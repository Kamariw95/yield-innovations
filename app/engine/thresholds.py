"""Soil threshold rules for the recommendation pipeline.

Thresholds are loaded from yi-product-guide.json lookup tables:
- Phosphorus critical level: 15 ppm (Ohio State University)
- Potassium critical level: varies by CEC (88-150 ppm)
- Response probability by nutrient level
"""

import structlog

from app.knowledge.product_guide import product_guide
from app.schemas.soil import SimpleSoilInput

logger = structlog.get_logger()


def apply_soil_thresholds(
    products: list[dict],
    soil: SimpleSoilInput,
) -> tuple[list[dict], dict]:
    """Apply soil-based threshold rules to adjust product prioritization.

    Rules (from yi-product-guide.json):
    - >30% fields below critical → Kickstart Plus is high priority (high P/K need)
    - ≤30% fields below critical → NKreaSe is preferred (maintenance + efficiency)
    - OM <3% → flag for HumiBond consideration
    - CEC ≤5 → sandy soil flag (HumiBond recommended, watch leaching)
    - P below critical → higher priority for phosphorus-containing products
    - K below critical (by CEC) → higher priority for potassium-containing products

    Returns (products, soil_flags) where soil_flags is metadata for scoring.
    """
    # Get thresholds from product guide (falls back to defaults if not loaded)
    p_critical = product_guide.get_p_critical_level()  # Default: 15 ppm
    k_critical = product_guide.get_k_critical_by_cec(soil.cec)  # Varies: 88-150 ppm by CEC

    # Get probability of yield response for P level
    p_response_probability = product_guide.get_p_response_probability(soil.phosphorus_ppm)

    flags: dict = {
        # Core decision flags
        "high_pct_below_critical": soil.pct_fields_below_critical > 30,
        "prefer_kickstart": soil.pct_fields_below_critical > 30,
        "prefer_nkrease": soil.pct_fields_below_critical <= 30,

        # Soil condition flags
        "low_organic_matter": soil.organic_matter_pct < 3.0,
        "sandy_soil": soil.cec <= 5.0,
        "high_ph": soil.ph > 7.0,

        # Nutrient deficiency flags (using product guide thresholds)
        "low_phosphorus": soil.phosphorus_ppm < p_critical,
        "low_potassium": soil.potassium_ppm < k_critical,

        # Response probability (from product guide lookup tables)
        "p_response_probability": p_response_probability,

        # Thresholds used (for transparency in rule trace)
        "_thresholds": {
            "p_critical_ppm": p_critical,
            "k_critical_ppm": k_critical,
            "k_critical_source": f"CEC {soil.cec}",
        },
    }

    logger.info(
        "Soil thresholds evaluated",
        om_pct=soil.organic_matter_pct,
        cec=soil.cec,
        pct_below_critical=soil.pct_fields_below_critical,
        p_ppm=soil.phosphorus_ppm,
        k_ppm=soil.potassium_ppm,
        ph=soil.ph,
        p_critical=p_critical,
        k_critical=k_critical,
        p_response_probability=p_response_probability,
        flags={k: v for k, v in flags.items() if v and not k.startswith("_")},
    )

    return products, flags
