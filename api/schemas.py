from pydantic import BaseModel, Field, model_validator
from datetime import date, datetime
from typing import List, Optional
from enum import Enum 

class SexEnum(str, Enum):
    male = "m"
    female = "f"

class WeightBase(BaseModel):
    weight_g: int = Field(..., gt=0, example=450)
    weighed_at: datetime = Field(default_factory=datetime.now)

class WeightCreate(WeightBase):
    pass

class Weight(WeightBase):
    id: int
    rat_id: int

    class Config:
        from_attributes = True

class WeightUpdate(BaseModel):
    weight_g: Optional[int] = Field(None, gt=0, example=450)
    weighed_at: Optional[datetime] = None

class AppointmentBase(BaseModel):
    appt_date: datetime = Field(default_factory=datetime.now)
    reason: str = Field(..., min_length=1, example="behavioral change")
    cost: Optional[float] = None
    notes: Optional[str] = None

class AppointmentCreate(AppointmentBase):
    rat_id: int

class Appointment(AppointmentBase):
    id: int
    rat_id: int

    class Config:
        from_attributes = True

class AppointmentUpdate(BaseModel):
    appt_date: Optional[datetime] = None
    reason: Optional[str] = None
    cost: Optional[float] = None
    notes: Optional[str] = None


class TreatmentBase(BaseModel):
    name: str
    from_date: date
    until_date: date
    how_often: str
    notes: Optional[str] = None

class TreatmentCreate(TreatmentBase):
    pass

class TreatmentUpdate(BaseModel):
    name: Optional[str] = None
    from_date: Optional[date] = None
    until_date: Optional[date] = None
    how_often: Optional[str] = None
    notes: Optional[str] = None

class Treatment(TreatmentBase):
    id: int
    rat_id: int
    class Config:
        from_attributes = True

class RatBase(BaseModel):
    name: str = Field(..., min_length = 1,  max_length = 50, example = "Remy")
    birthday: date
    sex: SexEnum
    deathday: Optional[date] = None
    color: Optional[str] = None   
    eye_color: Optional[str] = None

    @model_validator(mode="after")
    def check_dates(self) -> RatBase:
        if self.deathday and self.birthday:
            if self.deathday < self.birthday:
                raise ValueError("You cannot die before you lived...")
        return self

class RatCreate(RatBase):
    pass

class RatUpdate(BaseModel):
    name: Optional[str] = None
    birthday: Optional[date] = None
    sex: Optional[SexEnum] = None
    color: Optional[str] = None
    eye_color: Optional[str] = None
    deathday: Optional[date] = None

class Rat(RatBase):
    id: int

    weights: List[Weight] = []
    appointments: List[Appointment] = []
    treatments: List[Treatment] = []

    class Config:
        from_attributes = True
