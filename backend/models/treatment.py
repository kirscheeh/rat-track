from typing import Optional
from sqlalchemy import ForeignKey, String, Text, CheckConstraint, Index
from datetime import date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

class Treatment(Base):
    __tablename__ = "treatments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    rat_id: Mapped[int] = mapped_column(ForeignKey("rats.id", ondelete="CASCADE"))
    medication_name: Mapped[str] = mapped_column(String(100))
    dosage: Mapped[str] = mapped_column(String(50))
    frequency: Mapped[str] = mapped_column(String(50))
    start_date: Mapped[date] = mapped_column()
    end_date: Mapped[date] = mapped_column(nullable=True)
   
    # optional
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # relationship
    rat = relationship("Rat", back_populates="treatments")

    __table_args__ = (
        CheckConstraint(
            '(end_date IS NULL) OR (end_date > start_date)',
            name='check_end_date_after_start_date'
        ),
        Index("ix_treatment_rat_id", "rat_id"),
    )