"""Tests for the RuleEvaluator class."""

import pytest

from app.engine.rule_evaluator import (
    EvaluationContext,
    EvaluationResult,
    RuleEvaluator,
    RuleResult,
    evaluate_product_rules,
)
from app.schemas.questionnaire import (
    CropType,
    DiseasePressure,
    EquipmentType,
    NitrogenApproach,
    QuestionnaireInput,
    SprayerOwnership,
)


def _make_questionnaire(**overrides) -> QuestionnaireInput:
    """Create a questionnaire with sensible defaults."""
    defaults = {
        "farm_name": "Test Farm",
        "farmer_name": "Test Farmer",
        "total_acres": 1000,
        "crop_type": CropType.corn,
        "equipment": [EquipmentType.in_furrow, EquipmentType.two_by_two],
        "sprayer_ownership": SprayerOwnership.owns,
        "nitrogen_approach": NitrogenApproach.sidedress,
        "disease_pressure": DiseasePressure.moderate,
    }
    defaults.update(overrides)
    return QuestionnaireInput(**defaults)


def _make_context(**overrides) -> EvaluationContext:
    """Create an evaluation context with defaults."""
    defaults = {
        "equipment": frozenset({"in_furrow", "two_by_two"}),
        "soil_flags": {},
        "current_products": (),
        "nitrogen_approach": "sidedress",
        "crop_type": "corn",
        "sprayer_ownership": "owns",
    }
    defaults.update(overrides)
    return EvaluationContext(**defaults)


class TestEvaluationContext:
    """Tests for EvaluationContext creation."""

    def test_from_questionnaire_basic(self):
        q = _make_questionnaire()
        soil_flags = {"low_phosphorus": True}

        ctx = EvaluationContext.from_questionnaire(q, soil_flags)

        assert ctx.equipment == frozenset({"in_furrow", "two_by_two"})
        assert ctx.soil_flags == {"low_phosphorus": True}
        assert ctx.crop_type == "corn"
        assert ctx.nitrogen_approach == "sidedress"
        assert ctx.sprayer_ownership == "owns"

    def test_from_questionnaire_with_current_products(self):
        q = _make_questionnaire(
            current_in_furrow="10-34-0",
            current_sidedress_additive="Thio-Sul",
        )
        soil_flags = {}

        ctx = EvaluationContext.from_questionnaire(q, soil_flags)

        assert "10-34-0" in ctx.current_products
        assert "thio-sul" in ctx.current_products

    def test_from_questionnaire_no_nitrogen_approach(self):
        q = _make_questionnaire(nitrogen_approach=None)
        soil_flags = {}

        ctx = EvaluationContext.from_questionnaire(q, soil_flags)

        assert ctx.nitrogen_approach is None


