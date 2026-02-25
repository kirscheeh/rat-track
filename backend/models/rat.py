from typing import Optional
from sqlalchemy import ForeignKey, String, Text, CheckConstraint, Index
from datetime import date
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from common import SexEnum
from .base import Base

class Rat(Base):
    __tablename__ = "rats"

    # mandatory
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    birthday: Mapped[date] = mapped_column()
    sex: Mapped[SexEnum] = mapped_column()
    adopted_at: Mapped[date] = mapped_column()

    # optional
    adopted_from: Mapped[Optional[str]] = mapped_column(String(100))
    deathday: Mapped[Optional[date]] = mapped_column()
    color: Mapped[Optional[str]] = mapped_column(String(50))
    eye_color: Mapped[Optional[str]] = mapped_column(String(50))
    characteristics: Mapped[Optional[str]] = mapped_column(Text)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    # relations
    weights = relationship("Weight", back_populates="rat", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="rat", cascade="all, delete-orphan")
    treatments = relationship("Treatment", back_populates="rat", cascade="all, delete-orphan")
    happenings = relationship("Happening", back_populates="rat", cascade="all, delete-orphan")

    # database 
    __table_args__ = (
        CheckConstraint('deathday IS NULL OR birthday <= deathday', name='valid_lifespan'), 
        CheckConstraint('birthday <= CURRENT_DATE', name='valid_birthday'),
        CheckConstraint('deathday IS NULL OR (adopted_at <= deathday AND birthday <= adopted_at)', name="valid_adotion_date"),
        CheckConstraint("name != ''", name='name_not_empty'),
        Index('idx_rat_name', 'name'))

    # functions
    def __repr__(self) -> str:
        return (
            f"Rat(id={self.id!r}, name={self.name!r}, sex={self.sex!r}, "
            f"birthday={self.birthday!r}, deathday={self.deathday!r}, "
            f"adopted_at={self.adopted_at!r}, adopted_from={self.adopted_from!r}, "
            f"color={self.color!r}, eye_color={self.eye_color!r})"
        )