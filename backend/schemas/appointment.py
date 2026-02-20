from pydantic import BaseModel, Field, model_validator
from datetime import datetime, date
from decimal import Decimal
from typing import Optional
from common import StatusEnum

class AppointmentBase(BaseModel):
    appt_date: datetime
    reason: str = Field(..., max_length=255)
    vet_name: Optional[str] = Field(None, max_length=100)
    vet_clinic: Optional[str] = Field(None, max_length=150)
    diagnosis: Optional[str] = None
    treatment_plan: Optional[str] = None
    cost: Optional[Decimal] = Field(None, gt=0, max_digits=10, decimal_places=2)
    notes: Optional[str] = None
    status: StatusEnum = StatusEnum.SCHEDULED
    follow_up_needed: bool = False

    @model_validator(mode="after")
    def validate_completed_appointment(self):
        if self.status == StatusEnum.COMPLETED:
            if not self.diagnosis and not self.notes:
                raise ValueError("Completed appointments must have diagnosis or notes")
        return self

class AppointmentCreate(AppointmentBase):
    pass

class AppointmentUpdate(BaseModel):
    appt_date: Optional[datetime] = None
    reason: Optional[str] = Field(None, max_length=255)
    vet_name: Optional[str] = Field(None, max_length=100)
    vet_clinic: Optional[str] = Field(None, max_length=150)
    diagnosis: Optional[str] = None
    treatment_plan: Optional[str] = None
    cost: Optional[Decimal] = Field(None, gt=0, max_digits=10, decimal_places=2)
    notes: Optional[str] = None
    status: Optional[StatusEnum] = None
    follow_up_needed: Optional[bool] = None

class Appointment(AppointmentBase):
    id: int
    rat_id: int
    
    # Remove forward reference
    rat: Optional[dict] = None
    
    model_config = {"from_attributes": True}