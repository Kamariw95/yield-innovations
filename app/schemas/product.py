"""Product schema definitions for type-safe product access.

This module provides TypedDict definitions for product data loaded from
products.json, enabling static type checking and IDE support for product
field access throughout the codebase.
"""

from typing import Literal, NotRequired, TypedDict


class ProductRule(TypedDict):
    """A product-specific rule from products.json."""

    id: str
    when: dict[str, str | list[str]]  # Condition dict
    boost: int
    rationale: str


class ProductData(TypedDict):
    """Core product data structure from products.json.

    Required fields are always present in valid product data.
    NotRequired fields may be absent depending on product type.
    """

    # Required fields
    name: str
    slug: str
    category: str
    crops: list[str]
    application_type: list[str]
    what: str
    why: str
    how: str
    type: Literal["Foundational", "Personalized", "Adjuvant"]

    # Optional fields
    analysis: NotRequired[str]
    application_rates: NotRequired[list[str]]
    derived_from: NotRequired[str]
    taps_step: NotRequired[int | None]
    family: NotRequired[str | None]
    rules: NotRequired[list[ProductRule]]


class TAPSStep(TypedDict):
    """A step in The Agronomic Profit System."""

    step: int
    title: str
    content: str


class ProductCatalogData(TypedDict):
    """Root structure of products.json."""

    taps: dict[str, str | list[TAPSStep]]
    products: list[ProductData]
    categories: dict[str, str]


# Type alias for product dicts when we haven't fully validated
ProductDict = dict[str, object]


def validate_product(product: ProductDict) -> ProductData | None:
    """Validate a product dict has required fields.

    Returns the product cast to ProductData if valid, None otherwise.
    Logs warnings for missing or invalid fields.
    """
    import structlog

    logger = structlog.get_logger()

    required_fields = {"name", "slug", "category", "crops", "application_type", "what", "why", "how", "type"}
    missing = required_fields - set(product.keys())

    if missing:
        logger.warning(
            "Product missing required fields",
            slug=product.get("slug", "unknown"),
            missing=list(missing),
        )
        return None

    # Validate type field
    valid_types = {"Foundational", "Personalized", "Adjuvant"}
    product_type = product.get("type")
    if product_type not in valid_types:
        logger.warning(
            "Product has invalid type",
            slug=product.get("slug"),
            type=product_type,
            valid_types=list(valid_types),
        )
        # Don't fail, just warn - legacy data may have other types

    return product  # type: ignore[return-value]


def get_product_field(product: ProductDict, field: str, default: object = None) -> object:
    """Safely get a field from a product dict with default.

    This is a type-safe wrapper around dict.get() that avoids
    KeyError exceptions on missing fields.
    """
    return product.get(field, default)


def get_product_slug(product: ProductDict) -> str:
    """Get product slug, raising if missing."""
    slug = product.get("slug")
    if not isinstance(slug, str):
        raise ValueError(f"Product missing slug: {product.get('name', 'unknown')}")
    return slug


def get_product_analysis(product: ProductDict) -> str:
    """Get product analysis string (e.g., '8-19-3-1S-.2Zn')."""
    analysis = product.get("analysis", "")
    return analysis if isinstance(analysis, str) else ""


def parse_npk_from_analysis(analysis: str) -> tuple[float, float, float] | None:
    """Parse N-P-K values from product analysis string.

    Args:
        analysis: String like '8-19-3-1S-.2Zn'

    Returns:
        Tuple of (N, P, K) as floats, or None if parsing fails.
    """
    if not analysis:
        return None

    parts = analysis.split("-")
    if len(parts) < 3:
        return None

    try:
        n = float(parts[0])
        p = float(parts[1].split("S")[0].split(".")[0])  # Handle '3-1S' format
        # K may have suffix like '3-1S' or just '3'
        k_part = parts[2].split("S")[0].split(".")[0] if len(parts) > 2 else "0"
        k = float(k_part) if k_part else 0.0
        return (n, p, k)
    except (ValueError, IndexError):
        return None
