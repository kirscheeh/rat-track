from fastapi import APIRouter, HTTPException, Depends

from typing import List
from sqlalchemy.orm import Session

from database import get_db
import cruds
import schemas

router = APIRouter(
    prefix="/happenings",
    tags=["happenings"],
    responses={404: {"description": "Not found"}},
)

@router.get("/all", response_model=List[schemas.HappeningWithRatName])
def get_all_happenings(db: Session = Depends(get_db)):
    happenings, error = cruds.get_all_happenings(db)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return happenings

@router.post("/rat/{rat_id}", response_model=schemas.Happening, status_code=201)
def add_happening(rat_id: int, data: schemas.HappeningCreate, db: Session = Depends(get_db)):
    happening, error = cruds.create_happening(db, rat_id, data)

    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return happening

@router.get("/{happening_id}", response_model=schemas.Happening)
def get_happening(happening_id: int, db: Session = Depends(get_db)):
    happening, error = cruds.read_happening(db, happening_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return happening

@router.patch("/{happening_id}", response_model=schemas.Happening)
def update_happening(happening_id: int, data: schemas.HappeningUpdate, db: Session = Depends(get_db)):
    happening, error = cruds.update_happening(db, happening_id, data)

    if error:
        raise HTTPException(status_code=404, detail=error)
    
    return happening

@router.delete("/{happening_id}", response_model=schemas.Happening)
def delete_happening(happening_id: int, db: Session = Depends(get_db)):
    happening, error = cruds.delete_happening(db, happening_id)

    if error:
        raise HTTPException(status_code=404, detail=error)
    
    return happening

@router.get("/rat/{rat_id}/history", response_model=List[schemas.Happening])
def get_happening_history(rat_id: int, db: Session = Depends(get_db)):
    happenings, error = cruds.get_rat_happening_history(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return happenings

@router.get("/rat/{rat_id}/latest", response_model=schemas.Happening | None)
def get_latest_happening(rat_id: int, db: Session = Depends(get_db)):
    happening, error = cruds.get_latest_happening(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return happening


