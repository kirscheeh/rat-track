from pydantic import BaseModel, Field, model_validator
from datetime import datetime
from typing import Optional

class WeightBase(BaseModel):
    weight_g: int = Field(..., gt=0, le=2000)
    weighed_at: datetime = Field(default_factory=datetime.now)
    notes: Optional[str] = Field(None, max_length=500)

    @model_validator(mode="after")
    def validate_weight_data(self):
        if self.weighed_at > datetime.now():
            raise ValueError("Weigh time cannot be in the future")
        return self

class WeightCreate(WeightBase):
    pass

class WeightUpdate(BaseModel):
    weight_g: Optional[int] = Field(None, gt=0, le=2000)
    weighed_at: Optional[datetime] = None
    notes: Optional[str] = Field(None, max_length=500)

class Weight(WeightBase):
    id: int
    rat_id: int
    
    # Remove forward reference
    rat: Optional[dict] = None
    
    model_config = {"from_attributes": True}