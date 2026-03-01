from fastapi import APIRouter, HTTPException, Depends

from typing import List
from sqlalchemy.orm import Session

from database import get_db
import cruds
import schemas

router = APIRouter(
    prefix="/treatments",
    tags=["treatments"],
    responses={404: {"description": "Not found"}},
)

@router.get("/all", response_model=List[schemas.Treatment])
def get_all_treatments(db: Session = Depends(get_db)):
    rats, error = cruds.get_treatments(db)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return rats
@router.post("/rat/{rat_id}", response_model=schemas.Treatment, status_code=201)
def add_treatment(rat_id: int, data: schemas.TreatmentCreate, db: Session = Depends(get_db)):
    treatment, error = cruds.create_treatment(db, rat_id, data)

    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return treatment

@router.get("/{treatment_id}", response_model=schemas.Treatment)
def get_treatment(treatment_id: int, db: Session = Depends(get_db)):
    treatment, error = cruds.read_treatment(db, treatment_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return treatment

@router.patch("/{treatment_id}", response_model=schemas.Treatment)
def update_treatment(treatment_id: int, data: schemas.TreatmentUpdate, db: Session = Depends(get_db)):
    treatment, error = cruds.update_treatment(db, treatment_id, data)

    if error:
        raise HTTPException(status_code=404, detail=error)
    
    return treatment

@router.delete("/{treatment_id}", response_model=schemas.Treatment)
def delete_treatment(treatment_id: int, db: Session = Depends(get_db)):
    treatment, error = cruds.delete_treatment(db, treatment_id)

    if error:
        raise HTTPException(status_code=404, detail=error)
    
    return treatment

@router.get("/rat/{rat_id}/history", response_model=List[schemas.Treatment])
def get_treatment_history(rat_id: int, db: Session = Depends(get_db)):
    treatments, error = cruds.get_rat_treatment_history(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return treatments

@router.get("/rat/{rat_id}/latest", response_model=schemas.Treatment)
def get_latest_treatment(rat_id: int, db: Session = Depends(get_db)):
    treatment, error = cruds.get_latest_treatment(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return treatment

@router.get("/rat/{rat_id}/active", response_model=List[schemas.Treatment])
def get_active_treatments(rat_id: int, db: Session = Depends(get_db)):
    treatments, error = cruds.get_active_treatments(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return treatments