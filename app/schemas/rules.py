"""Product rule schema - defines valid conditions for product-specific rules.

Rules are stored in products.json and evaluated by the scorer.
This schema ensures rules use valid values that match our enums.
"""

from enum import Enum

from pydantic import BaseModel, Field


class RuleConditionType(str, Enum):
    """Valid condition types for product rules."""

    has_equipment = "has_equipment"
    not_has_equipment = "not_has_equipment"
    soil_flag = "soil_flag"
    current_product_contains = "current_product_contains"
    nitrogen_approach = "nitrogen_approach"
    crop_type = "crop_type"
    sprayer_ownership = "sprayer_ownership"


class EquipmentValue(str, Enum):
    """Valid equipment values (matches questionnaire.EquipmentType)."""

    in_furrow = "in_furrow"
    two_by_two = "two_by_two"
    sidedress = "sidedress"
    foliar_sprayer = "foliar_sprayer"
    y_drop = "y_drop"


class SoilFlagValue(str, Enum):
    """Valid soil flag values (from thresholds.py)."""

    high_pct_below_critical = "high_pct_below_critical"
    low_organic_matter = "low_organic_matter"
    sandy_soil = "sandy_soil"
    low_phosphorus = "low_phosphorus"
    low_potassium = "low_potassium"
    high_ph = "high_ph"
    high_magnesium = "high_magnesium"
    prefer_kickstart = "prefer_kickstart"
    prefer_nkrease = "prefer_nkrease"


class NitrogenApproachValue(str, Enum):
    """Valid nitrogen approach values (matches questionnaire.NitrogenApproach)."""

    sidedress = "sidedress"
    pre_plant = "pre_plant"
    split_applied = "split_applied"


class CropTypeValue(str, Enum):
    """Valid crop type values (matches questionnaire.CropType)."""

    corn = "corn"
    soybeans = "soybeans"
    wheat = "wheat"
    alfalfa = "alfalfa"


class SprayerOwnershipValue(str, Enum):
    """Valid sprayer ownership values (matches questionnaire.SprayerOwnership)."""

    owns = "owns"
    neighbor_friend = "neighbor_friend"
    third_party_retailer = "third_party_retailer"
    none = "none"


class RuleCondition(BaseModel):
    """A single condition in a product rule.

    Examples:
        {"has_equipment": ["two_by_two"]}
        {"not_has_equipment": ["in_furrow"]}
        {"soil_flag": "low_phosphorus"}
        {"current_product_contains": ["thio-sul", "ats"]}
        {"nitrogen_approach": ["sidedress", "split_applied"]}
    """

    has_equipment: list[EquipmentValue] | None = None
    not_has_equipment: list[EquipmentValue] | None = None
    soil_flag: SoilFlagValue | None = None
    current_product_contains: list[str] | None = None  # Free text for fuzzy matching
    nitrogen_approach: list[NitrogenApproachValue] | None = None
    crop_type: list[CropTypeValue] | None = None
    sprayer_ownership: list[SprayerOwnershipValue] | None = None


class ProductRule(BaseModel):
    """A product-specific rule extracted from Ryan's transcripts.

    Rules modify a product's score when conditions match the farmer's context.
    Positive boost = recommend more strongly.
    Negative boost = deprioritize.
    """

    id: str = Field(description="Unique rule identifier, e.g., 'kickstart-2x2-only'")
    when: RuleCondition = Field(description="Conditions that must all be true for rule to fire")
    boost: int = Field(description="Score modifier: positive to recommend, negative to deprioritize")
    rationale: str = Field(description="Ryan's reasoning - used in talking points")


# Export valid values for documentation
VALID_EQUIPMENT = [e.value for e in EquipmentValue]
VALID_SOIL_FLAGS = [e.value for e in SoilFlagValue]
VALID_NITROGEN_APPROACHES = [e.value for e in NitrogenApproachValue]
VALID_CROP_TYPES = [e.value for e in CropTypeValue]
VALID_SPRAYER_OWNERSHIP = [e.value for e in SprayerOwnershipValue]
