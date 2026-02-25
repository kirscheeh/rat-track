from fastapi import APIRouter, HTTPException, Depends


from typing import List
from sqlalchemy.orm import Session

from database import get_db
import cruds
import schemas

from common import SexEnum

router = APIRouter(
    prefix="/rats",
    tags=["rats"],
    responses={404: {"description": "Not found"}},
)

@router.get("/", response_model=List[schemas.Rat])
def get_rats(db: Session = Depends(get_db)):
    rats, error = cruds.get_rats(db)

    if error:
        raise HTTPException(status_code=500, detail=error)

    return rats

@router.post("/", response_model=schemas.Rat)
def add_rat(data: schemas.RatCreate, db: Session = Depends(get_db)):
    rat, error = cruds.create_rat(db, data)

    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return rat

@router.get("/{rat_id}", response_model=schemas.Rat)
def get_rat(rat_id: int, db: Session = Depends(get_db)):
    rat = cruds.read_rat(db, rat_id)

    if not rat:
        raise HTTPException(status_code=404, detail=f"Rat with rat_id {rat_id} does not exist.")
    
    return rat

@router.patch("/{rat_id}", response_model=schemas.Rat)
def update_rat(rat_id: int, update: schemas.RatUpdate, db: Session = Depends(get_db)):
    rat, error = cruds.update_rat(db, rat_id, update)
    
    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return rat

@router.delete("/{rat_id}", response_model=schemas.Rat)
def delete_rat(rat_id, db: Session = Depends(get_db)):
    rat, error = cruds.delete_rat(db, rat_id)

    if not rat:
        raise HTTPException(status_code=404, detail=f"Rat with rat_id {rat_id} does not exist.")

    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return rat

@router.get("/search/{name}", response_model=schemas.Rat, description = "Get living rat only, but by name")
def get_rat_by_name(name: str, db: Session = Depends(get_db)):
    rat, error = cruds.get_rat_by_name(db, name)

    if not rat:
        raise HTTPException(status_code=404, detail=f"Rat with name {name} does not exist either not exist or is not alive.")

    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return rat


@router.get("/age/{rat_id}", response_model=int)
def get_age_in_months(rat_id: int, db: Session = Depends(get_db)):
    age = cruds.get_age(db, rat_id)

    if age is None:
        raise HTTPException(status_code=404, detail=f"Rat with rat_id {rat_id} does not exist.")
    
    return age

@router.get("/sex/{rat_id}", response_model=SexEnum)
def get_sex(rat_id: int, db: Session = Depends(get_db)):
    rat = cruds.read_rat(db, rat_id)

    if rat is None:
        raise HTTPException(status_code=404, detail=f"Rat with rat_id {rat_id} does not exist.")
    
    return rat.sex

@router.get("/stats/alive", response_model=List[schemas.Rat])
def get_living_rats(db: Session = Depends(get_db)):
    rats, error = cruds.get_rats_alive(db)

    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return rats

@router.get("/stats/dead", response_model=List[schemas.Rat])
def get_living_rats(db: Session = Depends(get_db)):
    rats, error = cruds.get_rats_dead(db)

    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return rats

