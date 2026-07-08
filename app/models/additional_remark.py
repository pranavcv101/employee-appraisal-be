import uuid
from datetime import datetime, timezone

from sqlalchemy import Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AdditionalRemark(Base):
    __tablename__ = "additional_remarks"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    participant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("appraisal_participants.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    appraisee_remarks: Mapped[str | None] = mapped_column(Text, nullable=True)
    appraiser_remarks: Mapped[str | None] = mapped_column(Text, nullable=True)
    special_mentions: Mapped[str | None] = mapped_column(Text, nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    participant = relationship("AppraisalParticipant", back_populates="additional_remarks")
