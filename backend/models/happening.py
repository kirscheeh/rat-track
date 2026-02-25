from typing import Optional
from sqlalchemy import ForeignKey, String, Text, CheckConstraint, Index
from datetime import date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

class Happening(Base):
    __tablename__ = "happenings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    rat_id: Mapped[int] = mapped_column(ForeignKey("rats.id", ondelete="CASCADE"))
    noted_at: Mapped[date] = mapped_column()
    note: Mapped[str] = mapped_column(String(500))

    # relationship
    rat = relationship("Rat", back_populates="happenings")
