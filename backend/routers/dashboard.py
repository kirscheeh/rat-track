from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
import crud
from common import PetStatus

router = APIRouter(
    prefix="/dashboard",
    tags=["dashboard"],
)

@router.get("/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):
    """Get comprehensive dashboard statistics"""
    
    # Rat statistics
    living_rats_count = crud.count_living_rats(db)
    dead_rats_count = crud.count_dead_rats(db)
    average_age_living = crud.get_average_age_months(db, PetStatus.ALIVE)
    oldest_rat = crud.get_oldest_rat(db)
    youngest_rat = crud.get_youngest_rat(db)
    
    # Health statistics
    rats_needing_weights = crud.get_rats_without_recent_weights(db, 7)
    
    # Treatment statistics
    active_treatments_count = crud.count_active_treatments(db)
    
    # Appointment statistics
    upcoming_appointments = crud.get_upcoming_appointments(db, 7)
    total_costs = crud.get_total_costs(db)
    
    return {
        "rats": {
            "living": living_rats_count,
            "deceased": dead_rats_count,
            "total": living_rats_count + dead_rats_count,
            "average_age_months": average_age_living,
            "oldest_rat": oldest_rat.name if oldest_rat else None,
            "youngest_rat": youngest_rat.name if youngest_rat else None,
        },
        "health": {
            "rats_needing_weighing": len(rats_needing_weights),
            "active_treatments": active_treatments_count,
        },
        "appointments": {
            "upcoming_count": len(upcoming_appointments),
            "total_costs": total_costs,
        }
    }

@router.get("/health-alerts")
def get_health_alerts(db: Session = Depends(get_db)):
    """Get health-related alerts and warnings"""
    
    rats_needing_weights = crud.get_rats_without_recent_weights(db, 7)
    upcoming_appointments = crud.get_upcoming_appointments(db, 3)
    
    alerts = []
    
    if rats_needing_weights:
        alerts.append({
            "type": "weighing_overdue",
            "message": f"{len(rats_needing_weights)} rats need weighing",
            "count": len(rats_needing_weights),
            "rats": [rat.name for rat in rats_needing_weights[:5]]  # Top 5
        })
    
    if upcoming_appointments:
        alerts.append({
            "type": "appointments_upcoming",
            "message": f"{len(upcoming_appointments)} appointments in next 3 days",
            "count": len(upcoming_appointments),
            "appointments": upcoming_appointments[:5]  # Top 5
        })
    
    return {
        "alerts": alerts,
        "alert_count": len(alerts)
    }