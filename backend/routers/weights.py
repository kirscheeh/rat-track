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

@router.post("/rats/{rat_id}", response_model=schemas.Weight)
def add_weight(rat_id: int, data: schemas.WeightCreate, db: Session = Depends(get_db)):
    weight, error = cruds.create_weight(db, rat_id, data)

    if not weight:
        raise HTTPException(status_code=404, detail=error)
    
    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return weight
    
@router.get("/{weight_id}", response_model=schemas.Weight)
def get_weight(weight_id: int, db: Session = Depends(get_db)):
    weight = cruds.read_weight(db, weight_id)

    if not weight:
        raise HTTPException(status_code=500, detail=f"Weight with id {weight_id} does not exist.")

    return weight

@router.get("/rats/{rat_id}", response_model=List[schemas.Weight])
def get_weights_of_rat(rat_id: int, db: Session = Depends(get_db)):
    weight, error = cruds.get_rat_weight_history(db, rat_id)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return weight



@router.put("/{weight_id}", response_model=schemas.Weight)
def update_weight(weight_id: int, data: schemas.WeightCreate, db: Session = Depends(get_db)):
    weight, error = cruds.update_weight(db, weight_id, data)

    if not weight:
        raise HTTPException(status_code=404, detail=error)
    
    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return weight

@router.delete("/{weight_id}", response_model=schemas.Weight)
def delete_weight(weight_id: int, db: Session = Depends(get_db)):
    weight, error = cruds.delete_weight(db, weight_id)

    if not weight:
        raise HTTPException(status_code=404, detail=error)
    
    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return weight