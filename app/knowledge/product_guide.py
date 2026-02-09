"""Product guide loader - extracts decision rules, lookup tables, and application timing.

This loads the authoritative yi-product-guide.json which contains:
- Decision rules with conditions and thresholds
- Lookup tables for P/K response probability
- Crop growth stages and application windows
- Testimonials for talking points

Data extracted and where it's used:
- lookupTables.phosphorusResponse -> thresholds.py (P threshold logic)
- lookupTables.potassiumResponse -> thresholds.py (K threshold by CEC)
- lookupTables.criticalLevels -> thresholds.py (P/K critical levels)
- cropGrowthStages.*.applicationWindows -> rates.py (timing recommendations)
- testimonials -> pipeline.py (talking points)
"""

import json
from pathlib import Path

import structlog

logger = structlog.get_logger()


class ProductGuide:
    """Loads and provides access to the YI Product Guide data."""

    def __init__(self) -> None:
        self.raw_data: dict = {}
        self.decision_rules: list[dict] = []
        self.lookup_tables: dict = {}
        self.crop_stages: dict = {}
        self.testimonials: list[dict] = []
        self.taps_steps: list[dict] = []

    def load(self, path: Path | None = None) -> None:
        if path is None:
            # Default path relative to project root
            path = Path(__file__).parent.parent.parent / "json" / "yi-product-guide.json"

        if not path.exists():
            logger.warning("Product guide not found", path=str(path))
            return

        with open(path) as f:
            self.raw_data = json.load(f)

        self._extract_decision_rules()
        self._extract_lookup_tables()
        self._extract_crop_stages()
        self._extract_testimonials()
        self._extract_taps_steps()

        logger.info(
            "Product guide loaded",
            decision_rules=len(self.decision_rules),
            testimonials=len(self.testimonials),
            crops=list(self.crop_stages.keys()),
        )

    def _extract_decision_rules(self) -> None:
        """Extract decision rules for threshold logic."""
        self.decision_rules = self.raw_data.get("decisionRules", [])

    def _extract_lookup_tables(self) -> None:
        """Extract lookup tables for P/K thresholds.

        Extracted data structure:
        {
            "phosphorus": {
                "critical_level": 15,
                "ranges": [
                    {"range": "VERY_LOW", "ppm_min": 0, "ppm_max": 8, "probability": 80},
                    {"range": "LOW", "ppm_min": 9, "ppm_max": 15, "probability": 65},
                    ...
                ]
            },
            "potassium": {
                "critical_by_cec": [
                    {"cec": 5, "critical_k_ppm": 88},
                    {"cec": 10, "critical_k_ppm": 100},
                    ...
                ],
                "ranges": [...]
            }
        }
        """
        raw_tables = self.raw_data.get("lookupTables", {})

        # Extract phosphorus response data
        p_response = raw_tables.get("phosphorusResponse", {})
        p_ranges = []
        for r in p_response.get("ranges", []):
            ppm_parts = r.get("ppm", "0-0").replace("+", "-999").split("-")
            p_ranges.append({
                "range": r.get("range"),
                "ppm_min": int(ppm_parts[0]) if ppm_parts[0] else 0,
                "ppm_max": int(ppm_parts[1]) if len(ppm_parts) > 1 and ppm_parts[1] != "999" else 999,
                "probability_of_response": r.get("probabilityOfResponse", 0),
                "potential_yield_response": r.get("potentialYieldResponse"),
            })

        # Extract potassium response data
        k_response = raw_tables.get("potassiumResponse", {})
        k_by_cec = []
        for row in k_response.get("criticalLevelByCEC", {}).get("table", []):
            k_by_cec.append({
                "cec": row.get("CEC"),
                "critical_k_ppm": row.get("criticalK_ppm"),
            })

        # Extract critical levels
        critical = raw_tables.get("criticalLevels", {})

        self.lookup_tables = {
            "phosphorus": {
                "critical_level": critical.get("phosphorus", {}).get("criticalLevel", 15),
                "source": critical.get("phosphorus", {}).get("source", "Ohio State University"),
                "ranges": p_ranges,
            },
            "potassium": {
                "critical_level": critical.get("potassium", {}).get("criticalLevel", 100),
                "source": critical.get("potassium", {}).get("source", "Ohio State University"),
                "critical_by_cec": k_by_cec,
            },
        }

    def _extract_crop_stages(self) -> None:
        """Extract crop growth stages and application windows.

        Extracted data structure:
        {
            "corn": {
                "application_windows": {
                    "V2_V5": ["Sidedress N applications...", "Foliar Nutritional Products..."],
                    "VT_R3": ["Fungicide applications"]
                },
                "nutrient_requirements": {...}
            },
            ...
        }
        """
        raw_stages = self.raw_data.get("cropGrowthStages", {})

        for crop, data in raw_stages.items():
            windows = {}
            for window_key, window_data in data.get("applicationWindows", {}).items():
                windows[window_key] = window_data.get("applications", [])

            self.crop_stages[crop] = {
                "application_windows": windows,
                "nutrient_requirements": data.get("nutrientRequirements", {}),
                "key_facts": data.get("keyFacts", []),
            }

    def _extract_testimonials(self) -> None:
        """Extract testimonials for talking points.

        Extracted data structure:
        [
            {
                "customer": "Josh Blazier",
                "location": "London, OH",
                "products": ["Elevate", "PodFiller"],
                "quote": "...",
                "yield_increase": "8 bu/A on soybeans"
            },
            ...
        ]
        """
        raw_testimonials = self.raw_data.get("testimonials", [])

        for t in raw_testimonials:
            self.testimonials.append({
                "customer": t.get("customer"),
                "location": t.get("location"),
                "products": t.get("products", []),
                "quote": t.get("quote"),
                "yield_increase": t.get("yieldIncrease"),
                "category": t.get("category"),
            })

    def _extract_taps_steps(self) -> None:
        """Extract TAPS methodology steps."""
        taps = self.raw_data.get("tapsSystem", {})
        self.taps_steps = taps.get("steps", [])

    # --- Accessor methods for use in engine ---

    def get_p_critical_level(self) -> int:
        """Get phosphorus critical level (default 15 ppm)."""
        return self.lookup_tables.get("phosphorus", {}).get("critical_level", 15)

    def get_p_response_probability(self, ppm: float) -> int:
        """Get probability of yield response for a given P level."""
        ranges = self.lookup_tables.get("phosphorus", {}).get("ranges", [])
        for r in ranges:
            if r["ppm_min"] <= ppm <= r["ppm_max"]:
                return r["probability_of_response"]
        return 0

    def get_k_critical_by_cec(self, cec: float) -> int:
        """Get potassium critical level for a given CEC.

        Interpolates between CEC values in the lookup table.
        """
        k_table = self.lookup_tables.get("potassium", {}).get("critical_by_cec", [])
        if not k_table:
            return 100  # Default

        # Find bracketing CEC values
        for i, row in enumerate(k_table):
            if cec <= row["cec"]:
                if i == 0:
                    return row["critical_k_ppm"]
                # Interpolate
                prev = k_table[i - 1]
                ratio = (cec - prev["cec"]) / (row["cec"] - prev["cec"])
                return int(prev["critical_k_ppm"] + ratio * (row["critical_k_ppm"] - prev["critical_k_ppm"]))

        # CEC higher than table max
        return k_table[-1]["critical_k_ppm"]

    def get_application_window(self, crop: str, product_category: str) -> str | None:
        """Get recommended application window for a crop/category combo."""
        crop_data = self.crop_stages.get(crop, {})
        windows = crop_data.get("application_windows", {})

        # Map product categories to windows
        category_window_map = {
            "sidedress": "V2_V5",
            "foliar": "V2_V5",
            "fungicide": "VT_R3",
        }

        window_key = category_window_map.get(product_category)
        if window_key and window_key in windows:
            return window_key.replace("_", "-")

        return None

    def get_testimonial_for_product(self, product_name: str) -> dict | None:
        """Find a testimonial mentioning a specific product."""
        product_lower = product_name.lower()
        for t in self.testimonials:
            for p in t.get("products", []):
                if product_lower in p.lower():
                    return t
        return None

    def get_testimonials_by_category(self, category: str) -> list[dict]:
        """Get testimonials for a product category."""
        return [t for t in self.testimonials if t.get("category") == category]


# Singleton instance
product_guide = ProductGuide()
