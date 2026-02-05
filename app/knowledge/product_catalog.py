import json
from pathlib import Path

import structlog

from app.config import settings

logger = structlog.get_logger()


class ProductCatalog:
    """Loads and indexes the Yield Innovations product knowledge base."""

    def __init__(self) -> None:
        self.products: list[dict] = []
        self.lookup: dict[str, dict] = {}
        self.educational_content: dict = {}
        self._by_slug: dict[str, dict] = {}
        self._by_category: dict[str, list[dict]] = {}
        self._by_crop: dict[str, list[dict]] = {}
        self._by_application_type: dict[str, list[dict]] = {}

    def load(self) -> None:
        self._load_products(settings.products_json_path)
        self._load_lookup(settings.product_lookup_path)
        self._load_educational_content(settings.educational_content_path)
        self._build_indexes()
        logger.info("Product catalog loaded", product_count=len(self.products))

    def _load_products(self, path: Path) -> None:
        with open(path) as f:
            data = json.load(f)
        self.products = data.get("products", [])
        self.categories = data.get("categories", {})
        self.taps = data.get("taps", {})

    def _load_lookup(self, path: Path) -> None:
        with open(path) as f:
            self.lookup = json.load(f)

    def _load_educational_content(self, path: Path) -> None:
        with open(path) as f:
            self.educational_content = json.load(f)

    def _build_indexes(self) -> None:
        self._by_slug = {}
        self._by_category = {}
        self._by_crop = {}
        self._by_application_type = {}

        for product in self.products:
            slug = product.get("slug", "")
            self._by_slug[slug] = product

            category = product.get("category", "")
            self._by_category.setdefault(category, []).append(product)

            for crop in product.get("crops", []):
                self._by_crop.setdefault(crop, []).append(product)

            for app_type in product.get("application_type", []):
                self._by_application_type.setdefault(app_type, []).append(product)

    def get_by_slug(self, slug: str) -> dict | None:
        return self._by_slug.get(slug)

    def get_by_category(self, category: str) -> list[dict]:
        return self._by_category.get(category, [])

    def get_by_crop(self, crop: str) -> list[dict]:
        results = list(self._by_crop.get(crop, []))
        # Also include products marked for "all" crops
        for product in self._by_crop.get("all", []):
            if product not in results:
                results.append(product)
        return results

    def get_by_application_type(self, app_type: str) -> list[dict]:
        return self._by_application_type.get(app_type, [])

    def get_eligible_products(self, crop: str, application_types: list[str]) -> list[dict]:
        """Get products that match the crop and at least one application type."""
        crop_products = self.get_by_crop(crop)
        eligible = []
        for product in crop_products:
            product_app_types = set(product.get("application_type", []))
            if product_app_types.intersection(application_types):
                eligible.append(product)
        return eligible

    def get_talking_points(self, slug: str) -> dict | None:
        """Get educational talking points for a product from yi-educational-content.json."""
        points = self.educational_content.get("productTalkingPoints", {})
        # Normalize slug: "energiz-bolt" -> "energizbolt" for comparison
        norm_slug = slug.lower().replace("-", "").replace("_", "")
        for _family_key, family_data in points.items():
            if isinstance(family_data, dict):
                for product_key, product_data in family_data.items():
                    if isinstance(product_data, dict):
                        norm_key = product_key.lower().replace("-", "").replace("_", "")
                        if norm_key == norm_slug or norm_slug in norm_key or norm_key in norm_slug:
                            return product_data
        return None

    def get_all_slugs(self) -> list[str]:
        return list(self._by_slug.keys())

    def get_all_categories(self) -> list[str]:
        return list(self._by_category.keys())


# Singleton instance
catalog = ProductCatalog()
