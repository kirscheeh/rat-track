from sqlalchemy import Numeric, ForeignKey, String, CheckConstraint, Index, DateTime
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from decimal import Decimal

from common import ApptStatus
from . import Base

class Appointment(Base):
    __tablename__ = "vet_appts"

    # mandatory at creation
    id: Mapped[int] = mapped_column(primary_key=True)
    rat_id: Mapped[int] = mapped_column(ForeignKey("rats.id", ondelete="CASCADE"))
    appt_date: Mapped[datetime] = mapped_column(DateTime)
    reason: Mapped[str] = mapped_column(String(200))
    vet_clinic: Mapped[str] = mapped_column(String(200))
    status: Mapped[ApptStatus] = mapped_column(String(20), default=ApptStatus.SCHEDULED)

    # optional / can be updated after appointment
    vet_name: Mapped[str | None] = mapped_column(String(100))
    cost: Mapped[Decimal | None] = mapped_column(Numeric(8,2))
    diagnosis: Mapped[str | None] = mapped_column(String(200))
    treatment_plan: Mapped[str | None] = mapped_column(String(200))
    follow_up_needed: Mapped[bool | None] = mapped_column()
    notes: Mapped[str | None] = mapped_column(String(400))
   
    # relationship
    rat = relationship("Rat", back_populates="appointments")

    __table_args__ = (
        CheckConstraint(
            "status IN ('scheduled', 'completed', 'cancelled')",
            name="ck_appt_status"
        ),
        CheckConstraint(
            "cost IS NULL OR cost >= 0",
            name="ck_appt_cost_positive"
        ),
        CheckConstraint(
            "appt_date >= '2020-01-01'",
            name="ck_appt_date_valid"
        ),
        Index("ix_appt_rat_id", "rat_id"),
        Index("ix_appt_date", "appt_date"),
        Index("ix_appt_unique", "rat_id", "appt_date", "vet_clinic", unique=True),
    )
