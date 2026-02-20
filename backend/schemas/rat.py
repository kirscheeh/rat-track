from pydantic import BaseModel, Field, model_validator
from datetime import date
from typing import Optional, List
from common import SexEnum, PetStatus

class RatBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    birthday: date
    sex: SexEnum  
    deathday: Optional[date] = None
    color: Optional[str] = Field(None, max_length=100)
    eye_color: Optional[str] = Field(None, max_length=20)
    characteristics: Optional[str] = Field(None, max_length=500)
    notes: Optional[str] = Field(None, max_length=1000)

    @model_validator(mode="after")
    def validate_death_after_birth(self):
        if self.deathday and self.birthday and self.deathday <= self.birthday:
            raise ValueError("Death date must be after birth date")
        return self

class RatCreate(RatBase):
    def model_dump(self, **kwargs):
        """Override to convert enum to string value"""
        data = super().model_dump(**kwargs)
        if 'sex' in data and isinstance(data['sex'], SexEnum):
            data['sex'] = data['sex'].value # convert to one-string
        return data

class RatUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    deathday: Optional[date] = None
    color: Optional[str] = Field(None, max_length=100)
    eye_color: Optional[str] = Field(None, max_length=20)
    characteristics: Optional[str] = Field(None, max_length=500)
    notes: Optional[str] = Field(None, max_length=1000)

class Rat(RatBase):
    id: int
    
    # Remove forward references
    weights: Optional[List[dict]] = None
    appointments: Optional[List[dict]] = None
    treatments: Optional[List[dict]] = None
    
    model_config = {"from_attributes": True}