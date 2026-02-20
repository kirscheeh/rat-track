from pydantic import BaseModel, Field, model_validator
from datetime import date
from typing import Optional

class TreatmentBase(BaseModel):
    rat_id: int
    medication_name: str = Field(..., max_length=100)
    dosage: str = Field(..., max_length=50)
    frequency: str = Field(..., max_length=100)
    start_date: date
    end_date: date
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date must be after start date")
        return self

class TreatmentCreate(TreatmentBase):
    pass

class TreatmentUpdate(BaseModel):
    medication_name: Optional[str] = Field(None, max_length=100)
    dosage: Optional[str] = Field(None, max_length=50)
    frequency: Optional[str] = Field(None, max_length=100)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None

class Treatment(TreatmentBase):
    id: int
    
    # Remove forward reference
    rat: Optional[dict] = None
    
    @property
    def is_current(self) -> bool:
        today = date.today()
        return self.start_date <= today <= self.end_date
    
    model_config = {"from_attributes": True}

class TreatmentSummary(BaseModel):
    id: int
    rat_id: int
    medication_name: str
    start_date: date
    end_date: date
    frequency: str
    
    @property
    def is_current(self) -> bool:
        today = date.today()
        return self.start_date <= today <= self.end_date
    
    model_config = {"from_attributes": True}