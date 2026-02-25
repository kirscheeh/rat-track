from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List, Tuple

import models
import schemas
from cruds.rats import read_rat

# standard CRUD

def create_weight(db: Session, rat_id: int, weight: schemas.WeightCreate) -> Tuple[schemas.Weight | None, str | None]:
    try:
        _, error = read_rat(db, rat_id)
        
        if error:
            return None, error
        
        new_weight = models.Weight(**weight.model_dump(), rat_id=rat_id)

        db.add(new_weight)
        db.commit()
        db.refresh(new_weight)

        return new_weight, None
    except Exception as e:
        db.rollback()
        return None, str(e)

def read_weight(db: Session, weight_id: int) -> Tuple[schemas.Weight | None, str | None]:
    weight = db.get(models.Weight, weight_id)
    if not weight:
        return None, f"No entry with id {weight_id} in weights"
    return weight, None
    
def update_weight(db: Session, weight_id: int, weight_update: schemas.WeightUpdate) -> Tuple[schemas.Weight | None, str | None]:
    weight, error = read_weight(db, weight_id)

    if error:
        return None, error

    try:
        for key, value in weight_update.model_dump(exclude_unset=True).items():
            setattr(weight, key, value)
        db.commit()
        db.refresh(weight)
        return weight, None
    except Exception as e:
        db.rollback()
        return None, str(e)

def delete_weight(db: Session, weight_id: int) -> Tuple[schemas.Weight | None, str | None]:
    weight, error = read_weight(db, weight_id)

    if error:
        return None, error
    
    try:
        db.delete(weight)
        db.commit()
        return weight, None
    except Exception as e:
        db.rollback()
        return None, str(e)
    
# specialized functions related to rat
def get_rat_weight_history(db: Session, rat_id: int) -> Tuple[List[schemas.Weight], str | None]:
    try:
        _, error = read_rat(db, rat_id)

        if error:
            return [], error
        
        stmt  = select(models.Weight).where(models.Weight.rat_id == rat_id)
        weights = db.scalars(stmt).all()
        return weights, None
    except Exception as e:
        return [], str(e)
    
def get_latest_weight(db: Session, rat_id: int) -> Tuple[schemas.Weight | None, str | None]:
    try:
        _, error = read_rat(db, rat_id)
        
        if error:
            return None, error

        stmt = (
            select(models.Weight)
            .where(models.Weight.rat_id == rat_id)
            .order_by(models.Weight.weighed_at.desc())
        )
        weight = db.scalars(stmt).first()
        return weight, None
    except Exception as e:
        return None, str(e)
