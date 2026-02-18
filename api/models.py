from database import Base

from sqlalchemy import Column, ForeignKey, Index
from sqlalchemy import Integer, String, Date, DateTime, Numeric
from sqlalchemy.orm import relationship

class Rat(Base):
    __tablename__ = "rats"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    birthday = Column(Date, nullable=False)
    sex = Column(String(1), nullable=False)
    deathday = Column(Date, nullable=True)
    color = Column(String, nullable=True)
    eye_color = Column(String, nullable=True)


    weights = relationship("Weight", back_populates="rat")
    appointments = relationship("Appointment", back_populates="rat")
    treatments = relationship("Treatment", back_populates="rat")

    __table_args__ = (
        Index(
            "unique_living_rat_name", 
            "name", 
            unique=True, 
            postgresql_where=(deathday == None) # only living rats
        ),
    )
class Weight(Base):
    __tablename__ = "weights"

    id = Column(Integer, primary_key=True, index=True)
    rat_id = Column(Integer, ForeignKey("rats.id"))
    weight_g = Column(Integer, nullable=False)
    weighed_at = Column(DateTime, nullable=False)

    rat = relationship("Rat", back_populates="weights")

class Appointment(Base):
    __tablename__ = "vet_appts"

    id = Column(Integer, primary_key=True, index=True)
    rat_id = Column(Integer, ForeignKey("rats.id"))
    appt_date = Column(DateTime, nullable=False)
    reason = Column(String(255), nullable=False)
    cost = Column(Numeric(10, 2), nullable=True)
    notes = Column(String(255), nullable=True)

    rat = relationship("Rat", back_populates="appointments")

class Treatment(Base):
    __tablename__ = "treatments"

    id = Column(Integer, primary_key=True, index=True)
    rat_id = Column(Integer, ForeignKey("rats.id"))
    name = Column(String) 
    from_date = Column(Date)
    until_date = Column(Date)
    how_often = Column(String) 
    notes = Column(String, nullable=True)

    rat = relationship("Rat", back_populates="treatments")