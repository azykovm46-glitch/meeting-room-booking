from datetime import date as Date, datetime

from pydantic import BaseModel


class AvailabilitySlot(BaseModel):
    starts_at: datetime
    ends_at: datetime


class AvailabilityResponse(BaseModel):
    resource_id: int
    date: Date
    slots: list[AvailabilitySlot]