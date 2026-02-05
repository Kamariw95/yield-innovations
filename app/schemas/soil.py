from pydantic import BaseModel, Field


class SimpleSoilInput(BaseModel):
    organic_matter_pct: float = Field(ge=0, le=20, description="Organic matter percentage")
    cec: float = Field(ge=0, description="Cation exchange capacity")
    pct_fields_below_critical: float = Field(
        ge=0, le=100, description="Percentage of fields below critical nutrient levels"
    )
    phosphorus_ppm: float = Field(ge=0, description="Phosphorus in ppm (Bray P1)")
    potassium_ppm: float = Field(ge=0, description="Potassium in ppm")
    ph: float = Field(ge=3, le=10, description="Soil pH")
