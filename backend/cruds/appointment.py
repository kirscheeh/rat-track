from sqlalchemy.orm import Session
from sqlalchemy import select, func
from typing import List, Tuple
from datetime import datetime, timezone
from decimal import Decimal

import models
import schemas
from cruds.rats import read_rat
from common import ApptStatus



def create_appointment(db: Session, rat_id: int, appointment: schemas.AppointmentCreate) -> Tuple[models.Appointment | None, str | None]:
    _, error = read_rat(db, rat_id)

    if error:
        return None, error
    
    try:
        new_appointment = models.Appointment(**appointment.model_dump(), rat_id=rat_id)

        db.add(new_appointment)
        db.commit()
        db.refresh(new_appointment)

        return new_appointment, None
    except Exception as e:
        db.rollback()
        return None, str(e)

def get_appointments(db: Session) -> Tuple[List[models.Appointment], str | None]:
    try:
        return db.scalars(select(models.Appointment)).all(), None
    except Exception as e:
        return [], str(e)  

def read_appointment(db: Session, appointment_id: int) -> Tuple[models.Appointment | None, str | None]:
    appointment = db.get(models.Appointment, appointment_id)
    if not appointment:
        return None, f"No entry with id {appointment_id} in appointments"
    return appointment, None

def update_appointment(db: Session, appointment_id: int, update: schemas.AppointmentUpdate) -> Tuple[models.Appointment | None, str | None]:
    appointment, error = read_appointment(db, appointment_id)

    if error:
        return None, error

    try:
        for key, value in update.model_dump(exclude_unset=True).items():
            setattr(appointment, key, value)
        db.commit()
        db.refresh(appointment)
        return appointment, None
    except Exception as e:
        db.rollback()
        return None, str(e)

def delete_appointment(db: Session, appointment_id: int) -> Tuple[models.Appointment | None, str | None]:
    appointment, error = read_appointment(db, appointment_id)

    if error:
        return None, error

    try:
        db.delete(appointment)
        db.commit()
        return appointment, None
    except Exception as e:
        db.rollback()
        return None, str(e)

def get_rat_appointment_history(db: Session, rat_id: int) -> Tuple[List[models.Appointment], str | None]:
    _, error = read_rat(db, rat_id)

    if error:
        return [], error
    
    try:
        appointments = db.scalars(
            select(models.Appointment)
            .where(models.Appointment.rat_id == rat_id)
            .order_by(models.Appointment.appt_date.desc())
        ).all()
        return appointments, None
    except Exception as e:
        return [], str(e)

def get_costs(db: Session, rat_id: int) -> Tuple[Decimal | None, str | None]:
    _, error = read_rat(db, rat_id)

    if error:
        return None, error
    
    try:
        total_cost = db.scalar(
            select(func.coalesce(func.sum(models.Appointment.cost), 0.0))
            .where(models.Appointment.rat_id == rat_id)
        )
        return total_cost, None
    except Exception as e:
        return None, str(e)

def get_most_expensive_appointment(db: Session, rat_id: int) -> Tuple[models.Appointment | None, str | None]:
    _, error = read_rat(db, rat_id)

    if error:
        return None, error    
    
    try:
        appointment = db.scalars(
            select(models.Appointment)
            .where(models.Appointment.rat_id == rat_id)
            .order_by(models.Appointment.cost.desc())
        ).first()
        if not appointment:
            return None, "No appointments found"
        return appointment, None
    except Exception as e:
        return None, str(e)

def get_follow_ups(db: Session, rat_id: int) -> Tuple[List[models.Appointment], str | None]:
    """Given a rat, lists all appointments where follow-up appointments are requireds"""
    _, error = read_rat(db, rat_id)

    if error:
        return [], error  
        
    try:
        stmt = (
            select(models.Appointment)
            .where(
                models.Appointment.follow_up_needed == True,
                models.Appointment.rat_id == rat_id
            )
            .order_by(models.Appointment.appt_date.desc())
        )
        appointments = db.scalars(stmt).all()
        return appointments, None
    except Exception as e:
        return [], str(e)

def get_upcoming_appointments(db: Session, rat_id: int) -> Tuple[List[models.Appointment], str | None]:
    _, error = read_rat(db, rat_id)
    if error:
        return [], error
    try:
        now = datetime.now(timezone.utc)
        stmt = (
            select(models.Appointment)
            .where(
            models.Appointment.rat_id == rat_id,
            models.Appointment.appt_date > now,
            models.Appointment.status == ApptStatus.SCHEDULED
            )
            .order_by(models.Appointment.appt_date.asc())
        )
        appointments = db.scalars(stmt).all()
        return appointments, None
    except Exception as e:
        return [], str(e)
    
# for stats dashboard
def get_total_costs(db: Session) -> Tuple[Decimal | None, str | None]:
    try:
        total_cost = db.scalar(
            select(func.coalesce(func.sum(models.Appointment.cost), 0.0))
        )
        return total_cost, None
    except Exception as e:
        return None, str(e)
    
def get_appointments(db: Session) -> Tuple[List[models.Appointment], str | None]:
    try:
        appointments = db.scalars(
            select(models.Appointment).order_by(models.Appointment.appt_date.desc())
        ).all()
        return appointments, None
    except Exception as e:
        return [], str(e)
    

 