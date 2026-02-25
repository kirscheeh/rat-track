from typing import Optional
from sqlalchemy import ForeignKey, String, Text, CheckConstraint, Index
from datetime import date
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from .base import Base
from common import ApptStatus
class Appointment(Base):
    __tablename__ = "vet_appts"

    # mandatory at creation
    id: Mapped[int] = mapped_column(primary_key=True)
    rat_id: Mapped[int] = mapped_column(ForeignKey("rats.id", ondelete="CASCADE"))
    appt_date: Mapped[date] = mapped_column()
    reason: Mapped[str] = mapped_column(String(200))
    vet_clinic: Mapped[str] = mapped_column(String(200))
    status: Mapped[ApptStatus] = mapped_column(String(20), default=ApptStatus.SCHEDULED)

    # can be updated after appointment
    vet_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    cost: Mapped[Optional[float]] = mapped_column(nullable=True)
    diagnosis: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    treatment_plan: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    follow_up_needed: Mapped[Optional[bool]] = mapped_column(nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(String(400), nullable=True)
   
    # relationship
    rat = relationship("Rat", back_populates="vet_appts")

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


   

 