class TestRuleEvaluator:
    """Tests for RuleEvaluator condition checking."""

    def test_has_equipment_matches(self):
        ctx = _make_context(equipment=frozenset({"in_furrow", "two_by_two"}))
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"has_equipment": ["in_furrow"]},
            "boost": 10,
            "rationale": "Test rationale",
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 10
        assert "test-rule" in result.matched_rules

    def test_has_equipment_not_matches(self):
        ctx = _make_context(equipment=frozenset({"two_by_two"}))
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"has_equipment": ["in_furrow"]},
            "boost": 10,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 0
        assert "test-rule" not in result.matched_rules

    def test_not_has_equipment_matches(self):
        ctx = _make_context(equipment=frozenset({"two_by_two"}))
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"not_has_equipment": ["in_furrow"]},
            "boost": 15,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 15

    def test_not_has_equipment_fails_when_has(self):
        ctx = _make_context(equipment=frozenset({"in_furrow", "two_by_two"}))
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"not_has_equipment": ["in_furrow"]},
            "boost": 15,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 0

    def test_soil_flag_matches(self):
        ctx = _make_context(soil_flags={"low_phosphorus": True})
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"soil_flag": "low_phosphorus"},
            "boost": 20,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 20

    def test_soil_flag_not_set(self):
        ctx = _make_context(soil_flags={})
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"soil_flag": "low_phosphorus"},
            "boost": 20,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 0

    def test_current_product_contains_matches(self):
        ctx = _make_context(current_products=("thio-sul", "10-34-0"))
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"current_product_contains": ["thio", "ats"]},
            "boost": 30,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 30

    def test_current_product_contains_no_match(self):
        ctx = _make_context(current_products=("starter blend",))
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"current_product_contains": ["thio", "ats"]},
            "boost": 30,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 0

    def test_nitrogen_approach_matches(self):
        ctx = _make_context(nitrogen_approach="sidedress")
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"nitrogen_approach": ["sidedress", "split_applied"]},
            "boost": 10,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 10

    def test_nitrogen_approach_none_fails(self):
        ctx = _make_context(nitrogen_approach=None)
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"nitrogen_approach": ["sidedress"]},
            "boost": 10,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 0

    def test_crop_type_matches(self):
        ctx = _make_context(crop_type="soybeans")
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"crop_type": ["soybeans"]},
            "boost": 15,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 15

    def test_sprayer_ownership_matches(self):
        ctx = _make_context(sprayer_ownership="third_party_retailer")
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "test-rule",
            "when": {"sprayer_ownership": ["third_party_retailer"]},
            "boost": -100,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == -100

    def test_multiple_conditions_all_match(self):
        ctx = _make_context(
            equipment=frozenset({"two_by_two"}),
            soil_flags={"prefer_kickstart": True},
            crop_type="corn",
        )
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "kickstart-2x2-only",
            "when": {
                "has_equipment": ["two_by_two"],
                "not_has_equipment": ["in_furrow"],
                "crop_type": ["corn"],
            },
            "boost": 35,
            "rationale": "Kickstart Plus was made for 2x2 growers",
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 35
        assert "Kickstart Plus was made for 2x2 growers" in result.matched_rationales

    def test_multiple_conditions_one_fails(self):
        ctx = _make_context(
            equipment=frozenset({"in_furrow", "two_by_two"}),
            crop_type="corn",
        )
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "kickstart-2x2-only",
            "when": {
                "has_equipment": ["two_by_two"],
                "not_has_equipment": ["in_furrow"],  # This fails
            },
            "boost": 35,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 0

    def test_multiple_rules_evaluated(self):
        ctx = _make_context(
            equipment=frozenset({"in_furrow", "two_by_two"}),
            soil_flags={"low_phosphorus": True},
        )
        evaluator = RuleEvaluator(ctx)

        rules = [
            {"id": "rule-1", "when": {"has_equipment": ["in_furrow"]}, "boost": 10},
            {"id": "rule-2", "when": {"soil_flag": "low_phosphorus"}, "boost": 20},
            {"id": "rule-3", "when": {"has_equipment": ["sidedress"]}, "boost": 5},  # Fails
        ]

        result = evaluator.evaluate(rules)

        assert result.total_boost == 30
        assert "rule-1" in result.matched_rules
        assert "rule-2" in result.matched_rules
        assert "rule-3" not in result.matched_rules

    def test_no_conditions_always_matches(self):
        ctx = _make_context()
        evaluator = RuleEvaluator(ctx)

        rule = {
            "id": "always-match",
            "when": {},
            "boost": 5,
        }

        result = evaluator.evaluate([rule])

        assert result.total_boost == 5


class TestEvaluateProductRules:
    """Tests for the convenience function."""

    def test_product_with_no_rules(self):
        q = _make_questionnaire()
        product = {"slug": "test-product", "name": "Test"}

        boost, rationales = evaluate_product_rules(product, q, {})

        assert boost == 0.0
        assert rationales == []

    def test_product_with_matching_rule(self):
        q = _make_questionnaire(equipment=[EquipmentType.two_by_two])
        product = {
            "slug": "kickstart",
            "rules": [
                {
                    "id": "kickstart-2x2-only",
                    "when": {
                        "has_equipment": ["two_by_two"],
                        "not_has_equipment": ["in_furrow"],
                    },
                    "boost": 35,
                    "rationale": "Kickstart Plus was made for 2x2 growers",
                },
            ],
        }

        boost, rationales = evaluate_product_rules(product, q, {})

        assert boost == 35.0
        assert len(rationales) == 1
        assert "Kickstart Plus" in rationales[0]

    def test_real_world_scenario_third_party_blocked(self):
        q = _make_questionnaire(
            sprayer_ownership=SprayerOwnership.third_party_retailer,
            equipment=[EquipmentType.foliar_sprayer],
        )
        product = {
            "slug": "elevate-complete",
            "rules": [
                {
                    "id": "elevate-complete-third-party-blocked",
                    "when": {"sprayer_ownership": ["third_party_retailer"]},
                    "boost": -100,
                    "rationale": "Nanotech products cannot be applied through third-party retailers",
                },
                {
                    "id": "elevate-complete-foliar",
                    "when": {"has_equipment": ["foliar_sprayer"]},
                    "boost": 15,
                    "rationale": "Elevate Complete requires foliar equipment",
                },
            ],
        }

        boost, rationales = evaluate_product_rules(product, q, {})

        # Both rules match: -100 + 15 = -85
        assert boost == -85.0
        assert len(rationales) == 2
