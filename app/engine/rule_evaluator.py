"""Rule evaluation engine for product-specific rules.

This module provides a clean, testable abstraction for evaluating product rules
from products.json against the farmer's context (equipment, soil, crops, etc.).

Rules are extracted from Ryan McAllister's YouTube transcripts and encode
conditional logic like "If farmer has 2x2 but no in-furrow → Kickstart Plus".
"""

from dataclasses import dataclass, field
from typing import Any

import structlog

from app.schemas.questionnaire import QuestionnaireInput
from app.schemas.rules import (
    EquipmentValue,
    NitrogenApproachValue,
    SoilFlagValue,
)

logger = structlog.get_logger()


@dataclass
class EvaluationContext:
    """Pre-computed context for rule evaluation.

    Extracting this context once avoids repeated computation
    when evaluating multiple rules for multiple products.
    """

    # Equipment the farmer has (as enum values)
    equipment: frozenset[str]

    # Soil condition flags from threshold analysis
    soil_flags: dict[str, Any]

    # Current products farmer is using (lowercased for matching)
    current_products: tuple[str, ...]

    # Nitrogen approach (enum value or None)
    nitrogen_approach: str | None

    # Crop type (enum value)
    crop_type: str

    # Sprayer ownership (enum value)
    sprayer_ownership: str

    @classmethod
    def from_questionnaire(
        cls,
        questionnaire: QuestionnaireInput,
        soil_flags: dict[str, Any],
    ) -> "EvaluationContext":
        """Build context from questionnaire and soil flags."""
        # Convert equipment to set of enum values
        equipment = frozenset(e.value for e in questionnaire.equipment)

        # Collect current products for upgrade path matching
        current_products = []
        for field_value in [
            questionnaire.current_in_furrow,
            questionnaire.current_2x2,
            questionnaire.current_sidedress_additive,
            questionnaire.current_hopper_treatment,
            questionnaire.current_foliar,
        ]:
            if field_value:
                current_products.append(field_value.lower())

        return cls(
            equipment=equipment,
            soil_flags=soil_flags,
            current_products=tuple(current_products),
            nitrogen_approach=(
                questionnaire.nitrogen_approach.value
                if questionnaire.nitrogen_approach
                else None
            ),
            crop_type=questionnaire.crop_type.value,
            sprayer_ownership=questionnaire.sprayer_ownership.value,
        )


@dataclass
class RuleResult:
    """Result of evaluating a single rule."""

    matched: bool
    rule_id: str
    boost: int = 0
    rationale: str = ""


@dataclass
class EvaluationResult:
    """Result of evaluating all rules for a product."""

    total_boost: float = 0.0
    matched_rationales: list[str] = field(default_factory=list)
    matched_rules: list[str] = field(default_factory=list)


