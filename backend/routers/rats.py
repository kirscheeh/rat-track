from fastapi import APIRouter, HTTPException, Depends

from typing import List
from sqlalchemy.orm import Session

from database import get_db
from common import SexEnum
import cruds
import schemas

router = APIRouter(
    prefix="/rats",
    tags=["rats"],
    responses={404: {"description": "Not found"}},
)

@router.post("/", response_model=schemas.Rat, status_code=201)
def add_rat(data: schemas.RatCreate, db: Session = Depends(get_db)):
    rat, error = cruds.create_rat(db, data)

    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return rat

# spezialisierte Endpunkte VOR /{rat_id}
@router.get("/all", response_model=List[schemas.Rat])
def get_all_rats(db: Session = Depends(get_db)):
    rats, error = cruds.get_rats(db)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return rats

@router.get("/alive", response_model=List[schemas.Rat])
def get_living_rats(db: Session = Depends(get_db)):
    rats, error = cruds.get_rats_alive(db)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return rats

@router.get("/dead", response_model=List[schemas.Rat])
def get_dead_rats(db: Session = Depends(get_db)):
    rats, error = cruds.get_rats_dead(db)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return rats

@router.get("/search/{name}", response_model=schemas.Rat)
def get_rat_by_name(name: str, db: Session = Depends(get_db)):
    rat, error = cruds.get_rat_by_name(db, name)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return rat

@router.get("/sex/{sex}", response_model=List[schemas.Rat])
def get_rats_by_sex(sex: SexEnum, include_dead: bool = False, db: Session = Depends(get_db)):
    rats, error = cruds.get_rats_by_sex(db, sex, include_dead)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return rats

# /{rat_id} Endpunkte
@router.get("/{rat_id}", response_model=schemas.Rat)
def get_rat(rat_id: int, db: Session = Depends(get_db)):
    rat, error = cruds.read_rat(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return rat

@router.get("/{rat_id}/age")
def get_rat_age(rat_id: int, db: Session = Depends(get_db)):
    age, error = cruds.get_age(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return {"rat_id": rat_id, "age_months": age}

@router.patch("/{rat_id}", response_model=schemas.Rat)
def update_rat(rat_id: int, data: schemas.RatUpdate, db: Session = Depends(get_db)):
    rat, error = cruds.update_rat(db, rat_id, data)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return rat

@router.delete("/{rat_id}", response_model=schemas.Rat)
def delete_rat(rat_id: int, db: Session = Depends(get_db)):
    rat, error = cruds.delete_rat(db, rat_id)

    if error:
        raise HTTPException(status_code=404, detail=error)

    return rat