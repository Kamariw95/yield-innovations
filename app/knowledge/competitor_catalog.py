"""Competitor product mappings for upgrade-based recommendations."""

import json
from pathlib import Path

import structlog

from app.config import settings

logger = structlog.get_logger()


class CompetitorCatalog:
    """Loads competitor products and their YI replacement mappings."""

    def __init__(self) -> None:
        self.competitors: list[dict] = []
        self._by_id: dict[str, dict] = {}
        self._by_slot: dict[str, list[dict]] = {}
        self._alias_map: dict[str, dict] = {}  # normalized alias -> competitor

    def load(self) -> None:
        path = settings.knowledge_base_dir / "competitors.json"
        if not path.exists():
            logger.warning("Competitors file not found", path=str(path))
            return

        with open(path) as f:
            data = json.load(f)

        self.competitors = data.get("competitors", [])
        self._build_indexes()
        logger.info("Competitor catalog loaded", count=len(self.competitors))

    def _build_indexes(self) -> None:
        self._by_id = {}
        self._by_slot = {}
        self._alias_map = {}

        for competitor in self.competitors:
            comp_id = competitor.get("id", "")
            self._by_id[comp_id] = competitor

            slot = competitor.get("slot", "")
            self._by_slot.setdefault(slot, []).append(competitor)

            # Index by normalized aliases for fuzzy matching
            for alias in competitor.get("aliases", []):
                norm = self._normalize(alias)
                self._alias_map[norm] = competitor

            # Also index by name
            norm_name = self._normalize(competitor.get("name", ""))
            self._alias_map[norm_name] = competitor

    def _normalize(self, text: str) -> str:
        """Normalize text for fuzzy matching."""
        return text.lower().replace("-", "").replace("_", "").replace(" ", "").strip()

    def match_competitor(self, user_input: str) -> dict | None:
        """Try to match user input to a known competitor.

        Args:
            user_input: What the farmer says they're using (e.g., "Thio-Sul", "just UAN")

        Returns:
            Competitor dict if matched, None otherwise
        """
        if not user_input:
            return None

        norm_input = self._normalize(user_input)

        # Direct alias match
        if norm_input in self._alias_map:
            return self._alias_map[norm_input]

        # Substring match (e.g., "thio" matches "thio-sul")
        for alias, competitor in self._alias_map.items():
            if norm_input in alias or alias in norm_input:
                return competitor

        return None

    def get_replacement_slug(self, user_input: str) -> str | None:
        """Get the YI product slug that replaces a competitor product."""
        competitor = self.match_competitor(user_input)
        if competitor:
            return competitor.get("yi_replacement")
        return None

    def get_comparison_points(self, user_input: str) -> list[str]:
        """Get talking points comparing YI product to competitor."""
        competitor = self.match_competitor(user_input)
        if competitor:
            return competitor.get("comparison_points", [])
        return []

    def get_by_slot(self, slot: str) -> list[dict]:
        """Get all known competitors for a given application slot."""
        return self._by_slot.get(slot, [])


# Singleton instance
competitor_catalog = CompetitorCatalog()