class RuleEvaluator:
    """Evaluates product-specific rules against farmer context.

    This class encapsulates the rule matching logic, making it:
    - Testable in isolation
    - Reusable across different scoring contexts
    - Easy to extend with new condition types

    Usage:
        context = EvaluationContext.from_questionnaire(questionnaire, soil_flags)
        evaluator = RuleEvaluator(context)
        result = evaluator.evaluate(product_rules)
    """

    # Valid enum values for validation
    VALID_EQUIPMENT = frozenset(e.value for e in EquipmentValue)
    VALID_SOIL_FLAGS = frozenset(f.value for f in SoilFlagValue)
    VALID_NITROGEN_APPROACHES = frozenset(n.value for n in NitrogenApproachValue)

    def __init__(self, context: EvaluationContext):
        """Initialize evaluator with pre-computed context."""
        self.context = context

    def evaluate(self, rules: list[dict]) -> EvaluationResult:
        """Evaluate all rules and return combined result.

        Args:
            rules: List of rule dicts from product["rules"]

        Returns:
            EvaluationResult with total boost and matched rationales
        """
        result = EvaluationResult()

        for rule in rules:
            rule_result = self._evaluate_rule(rule)
            if rule_result.matched:
                result.total_boost += rule_result.boost
                result.matched_rules.append(rule_result.rule_id)
                if rule_result.rationale:
                    result.matched_rationales.append(rule_result.rationale)

        return result

    def _evaluate_rule(self, rule: dict) -> RuleResult:
        """Evaluate a single rule against context.

        A rule matches if ALL conditions in its "when" clause are satisfied.
        """
        rule_id = rule.get("id", "unknown")
        when = rule.get("when", {})

        # Check each condition type
        if not self._check_has_equipment(when, rule_id):
            return RuleResult(matched=False, rule_id=rule_id)

        if not self._check_not_has_equipment(when, rule_id):
            return RuleResult(matched=False, rule_id=rule_id)

        if not self._check_soil_flag(when, rule_id):
            return RuleResult(matched=False, rule_id=rule_id)

        if not self._check_current_product_contains(when):
            return RuleResult(matched=False, rule_id=rule_id)

        if not self._check_nitrogen_approach(when, rule_id):
            return RuleResult(matched=False, rule_id=rule_id)

        if not self._check_crop_type(when):
            return RuleResult(matched=False, rule_id=rule_id)

        if not self._check_sprayer_ownership(when):
            return RuleResult(matched=False, rule_id=rule_id)

        # All conditions passed
        return RuleResult(
            matched=True,
            rule_id=rule_id,
            boost=rule.get("boost", 0),
            rationale=rule.get("rationale", ""),
        )

    def _check_has_equipment(self, when: dict, rule_id: str) -> bool:
        """Check if farmer has all required equipment."""
        if "has_equipment" not in when:
            return True  # No constraint

        required = set(when["has_equipment"])

        # Validate values
        invalid = required - self.VALID_EQUIPMENT
        if invalid:
            logger.warning(
                "Invalid equipment values in rule",
                rule_id=rule_id,
                invalid=list(invalid),
            )

        return required.issubset(self.context.equipment)

    def _check_not_has_equipment(self, when: dict, rule_id: str) -> bool:
        """Check if farmer does NOT have excluded equipment."""
        if "not_has_equipment" not in when:
            return True  # No constraint

        excluded = set(when["not_has_equipment"])

        # Validate values
        invalid = excluded - self.VALID_EQUIPMENT
        if invalid:
            logger.warning(
                "Invalid equipment values in rule",
                rule_id=rule_id,
                invalid=list(invalid),
            )

        # Fail if farmer HAS any of the excluded equipment
        return not excluded.intersection(self.context.equipment)

    def _check_soil_flag(self, when: dict, rule_id: str) -> bool:
        """Check if specified soil flag is set."""
        if "soil_flag" not in when:
            return True  # No constraint

        flag_name = when["soil_flag"]

        # Validate value
        if flag_name not in self.VALID_SOIL_FLAGS:
            logger.warning(
                "Invalid soil flag in rule",
                rule_id=rule_id,
                flag=flag_name,
            )

        return bool(self.context.soil_flags.get(flag_name))

    def _check_current_product_contains(self, when: dict) -> bool:
        """Check if farmer's current products contain any search terms.

        This is fuzzy matching for competitor product detection.
        """
        if "current_product_contains" not in when:
            return True  # No constraint

        search_terms = [t.lower() for t in when["current_product_contains"]]

        for current in self.context.current_products:
            for term in search_terms:
                if term in current:
                    return True

        return False

    def _check_nitrogen_approach(self, when: dict, rule_id: str) -> bool:
        """Check if farmer's nitrogen approach matches."""
        if "nitrogen_approach" not in when:
            return True  # No constraint

        valid_approaches = when["nitrogen_approach"]

        # Validate values
        invalid = set(valid_approaches) - self.VALID_NITROGEN_APPROACHES
        if invalid:
            logger.warning(
                "Invalid nitrogen approach in rule",
                rule_id=rule_id,
                invalid=list(invalid),
            )

        if self.context.nitrogen_approach is None:
            return False

        return self.context.nitrogen_approach in valid_approaches

    def _check_crop_type(self, when: dict) -> bool:
        """Check if farmer's crop type matches."""
        if "crop_type" not in when:
            return True  # No constraint

        valid_crops = when["crop_type"]
        return self.context.crop_type in valid_crops

    def _check_sprayer_ownership(self, when: dict) -> bool:
        """Check if farmer's sprayer ownership matches."""
        if "sprayer_ownership" not in when:
            return True  # No constraint

        valid_ownership = when["sprayer_ownership"]
        return self.context.sprayer_ownership in valid_ownership


def evaluate_product_rules(
    product: dict,
    questionnaire: QuestionnaireInput,
    soil_flags: dict,
) -> tuple[float, list[str]]:
    """Convenience function for evaluating rules on a single product.

    This maintains backward compatibility with the original function signature.

    Args:
        product: Product dict from catalog
        questionnaire: Farmer questionnaire input
        soil_flags: Soil condition flags from threshold analysis

    Returns:
        (total_boost, list of rationales from matched rules)
    """
    rules = product.get("rules", [])
    if not rules:
        return 0.0, []

    context = EvaluationContext.from_questionnaire(questionnaire, soil_flags)
    evaluator = RuleEvaluator(context)
    result = evaluator.evaluate(rules)

    # Log matched rules
    if result.matched_rules:
        logger.debug(
            "Product rules matched",
            product=product.get("slug"),
            rules=result.matched_rules,
            boost=result.total_boost,
        )

    return result.total_boost, result.matched_rationales
