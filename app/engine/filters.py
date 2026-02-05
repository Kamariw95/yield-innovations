"""Sprayer and equipment filters for the recommendation pipeline."""

import structlog

from app.schemas.questionnaire import EquipmentType, SprayerOwnership

logger = structlog.get_logger()

# Categories that require a sprayer
SPRAYER_DEPENDENT_CATEGORIES = {"foliar", "adjuvant", "nanotech-additive"}

# Map equipment types to product application types
EQUIPMENT_TO_APP_TYPE: dict[EquipmentType, set[str]] = {
    EquipmentType.in_furrow: {"in-furrow"},
    EquipmentType.two_by_two: {"2x2"},
    EquipmentType.sidedress: {"sidedress"},
    EquipmentType.foliar_sprayer: {"foliar"},
    EquipmentType.y_drop: {"y-drop"},
}


def apply_sprayer_filter(
    products: list[dict],
    sprayer_ownership: SprayerOwnership,
) -> tuple[list[dict], list[dict]]:
    """Filter products based on sprayer ownership.

    - third_party_retailer: eliminate foliar, adjuvant, nanotech products
      (retailer may not carry YI products)
    - none: eliminate foliar products (can't spray at all)
    - neighbor_friend: keep all (friend will spray what you provide)
    - owns: keep all

    Returns (kept, removed) tuples for rule trace.
    """
    if sprayer_ownership in (SprayerOwnership.owns, SprayerOwnership.neighbor_friend):
        return products, []

    kept = []
    removed = []

    for product in products:
        category = product.get("category", "")
        app_types = set(product.get("application_type", []))

        if sprayer_ownership == SprayerOwnership.third_party_retailer:
            # Remove products that are sprayer-dependent categories
            if category in SPRAYER_DEPENDENT_CATEGORIES:
                removed.append(product)
                continue
        elif sprayer_ownership == SprayerOwnership.none:
            # Remove products that can ONLY be applied via foliar
            non_foliar_types = app_types - {"foliar", "dry-blend"}
            if not non_foliar_types and category in SPRAYER_DEPENDENT_CATEGORIES:
                removed.append(product)
                continue

        kept.append(product)

    logger.info(
        "Sprayer filter applied",
        ownership=sprayer_ownership.value,
        kept=len(kept),
        removed=len(removed),
    )
    return kept, removed


def apply_equipment_filter(
    products: list[dict],
    equipment: list[EquipmentType],
) -> tuple[list[dict], list[dict]]:
    """Filter products based on available equipment.

    A product is kept if it has at least one application type that matches
    the farmer's equipment. Products with 'dry-blend' as an option are
    always kept since that doesn't require specialized equipment.
    """
    if not equipment:
        # No equipment specified — only keep products that can be dry-blended
        kept = []
        removed = []
        for product in products:
            app_types = set(product.get("application_type", []))
            if "dry-blend" in app_types:
                kept.append(product)
            else:
                removed.append(product)
        return kept, removed

    # Build set of application types the farmer can do
    available_app_types = {"dry-blend"}  # Always available
    for equip in equipment:
        available_app_types.update(EQUIPMENT_TO_APP_TYPE.get(equip, set()))

    kept = []
    removed = []

    for product in products:
        product_app_types = set(product.get("application_type", []))
        if product_app_types.intersection(available_app_types):
            kept.append(product)
        else:
            removed.append(product)

    logger.info(
        "Equipment filter applied",
        equipment=[e.value for e in equipment],
        available_app_types=sorted(available_app_types),
        kept=len(kept),
        removed=len(removed),
    )
    return kept, removed
