from pydantic import BaseModel, Field
from datetime import datetime

class HappeningBase(BaseModel):
    written_at: datetime
    note: str = Field(..., min_length=1, max_length=500)

class HappeningCreate(HappeningBase):
    pass

class HappeningUpdate(BaseModel):
    note: str | None = Field(None,  min_length=1, max_length=500)

class Happening(HappeningBase):
    id: int
    rat_id: int

    class Config:
        from_attributes = True

class HappeningWithRatName(Happening):
    rat_name: str