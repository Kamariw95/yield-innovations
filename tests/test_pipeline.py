"""Unit tests for the recommendation engine pipeline."""

import json
from pathlib import Path

import pytest

from app.engine.eligibility import apply_crop_filter
from app.engine.filters import apply_equipment_filter, apply_sprayer_filter
from app.engine.pipeline import RecommendationPipeline
from app.engine.thresholds import apply_soil_thresholds
from app.knowledge import catalog
from app.schemas.questionnaire import (
    CropType,
    EquipmentType,
    QuestionnaireInput,
    SprayerOwnership,
)
from app.schemas.soil import SimpleSoilInput

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def load_catalog():
    if not catalog.products:
        catalog.load()


def _make_questionnaire(**overrides) -> QuestionnaireInput:
    defaults = {
        "crop_type": "corn",
        "total_acres": 500,
        "farmer_name": "Test",
        "farm_name": "Test Farm",
        "equipment": ["in_furrow", "two_by_two", "foliar_sprayer", "sidedress"],
        "sprayer_ownership": "owns",
        "nitrogen_approach": "sidedress",
        "nitrogen_type": "uan_28",
        "disease_pressure": "moderate",
        "uses_fungicide": True,
    }
    defaults.update(overrides)
    return QuestionnaireInput(**defaults)


def _make_soil(**overrides) -> SimpleSoilInput:
    defaults = {
        "organic_matter_pct": 3.5,
        "cec": 12.0,
        "pct_fields_below_critical": 25.0,
        "phosphorus_ppm": 18.0,
        "potassium_ppm": 120.0,
        "ph": 6.5,
    }
    defaults.update(overrides)
    return SimpleSoilInput(**defaults)


class TestSprayerFilter:
    def test_owns_sprayer_keeps_all(self):
        products = list(catalog.products)
        kept, removed = apply_sprayer_filter(products, SprayerOwnership.owns)
        assert len(kept) == len(products)
        assert len(removed) == 0

    def test_neighbor_friend_keeps_all(self):
        products = list(catalog.products)
        kept, removed = apply_sprayer_filter(products, SprayerOwnership.neighbor_friend)
        assert len(kept) == len(products)
        assert len(removed) == 0

    def test_third_party_removes_sprayer_dependent(self):
        products = list(catalog.products)
        kept, removed = apply_sprayer_filter(products, SprayerOwnership.third_party_retailer)
        assert len(removed) > 0
        # All removed should be foliar/adjuvant/nanotech categories
        for p in removed:
            assert p["category"] in ("foliar", "adjuvant", "nanotech-additive")

    def test_no_sprayer_removes_foliar_only(self):
        products = list(catalog.products)
        kept, removed = apply_sprayer_filter(products, SprayerOwnership.none)
        assert len(removed) > 0


class TestEquipmentFilter:
    def test_full_equipment_keeps_most(self):
        products = list(catalog.products)
        equipment = [
            EquipmentType.in_furrow,
            EquipmentType.two_by_two,
            EquipmentType.sidedress,
            EquipmentType.foliar_sprayer,
        ]
        kept, removed = apply_equipment_filter(products, equipment)
        assert len(kept) == len(products)

    def test_no_in_furrow_removes_in_furrow_only(self):
        products = list(catalog.products)
        equipment = [EquipmentType.two_by_two, EquipmentType.foliar_sprayer]
        kept, removed = apply_equipment_filter(products, equipment)
        # Products that ONLY have in-furrow should be removed
        for p in removed:
            app_types = set(p["application_type"])
            # Should have no overlap with available equipment types
            assert not app_types.intersection({"2x2", "foliar", "dry-blend"})

    def test_no_equipment_keeps_dry_blend(self):
        products = list(catalog.products)
        kept, removed = apply_equipment_filter(products, [])
        # Only dry-blend products should remain
        for p in kept:
            assert "dry-blend" in p["application_type"]


