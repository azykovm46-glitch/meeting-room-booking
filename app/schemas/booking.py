from datetime import datetime, timedelta
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    AwareDatetime,
    ValidationInfo,
    field_validator
)

from app.schemas.resource import Pagination

class CreateBookingRequest(BaseModel):
    resource_id: int = Field(ge=1, le=2**63 - 1)
    starts_at: AwareDatetime
    ends_at: AwareDatetime
    comment: str | None = Field(default=None, max_length=500)

    @field_validator("starts_at")
    @classmethod
    def validate_start(cls, value: datetime) -> datetime:
        if value.minute % 15 != 0 or value.second or value.microsecond:
            raise ValueError(
                "Время начала должно быть кратно 15 минутам"
            )

        return value

    @field_validator("ends_at")
    @classmethod
    def validate_end(
        cls,
        value: datetime,
        info: ValidationInfo
    ) -> datetime:
        start = info.data.get("starts_at")

        if start is None:
            return value

        duration = value - start

        if duration < timedelta(minutes=15):
            raise ValueError(
                "Минимальная длительность брони — 15 минут"
            )

        if duration > timedelta(hours=8):
            raise ValueError(
                "Максимальная длительность брони — 8 часов"
            )

        return value


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    resource_id: int
    user_id: int
    starts_at: datetime
    ends_at: datetime
    status: Literal["pending", "confirmed", "cancelled"]
    comment: str | None
    created_at: datetime
    calendar_data_stale: bool

class BookingList(BaseModel):
    data: list[BookingResponse]
    pagination: Pagination