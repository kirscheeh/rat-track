from pydantic import BaseModel, field_validator, Field
from datetime import date
from typing import List

from common import SexEnum

class RatValidators:
    @field_validator('birthday')
    @classmethod
    def validate_birthday(cls, v):
        if v and v > date.today():
            raise ValueError('Birthday cannot be in the future')
        return v  
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip() if v is not None else v
    
    @field_validator('deathday')
    @classmethod
    def validate_deathday(cls, v, values):
        birthday = values.data.get('birthday')
        if v and birthday and v <= birthday:
            raise ValueError('Deathday must be after birthday')
        return v

class RatBase(BaseModel, RatValidators):
    name: str = Field(..., min_length=1, max_length=100)
    birthday: date
    sex: SexEnum
    adopted_at: date

    adopted_from: str | None = Field(None, min_length=1, max_length=100)
    deathday: date | None = Field(None)
    color: str | None = Field(None, min_length=1, max_length=50)
    eye_color: str | None = Field(None, min_length=1, max_length=50)
    characteristics: str | None = Field(None)
    notes: str | None = Field(None)

    #weights: List[dict] | None = []

class Rat(RatBase): # response schema
    id: int

    class Config:
        from_attributes = True

class RatCreate(RatBase):
    pass

class RatUpdate(BaseModel, RatValidators):
    name: str | None = Field(None, min_length=1, max_length=100)
    birthday: date | None = None
    sex: SexEnum | None = None
    adopted_at: date | None = None

    adopted_from: str | None = Field(None, min_length=1, max_length=100)
    deathday: date | None = None
    color: str | None = Field(None, min_length=1, max_length=50)
    eye_color: str | None = Field(None, min_length=1, max_length=50)
    characteristics: str | None = None
    notes: str | None = None
