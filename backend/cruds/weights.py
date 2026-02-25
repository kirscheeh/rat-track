from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from typing import List, Optional, Tuple
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

import models
import schemas
from cruds.rats import read_rat

# standard CRUD
def create_weight(db: Session, rat_id: int, weight: schemas.WeightCreate) -> Tuple[schemas.Weight | None, str | None]:
    try:
        rat = read_rat(db, rat_id)
        
        if not rat:
            return None, f"No entry with id {rat_id}"
        
        new_weight = models.Weight(**weight.model_dump(), rat_id=rat_id)

        db.add(new_weight)
        db.commit()
        db.refresh(new_weight)

        return new_weight, None
    except Exception as e:
        db.rollback()
        return None, str(e)
    
def read_weight(db: Session, weight_id: int) -> schemas.Weight | None:
    return db.get(models.Weight, weight_id)

def update_weight(db: Session, weight_id: int, update: schemas.WeightUpdate) -> Tuple[schemas.Weight | None, str | None]:
    weight = read_weight(db, weight_id)

    if not weight:
         return None, f"No entry with id {weight_id} in weights"
    try:
        data = update.model_dump(exclude_unset=True)

        for key, value in data.items():
            setattr(weight, key, value)

        db.commit()
        db.refresh(weight)

        return weight, None

    except Exception as e:
        db.rollback()
        return None, str(e)
    
def delete_weight(db: Session, weight_id: int) -> Tuple[schemas.Weight | None, str | None]:
    weight = read_weight(db, weight_id)

    if not weight:
        return None, f"No entry with id {weight_id} in weights"
    
    try:
        db.delete(weight)
        db.commit()

        return weight, None
    
    except Exception as e:
        db.rollback()
        return None, str(e)
    
# specialized functions related to rat
def get_rat_weight_history(db: Session, rat_id: int) -> Tuple[List[schemas.Weight] | None, str | None]:
    try:
        weights = db.query(models.Weight).filter(models.Weight.rat_id == rat_id).all()
        return weights, None
    except Exception as e:
        return None, str(e)