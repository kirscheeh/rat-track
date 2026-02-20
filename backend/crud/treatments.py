from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

import models
import schemas
from crud.rats import get_rat

# Basic CRUD Operations

def create_treatment(db: Session, rat_id: int, treatment_data: schemas.TreatmentCreate) -> Optional[models.Treatment]:
    rat = get_rat(db, rat_id)
    
    if not rat:
        return None
    
    data = treatment_data.model_dump()
    data['rat_id'] = rat_id
    treatment = models.Treatment(**data)
    
    db.add(treatment)
    db.commit()
    db.refresh(treatment)
    
    return treatment

def get_treatment(db: Session, treatment_id: int) -> Optional[models.Treatment]:
    return db.query(models.Treatment).filter(models.Treatment.id == treatment_id).first()

def get_treatments(db: Session) -> List[models.Treatment]:
    return db.query(models.Treatment).order_by(models.Treatment.start_date.desc()).all()

def update_treatment(db: Session, treatment_id: int, update: schemas.TreatmentUpdate) -> Optional[models.Treatment]:
    treatment = get_treatment(db, treatment_id)
    
    if not treatment:
        return None
    
    data = update.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(treatment, key, value)
    
    db.commit()
    db.refresh(treatment)
    
    return treatment

def delete_treatment(db: Session, treatment_id: int) -> Optional[models.Treatment]:
    treatment = get_treatment(db, treatment_id)
    
    if not treatment:
        return None
    
    db.delete(treatment)
    db.commit()
    
    return treatment

# specialized cruds

def get_active_treatments(db: Session) -> List[models.Treatment]:
    today = date.today()
    
    return db.query(models.Treatment).filter(
        models.Treatment.start_date <= today,
        models.Treatment.end_date >= today
    ).order_by(models.Treatment.start_date.desc()).all()

def get_treatments_by_ratid(db: Session, rat_id: int) -> List[models.Treatment]:
    return db.query(models.Treatment).filter(
        models.Treatment.rat_id == rat_id
    ).order_by(models.Treatment.start_date.desc()).all()

def count_active_treatments(db: Session) -> int:
    return len(get_active_treatments(db))

def get_treatment_summary(db: Session) -> dict:
    active_treatments = get_active_treatments(db)
    
    return {
        "total_treatments": db.query(models.Treatment).count(),
        "active_treatments": len(active_treatments),
    }