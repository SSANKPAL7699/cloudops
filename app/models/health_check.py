from datetime import datetime

from sqlalchemy import (
    Boolean, DateTime, Float,
    ForeignKey, Integer, String, func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class HealthCheck(Base):
    __tablename__ = "health_checks"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    service_id: Mapped[int] = mapped_column(
        ForeignKey("services.id", ondelete="CASCADE"),
        index=True,
    )

    status_code: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    response_time_ms: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    is_healthy: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )

    error_message: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True,
    )
