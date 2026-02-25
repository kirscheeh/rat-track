from typing import Optional, TYPE_CHECKING
from sqlalchemy import ForeignKey, Text, CheckConstraint, Index
from datetime import date
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from .base import Base
class Weight(Base):
    __tablename__ = "weights"

    # mandatory
    id: Mapped[int] = mapped_column(primary_key=True)
    rat_id: Mapped[int] = mapped_column(ForeignKey("rats.id", ondelete="CASCADE"))
    weight_g: Mapped[int] = mapped_column()
    weighed_at: Mapped[date] = mapped_column()

    # optional
    notes: Mapped[Optional[str]] = mapped_column(Text)

    # relationship
    rat = relationship("Rat", back_populates="weights")

    # database
    __table_args__ = (
        CheckConstraint('weight_g > 0', name='positive_weight'),
        Index('idx_rat_id', 'rat_id'),
        Index('idx_weight_at', 'weighed_at'),
    )