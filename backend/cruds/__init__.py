from .rats import *
from .weights import *
from .treatment import *
from .appointment import *
from .happening import *

__all__ = [
    # rats
    "create_rat", "read_rat", "update_rat", "delete_rat",
    "get_rats", "get_rats_alive", "get_rats_dead",
    "get_rat_by_name", "get_rats_by_sex", "get_age",
    # weights
    "create_weight", "read_weight", "update_weight", "delete_weight",
    "get_rat_weight_history", "get_latest_weight",
    # treatments
    "create_treatment", "read_treatment", "update_treatment", "delete_treatment",
    "get_rat_treatment_history", "get_latest_treatment", "get_active_treatments",
    # appointments
    "create_appointment", "read_appointment", "update_appointment", "delete_appointment",
    "get_rat_appointment_history", "get_costs", "get_most_expensive_appointment",
    "get_follow_ups", "get_upcoming_appointments", "get_total_costs", "get_appointments",
    # happenings
    "create_happening", "read_happening", "update_happening", "delete_happening",
    "get_rat_happening_history", "get_latest_happening", "get_all_happenings",
]