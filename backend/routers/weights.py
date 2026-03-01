from fastapi import APIRouter, HTTPException, Depends

from typing import List
from sqlalchemy.orm import Session

from database import get_db
import cruds
import schemas

router = APIRouter(
    prefix="/weights",
    tags=["weights"],
    responses={404: {"description": "Not found"}},
)

@router.post("/rat/{rat_id}", response_model=schemas.Weight, status_code=201)
def add_weight(rat_id: int, data: schemas.WeightCreate, db: Session = Depends(get_db)):
    weight, error = cruds.create_weight(db, rat_id, data)

    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return weight

@router.get("/{weight_id}", response_model=schemas.Weight)
def get_weight(weight_id: int, db: Session = Depends(get_db)):
    weight, error = cruds.read_weight(db, weight_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return weight

@router.patch("/{weight_id}", response_model=schemas.Weight)
def update_weight(weight_id: int, data: schemas.WeightUpdate, db: Session = Depends(get_db)):
    weight, error = cruds.update_weight(db, weight_id, data)

    if error:
        raise HTTPException(status_code=404, detail=error)
    
    return weight

@router.delete("/{weight_id}", response_model=schemas.Weight)
def delete_weight(weight_id: int, db: Session = Depends(get_db)):
    weight, error = cruds.delete_weight(db, weight_id)

    if error:
        raise HTTPException(status_code=404, detail=error)
    
    return weight

@router.get("/rat/{rat_id}/history", response_model=List[schemas.Weight])
def get_weight_history(rat_id: int, db: Session = Depends(get_db)):
    weights, error = cruds.get_rat_weight_history(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return weights

@router.get("/rat/{rat_id}/latest", response_model=schemas.Weight | None)
def get_latest_weight(rat_id: int, db: Session = Depends(get_db)):
    weight, error = cruds.get_latest_weight(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return weight