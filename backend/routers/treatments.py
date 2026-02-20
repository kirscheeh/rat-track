from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
import schemas
import crud

router = APIRouter(
    prefix="/treatments",
    tags=["treatments"],
    responses={404: {"description": "Not found"}},
)

@router.get("/", response_model=List[schemas.Treatment])
def get_treatments(db: Session = Depends(get_db)):
    """Get all treatments"""
    return crud.get_treatments(db)

@router.post("/", response_model=schemas.Treatment)
def create_treatment(treatment: schemas.TreatmentCreate, db: Session = Depends(get_db)):
    """Create a new treatment"""
    return crud.create_treatment(db, treatment.rat_id, treatment)

@router.get("/active", response_model=List[schemas.Treatment])
def get_active_treatments(db: Session = Depends(get_db)):
    """Get all currently active treatments"""
    return crud.get_active_treatments(db)

@router.get("/statistics")
def get_treatment_statistics(db: Session = Depends(get_db)):
    """Get treatment statistics"""
    return crud.get_treatment_summary(db)

@router.get("/{treatment_id}", response_model=schemas.Treatment)
def get_treatment(treatment_id: int, db: Session = Depends(get_db)):
    """Get a specific treatment"""
    treatment = crud.get_treatment(db, treatment_id)
    if not treatment:
        raise HTTPException(
            status_code=404,
            detail=f"Treatment with ID {treatment_id} not found"
        )
    return treatment

@router.put("/{treatment_id}", response_model=schemas.Treatment)
def update_treatment(
    treatment_id: int,
    treatment_update: schemas.TreatmentUpdate,
    db: Session = Depends(get_db)
):
    """Update a treatment"""
    treatment = crud.update_treatment(db, treatment_id, treatment_update)
    if not treatment:
        raise HTTPException(
            status_code=404,
            detail=f"Treatment with ID {treatment_id} not found"
        )
    return treatment

@router.delete("/{treatment_id}", response_model=schemas.Treatment)
def delete_treatment(treatment_id: int, db: Session = Depends(get_db)):
    """Delete a treatment"""
    treatment = crud.delete_treatment(db, treatment_id)
    if not treatment:
        raise HTTPException(
            status_code=404,
            detail=f"Treatment with ID {treatment_id} not found"
        )
    return treatment