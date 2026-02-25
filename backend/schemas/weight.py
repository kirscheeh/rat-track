from pydantic import BaseModel, Field
from datetime import date

class WeightBase(BaseModel):
    weight_g: int = Field(gt=0, description="weight in gram")
    weighed_at: date

    # optional
    notes: str | None = Field(None)

class Weight(WeightBase):
    id: int
    rat_id: int

    class Config:
        from_attributes = True

class WeightCreate(WeightBase):
    pass

class WeightUpdate(BaseModel):
    
    weight_g: int | None = Field(None, gt=0)
    weighed_at: date | None = Field(None)
    notes: str | None = Field(None)