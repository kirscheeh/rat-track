from pydantic import BaseModel, Field, model_validator
from datetime import date

class TreatmentBase(BaseModel):
    medication_name: str = Field(..., min_length=1, max_length=200)
    dosage: str = Field(..., min_length=1, max_length=200, description="How much?")
    frequency: str = Field(..., min_length=1, max_length=200, description="How often?")
    start_date: date

    end_date: date | None = Field(None)
    notes: str | None = Field(None)

    @model_validator(mode='after')
    def validate_end_date_after_start_date(self):
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError('end_date must be after start_date')
        return self

class Treatment(TreatmentBase):
    id: int
    rat_id: int

    class Config:
        from_attributes = True

class TreatmentCreate(TreatmentBase):
    pass

class TreatmentUpdate(BaseModel):
    
    #dosage: str | None = Field(None, min_length=1, max_length=200)
    #frequency: str | None = Field(None, min_length=1, max_length=200)
    end_date: date | None = Field(None)
    notes: str | None = Field(None)