"""Product catalog browsing/debug API routes."""

from fastapi import APIRouter, HTTPException

from app.knowledge import catalog

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/")
def list_products():
    """List all products in the catalog."""
    return {
        "count": len(catalog.products),
        "categories": catalog.get_all_categories(),
        "products": [
            {
                "slug": p["slug"],
                "name": p["name"],
                "category": p["category"],
                "crops": p.get("crops", []),
                "application_type": p.get("application_type", []),
            }
            for p in catalog.products
        ],
    }


@router.get("/{slug}")
def get_product(slug: str):
    """Get detailed product information by slug."""
    product = catalog.get_by_slug(slug)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product '{slug}' not found")

    talking_points = catalog.get_talking_points(slug)

    return {
        **product,
        "educational_talking_points": talking_points,
    }
