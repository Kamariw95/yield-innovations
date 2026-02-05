"""LLM service with graceful degradation when no API key is configured."""

import json
import time

import structlog

from app.config import settings
from app.schemas.questionnaire import QuestionnaireInput
from app.schemas.recommendation import ProductRecommendation
from app.schemas.soil import SimpleSoilInput
from app.services.prompts import BRAND_VOICE, NARRATIVE_TEMPLATE, TALKING_POINTS_TEMPLATE

logger = structlog.get_logger()


class LLMService:
    """Wraps the Anthropic SDK for generating talking points and narrative sections.

    Falls back to static text from product data when LLM_API_KEY is not set.
    """

    def __init__(self) -> None:
        self.client = None
        self.model = "claude-sonnet-4-20250514"
        if settings.llm_api_key:
            try:
                import anthropic

                self.client = anthropic.Anthropic(api_key=settings.llm_api_key)
                logger.info("LLM service initialized with Anthropic API")
            except Exception as e:
                logger.warning("Failed to initialize Anthropic client", error=str(e))

    @property
    def is_available(self) -> bool:
        return self.client is not None

    def generate_talking_points(
        self,
        product: dict,
        recommendation: ProductRecommendation,
        questionnaire: QuestionnaireInput,
        soil: SimpleSoilInput,
    ) -> list[str]:
        """Generate 3-5 talking points for a product recommendation.

        Falls back to product what/why fields if LLM is unavailable.
        """
        if not self.is_available:
            return self._static_talking_points(product)

        prompt = TALKING_POINTS_TEMPLATE.format(
            product_name=product.get("name", ""),
            crop_type=questionnaire.crop_type.value,
            total_acres=questionnaire.total_acres,
            category=product.get("category", ""),
            application_type=recommendation.application_type,
            rate=recommendation.rate,
            what=product.get("what", ""),
            why=product.get("why", "")[:500],
            om_pct=soil.organic_matter_pct,
            cec=soil.cec,
            p_ppm=soil.phosphorus_ppm,
            k_ppm=soil.potassium_ppm,
            brand_voice=BRAND_VOICE,
        )

        try:
            start = time.time()
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}],
            )
            latency = time.time() - start
            text = response.content[0].text
            logger.info(
                "LLM talking points generated",
                product=product.get("slug"),
                latency_ms=round(latency * 1000),
                tokens=response.usage.input_tokens + response.usage.output_tokens,
            )
            # Parse bullet points
            points = [
                line.strip().lstrip("•-* ").strip()
                for line in text.strip().split("\n")
                if line.strip() and not line.strip().startswith("#")
            ]
            return points[:5] if points else self._static_talking_points(product)
        except Exception as e:
            logger.warning("LLM talking points failed, using static fallback", error=str(e))
            return self._static_talking_points(product)

    def generate_narrative_sections(
        self,
        recommendations: list[ProductRecommendation],
        questionnaire: QuestionnaireInput,
        soil: SimpleSoilInput,
        products_data: dict[str, dict],
    ) -> dict:
        """Generate narrative sections for the recommendation PDF.

        Falls back to a simple structured summary if LLM is unavailable.
        """
        if not self.is_available:
            return self._static_narrative(recommendations, questionnaire, soil)

        product_list = "\n".join(
            f"- {r.product_name} ({r.application_type}): {r.rate} — {r.rationale[:100]}"
            for r in recommendations
        )

        prompt = NARRATIVE_TEMPLATE.format(
            crop_type=questionnaire.crop_type.value,
            farmer_name=questionnaire.farmer_name,
            farm_name=questionnaire.farm_name,
            total_acres=questionnaire.total_acres,
            equipment=", ".join(e.value for e in questionnaire.equipment),
            om_pct=soil.organic_matter_pct,
            cec=soil.cec,
            ph=soil.ph,
            p_ppm=soil.phosphorus_ppm,
            k_ppm=soil.potassium_ppm,
            pct_below_critical=soil.pct_fields_below_critical,
            product_list=product_list,
            brand_voice=BRAND_VOICE,
        )

        try:
            start = time.time()
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                messages=[{"role": "user", "content": prompt}],
            )
            latency = time.time() - start
            text = response.content[0].text
            logger.info(
                "LLM narrative generated",
                latency_ms=round(latency * 1000),
                tokens=response.usage.input_tokens + response.usage.output_tokens,
            )
            # Try to parse as JSON
            try:
                # Find JSON in the response
                json_start = text.find("{")
                json_end = text.rfind("}") + 1
                if json_start >= 0 and json_end > json_start:
                    return json.loads(text[json_start:json_end])
            except json.JSONDecodeError:
                pass
            # Fall back to using raw text as executive summary
            return {"executive_summary": text, **self._static_narrative(recommendations, questionnaire, soil)}
        except Exception as e:
            logger.warning("LLM narrative failed, using static fallback", error=str(e))
            return self._static_narrative(recommendations, questionnaire, soil)

    def _static_talking_points(self, product: dict) -> list[str]:
        """Generate talking points from product what/why fields."""
        points = []
        what = product.get("what", "")
        why = product.get("why", "")

        if what:
            first_line = what.split("\n")[0].strip()
            if first_line:
                points.append(first_line)

        if why:
            for line in why.split("\n"):
                line = line.strip()
                if line and len(line) > 20 and not line.startswith("DID YOU"):
                    points.append(line)
                    if len(points) >= 3:
                        break

        return points if points else [f"{product.get('name', 'Product')} — see product guide for details."]

    def _static_narrative(
        self,
        recommendations: list[ProductRecommendation],
        questionnaire: QuestionnaireInput,
        soil: SimpleSoilInput,
    ) -> dict:
        """Generate a simple structured narrative without LLM."""
        crop = questionnaire.crop_type.value

        # Group by application type
        by_type: dict[str, list[ProductRecommendation]] = {}
        for r in recommendations:
            by_type.setdefault(r.application_type, []).append(r)

        exec_summary = (
            f"This recommendation plan for {questionnaire.farmer_name}'s {questionnaire.total_acres}-acre "
            f"{crop} operation includes {len(recommendations)} products across "
            f"{len(by_type)} application windows, aligned with the TAPS methodology."
        )

        soil_summary = (
            f"Soil analysis shows {soil.organic_matter_pct}% organic matter, "
            f"CEC of {soil.cec}, pH {soil.ph}, "
            f"P at {soil.phosphorus_ppm} ppm, and K at {soil.potassium_ppm} ppm. "
            f"{soil.pct_fields_below_critical}% of fields are below critical nutrient levels."
        )

        sections = {
            "executive_summary": exec_summary,
            "soil_summary": soil_summary,
        }

        for app_type in ("in-furrow", "2x2", "sidedress", "foliar"):
            key = f"{app_type.replace('-', '_')}_section"
            recs = by_type.get(app_type, [])
            if recs:
                products_text = "; ".join(f"{r.product_name} at {r.rate}" for r in recs)
                sections[key] = f"Recommended {app_type} products: {products_text}."
            else:
                sections[key] = ""

        sections["taps_alignment"] = (
            "This plan follows the TAPS (The Agronomic Profit System) methodology: "
            "addressing critical nutrient levels, spoon-feeding nutrition at key growth stages, "
            "and leveraging nanotechnology for maximum plant uptake efficiency."
        )

        return sections


# Singleton
llm_service = LLMService()
