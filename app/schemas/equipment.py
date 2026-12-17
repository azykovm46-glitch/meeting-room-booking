from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CreateEquipmentRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)


class EquipmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime


class EquipmentList(BaseModel):
    data: list[EquipmentResponse]


class AttachEquipmentRequest(BaseModel):
    equipment_id: int = Field(ge=1, le=2**63 - 1)