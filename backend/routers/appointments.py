from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

from database import get_db
import schemas
import crud
from common import StatusEnum

router = APIRouter(
    prefix="/appointments",
    tags=["appointments"],
    responses={404: {"description": "Not found"}},
)

@router.get("/", response_model=List[schemas.Appointment])
def get_appointments(
    status_filter: Optional[StatusEnum] = Query(None, description="Filter by status"),
    db: Session = Depends(get_db)
):
    """Get all appointments with optional status filter"""
    if status_filter:
        return crud.get_appointments_by_status(db, status_filter)
    return crud.get_appointments(db)

@router.post("/", response_model=schemas.Appointment)
def create_appointment(appointment: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    """Create a new appointment"""
    # Extract rat_id from appointment data or handle differently
    return crud.create_appointment(db, appointment.rat_id if hasattr(appointment, 'rat_id') else 1, appointment)

@router.get("/scheduled", response_model=List[schemas.Appointment])
def get_scheduled_appointments(db: Session = Depends(get_db)):
    """Get all scheduled appointments"""
    return crud.get_scheduled_appointments(db)

@router.get("/upcoming", response_model=List[schemas.Appointment])
def get_upcoming_appointments(
    days: int = Query(7, description="Days ahead to look"),
    db: Session = Depends(get_db)
):
    """Get upcoming appointments"""
    return crud.get_upcoming_appointments(db, days)

@router.get("/costs", response_model=dict)
def get_appointment_costs(db: Session = Depends(get_db)):
    """Get appointment cost statistics"""
    total_costs = crud.get_total_costs(db)
    average_cost = crud.get_average_cost_per_rat(db)
    
    return {
        "total_costs": total_costs,
        "average_cost_per_rat": average_cost
    }

@router.get("/{appointment_id}", response_model=schemas.Appointment)
def get_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Get a specific appointment"""
    appointment = crud.get_appointment(db, appointment_id)
    if not appointment:
        raise HTTPException(
            status_code=404,
            detail=f"Appointment with ID {appointment_id} not found"
        )
    return appointment

@router.put("/{appointment_id}", response_model=schemas.Appointment)
def update_appointment(
    appointment_id: int,
    appointment_update: schemas.AppointmentUpdate,
    db: Session = Depends(get_db)
):
    """Update an appointment"""
    appointment = crud.update_appointment(db, appointment_id, appointment_update)
    if not appointment:
        raise HTTPException(
            status_code=404,
            detail=f"Appointment with ID {appointment_id} not found"
        )
    return appointment

@router.delete("/{appointment_id}", response_model=schemas.Appointment)
def delete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Delete an appointment"""
    appointment = crud.delete_appointment(db, appointment_id)
    if not appointment:
        raise HTTPException(
            status_code=404,
            detail=f"Appointment with ID {appointment_id} not found"
        )
    return appointment