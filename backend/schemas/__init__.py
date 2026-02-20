from .rat import Rat, RatCreate, RatUpdate, RatBase
from .weight import Weight, WeightCreate, WeightUpdate, WeightBase  
from .appointment import Appointment, AppointmentCreate, AppointmentUpdate, AppointmentBase
from .treatment import Treatment, TreatmentCreate, TreatmentUpdate, TreatmentBase

# Import enums for easy access
from common import SexEnum, StatusEnum

__all__ = [
    "RatBase", "RatCreate", "RatUpdate", "Rat", 
    "WeightBase", "WeightCreate", "WeightUpdate", "Weight", 
    "AppointmentBase", "AppointmentCreate", "AppointmentUpdate", "Appointment",
    "TreatmentBase", "TreatmentCreate", "TreatmentUpdate", "Treatment",
    "SexEnum", "StatusEnum"
]
