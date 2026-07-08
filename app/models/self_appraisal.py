import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class SelfAppraisal(Base):
    __tablename__ = "self_appraisals"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    participant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("appraisal_participants.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    team_worked_in: Mapped[str] = mapped_column(String(255), nullable=False)
    contributions: Mapped[str] = mapped_column(Text, nullable=False)
    challenges: Mapped[str] = mapped_column(Text, nullable=False)
    skills_improved: Mapped[str] = mapped_column(Text, nullable=False)
    feedback_acted_on: Mapped[str] = mapped_column(Text, nullable=False)
    additional_responsibilities: Mapped[str] = mapped_column(Text, nullable=False)
    future_goals: Mapped[str] = mapped_column(Text, nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    participant = relationship("AppraisalParticipant", back_populates="self_appraisal")
