from pydantic import BaseModel, Field


class CustomerTestimonial(BaseModel):
    """Customer testimonial for a product - separate from talking points."""

    customer: str
    location: str | None = None
    quote: str
    yield_increase: str | None = None


class ProductRecommendation(BaseModel):
    product_slug: str
    product_name: str
    category: str
    application_type: str
    rate: str
    timing: str
    rationale: str
    confidence: float = Field(ge=0, le=1)
    talking_points: list[str] = Field(default_factory=list)
    testimonial: CustomerTestimonial | None = None  # "What customers have said"


class RecommendationOutput(BaseModel):
    session_id: str
    recommendations: list[ProductRecommendation]
    rule_trace: dict
    narrative_sections: dict | None = None
    scoring_confidence: float
