from database import Base
from common import StatusEnum

from sqlalchemy import Column, ForeignKey, Index
from sqlalchemy import Integer, String, Enum, Text, DateTime, Numeric, Boolean
from sqlalchemy.orm import relationship


class Appointment(Base):
    __tablename__ = "vet_appts"

    id = Column(Integer, primary_key=True, index=True)
    rat_id = Column(Integer, ForeignKey("rats.id", ondelete="CASCADE"))
    appt_date = Column(DateTime, nullable=False)
    reason = Column(String(255), nullable=False)
    
    vet_name = Column(String(100), nullable=True)
    vet_clinic = Column(String(150), nullable=True)
    
    diagnosis = Column(Text, nullable=True) # from vet
    treatment_plan = Column(Text, nullable=True)

    cost = Column(Numeric(10, 2), nullable=True)
    notes = Column(Text, nullable=True)
    status = Column(Enum(StatusEnum), nullable=False, default=StatusEnum.SCHEDULED.value)
    follow_up_needed = Column(Boolean, default=False)

    rat = relationship("Rat", back_populates="appointments")

    __table_args__ = (
        Index('idx_rat_appt_date', 'rat_id', 'appt_date'),  
        Index('idx_appt_date_status', 'appt_date', 'status'),
    )

    

