# Rats CRUD
from .rats import (
    # Basic CRUD
    create_rat,
    get_rat,
    get_rats, 
    update_rat,
    delete_rat,
    
    # Specialized queries
    get_rat_by_name,
    get_ratid_by_name,
    get_living_rats,
    get_dead_rats,
    get_rats_older_than,
    get_all_rats_with_sex,
    get_rats_without_recent_weights,
    get_oldest_rat,
    get_youngest_rat,
    get_rat_complete,
    
    # Statistics
    count_living_rats,
    count_dead_rats,
    get_average_age_months,
)

# Weights CRUD
from .weights import (
    create_weight,
    get_weight,
    get_weights,
    update_weight,
    delete_weight,
    get_weights_by_ratid,
)

# Appointments CRUD
from .appointments import (
    # Basic CRUD
    create_appointment,
    get_appointment,
    get_appointments,
    update_appointment,
    delete_appointment,
    
    # Specialized queries
    get_appointments_by_ratid,
    get_scheduled_appointments,
    get_upcoming_appointments,
    get_appointments_by_status,
    get_appointments_this_month,
    get_expensive_appointments,
    get_rats_needing_followup,
    
    # Cost functions
    get_total_costs,
    get_costs_by_ratid,
    get_average_cost_per_rat,
    
    # Statistics
    count_appointments_by_status,
    get_appointment_summary,
)

# Treatments CRUD
from .treatments import (
    # Basic CRUD
    create_treatment,
    get_treatment,
    get_treatments,
    update_treatment,
    delete_treatment,
    
    # Specialized queries
    get_active_treatments,
    get_treatments_by_ratid,
    
    # Statistics
    count_active_treatments,
    get_treatment_summary,
)