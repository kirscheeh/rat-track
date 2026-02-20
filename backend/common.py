from enum import Enum

class SexEnum(str, Enum):
    MALE = "m" 
    FEMALE = "f"

# Add other shared enums here as your app grows
class StatusEnum(str, Enum):
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

# Alias for backwards compatibility
AppointmentStatusEnum = StatusEnum

class PetStatus(str, Enum):
    ALIVE = "living"
    DEAD = "dead"
    ALL = "all"