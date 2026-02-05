"""Crop eligibility filter for the recommendation pipeline."""

import structlog

from app.schemas.questionnaire import CropType

logger = structlog.get_logger()


def apply_crop_filter(
    products: list[dict],
    crop_type: CropType,
) -> tuple[list[dict], list[dict]]:
    """Filter products that don't support the farmer's crop.

    Products with "all" in their crops list are always eligible.

    Returns (kept, removed) tuples for rule trace.
    """
    crop_value = crop_type.value
    kept = []
    removed = []

    for product in products:
        crops = product.get("crops", [])
        if crop_value in crops or "all" in crops:
            kept.append(product)
        else:
            removed.append(product)

    logger.info(
        "Crop filter applied",
        crop=crop_value,
        kept=len(kept),
        removed=len(removed),
    )
    return kept, removed
