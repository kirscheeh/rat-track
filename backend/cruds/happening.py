from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List, Tuple

import models
import schemas
from cruds.rats import read_rat

def create_happening(db: Session, rat_id: int, happening: schemas.HappeningCreate) -> Tuple[models.Happening | None, str | None]:
    _, error = read_rat(db, rat_id)

    if error:
        return None, error
    
    try:   
        new_happening = models.Happening(**happening.model_dump(), rat_id=rat_id)

        db.add(new_happening)
        db.commit()
        db.refresh(new_happening)

        return new_happening, None
    except Exception as e:
        db.rollback()
        return None, str(e)
    
def read_happening(db: Session, happening_id: int) -> Tuple[models.Happening | None, str | None]:
    happening = db.get(models.Happening, happening_id)
    if not happening:
        return None, f"No entry with id {happening_id} in happenings"
    return happening, None
    
def update_happening(db: Session, happening_id: int, update: schemas.HappeningUpdate) -> Tuple[models.Happening | None, str | None]:
    happening, error = read_happening(db, happening_id)

    if error:
        return None, error

    try:
        for key, value in update.model_dump(exclude_unset=True).items():
            setattr(happening, key, value)
        db.commit()
        db.refresh(happening)
        return happening, None
    except Exception as e:
        db.rollback()
        return None, str(e)
    
def delete_happening(db: Session, happening_id: int) -> Tuple[models.Happening | None, str | None]:
    happening, error = read_happening(db, happening_id)

    if error:
        return None, error

    try:
        db.delete(happening)
        db.commit()
        return happening, None
    except Exception as e:
        db.rollback()
        return None, str(e)
    
def get_rat_happening_history(db: Session, rat_id: int) -> Tuple[List[models.Happening], str | None]:
    _, error = read_rat(db, rat_id)

    if error:
        return [], error

    try:
        stmt = (
            select(models.Happening)
            .where(models.Happening.rat_id == rat_id)
            .order_by(models.Happening.written_at.desc())
        )
        happenings = db.scalars(stmt).all()
        return happenings, None
    except Exception as e:
        return [], str(e)

def get_all_happenings(db: Session) -> Tuple[List[models.Happening] | None, str | None]:
    try:
        stmt = (
            select(models.Happening, models.Rat.name)
            .join(models.Rat, models.Happening.rat_id == models.Rat.id)
            .order_by(models.Happening.written_at.desc())
        )
        results = db.execute(stmt).all()
        happenings = [
            {
            **happening.__dict__,
            "rat_name": rat_name
            }
            for happening, rat_name in results
        ]
        return happenings, None
    except Exception as e:
        return None, str(e)

def get_latest_happening(db: Session, rat_id: int) -> Tuple[models.Happening | None, str | None]:
    happenings, error = get_rat_happening_history(db, rat_id)

    if error:
        return None, error

    return (happenings[0] if happenings else None), None



