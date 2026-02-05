"""Soil threshold rules for the recommendation pipeline."""

import structlog

from app.schemas.soil import SimpleSoilInput

logger = structlog.get_logger()


def apply_soil_thresholds(
    products: list[dict],
    soil: SimpleSoilInput,
) -> tuple[list[dict], dict]:
    """Apply soil-based threshold rules to adjust product prioritization.

    Rules:
    - >30% fields below critical → Kickstart Plus is high priority (high P/K need)
    - ≤30% fields below critical → NKreaSe is preferred (maintenance + efficiency)
    - OM <3% → flag for HumiBond consideration
    - CEC ≤5 → sandy soil flag (HumiBond recommended, watch leaching)
    - P <15 ppm → higher priority for phosphorus-containing products
    - K <100 ppm → higher priority for potassium-containing products

    Returns (products, soil_flags) where soil_flags is metadata for scoring.
    """
    flags: dict = {
        "high_pct_below_critical": soil.pct_fields_below_critical > 30,
        "low_organic_matter": soil.organic_matter_pct < 3.0,
        "sandy_soil": soil.cec <= 5.0,
        "low_phosphorus": soil.phosphorus_ppm < 15.0,
        "low_potassium": soil.potassium_ppm < 100.0,
        "high_ph": soil.ph > 7.0,
        "prefer_kickstart": soil.pct_fields_below_critical > 30,
        "prefer_nkrease": soil.pct_fields_below_critical <= 30,
    }

    logger.info(
        "Soil thresholds evaluated",
        om_pct=soil.organic_matter_pct,
        cec=soil.cec,
        pct_below_critical=soil.pct_fields_below_critical,
        p_ppm=soil.phosphorus_ppm,
        k_ppm=soil.potassium_ppm,
        ph=soil.ph,
        flags={k: v for k, v in flags.items() if v},
    )

    return products, flags
