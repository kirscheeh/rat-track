from sqlalchemy.orm import Session
from sqlalchemy import select

from typing import List, Tuple
from datetime import date
from dateutil.relativedelta import relativedelta

import models
import schemas
from common import SexEnum

def create_rat(db: Session, rat: schemas.RatCreate) -> Tuple[models.Rat | None, str | None]:
    try:
        new_rat = models.Rat(**rat.model_dump())

        db.add(new_rat)
        db.commit()
        db.refresh(new_rat)

        return new_rat, None
    
    except Exception as e:
        db.rollback()
        return None, str(e)
    
def read_rat(db: Session, rat_id: int) -> Tuple[models.Rat | None, str | None]:
    rat = db.get(models.Rat, rat_id)
    if not rat:
        return None, f"No entry with id {rat_id} in rats"
    return rat, None

def update_rat(db: Session, rat_id: int, update: schemas.RatUpdate) -> Tuple[models.Rat | None, str | None]:
    rat, error = read_rat(db, rat_id)

    if error:
        return None, error
    
    try:
        data = update.model_dump(exclude_unset=True)

        for key, value in data.items():
            setattr(rat, key, value)

        db.commit()
        db.refresh(rat)

        return rat, None

    except Exception as e:
        db.rollback()
        return None, str(e)

def delete_rat(db: Session, rat_id: int) -> Tuple[models.Rat | None, str | None]:
    rat, error = read_rat(db, rat_id)

    if error:
        return None, error
    
    try:
        db.delete(rat)
        db.commit()

        return rat, None
    
    except Exception as e:
        db.rollback()
        return None, str(e)

def get_rats(db: Session) -> Tuple[List[models.Rat], str | None]:
    try:
        return db.scalars(select(models.Rat)).all(), None
    except Exception as e:
        return [], str(e)  

def get_rats_alive(db: Session) -> Tuple[List[models.Rat], str | None]:
    try:
        return db.scalars(select(models.Rat).where(models.Rat.deathday.is_(None))).all(), None
    except Exception as e:
        return [], str(e)

def get_rats_dead(db: Session) -> Tuple[List[models.Rat], str | None]:
    try:
        return db.scalars(select(models.Rat).where(models.Rat.deathday.is_not(None))).all(), None
    except Exception as e:
        return [], str(e)

def get_rat_by_name(db: Session, name:str) -> Tuple[models.Rat | None, str | None]:
    # default: only living rats
    try:
        rat =  db.scalars(select(models.Rat).where(models.Rat.deathday.is_(None), models.Rat.name == name)).first()

        if not rat: 
            return None, f"No living rat with name '{name}'"
        
        return rat, None
    except Exception as e:
        return None, str(e)

def get_rats_by_sex(db: Session, sex: SexEnum, include_dead: bool = False) -> Tuple[List[models.Rat], str | None]:
    try:
        query = select(models.Rat).where(models.Rat.sex == sex)
        
        if not include_dead:
            query = query.where(models.Rat.deathday.is_(None))
        
        return db.scalars(query).all(), None
    except Exception as e:
        return [], str(e)

def get_age(db: Session, rat_id: int) -> Tuple[int | None, str | None]:
    """ Returns age in months if rat is alive, otherwise return age at time of death in months."""
    rat, error = read_rat(db, rat_id)

    if error:
        return None, error
    
    end_date = rat.deathday if rat.deathday else date.today()
    age = relativedelta(end_date, rat.birthday)
    
    return age.years * 12 + age.months, None


