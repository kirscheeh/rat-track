from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List, Tuple

import models
import schemas
from cruds.rats import read_rat

# CRUD
def create_treatment(db: Session, rat_id: int, treatment: schemas.TreatmentCreate) -> Tuple[schemas.Treatment | None, str | None]:
    _, error = read_rat(db, rat_id)
        
    if error:
        return None, error


    try:   
        new_treatment = models.Treatment(**treatment.model_dump(), rat_id=rat_id)

        db.add(new_treatment)
        db.commit()
        db.refresh(new_treatment)

        return new_treatment, None
    except Exception as e:
        db.rollback()
        return None, str(e)

def read_treatment(db: Session, treatment_id: int) -> Tuple[schemas.Treatment | None, str | None]:
    treatment = db.get(models.Treatment, treatment_id)
    if not treatment:
        return None, f"No entry with id {treatment_id} in treatments"
    return treatment, None

def update_treatment(db: Session, treatment_id: int, update: schemas.TreatmentUpdate) -> Tuple[schemas.Treatment | None, str | None]:
    treatment, error = read_treatment(db, treatment_id)

    if error:
        return None, error

    try:
        for key, value in update.model_dump(exclude_unset=True).items():
            setattr(treatment, key, value)
        db.commit()
        db.refresh(treatment)
        return treatment, None
    except Exception as e:
        db.rollback()
        return None, str(e)
    
def delete_treatment(db: Session, treatment_id: int) -> Tuple[schemas.Treatment | None, str | None]:
    treatment, error = read_treatment(db, treatment_id)

    if error:
        return None, error
    
    try:
        db.delete(treatment)
        db.commit()
        return treatment, None
    except Exception as e:
        db.rollback()
        return None, str(e)
    

# specialized functions related to rat
def get_rat_treatment_history(db: Session, rat_id: int) -> Tuple[List[schemas.Treatment], str | None]:
    _, error = read_rat(db, rat_id)

    if error:
        return [], error
    
    try:
        stmt = select(models.Treatment).where(models.Treatment.rat_id == rat_id)
        treatments = db.scalars(stmt).all()

        return treatments, None
    
    except Exception as e:
        return [], str(e)


def get_latest_treatment(db: Session, rat_id: int) -> Tuple[schemas.Treatment | None, str | None]:
    _, error = read_rat(db, rat_id)

    if error:
        return None, error
    
    try:
        stmt = select(models.Treatment).where(models.Treatment.rat_id == rat_id).order_by(models.Treatment.start_date.desc())
        treatment = db.scalars(stmt).first()

        return treatment, None
    
    except Exception as e:
        return None, str(e)


def get_active_treatments(db: Session, rat_id: int) -> Tuple[List[schemas.Treatment], str | None]:
    _, error = read_rat(db, rat_id)
    if error:
        return [], error
    try:
        stmt = select(models.Treatment).where(
            models.Treatment.rat_id == rat_id,
            models.Treatment.end_date.is_(None)
        )
        treatments = db.scalars(stmt).all()
        return treatments, None
    except Exception as e:
        return [], str(e)


