from sqlalchemy.orm import Session
from typing import List, Optional

import models
import schemas


from crud.rats import get_rat

def create_weight(db: Session, rat_id: int, weight_data: schemas.WeightCreate) -> Optional[models.Weight]:
    rat = get_rat(db, rat_id)

    if not rat:
        return None
    
    data = weight_data.model_dump()
    data['rat_id'] = rat_id
    weight = models.Weight(**data)

    db.add(weight)
    db.commit()
    db.refresh(weight)

    return weight

def get_weight(db: Session, weight_id: int) -> Optional[models.Weight]:
    return db.query(models.Weight).filter(models.Weight.id == weight_id).first()

def get_weights(db: Session) -> List[models.Weight]:
    return db.query(models.Weight).all()

def update_weight(db: Session, weight_id: int, update: schemas.WeightUpdate) -> Optional[models.Weight]:
    weight = get_weight(db, weight_id)

    if not weight:
        return None
    
    data = update.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(weight, key, value)

    db.commit()
    db.refresh(weight)

    return weight

def delete_weight(db: Session, weight_id: int) -> Optional[models.Weight]:
    weight = get_weight(db, weight_id)

    if not weight:
        return None
    
    db.delete(weight)
    db.commit()

    return weight

# special crud
def get_weights_by_ratid(db: Session, rat_id: int) -> List[models.Weight]:
    return db.query(models.Weight).filter(models.Weight.rat_id == rat_id).order_by(models.Weight.weighed_at.desc()).all()

