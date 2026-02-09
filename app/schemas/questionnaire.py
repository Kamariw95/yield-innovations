from enum import Enum

from pydantic import BaseModel, Field


class CropType(str, Enum):
    corn = "corn"
    soybeans = "soybeans"
    wheat = "wheat"
    alfalfa = "alfalfa"


class EquipmentType(str, Enum):
    in_furrow = "in_furrow"
    two_by_two = "two_by_two"
    sidedress = "sidedress"
    foliar_sprayer = "foliar_sprayer"
    y_drop = "y_drop"


class SprayerOwnership(str, Enum):
    owns = "owns"
    neighbor_friend = "neighbor_friend"
    third_party_retailer = "third_party_retailer"
    none = "none"


class NitrogenApproach(str, Enum):
    sidedress = "sidedress"
    pre_plant = "pre_plant"
    split_applied = "split_applied"


class NitrogenType(str, Enum):
    uan_28 = "uan_28"
    uan_32 = "uan_32"
    anhydrous = "anhydrous"
    urea = "urea"
    other = "other"


class DiseasePressure(str, Enum):
    low = "low"
    moderate = "moderate"
    high = "high"


class QuestionnaireInput(BaseModel):
    crop_type: CropType
    total_acres: int = Field(gt=0, description="Total farm acres")
    farmer_name: str = Field(min_length=1)
    farm_name: str = Field(min_length=1)
    equipment: list[EquipmentType] = Field(default_factory=list)
    sprayer_ownership: SprayerOwnership = SprayerOwnership.none
    nitrogen_approach: NitrogenApproach | None = None
    nitrogen_type: NitrogenType | None = None
    disease_pressure: DiseasePressure = DiseasePressure.moderate
    uses_fungicide: bool = False
    fungicide_timing: str | None = None
    target_yield: int | None = None
    notes: str | None = None

    # Current products - captures "what are you using now?" for upgrade recommendations
    # These are free-text to allow any competitor product name
    current_in_furrow: str | None = Field(
        default=None,
        description="Current in-furrow starter product (e.g., '10-34-0', 'Jumpstart')"
    )
    current_2x2: str | None = Field(
        default=None,
        description="Current 2x2 starter product"
    )
    current_sidedress_additive: str | None = Field(
        default=None,
        description="Current sidedress additive (e.g., 'Thio-Sul', 'ATS', 'just UAN')"
    )
    current_hopper_treatment: str | None = Field(
        default=None,
        description="Current seed hopper treatment (e.g., 'talc', 'graphite')"
    )
    current_foliar: str | None = Field(
        default=None,
        description="Current foliar products or program"
    )
