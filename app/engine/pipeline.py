"""Main recommendation pipeline orchestrator."""

import uuid

import structlog

from app.constants import CONFIDENCE_SCORE_DIVISOR
from app.engine.eligibility import apply_crop_filter
from app.engine.filters import apply_equipment_filter, apply_sprayer_filter
from app.engine.rates import generate_rationale, get_rate_and_timing
from app.engine.scorer import score_products
from app.engine.thresholds import apply_soil_thresholds
from app.knowledge.competitor_catalog import competitor_catalog
from app.knowledge.product_catalog import catalog
from app.knowledge.product_guide import product_guide
from app.schemas.questionnaire import QuestionnaireInput
from app.schemas.recommendation import CustomerTestimonial, ProductRecommendation, RecommendationOutput
from app.schemas.soil import SimpleSoilInput

logger = structlog.get_logger()


class RecommendationPipeline:
    """Orchestrates the full recommendation pipeline.

    Pipeline: INPUT → SPRAYER CHECK → EQUIPMENT CHECK → CROP FILTER
              → SOIL THRESHOLDS → SCORING → RATES → recommendation_json
    """

    def run(
        self,
        questionnaire: QuestionnaireInput,
        soil: SimpleSoilInput,
        session_id: str | None = None,
    ) -> tuple[RecommendationOutput, dict]:
        """Run the full pipeline and return (output, rule_trace)."""
        run_id = str(uuid.uuid4())
        rule_trace: dict = {"run_id": run_id, "steps": []}

        logger.info("Pipeline starting", run_id=run_id, crop=questionnaire.crop_type.value)

        # Start with all products from catalog
        all_products = list(catalog.products)
        rule_trace["steps"].append({
            "step": "initial",
            "product_count": len(all_products),
        })

        # Step 1: Sprayer filter
        products, sprayer_removed = apply_sprayer_filter(
            all_products, questionnaire.sprayer_ownership
        )
        rule_trace["steps"].append({
            "step": "sprayer_filter",
            "ownership": questionnaire.sprayer_ownership.value,
            "kept": len(products),
            "removed": [p["slug"] for p in sprayer_removed],
        })

        # Step 2: Equipment filter
        products, equip_removed = apply_equipment_filter(
            products, questionnaire.equipment
        )
        rule_trace["steps"].append({
            "step": "equipment_filter",
            "equipment": [e.value for e in questionnaire.equipment],
            "kept": len(products),
            "removed": [p["slug"] for p in equip_removed],
        })

        # Step 3: Crop filter
        products, crop_removed = apply_crop_filter(
            products, questionnaire.crop_type
        )
        rule_trace["steps"].append({
            "step": "crop_filter",
            "crop": questionnaire.crop_type.value,
            "kept": len(products),
            "removed": [p["slug"] for p in crop_removed],
        })

        # Step 4: Soil thresholds
        products, soil_flags = apply_soil_thresholds(products, soil)
        rule_trace["steps"].append({
            "step": "soil_thresholds",
            "flags": {k: v for k, v in soil_flags.items() if v},
        })

        # Step 5: Scoring (includes upgrade path detection)
        scored_by_slot, scored_adjuvants, overall_confidence, upgrade_paths = score_products(
            products, soil_flags, questionnaire
        )
        rule_trace["steps"].append({
            "step": "scoring",
            "confidence": round(overall_confidence, 2),
            "upgrade_paths": upgrade_paths,
            "slots": {
                slot: [
                    {"slug": p["slug"], "score": round(s, 1)}
                    for p, s in items
                ]
                for slot, items in scored_by_slot.items()
            },
            "adjuvants": [
                {"slug": p["slug"], "score": round(s, 1)}
                for p, s in scored_adjuvants[:5]  # Top 5 adjuvants
            ],
        })

        # Step 6: Build recommendations with rates and rationale
        recommendations: list[ProductRecommendation] = []
        seen_slugs: set[str] = set()

        # Map slots to current product fields for comparison point lookup
        slot_to_current = {
            "in-furrow": questionnaire.current_in_furrow,
            "2x2": questionnaire.current_2x2,
            "sidedress": questionnaire.current_sidedress_additive,
            "hopper": questionnaire.current_hopper_treatment,
            "foliar": questionnaire.current_foliar,
        }

        for slot, scored_items in scored_by_slot.items():
            for product, score in scored_items:
                slug = product["slug"]
                if slug in seen_slugs:
                    continue
                seen_slugs.add(slug)

                rate, timing = get_rate_and_timing(product, slot, questionnaire)
                rationale = generate_rationale(product, slot, soil_flags, questionnaire)

                # Get talking points from educational content
                tp_data = catalog.get_talking_points(slug)
                talking_points: list[str] = []
                if tp_data:
                    if "positioning" in tp_data:
                        talking_points.append(tp_data["positioning"])
                    for key in ("keyInsight", "reframing", "callToAction"):
                        if key in tp_data:
                            talking_points.append(tp_data[key])

                # Add comparison talking points if this is an upgrade from a known competitor
                current_product = slot_to_current.get(slot)
                if current_product:
                    comparison_points = competitor_catalog.get_comparison_points(current_product)
                    if comparison_points:
                        # Prepend comparison points - these are the most valuable for the consultant
                        talking_points = comparison_points + talking_points
                        logger.debug(
                            "Added comparison points",
                            slug=slug,
                            current=current_product,
                            points=len(comparison_points),
                        )

                # Get testimonial from product guide (separate from talking points)
                testimonial_data = product_guide.get_testimonial_for_product(product["name"])
                testimonial = None
                if testimonial_data and testimonial_data.get("quote"):
                    testimonial = CustomerTestimonial(
                        customer=testimonial_data.get("customer", "Customer"),
                        location=testimonial_data.get("location"),
                        quote=testimonial_data["quote"],
                        yield_increase=testimonial_data.get("yield_increase"),
                    )

                rec = ProductRecommendation(
                    product_slug=slug,
                    product_name=product["name"],
                    category=product.get("category", ""),
                    application_type=slot,
                    rate=rate,
                    timing=timing,
                    rationale=rationale,
                    confidence=min(score / CONFIDENCE_SCORE_DIVISOR, 1.0),
                    talking_points=talking_points,
                    testimonial=testimonial,
                )
                recommendations.append(rec)

        rule_trace["steps"].append({
            "step": "final_recommendations",
            "count": len(recommendations),
            "products": [r.product_slug for r in recommendations],
        })

        output = RecommendationOutput(
            session_id=session_id or run_id,
            recommendations=recommendations,
            rule_trace=rule_trace,
            scoring_confidence=overall_confidence,
        )

        logger.info(
            "Pipeline complete",
            run_id=run_id,
            recommendation_count=len(recommendations),
            confidence=round(overall_confidence, 2),
        )

        return output, rule_trace
