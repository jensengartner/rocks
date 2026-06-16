"""Pydantic request and response models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RockResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    chemical_composition: str | None
    identified_class: str | None
    identification_confidence: float | None
    image_filename: str | None
    created_at: datetime
    updated_at: datetime
