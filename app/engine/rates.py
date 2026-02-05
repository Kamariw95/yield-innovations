"""Rate lookup and rationale generation for recommended products."""

import structlog

from app.knowledge.product_catalog import catalog
from app.schemas.questionnaire import CropType, QuestionnaireInput

logger = structlog.get_logger()


def get_rate_and_timing(
    product: dict,
    slot: str,
    questionnaire: QuestionnaireInput,
) -> tuple[str, str]:
    """Extract the appropriate rate and timing for a product in a given slot.

    Returns (rate, timing) strings.
    """
    rates = product.get("application_rates", [])
    how = product.get("how", "")
    crop = questionnaire.crop_type

    # Try to extract rate for the specific application slot
    rate = _extract_rate_for_slot(rates, how, slot, crop)
    timing = _extract_timing(how, slot, crop)

    return rate, timing


def _extract_rate_for_slot(
    rates: list[str],
    how: str,
    slot: str,
    crop: CropType,
) -> str:
    """Extract the most appropriate rate for the given slot."""
    how_lower = how.lower()

    # Slot-specific keywords to look for in the 'how' text
    slot_keywords = {
        "in-furrow": ["in-furrow", "in furrow"],
        "2x2": ["2x2", "2x2x2"],
        "sidedress": ["sidedress", "side dress", "y-drop"],
        "foliar": ["foliar", "spray"],
    }

    keywords = slot_keywords.get(slot, [])

    # Search 'how' text for slot-specific rate mentions
    for keyword in keywords:
        idx = how_lower.find(keyword)
        if idx != -1:
            # Look for rate patterns near this keyword
            context = how[max(0, idx - 50) : idx + 150]
            rate = _find_rate_in_text(context)
            if rate:
                return rate

    # Crop-specific rate search
    crop_name = crop.value.upper()
    if crop_name in how.upper():
        idx = how.upper().find(crop_name)
        context = how[idx : idx + 200]
        rate = _find_rate_in_text(context)
        if rate:
            return rate

    # Fall back to first listed rate
    if rates:
        return rates[0]

    return "See product label"


def _find_rate_in_text(text: str) -> str | None:
    """Find a rate pattern like '3-5 Gal/A' or '1 qt/A' in text."""
    import re

    patterns = [
        r"(\d+(?:-\d+)?\s*(?:gal|qt|pt|oz)\.?/\s*A\.?)",
        r"(\d+(?:\.\d+)?\s*(?:gal|qt|pt|oz)\.?/\s*A\.?)",
        r"at\s+(\d+(?:-\d+)?\s*(?:gal|qt|pt|oz)\.?/\s*A\.?)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None


def _extract_timing(how: str, slot: str, crop: CropType) -> str:
    """Extract timing information from the 'how' text."""
    how_lower = how.lower()

    # Crop + slot specific timing defaults
    crop_timing = {
        CropType.corn: {
            "in-furrow": "At planting",
            "2x2": "At planting or sidedress",
            "sidedress": "V4-V8",
            "foliar": "V5-VT or R3 with fungicide",
        },
        CropType.soybeans: {
            "in-furrow": "At planting",
            "2x2": "At planting",
            "sidedress": "Vegetative stages",
            "foliar": "V8-R3 with or without fungicide",
        },
        CropType.wheat: {
            "in-furrow": "At planting",
            "2x2": "Topdress with UAN",
            "sidedress": "With nitrogen application",
            "foliar": "Feekes 9-10.5 with fungicide",
        },
        CropType.alfalfa: {
            "in-furrow": "At planting",
            "2x2": "Not applicable",
            "sidedress": "Not applicable",
            "foliar": "7 days after cutting",
        },
    }

    # Check for specific growth stage mentions in how text
    import re

    stage_patterns = [
        r"(V\d+\s*-\s*(?:V|R)\d+)",
        r"(R\d+\s*-\s*R\d+)",
        r"(Feekes\s+\d+(?:\.\d+)?(?:\s*-\s*\d+(?:\.\d+)?)?)",
        r"(from\s+(?:V|R)\d+\s*(?:to|-)?\s*(?:V|R)\d+)",
    ]
    for pattern in stage_patterns:
        match = re.search(pattern, how, re.IGNORECASE)
        if match:
            return match.group(1).strip()

    # Fall back to crop/slot defaults
    return crop_timing.get(crop, {}).get(slot, "Consult product label")


def generate_rationale(
    product: dict,
    slot: str,
    soil_flags: dict,
    questionnaire: QuestionnaireInput,
) -> str:
    """Generate a rationale string explaining why this product was recommended."""
    parts = []
    slug = product.get("slug", "")
    name = product.get("name", "")
    category = product.get("category", "")

    # Base rationale from product 'why' field
    why = product.get("why", "")
    if why:
        # Take first sentence or first 200 chars
        first_sentence = why.split("\n")[0].strip()
        if len(first_sentence) > 200:
            first_sentence = first_sentence[:200] + "..."
        parts.append(first_sentence)

    # Soil-driven rationale
    if soil_flags.get("high_pct_below_critical") and slug == "kickstart":
        parts.append(
            "Recommended due to >30% of fields below critical nutrient levels. "
            "Contains 20% more orthophosphate than 10-34-0."
        )
    elif soil_flags.get("prefer_nkrease") and slug == "nkrease":
        parts.append(
            "Fields are near maintenance levels. NKreaSe provides efficient nutrient delivery "
            "with HumiBond and NanoBond technology."
        )

    if soil_flags.get("low_organic_matter") and slug == "humibond":
        parts.append(
            f"Low organic matter ({questionnaire.crop_type.value} field at <3% OM) "
            "makes HumiBond's CEC of 306 especially valuable for holding nutrients."
        )

    if soil_flags.get("low_potassium") and "ka" in slug:
        parts.append(
            "Low potassium levels make readily available potassium acetate important. "
            "KA requires only 23% soil moisture vs 85% for 0-0-60."
        )

    if not parts:
        parts.append(f"{name} supports the {slot} application slot for {questionnaire.crop_type.value}.")

    return " ".join(parts)
