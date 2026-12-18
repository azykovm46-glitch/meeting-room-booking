"""Индексы для списка броней, занятости комнат и автоотмены."""

from alembic import op
import sqlalchemy as sa


revision = "9c52d7f0a831"
down_revision = "c982d2370f0f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("ix_bookings_user_start_id", "bookings", ["user_id", "starts_at", "id"])
    op.create_index("ix_bookings_user_created_id", "bookings", ["user_id", "created_at", "id"])
    op.create_index("ix_bookings_room_start", "bookings", ["resource_id", "starts_at"])
    op.create_index(
        "ix_bookings_pending_created", "bookings", ["created_at"],
        postgresql_where=sa.text("status = 'pending'")
    )


def downgrade() -> None:
    op.drop_index("ix_bookings_pending_created", table_name="bookings")
    op.drop_index("ix_bookings_room_start", table_name="bookings")
    op.drop_index("ix_bookings_user_created_id", table_name="bookings")
    op.drop_index("ix_bookings_user_start_id", table_name="bookings")
