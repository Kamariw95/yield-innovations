"""Score remaining product candidates per application slot."""

import structlog

from app.schemas.questionnaire import CropType, EquipmentType, QuestionnaireInput
from app.schemas.soil import SimpleSoilInput

logger = structlog.get_logger()

# Application slots in priority order
APPLICATION_SLOTS = ["in-furrow", "2x2", "sidedress", "foliar"]

# Foundational products (recommended for every grower)
FOUNDATIONAL_SLUGS = {
    "energiz-bolt",
    "energiz-spark",
    "vitaliz-gold",
    "vitaliz-silver",
    "nkrease",
    "elevate",
    "elevate-complete",
}

# Category priority within each slot
CATEGORY_SLOT_MAP: dict[str, list[str]] = {
    "in-furrow": ["in-furrow-starter", "starter", "specialty"],
    "2x2": ["starter", "sidedress", "nanotech-additive"],
    "sidedress": ["sidedress", "starter", "nanotech-additive"],
    "foliar": ["foliar", "nanotech-additive", "adjuvant", "specialty"],
}

# "Complete" variants are preferred over base products
COMPLETE_BONUS = 10

# Max products to recommend per slot
MAX_PER_SLOT = 3


def _score_product(
    product: dict,
    slot: str,
    soil_flags: dict,
    questionnaire: QuestionnaireInput,
) -> float:
    """Score a single product for a given application slot."""
    score = 0.0
    slug = product.get("slug", "")
    category = product.get("category", "")
    app_types = set(product.get("application_type", []))

    # Must be applicable to this slot
    if slot not in app_types and slot != "foliar":
        return -1.0
    if slot == "foliar" and "foliar" not in app_types:
        return -1.0

    # Base score: foundational products get a boost
    if slug in FOUNDATIONAL_SLUGS:
        score += 20

    # Category match for this slot
    slot_categories = CATEGORY_SLOT_MAP.get(slot, [])
    if category in slot_categories:
        idx = slot_categories.index(category)
        score += 15 - (idx * 3)  # Higher score for primary category

    # "Complete" variants preferred
    if "complete" in slug:
        score += COMPLETE_BONUS

    # Soil-driven scoring
    if soil_flags.get("high_pct_below_critical"):
        if slug == "kickstart":
            score += 25  # Strong preference
        if "phosphorus" in product.get("why", "").lower() or "12" in product.get("analysis", ""):
            score += 5
    elif soil_flags.get("prefer_nkrease"):
        if slug == "nkrease":
            score += 25

    if soil_flags.get("low_organic_matter") or soil_flags.get("sandy_soil"):
        if slug == "humibond":
            score += 15
        if "humibond" in product.get("derived_from", "").lower():
            score += 5

    if soil_flags.get("low_phosphorus"):
        analysis = product.get("analysis", "")
        # Products with phosphorus in analysis (e.g., 8-19-3 has 19% P)
        parts = analysis.split("-")
        if len(parts) >= 2:
            try:
                p_value = float(parts[1].split("S")[0].split(".")[0])
                if p_value > 0:
                    score += 8
            except (ValueError, IndexError):
                pass

    if soil_flags.get("low_potassium"):
        if "potassium" in product.get("why", "").lower() or "ka" in slug:
            score += 8
        if slug == "nanobond-ka":
            score += 10

    if soil_flags.get("high_ph"):
        if slug == "nanobond-mn":
            score += 10  # Mn deficiency common in high pH soils

    # Crop-specific scoring
    crop = questionnaire.crop_type
    if crop == CropType.corn:
        if slug in ("kernelfiller", "kernelfiller-complete"):
            score += 10 if slot == "foliar" else 0
        if slug == "znb":
            score += 5 if slot in ("2x2", "sidedress") else 0
    elif crop == CropType.soybeans:
        if slug in ("podfiller", "podfiller-complete"):
            score += 15 if slot == "foliar" else 0
        if slug == "jumpstart-sb":
            score += 15 if slot == "in-furrow" else 0
    elif crop == CropType.wheat:
        if slug == "headfiller":
            score += 15 if slot == "foliar" else 0

    # Nitrogen approach alignment
    if questionnaire.nitrogen_approach is not None:
        if questionnaire.nitrogen_approach.value in ("sidedress", "split_applied"):
            if category == "sidedress" and slot in ("2x2", "sidedress"):
                score += 5

    # Disease pressure alignment
    if questionnaire.disease_pressure.value == "high":
        if "disease" in product.get("why", "").lower():
            score += 5

    return score


def score_products(
    products: list[dict],
    soil_flags: dict,
    questionnaire: QuestionnaireInput,
) -> tuple[dict[str, list[tuple[dict, float]]], float]:
    """Score all products across application slots.

    Returns:
        scored_by_slot: dict mapping slot name to list of (product, score) sorted descending
        overall_confidence: float 0-1 representing scoring confidence
    """
    # Determine which slots the farmer can use
    available_slots = set()
    for equip in questionnaire.equipment:
        mapping = {
            EquipmentType.in_furrow: "in-furrow",
            EquipmentType.two_by_two: "2x2",
            EquipmentType.sidedress: "sidedress",
            EquipmentType.foliar_sprayer: "foliar",
            EquipmentType.y_drop: "sidedress",  # Y-drop maps to sidedress slot
        }
        slot = mapping.get(equip)
        if slot:
            available_slots.add(slot)

    scored_by_slot: dict[str, list[tuple[dict, float]]] = {}
    all_scores: list[float] = []

    for slot in APPLICATION_SLOTS:
        if slot not in available_slots:
            continue

        slot_scores: list[tuple[dict, float]] = []
        for product in products:
            score = _score_product(product, slot, soil_flags, questionnaire)
            if score > 0:
                slot_scores.append((product, score))
                all_scores.append(score)

        # Sort by score descending
        slot_scores.sort(key=lambda x: x[1], reverse=True)
        scored_by_slot[slot] = slot_scores[:MAX_PER_SLOT]

    # Calculate overall confidence
    if all_scores:
        max_possible = max(all_scores)
        avg_score = sum(s for _, s in _flatten(scored_by_slot)) / max(
            len(list(_flatten(scored_by_slot))), 1
        )
        overall_confidence = min(avg_score / max(max_possible, 1), 1.0)
    else:
        overall_confidence = 0.0

    # If confidence is too low, fall back to rule-based ordering
    if overall_confidence < 0.3:
        logger.warning("Low scoring confidence, using rule-based fallback", confidence=overall_confidence)
        overall_confidence = max(overall_confidence, 0.3)

    logger.info(
        "Products scored",
        slots=list(scored_by_slot.keys()),
        products_per_slot={k: len(v) for k, v in scored_by_slot.items()},
        confidence=round(overall_confidence, 2),
    )
    return scored_by_slot, overall_confidence


def _flatten(scored_by_slot: dict[str, list[tuple[dict, float]]]) -> list[tuple[dict, float]]:
    result = []
    for items in scored_by_slot.values():
        result.extend(items)
    return result
