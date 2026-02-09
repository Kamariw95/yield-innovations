"""Score remaining product candidates per application slot."""

import structlog

from app.constants import (
    ADJUVANT_BASE_SCORE,
    ADJUVANT_CATEGORIES,
    ADJUVANT_CROP_OIL_BONUS,
    ADJUVANT_CROP_SPECIFIC_BONUS,
    ADJUVANT_DEFOAMER_BONUS,
    ADJUVANT_DRIFT_CONTROL_BONUS,
    ADJUVANT_SURFACTANT_BONUS,
    ADJUVANT_TANK_CLEANER_BONUS,
    ADJUVANT_WATER_CONDITIONER_BONUS,
    APPLICATION_SLOTS,
    CATEGORY_PRIORITY_BONUS,
    CATEGORY_PRIORITY_DECAY,
    CATEGORY_SLOT_MAP,
    COMPLETE_VARIANT_BONUS,
    CORN_PRODUCTS,
    CROP_MINOR_BONUS,
    CROP_SECONDARY_BONUS,
    CROP_SPECIFIC_BONUS,
    FOUNDATIONAL_PRODUCT_BONUS,
    MAX_PRODUCTS_PER_SLOT,
    MIN_CONFIDENCE_THRESHOLD,
    SOIL_FLAG_BONUS_HIGH,
    SOIL_FLAG_BONUS_LOW,
    SOIL_FLAG_BONUS_MEDIUM,
    SOYBEAN_PRODUCTS,
    TAPS_STEP_BONUSES,
    UPGRADE_PATH_BONUS,
    WHEAT_PRODUCTS,
)
from app.knowledge.competitor_catalog import competitor_catalog
from app.schemas.questionnaire import CropType, EquipmentType, QuestionnaireInput
from app.schemas.rules import (
    EquipmentValue,
    NitrogenApproachValue,
    SoilFlagValue,
)

logger = structlog.get_logger()


def _evaluate_product_rules(
    product: dict,
    questionnaire: QuestionnaireInput,
    soil_flags: dict,
) -> tuple[float, list[str]]:
    """Evaluate product-specific rules from products.json.

    Rules use standardized enum values defined in app.schemas.rules:
    - EquipmentValue: in_furrow, two_by_two, sidedress, foliar_sprayer, y_drop
    - SoilFlagValue: low_phosphorus, low_potassium, sandy_soil, etc.
    - NitrogenApproachValue: sidedress, pre_plant, split_applied

    Returns:
        (total_boost, list of rationales from matched rules)
    """
    rules = product.get("rules", [])
    if not rules:
        return 0.0, []

    total_boost = 0.0
    matched_rationales: list[str] = []

    # Convert equipment to set of valid enum values
    equipment_values = {e.value for e in questionnaire.equipment}

    # Build current products list for matching
    current_products = []
    for field in [
        questionnaire.current_in_furrow,
        questionnaire.current_2x2,
        questionnaire.current_sidedress_additive,
        questionnaire.current_hopper_treatment,
        questionnaire.current_foliar,
    ]:
        if field:
            current_products.append(field.lower())

    for rule in rules:
        when = rule.get("when", {})
        matched = True

        # Check has_equipment condition (uses EquipmentValue enum)
        if "has_equipment" in when:
            required = set(when["has_equipment"])
            # Validate values are valid EquipmentValue
            for val in required:
                if val not in [e.value for e in EquipmentValue]:
                    logger.warning("Invalid equipment value in rule", value=val, rule_id=rule.get("id"))
            if not required.issubset(equipment_values):
                matched = False

        # Check not_has_equipment condition (uses EquipmentValue enum)
        if matched and "not_has_equipment" in when:
            excluded = set(when["not_has_equipment"])
            for val in excluded:
                if val not in [e.value for e in EquipmentValue]:
                    logger.warning("Invalid equipment value in rule", value=val, rule_id=rule.get("id"))
            if excluded.intersection(equipment_values):
                matched = False

        # Check soil_flag condition (uses SoilFlagValue enum)
        if matched and "soil_flag" in when:
            flag_name = when["soil_flag"]
            if flag_name not in [f.value for f in SoilFlagValue]:
                logger.warning("Invalid soil flag in rule", flag=flag_name, rule_id=rule.get("id"))
            if not soil_flags.get(flag_name):
                matched = False

        # Check current_product_contains condition (free text for fuzzy matching)
        if matched and "current_product_contains" in when:
            search_terms = [t.lower() for t in when["current_product_contains"]]
            found = False
            for current in current_products:
                for term in search_terms:
                    if term in current:
                        found = True
                        break
                if found:
                    break
            if not found:
                matched = False

        # Check nitrogen_approach condition (uses NitrogenApproachValue enum)
        if matched and "nitrogen_approach" in when:
            valid_approaches = when["nitrogen_approach"]
            for val in valid_approaches:
                if val not in [n.value for n in NitrogenApproachValue]:
                    logger.warning("Invalid nitrogen approach in rule", value=val, rule_id=rule.get("id"))
            if questionnaire.nitrogen_approach is None:
                matched = False
            elif questionnaire.nitrogen_approach.value not in valid_approaches:
                matched = False

        # Check crop_type condition
        if matched and "crop_type" in when:
            valid_crops = when["crop_type"]
            if questionnaire.crop_type.value not in valid_crops:
                matched = False

        # Check sprayer_ownership condition
        if matched and "sprayer_ownership" in when:
            valid_ownership = when["sprayer_ownership"]
            if questionnaire.sprayer_ownership.value not in valid_ownership:
                matched = False

        if matched:
            boost = rule.get("boost", 0)
            total_boost += boost
            rationale = rule.get("rationale", "")
            if rationale:
                matched_rationales.append(rationale)
            logger.debug(
                "Product rule matched",
                product=product.get("slug"),
                rule_id=rule.get("id"),
                boost=boost,
            )

    return total_boost, matched_rationales

