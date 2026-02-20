from database import Base
from common import SexEnum, PetStatus

from sqlalchemy import Column, ForeignKey, Index, Date, func
from sqlalchemy import Integer, String, Enum, Text
from sqlalchemy.orm import relationship

from datetime import date
from dateutil.relativedelta import relativedelta

class Rat(Base):
    __tablename__ = "rats"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    birthday = Column(Date, nullable=False, index=True)  
    
    sex = Column(String(1), nullable=False) 
    
    deathday = Column(Date, nullable=True)
    
    # Physical characteristics
    color = Column(String(100), nullable=True)
    eye_color = Column(String(20), nullable=True) 
    characteristics = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)

    # Relationships
    weights = relationship("Weight", back_populates="rat", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="rat", cascade="all, delete-orphan")
    treatments = relationship("Treatment", back_populates="rat", cascade="all, delete-orphan")

    @property
    def age_days(self) -> int:
        end_date = self.deathday or date.today()
        return (end_date - self.birthday).days

    @property
    def age_months(self) -> int:
        end_date = self.deathday or date.today()
        delta = relativedelta(end_date, self.birthday)
        return delta.years * 12 + delta.months

    @property
    def status(self) -> PetStatus:
        return PetStatus.DECEASED if self.deathday else PetStatus.ALIVE

    def __repr__(self):
        return f"<Rat(name='{self.name}', age={self.age_months}mo, status={self.status.value})>"
