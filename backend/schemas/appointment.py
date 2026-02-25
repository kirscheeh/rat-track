from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal

from common import ApptStatus


class AppointmentBase(BaseModel):
    appt_date: datetime
    reason: str = Field(..., min_length=1, max_length=500)
    vet_clinic: str = Field(..., min_length=1, max_length=200)
    status: ApptStatus

    vet_name: str | None = Field(None, min_length=1, max_length=200)
    cost: Decimal | None = Field(None, ge=0, decimal_places=2)
    diagnosis: str | None = Field(None, max_length=500)
    treatment_plan: str | None = Field(None, max_length=2000)
    follow_up_needed: bool | None = Field(None)
    notes: str | None = Field(None, max_length=2000)

class Appointment(AppointmentBase):
    id: int
    rat_id: int

    class Config:
        from_attributes = True

class AppointmentCreate(AppointmentBase):
    pass

class AppointmentUpdate(BaseModel):
    appt_date: datetime | None = None
    status: ApptStatus | None = None
    vet_name: str | None = Field(None, min_length=1, max_length=200)
    cost: Decimal | None = Field(None, ge=0, decimal_places=2)
    diagnosis: str | None = Field(None, max_length=500)
    treatment_plan: str | None = Field(None, max_length=2000)
    follow_up_needed: bool | None = Field(None)
    notes: str | None = Field(None, max_length=2000)