# Note: All scoring constants are now in app/constants.py with documentation.
# Foundational products (from product guide): Ethos Elite LFR, Xyway LFR, NanoBond 4Z
# These are recommended broadly; Personalized products depend on farm situation.


def _get_upgrade_paths(questionnaire: QuestionnaireInput) -> dict[str, str]:
    """Extract upgrade paths from questionnaire's current product fields.

    Returns:
        dict mapping slot to YI replacement slug, e.g. {"sidedress": "nkrease"}
    """
    upgrade_paths: dict[str, str] = {}

    # Check each current product field against known competitors
    slot_field_map = [
        ("in-furrow", questionnaire.current_in_furrow),
        ("2x2", questionnaire.current_2x2),
        ("sidedress", questionnaire.current_sidedress_additive),
        ("hopper", questionnaire.current_hopper_treatment),
        ("foliar", questionnaire.current_foliar),
    ]

    for slot, current_product in slot_field_map:
        if current_product:
            replacement = competitor_catalog.get_replacement_slug(current_product)
            if replacement:
                upgrade_paths[slot] = replacement
                logger.debug(
                    "Upgrade path detected",
                    slot=slot,
                    current=current_product,
                    replacement=replacement,
                )

    return upgrade_paths


def _score_adjuvant(
    product: dict,
    questionnaire: QuestionnaireInput,
) -> float:
    """Score an adjuvant product for spray tank enhancement.

    Adjuvants are scored separately from main agronomic products.
    They enhance herbicide/fungicide applications rather than providing
    direct nutritional or yield benefits.
    """
    score = 0.0
    slug = product.get("slug", "")

    # Base score for all adjuvants
    score += ADJUVANT_BASE_SCORE

    # Surfactants - useful for most foliar applications
    if slug in ADJUVANT_CATEGORIES.get("surfactant", ()):
        score += ADJUVANT_SURFACTANT_BONUS
        # CobSafe specifically for pre-tassel corn (APE-free)
        if slug == "cobsafe-1q" and questionnaire.crop_type == CropType.corn:
            score += ADJUVANT_CROP_SPECIFIC_BONUS

    # Drift control - important for aerial or windy conditions
    if slug in ADJUVANT_CATEGORIES.get("drift_control", ()):
        score += ADJUVANT_DRIFT_CONTROL_BONUS
        # TargetLock for aerial applications
        if slug == "targetlock":
            score += 3

    # Crop oils and MSO - for burndown effectiveness
    if slug in ADJUVANT_CATEGORIES.get("crop_oil", ()) or slug in ADJUVANT_CATEGORIES.get("mso", ()):
        score += ADJUVANT_CROP_OIL_BONUS

    # Water conditioner - protects glyphosate from hard water
    if slug in ADJUVANT_CATEGORIES.get("water_conditioner", ()):
        score += ADJUVANT_WATER_CONDITIONER_BONUS

    # Tank cleaner - always useful
    if slug in ADJUVANT_CATEGORIES.get("tank_cleaner", ()):
        score += ADJUVANT_TANK_CLEANER_BONUS

    # Defoamer - situational
    if slug in ADJUVANT_CATEGORIES.get("defoamer", ()):
        score += ADJUVANT_DEFOAMER_BONUS

    return score


