from database import Base
from sqlalchemy import Column, ForeignKey, Date, CheckConstraint
from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import relationship
from datetime import date

class Treatment(Base):
    __tablename__ = "treatments"

    id = Column(Integer, primary_key=True, index=True)
    rat_id = Column(Integer, ForeignKey("rats.id", ondelete="CASCADE"), nullable=False)
    
    # Korrigiere die Spalten-Namen zu den erwarteten
    medication_name = Column(String(100), nullable=False)
    dosage = Column(String(50), nullable=False)  # Nicht dosage_amount
    frequency = Column(String(100), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    notes = Column(Text, nullable=True)

    # Relationships
    rat = relationship("Rat", back_populates="treatments")

    # Constraints
    __table_args__ = (
        CheckConstraint('end_date >= start_date', name='check_treatment_dates'),
    )

    @property
    def is_current(self) -> bool:
        today = date.today()
        return self.start_date <= today <= self.end_date

    def __repr__(self):
        return f"<Treatment(rat_id={self.rat_id}, medication='{self.medication_name}')>"