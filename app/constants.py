"""Centralized constants for the recommendation engine.

This module consolidates all magic numbers and configuration values
that were previously scattered across the codebase. Each constant
is documented with its purpose and reasoning.
"""

from typing import Final

# =============================================================================
# SCORING CONSTANTS
# =============================================================================

# Bonus for "Complete" variants (e.g., Elevate Complete vs Elevate).
# Complete products include additional components (SugarKick, NanoBond 4Z)
# that provide stress mitigation and enhanced uptake.
COMPLETE_VARIANT_BONUS: Final[int] = 10

# Bonus when product is a direct replacement for farmer's current competitor product.
# This is the most important scoring signal - Ryan says 85% of recommendations
# are based on what the farmer is already doing. We boost heavily to prioritize
# upgrade paths over introducing entirely new products.
UPGRADE_PATH_BONUS: Final[int] = 30

# Maximum products to recommend per application slot.
# Limits recommendations to avoid overwhelming the consultant/farmer.
MAX_PRODUCTS_PER_SLOT: Final[int] = 3

# Score boost for Foundational products (Ethos Elite LFR, Xyway LFR, NanoBond 4Z).
# These are broadly applicable and recommended proactively.
FOUNDATIONAL_PRODUCT_BONUS: Final[int] = 20

# TAPS step bonuses - products aligned with The Agronomic Profit System steps
# get priority based on how critical the step is.
TAPS_STEP_BONUSES: Final[dict[int, int]] = {
    3: 15,  # Root Rot Protection (Ethos Elite) - high priority, prevents hidden yield loss
    4: 15,  # Crown Health & Disease (Xyway) - proactive disease management
    6: 5,   # Nanotechnology - enhancers that boost other products' effectiveness
}

# Category priority bonus - products matching their primary slot get higher scores.
# First category in list gets full bonus, decreasing by this amount per position.
CATEGORY_PRIORITY_BONUS: Final[int] = 15
CATEGORY_PRIORITY_DECAY: Final[int] = 3

# Soil-driven scoring bonuses
SOIL_FLAG_BONUS_HIGH: Final[int] = 25   # Strong recommendation (e.g., Kickstart for high P need)
SOIL_FLAG_BONUS_MEDIUM: Final[int] = 15  # Moderate boost (e.g., HumiBond for low OM)
SOIL_FLAG_BONUS_LOW: Final[int] = 8      # Minor boost (e.g., products with P in analysis)

# Crop-specific product bonuses
CROP_SPECIFIC_BONUS: Final[int] = 15     # e.g., PodFiller for soybeans, HeadFiller for wheat
CROP_SECONDARY_BONUS: Final[int] = 10    # e.g., KernelFiller for corn
CROP_MINOR_BONUS: Final[int] = 5         # e.g., ZnB for corn sidedress

# Confidence normalization divisor.
# Used in pipeline to convert raw score to 0-1 confidence range.
# 50 represents a "good" score that should map to 100% confidence.
CONFIDENCE_SCORE_DIVISOR: Final[float] = 50.0

# Minimum confidence threshold before falling back to rule-based ordering.
MIN_CONFIDENCE_THRESHOLD: Final[float] = 0.3

# =============================================================================
# ADJUVANT SCORING CONSTANTS
# =============================================================================

ADJUVANT_BASE_SCORE: Final[int] = 5
ADJUVANT_SURFACTANT_BONUS: Final[int] = 10
ADJUVANT_DRIFT_CONTROL_BONUS: Final[int] = 8
ADJUVANT_CROP_OIL_BONUS: Final[int] = 8
ADJUVANT_WATER_CONDITIONER_BONUS: Final[int] = 10
ADJUVANT_TANK_CLEANER_BONUS: Final[int] = 5
ADJUVANT_DEFOAMER_BONUS: Final[int] = 3
ADJUVANT_CROP_SPECIFIC_BONUS: Final[int] = 5  # e.g., CobSafe for corn

# =============================================================================
# APPLICATION SLOTS
# =============================================================================

# Application slots in priority order for recommendation output.
APPLICATION_SLOTS: Final[tuple[str, ...]] = ("in-furrow", "2x2", "sidedress", "foliar")

# Map of slot to eligible product categories, in priority order.
# First category gets highest score within that slot.
CATEGORY_SLOT_MAP: Final[dict[str, tuple[str, ...]]] = {
    "in-furrow": ("in-furrow-starter", "starter", "specialty"),
    "2x2": ("starter", "sidedress", "nanotech-additive"),
    "sidedress": ("sidedress", "starter", "nanotech-additive"),
    "foliar": ("foliar", "nanotech-additive", "adjuvant", "specialty"),
}

# =============================================================================
# FILTER CONSTANTS
# =============================================================================

# Categories that require sprayer capability.
# Products in these categories are removed if farmer uses third-party retailer
# (who may not carry YI products) or has no sprayer.
SPRAYER_DEPENDENT_CATEGORIES: Final[frozenset[str]] = frozenset({
    "foliar",
    "adjuvant",
    "nanotech-additive",
})

# =============================================================================
# ADJUVANT CATEGORIES
# =============================================================================

# Map adjuvant function to product slugs.
# Used for targeted adjuvant recommendations based on use case.
ADJUVANT_CATEGORIES: Final[dict[str, tuple[str, ...]]] = {
    "surfactant": ("cobsafe-1q", "leaflock"),
    "drift_control": ("driftlock", "targetlock"),
    "crop_oil": ("igniter-2q",),
    "mso": ("inferno-2q",),
    "defoamer": ("foamaway",),
    "tank_cleaner": ("triplerinse-1q",),
    "water_conditioner": ("watersoft-1q",),
}

# =============================================================================
# CROP-SPECIFIC PRODUCTS
# =============================================================================

# Products specifically designed for each crop type.
# Used for targeted scoring when crop matches product purpose.
CORN_PRODUCTS: Final[frozenset[str]] = frozenset({
    "kernelfiller",
    "kernelfiller-complete",
    "znb",
    "vitaliz-gold",
    "vitaliz-silver",
    "cobsafe-1q",
})

SOYBEAN_PRODUCTS: Final[frozenset[str]] = frozenset({
    "podfiller",
    "podfiller-complete",
    "jumpstart-sb",
    "hopperstart-sb",
    "hopperstart-biosb",
})

WHEAT_PRODUCTS: Final[frozenset[str]] = frozenset({
    "headfiller",
})