def _score_product(
    product: dict,
    slot: str,
    soil_flags: dict,
    questionnaire: QuestionnaireInput,
    upgrade_paths: dict[str, str] | None = None,
) -> float:
    """Score a single product for a given application slot.

    Args:
        product: Product dict from catalog
        slot: Application slot (in-furrow, 2x2, sidedress, foliar)
        soil_flags: Soil condition flags from threshold analysis
        questionnaire: Farmer questionnaire input
        upgrade_paths: Optional dict mapping slot -> YI replacement slug for upgrade scoring
    """
    score = 0.0
    slug = product.get("slug", "")
    category = product.get("category", "")
    app_types = set(product.get("application_type", []))

    # Adjuvants are scored separately - skip in main scoring
    if product.get("type") == "Adjuvant":
        return -1.0

    # Must be applicable to this slot
    if slot not in app_types and slot != "foliar":
        return -1.0
    if slot == "foliar" and "foliar" not in app_types:
        return -1.0

    # Base score: Foundational products get a boost (from product guide classification)
    if product.get("type") == "Foundational":
        score += FOUNDATIONAL_PRODUCT_BONUS

    # UPGRADE PATH SCORING - the most important signal (85% of recommendations)
    # If this product is the YI replacement for what they're currently using, big boost
    if upgrade_paths:
        if upgrade_paths.get(slot) == slug:
            score += UPGRADE_PATH_BONUS
            logger.debug("Upgrade path match", slug=slug, slot=slot)
        # Also check base slug for "complete" variants
        # e.g., if upgrade path is "kickstart", also boost "kickstart-complete"
        base_slug = slug.rsplit("-complete", 1)[0] if slug.endswith("-complete") else None
        if base_slug and upgrade_paths.get(slot) == base_slug:
            score += UPGRADE_PATH_BONUS + COMPLETE_VARIANT_BONUS
            logger.debug("Upgrade path match (complete variant)", slug=slug, slot=slot)

    # TAPS step scoring - bonuses defined in constants
    taps_step = product.get("taps_step")
    if taps_step in TAPS_STEP_BONUSES:
        score += TAPS_STEP_BONUSES[taps_step]

    # Category match for this slot
    slot_categories = CATEGORY_SLOT_MAP.get(slot, ())
    if category in slot_categories:
        idx = slot_categories.index(category)
        score += CATEGORY_PRIORITY_BONUS - (idx * CATEGORY_PRIORITY_DECAY)

    # "Complete" variants preferred
    if "complete" in slug:
        score += COMPLETE_VARIANT_BONUS

    # Soil-driven scoring
    if soil_flags.get("high_pct_below_critical"):
        if slug == "kickstart":
            score += SOIL_FLAG_BONUS_HIGH
        if "phosphorus" in product.get("why", "").lower() or "12" in product.get("analysis", ""):
            score += CROP_MINOR_BONUS
    elif soil_flags.get("prefer_nkrease"):
        if slug == "nkrease":
            score += SOIL_FLAG_BONUS_HIGH

    if soil_flags.get("low_organic_matter") or soil_flags.get("sandy_soil"):
        if slug == "humibond":
            score += SOIL_FLAG_BONUS_MEDIUM
        if "humibond" in product.get("derived_from", "").lower():
            score += CROP_MINOR_BONUS

    if soil_flags.get("low_phosphorus"):
        from app.schemas.product import parse_npk_from_analysis

        npk = parse_npk_from_analysis(product.get("analysis", ""))
        if npk and npk[1] > 0:  # Has phosphorus
            score += SOIL_FLAG_BONUS_LOW

    if soil_flags.get("low_potassium"):
        if "potassium" in product.get("why", "").lower() or "ka" in slug:
            score += SOIL_FLAG_BONUS_LOW
        if slug == "nanobond-ka":
            score += CROP_SECONDARY_BONUS

    if soil_flags.get("high_ph"):
        if slug == "nanobond-mn":
            score += CROP_SECONDARY_BONUS  # Mn deficiency common in high pH soils

    # Crop-specific scoring using constants
    crop = questionnaire.crop_type
    if crop == CropType.corn:
        if slug in CORN_PRODUCTS:
            if slug in ("kernelfiller", "kernelfiller-complete") and slot == "foliar":
                score += CROP_SECONDARY_BONUS
            elif slug == "znb" and slot in ("2x2", "sidedress"):
                score += CROP_MINOR_BONUS
    elif crop == CropType.soybeans:
        if slug in SOYBEAN_PRODUCTS:
            if slug in ("podfiller", "podfiller-complete") and slot == "foliar":
                score += CROP_SPECIFIC_BONUS
            elif slug == "jumpstart-sb" and slot == "in-furrow":
                score += CROP_SPECIFIC_BONUS
    elif crop == CropType.wheat:
        if slug in WHEAT_PRODUCTS:
            if slug == "headfiller" and slot == "foliar":
                score += CROP_SPECIFIC_BONUS

    # Nitrogen approach alignment
    if questionnaire.nitrogen_approach is not None:
        if questionnaire.nitrogen_approach.value in ("sidedress", "split_applied"):
            if category == "sidedress" and slot in ("2x2", "sidedress"):
                score += CROP_MINOR_BONUS

    # Disease pressure alignment
    if questionnaire.disease_pressure.value == "high":
        if "disease" in product.get("why", "").lower():
            score += CROP_MINOR_BONUS

    # Product-specific rules from products.json (extracted from Ryan's transcripts)
    rule_boost, rule_rationales = _evaluate_product_rules(product, questionnaire, soil_flags)
    if rule_boost != 0:
        score += rule_boost
        logger.debug(
            "Applied product rules",
            slug=slug,
            rule_boost=rule_boost,
            rationales=len(rule_rationales),
        )

    return score