class TestCropFilter:
    def test_corn_filter(self):
        products = list(catalog.products)
        kept, removed = apply_crop_filter(products, CropType.corn)
        assert len(kept) > 0
        for p in kept:
            assert "corn" in p["crops"] or "all" in p["crops"]

    def test_soybeans_filter(self):
        products = list(catalog.products)
        kept, removed = apply_crop_filter(products, CropType.soybeans)
        assert len(kept) > 0
        for p in kept:
            assert "soybeans" in p["crops"] or "all" in p["crops"]

    def test_wheat_filter(self):
        products = list(catalog.products)
        kept, removed = apply_crop_filter(products, CropType.wheat)
        assert len(kept) > 0


class TestSoilThresholds:
    def test_high_below_critical_flags_kickstart(self):
        soil = _make_soil(pct_fields_below_critical=35.0)
        products = list(catalog.products)
        _, flags = apply_soil_thresholds(products, soil)
        assert flags["high_pct_below_critical"] is True
        assert flags["prefer_kickstart"] is True

    def test_low_below_critical_flags_nkrease(self):
        soil = _make_soil(pct_fields_below_critical=20.0)
        products = list(catalog.products)
        _, flags = apply_soil_thresholds(products, soil)
        assert flags["prefer_nkrease"] is True

    def test_low_om_flag(self):
        soil = _make_soil(organic_matter_pct=2.5)
        products = list(catalog.products)
        _, flags = apply_soil_thresholds(products, soil)
        assert flags["low_organic_matter"] is True

    def test_sandy_soil_flag(self):
        soil = _make_soil(cec=4.0)
        products = list(catalog.products)
        _, flags = apply_soil_thresholds(products, soil)
        assert flags["sandy_soil"] is True


class TestPipeline:
    def test_full_pipeline_corn(self):
        q = _make_questionnaire()
        s = _make_soil()
        pipeline = RecommendationPipeline()
        output, trace = pipeline.run(q, s, session_id="test")

        assert len(output.recommendations) > 0
        assert output.scoring_confidence > 0
        assert "steps" in trace

        # Should have products across multiple slots
        slots = {r.application_type for r in output.recommendations}
        assert len(slots) >= 2

    def test_pipeline_with_fixtures(self):
        q_data = json.loads((FIXTURES / "sample_questionnaire.json").read_text())
        s_data = json.loads((FIXTURES / "sample_soil.json").read_text())

        q = QuestionnaireInput(**q_data)
        s = SimpleSoilInput(**s_data)

        pipeline = RecommendationPipeline()
        output, trace = pipeline.run(q, s, session_id="fixture-test")

        assert len(output.recommendations) > 0
        # Each recommendation should have rate and timing
        for r in output.recommendations:
            assert r.rate
            assert r.timing
            assert r.confidence > 0

    def test_pipeline_soybeans(self):
        q = _make_questionnaire(crop_type="soybeans")
        s = _make_soil()
        pipeline = RecommendationPipeline()
        output, _ = pipeline.run(q, s, session_id="soybean-test")

        assert len(output.recommendations) > 0
        # Should not include corn-only products
        slugs = {r.product_slug for r in output.recommendations}
        assert "vitaliz-gold" not in slugs  # Corn only
        assert "vitaliz-silver" not in slugs  # Corn only

    def test_pipeline_no_sprayer(self):
        q = _make_questionnaire(
            sprayer_ownership="third_party_retailer",
            equipment=["in_furrow", "two_by_two"],
        )
        s = _make_soil()
        pipeline = RecommendationPipeline()
        output, trace = pipeline.run(q, s, session_id="no-sprayer-test")

        # Should not have foliar-only products
        for r in output.recommendations:
            assert r.application_type != "foliar"

    def test_pipeline_high_below_critical(self):
        q = _make_questionnaire()
        s = _make_soil(pct_fields_below_critical=40.0)
        pipeline = RecommendationPipeline()
        output, _ = pipeline.run(q, s, session_id="high-critical-test")

        slugs = {r.product_slug for r in output.recommendations}
        # Kickstart should be highly ranked when >30% below critical
        assert "kickstart" in slugs
