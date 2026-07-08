import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

PARTICIPANT_STATUSES = [
    "pending_self_appraisal",
    "self_appraisal_submitted",
    "hr_reviewed",
    "lead_reviewing",
    "lead_reviewed",
    "meeting_scheduled",
    "completed",
]


class AppraisalParticipant(Base):
    __tablename__ = "appraisal_participants"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    cycle_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("appraisal_cycles.id", ondelete="CASCADE"), nullable=False
    )
    employee_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    lead_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    assigned_hr_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(40), nullable=False, default="pending_self_appraisal"
    )
    meeting_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    cycle = relationship("AppraisalCycle", back_populates="participants")
    employee = relationship("User", foreign_keys=[employee_id])
    lead = relationship("User", foreign_keys=[lead_id])
    assigned_hr = relationship("User", foreign_keys=[assigned_hr_id])
    self_appraisal = relationship("SelfAppraisal", back_populates="participant", uselist=False, cascade="all, delete-orphan")
    performance_ratings = relationship("PerformanceRating", back_populates="participant", cascade="all, delete-orphan")
    development_plans = relationship("DevelopmentPlan", back_populates="participant", cascade="all, delete-orphan")
    additional_remarks = relationship("AdditionalRemark", back_populates="participant", uselist=False, cascade="all, delete-orphan")
