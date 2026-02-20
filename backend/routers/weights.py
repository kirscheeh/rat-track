from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
import schemas
import crud

router = APIRouter(
    prefix="/weights",
    tags=["weights"],
    responses={404: {"description": "Not found"}},
)

@router.get("/", response_model=List[schemas.Weight])
def get_all_weights(db: Session = Depends(get_db)):
    """Get all weight records"""
    return crud.get_weights(db)

@router.get("/{weight_id}", response_model=schemas.Weight)
def get_weight(weight_id: int, db: Session = Depends(get_db)):
    """Get a specific weight record"""
    weight = crud.get_weight(db, weight_id)
    if not weight:
        raise HTTPException(
            status_code=404,
            detail=f"Weight with ID {weight_id} not found"
        )
    return weight

@router.put("/{weight_id}", response_model=schemas.Weight)
def update_weight(
    weight_id: int,
    weight_update: schemas.WeightUpdate,
    db: Session = Depends(get_db)
):
    """Update a weight record"""
    weight = crud.update_weight(db, weight_id, weight_update)
    if not weight:
        raise HTTPException(
            status_code=404,
            detail=f"Weight with ID {weight_id} not found"
        )
    return weight

@router.delete("/{weight_id}", response_model=schemas.Weight)
def delete_weight(weight_id: int, db: Session = Depends(get_db)):
    """Delete a weight record"""
    weight = crud.delete_weight(db, weight_id)
    if not weight:
        raise HTTPException(
            status_code=404,
            detail=f"Weight with ID {weight_id} not found"
        )
    return weight