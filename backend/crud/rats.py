from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from typing import List, Optional
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

import models
import schemas
from common import SexEnum, PetStatus

def create_rat(db: Session, rat: schemas.RatCreate) -> models.Rat:
    new_rat = models.Rat(**rat.model_dump())

    db.add(new_rat)
    db.commit()
    db.refresh(new_rat)

    return new_rat

def get_rat(db: Session, rat_id: int) -> Optional[models.Rat]:
    return db.query(models.Rat).filter(models.Rat.id == rat_id).first()

def get_rats(db: Session) -> List[models.Rat]:
    return db.query(models.Rat).all()

def update_rat(db: Session, rat_id: int, update: schemas.RatUpdate) -> Optional[models.Rat]:
    rat = get_rat(db, rat_id)

    if not rat:
        return None

    data = update.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(rat, key, value)

    db.commit()
    db.refresh(rat)

    return rat

def delete_rat(db: Session, rat_id: int) -> Optional[models.Rat]:
    rat = get_rat(db, rat_id)

    if not rat:
        return None

    db.delete(rat)
    db.commit()

    return rat

# specialized cruds

def get_rat_by_name(db: Session, name: str) -> Optional[models.Rat]:
    # default: only living rats are considered
    return db.query(models.Rat).filter(models.Rat.deathday == None, models.Rat.name == name).first()

def get_ratid_by_name(db: Session, name: str) -> Optional[int]:
    rat = get_rat_by_name(db, name)

    if not rat:
        return None
    
    return rat.id

def get_living_rats(db: Session) -> List[models.Rat]:
    return db.query(models.Rat).filter(models.Rat.deathday == None).all()

def get_dead_rats(db: Session) -> List[models.Rat]:
    return db.query(models.Rat).filter(models.Rat.deathday != None).all()

def get_rats_older_than(db: Session, age_months: int) -> List[models.Rat]:
    cutoff_date = date.today() - relativedelta(months=age_months)

    return db.query(models.Rat).filter(models.Rat.birthday < cutoff_date).all()

def get_all_rats_with_sex(db: Session, sex: SexEnum) -> List[models.Rat]:
    return db.query(models.Rat).filter(models.Rat.sex == sex).all()

# statistic functions
def count_living_rats(db: Session) -> int:
    return db.query(models.Rat).filter(models.Rat.deathday == None).count()    

def count_dead_rats(db: Session) -> int:
    return db.query(models.Rat).filter(models.Rat.deathday != None).count() 

def get_average_age_months(db: Session, status: PetStatus) -> float:
    match status:
        case PetStatus.ALIVE: rats = get_living_rats(db)
        case PetStatus.DEAD: rats = get_dead_rats(db)
        case PetStatus.ALL: rats = get_rats(db)
        case _ : return float("NaN") 

    if not rats:
        return 0.0

    total_days = 0
    for rat in rats:
        rat_today = date.today() if not rat.deathday else rat.deathday
        age_days = (rat_today - rat.birthday).days
        
        total_days += age_days
    
    average_days = total_days / len(rats)
    average_months = average_days / 30.44

    return round(average_months, 1)
    
# health realted funcrions
def get_rats_without_recent_weights(db: Session, days: int = 7) -> List[models.Rat]:

    cutoff_date = date.today() - timedelta(days=days)
    
    return db.query(models.Rat).outerjoin(models.Weight).filter(
        models.Rat.deathday == None,
        or_(
            models.Weight.weighed_at == None,
            models.Weight.weighed_at < cutoff_date
        )
    ).all()

def get_oldest_rat(db: Session) -> Optional[models.Rat]:
    return db.query(models.Rat).filter(models.Rat.deathday == None).order_by(models.Rat.birthday.asc()).first()

def get_youngest_rat(db: Session) -> Optional[models.Rat]:
    return db.query(models.Rat).filter(models.Rat.deathday == None).order_by(models.Rat.birthday.desc()).first()

def get_rat_complete(db: Session, rat_id: int) -> Optional[models.Rat]:
    return db.query(models.Rat).options(
        joinedload(models.Rat.weights),
        joinedload(models.Rat.appointments), 
        joinedload(models.Rat.treatments)
    ).filter(models.Rat.id == rat_id).first()