def score_products(
    products: list[dict],
    soil_flags: dict,
    questionnaire: QuestionnaireInput,
) -> tuple[dict[str, list[tuple[dict, float]]], list[tuple[dict, float]], float, dict[str, str]]:
    """Score all products across application slots.

    Returns:
        scored_by_slot: dict mapping slot name to list of (product, score) sorted descending
        scored_adjuvants: list of (adjuvant, score) sorted descending - spray tank enhancements
        overall_confidence: float 0-1 representing scoring confidence
        upgrade_paths: dict mapping slot to YI replacement slug (for talking point generation)
    """
    # Detect upgrade paths from what farmer is currently using
    upgrade_paths = _get_upgrade_paths(questionnaire)
    if upgrade_paths:
        logger.info("Upgrade paths detected", paths=upgrade_paths)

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
            score = _score_product(product, slot, soil_flags, questionnaire, upgrade_paths)
            if score > 0:
                slot_scores.append((product, score))
                all_scores.append(score)

        # Sort by score descending
        slot_scores.sort(key=lambda x: x[1], reverse=True)
        scored_by_slot[slot] = slot_scores[:MAX_PRODUCTS_PER_SLOT]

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
    if overall_confidence < MIN_CONFIDENCE_THRESHOLD:
        logger.warning("Low scoring confidence, using rule-based fallback", confidence=overall_confidence)
        overall_confidence = max(overall_confidence, MIN_CONFIDENCE_THRESHOLD)

    # Score adjuvants separately (only if farmer owns sprayer)
    scored_adjuvants: list[tuple[dict, float]] = []
    if "foliar" in available_slots:  # Implies they have spraying capability
        for product in products:
            if product.get("type") == "Adjuvant":
                adj_score = _score_adjuvant(product, questionnaire)
                if adj_score > 0:
                    scored_adjuvants.append((product, adj_score))
        scored_adjuvants.sort(key=lambda x: x[1], reverse=True)

    logger.info(
        "Products scored",
        slots=list(scored_by_slot.keys()),
        products_per_slot={k: len(v) for k, v in scored_by_slot.items()},
        adjuvants_scored=len(scored_adjuvants),
        confidence=round(overall_confidence, 2),
        upgrade_paths=upgrade_paths,
    )
    return scored_by_slot, scored_adjuvants, overall_confidence, upgrade_paths


def _flatten(scored_by_slot: dict[str, list[tuple[dict, float]]]) -> list[tuple[dict, float]]:
    result = []
    for items in scored_by_slot.values():
        result.extend(items)
    return result
