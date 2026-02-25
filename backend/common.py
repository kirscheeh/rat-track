from enum import Enum

class SexEnum(str, Enum):
    m = "m" 
    f = "f"

class ApptStatus(str, Enum):
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
