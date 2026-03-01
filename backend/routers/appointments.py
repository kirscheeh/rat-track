from fastapi import APIRouter, HTTPException, Depends

from typing import List
from sqlalchemy.orm import Session

from database import get_db
import cruds
import schemas

router = APIRouter(
    prefix="/appointments",
    tags=["appointments"],
    responses={404: {"description": "Not found"}},
)

@router.get("/all", response_model=List[schemas.Appointment])
def get_all_appointments(db: Session = Depends(get_db)):
    rats, error = cruds.get_appointments(db)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return rats

@router.get("/total-costs")
def get_total_costs(db: Session = Depends(get_db)):
    costs, error = cruds.get_total_costs(db)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return costs

@router.get("/all", response_model=List[schemas.Appointment])
def get_all_appointments(db: Session = Depends(get_db)):
    appointments, error = cruds.get_appointments(db)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return appointments

@router.post("/rat/{rat_id}", response_model=schemas.Appointment, status_code=201)
def add_appointment(rat_id: int, data: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    appointment, error = cruds.create_appointment(db, rat_id, data)

    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return appointment

@router.get("/{appointment_id}", response_model=schemas.Appointment)
def get_appointment(appointment_id: int, db: Session = Depends(get_db)):
    appointment, error = cruds.read_appointment(db, appointment_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return appointment

@router.patch("/{appointment_id}", response_model=schemas.Appointment)
def update_appointment(appointment_id: int, data: schemas.AppointmentUpdate, db: Session = Depends(get_db)):
    appointment, error = cruds.update_appointment(db, appointment_id, data)

    if error:
        raise HTTPException(status_code=404, detail=error)
    
    return appointment

@router.delete("/{appointment_id}", response_model=schemas.Appointment)
def delete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    appointment, error = cruds.delete_appointment(db, appointment_id)

    if error:
        raise HTTPException(status_code=404, detail=error)
    
    return appointment

@router.get("/rat/{rat_id}/history", response_model=List[schemas.Appointment])
def get_appointment_history(rat_id: int, db: Session = Depends(get_db)):
    appointments, error = cruds.get_rat_appointment_history(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return appointments

@router.get("/rat/{rat_id}/costs")
def get_vet_costs(rat_id: int, db: Session = Depends(get_db)):
    costs, error = cruds.get_costs(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return costs

@router.get("/rat/{rat_id}/costs/most-expensive", response_model=schemas.Appointment)
def get_most_expensive_vet_visit(rat_id: int, db: Session = Depends(get_db)):
    appointment, error = cruds.get_most_expensive_appointment(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return appointment

@router.get("/rat/{rat_id}/follow-ups", response_model=List[schemas.Appointment])
def get_follow_ups(rat_id: int, db: Session = Depends(get_db)):
    follow_ups, error = cruds.get_follow_ups(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return follow_ups

@router.get("/rat/{rat_id}/upcoming", response_model=List[schemas.Appointment])
def get_upcoming(rat_id: int, db: Session = Depends(get_db)):
    appointments, error = cruds.get_upcoming_appointments(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return appointments

