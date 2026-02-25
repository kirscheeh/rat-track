from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from typing import List, Optional, Tuple
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

import models
import schemas
from common import SexEnum

# standard CRUD
def create_rat(db: Session, rat: schemas.RatCreate) -> Tuple[schemas.Rat | None, str | None]:
    try:
        new_rat = models.Rat(**rat.model_dump())

        db.add(new_rat)
        db.commit()
        db.refresh(new_rat)

        return new_rat, None
    
    except Exception as e:
        db.rollback()
        return None, str(e)
    
def read_rat(db: Session, rat_id: int) -> schemas.Rat | None:
    return db.get(models.Rat, rat_id)

def update_rat(db: Session, rat_id: int, update: schemas.RatUpdate) -> Tuple[schemas.Rat | None, str | None]:
    rat = read_rat(db, rat_id)

    if not rat:
        return None, f"No entry with id {rat_id} in rats"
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

def delete_rat(db: Session, rat_id: int) -> Tuple[schemas.Rat | None, str | None]:
    rat = read_rat(db, rat_id)

    if not rat:
        return None, f"No entry with id {rat_id} in rats"
    
    try:
        db.delete(rat)
        db.commit()

        return rat, None
    
    except Exception as e:
        db.rollback()
        return None, str(e)

# additional CRUD
def get_rats(db: Session) -> Tuple[List[schemas.Rat], str | None]:
    try:
        return db.scalars(select(models.Rat)).all(), None
    except Exception as e:
        return [], str(e)  

def get_rats_alive(db: Session) -> Tuple[List[schemas.Rat], str | None]:
    try:
        return db.scalars(select(models.Rat).where(models.Rat.deathday.is_(None))).all(), None
    except Exception as e:
        return [], str(e)

def get_rats_dead(db: Session) -> Tuple[List[schemas.Rat], str | None]:
    try:
        return db.scalars(select(models.Rat).where(models.Rat.deathday.is_not(None))).all(), None
    except Exception as e:
        return [], str(e)

def get_rat_by_name(db: Session, name:str) -> Tuple[schemas.Rat | None, str | None]:
    # default: only living rats
    try:
        return db.scalars(select(models.Rat).where(models.Rat.deathday.is_(None), models.Rat.name == name)).first(), None
    except Exception as e:
        return None, str(e)

def get_rats_by_sex(db: Session, sex: SexEnum, include_dead: bool = False) -> Tuple[List[schemas.Rat], str | None]:
    try:
        query = select(models.Rat).where(models.Rat.sex == sex)
        
        if not include_dead:
            query = query.where(models.Rat.deathday.is_(None))
        
        return db.scalars(query).all(), None
    except Exception as e:
        return [], str(e)

def get_age(db: Session, rat_id: int) -> int | None:
    # age in months
    rat = read_rat(db, rat_id)

    if not rat:
        return None
    
    end_date = rat.deathday if rat.deathday else date.today()
    age = relativedelta(end_date, rat.birthday)
    
    return age.years * 12 + age.months