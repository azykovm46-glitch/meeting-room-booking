from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Index,
    text,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        index=True
    )

    resource_id: Mapped[int] = mapped_column(
        ForeignKey("resources.id"),
        index=True
    )

    starts_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    ends_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="pending"
    )

    comment: Mapped[str | None] = mapped_column(
        String(500)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    calendar_data_stale: Mapped[bool] = mapped_column(
        default=False
    )

    __table_args__ = (
        Index("ix_bookings_user_start_id", "user_id", "starts_at", "id"),
        Index("ix_bookings_user_created_id", "user_id", "created_at", "id"),
        Index("ix_bookings_room_start", "resource_id", "starts_at"),
        Index(
            "ix_bookings_pending_created", "created_at",
            postgresql_where=text("status = 'pending'")
        ),
        CheckConstraint(
            "ends_at > starts_at",
            name="check_booking_time"
        ),
        CheckConstraint(
            "status IN ('pending', 'confirmed', 'cancelled')",
            name="check_booking_status"
        ),
    )
