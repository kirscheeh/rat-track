from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
import schemas
import crud
from common import SexEnum, PetStatus

router = APIRouter(
    prefix="/rats",
    tags=["rats"],
    responses={404: {"description": "Not found"}},
)

@router.get("/", response_model=List[schemas.Rat])
def get_rats(db: Session = Depends(get_db)):
    return crud.get_rats(db)

@router.post("/", response_model=schemas.Rat, status_code=status.HTTP_201_CREATED)
def create_rat(rat: schemas.RatCreate, db: Session = Depends(get_db)):
    return crud.create_rat(db, rat)

@router.get("/{rat_id}", response_model=schemas.Rat)
def get_rat(rat_id: int, db: Session = Depends(get_db)):
    rat = crud.get_rat(db, rat_id)
    if not rat:
        raise HTTPException(status_code=404, detail="Rat not found")
    return rat

@router.get("/{rat_id}/complete", response_model=schemas.Rat)
def get_rat_complete(rat_id: int, db: Session = Depends(get_db)):
    rat = crud.get_rat_complete(db, rat_id)
    if not rat:
        raise HTTPException(
            status_code=404,
            detail=f"Rat with ID {rat_id} not found..."
        )
    return rat

@router.put("/{rat_id}", response_model=schemas.Rat)
def update_rat(
    rat_id: int,
    rat_update: schemas.RatUpdate,
    db: Session = Depends(get_db)
):
    rat = crud.update_rat(db, rat_id, rat_update)
    if not rat:
        raise HTTPException(
            status_code=404,
            detail=f"Rat with ID {rat_id} not found!"
        )
    return rat

@router.delete("/{rat_id}", response_model=schemas.Rat)
def delete_rat(rat_id: int, db: Session = Depends(get_db)):
    rat = crud.delete_rat(db, rat_id)
    if not rat:
        raise HTTPException(
            status_code=404,
            detail=f"Rat with ID {rat_id} not found"
        )
    return rat

@router.get("/living/count")
def count_living_rats(db: Session = Depends(get_db)):
    """Get count of living rats"""
    return {"count": crud.count_living_rats(db)}


@router.get("/search/{name}", response_model=schemas.Rat)
def get_rat_by_name(name: str, db: Session = Depends(get_db)):
    """Find rat by name (living rats only)"""
    rat = crud.get_rat_by_name(db, name)
    if not rat:
        raise HTTPException(
            status_code=404,
            detail=f"No living rat named '{name}' found"
        )
    return rat


@router.get("/age/older-than/{months}")
def get_rats_older_than(
    months: int,
    db: Session = Depends(get_db)
):
    """Get rats older than specified months"""
    if months < 0:
        raise HTTPException(
            status_code=400,
            detail="Months must be a positive number"
        )
    
    rats = crud.get_rats_older_than(db, months)
    return {
        "months": months,
        "count": len(rats),
        "rats": rats
    }


@router.get("/statistics/age")
def get_age_statistics(
    status: PetStatus = Query(PetStatus.ALIVE, description="Rat status"),
    db: Session = Depends(get_db)
):
    """Get age statistics"""
    average_age = crud.get_average_age_months(db, status)
    oldest_rat = crud.get_oldest_rat(db) if status == PetStatus.ALIVE else None
    youngest_rat = crud.get_youngest_rat(db) if status == PetStatus.ALIVE else None
    
    return {
        "status": status,
        "average_age_months": average_age,
        "oldest_rat": oldest_rat,
        "youngest_rat": youngest_rat,
        "living_count": crud.count_living_rats(db),
        "total_count": len(crud.get_rats(db))
    }


@router.get("/health/needs-weighing")
def get_rats_needing_weighing(
    days: int = Query(7, description="Days since last weighing"),
    db: Session = Depends(get_db)
):
    """Get rats that haven't been weighed recently"""
    if days < 1:
        raise HTTPException(
            status_code=400,
            detail="Days must be at least 1"
        )
    
    rats = crud.get_rats_without_recent_weights(db, days)
    return {
        "days_threshold": days,
        "count": len(rats),
        "rats": rats
    }

# Rat Weights Sub-routes

@router.post("/{rat_id}/weights", response_model=schemas.Weight, status_code=status.HTTP_201_CREATED)
def add_weight(
    rat_id: int,
    weight_data: schemas.WeightCreate,
    db: Session = Depends(get_db)
):
    """Add a weight record for a rat"""
    weight = crud.create_weight(db, rat_id, weight_data)
    if not weight:
        raise HTTPException(
            status_code=404,
            detail=f"Rat with ID {rat_id} not found"
        )
    return weight


@router.get("/{rat_id}/weights", response_model=List[schemas.Weight])
def get_rat_weights(rat_id: int, db: Session = Depends(get_db)):
    """Get all weight records for a rat"""
    # Verify rat exists
    rat = crud.get_rat(db, rat_id)
    if not rat:
        raise HTTPException(
            status_code=404,
            detail=f"Rat with ID {rat_id} not found"
        )
    
    return crud.get_weights_by_ratid(db, rat_id)


# Rat Appointments Sub-routes

@router.post("/{rat_id}/appointments", response_model=schemas.Appointment, status_code=status.HTTP_201_CREATED)
def create_appointment(
    rat_id: int,
    appointment_data: schemas.AppointmentCreate,
    db: Session = Depends(get_db)
):
    """Create an appointment for a rat"""
    appointment = crud.create_appointment(db, rat_id, appointment_data)
    if not appointment:
        raise HTTPException(
            status_code=404,
            detail=f"Rat with ID {rat_id} not found"
        )
    return appointment


@router.get("/{rat_id}/appointments", response_model=List[schemas.Appointment])
def get_rat_appointments(rat_id: int, db: Session = Depends(get_db)):
    """Get all appointments for a rat"""
    # Verify rat exists
    rat = crud.get_rat(db, rat_id)
    if not rat:
        raise HTTPException(
            status_code=404,
            detail=f"Rat with ID {rat_id} not found"
        )
    
    return crud.get_appointments_by_ratid(db, rat_id)


# Rat Treatments Sub-routes

@router.post("/{rat_id}/treatments", response_model=schemas.Treatment, status_code=status.HTTP_201_CREATED)
def create_treatment(
    rat_id: int,
    treatment_data: schemas.TreatmentCreate,
    db: Session = Depends(get_db)
):
    """Create a treatment for a rat"""
    treatment = crud.create_treatment(db, rat_id, treatment_data)
    if not treatment:
        raise HTTPException(
            status_code=404,
            detail=f"Rat with ID {rat_id} not found"
        )
    return treatment


@router.get("/{rat_id}/treatments", response_model=List[schemas.Treatment])
def get_rat_treatments(rat_id: int, db: Session = Depends(get_db)):
    """Get all treatments for a rat"""
    # Verify rat exists
    rat = crud.get_rat(db, rat_id)
    if not rat:
        raise HTTPException(
            status_code=404,
            detail=f"Rat with ID {rat_id} not found"
        )
    
    return crud.get_treatments_by_ratid(db, rat_id)