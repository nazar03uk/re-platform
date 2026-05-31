import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AnalysisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    investment_score: int
    summary: str
    created_at: datetime


class ListingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    external_id: str
    title: str
    description: str | None
    price: int | None
    city: str | None
    created_at: datetime
    updated_at: datetime
    latest_analysis: AnalysisOut | None = None


class IngestionResult(BaseModel):
    message: str
    created: int
    skipped: int
