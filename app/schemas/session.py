from datetime import datetime

from pydantic import BaseModel


class SessionCreate(BaseModel):
    farmer_name: str
    farm_name: str


class SessionResponse(BaseModel):
    id: str
    farmer_name: str | None
    farm_name: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RecommendationRunRequest(BaseModel):
    async_mode: bool = False
