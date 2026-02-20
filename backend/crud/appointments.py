from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from typing import List, Optional
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta

import models
import schemas
from common import StatusEnum
from crud.rats import get_rat

def create_appointment(db: Session, rat_id: int, appointment_data: schemas.AppointmentCreate) -> Optional[models.Appointment]:
    rat = get_rat(db, rat_id)
    
    if not rat:
        return None
    
    data = appointment_data.model_dump()
    data['rat_id'] = rat_id
    appointment = models.Appointment(**data)
    
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    
    return appointment

def get_appointment(db: Session, appointment_id: int) -> Optional[models.Appointment]:
    return db.query(models.Appointment).filter(models.Appointment.id == appointment_id).first()

def get_appointments(db: Session) -> List[models.Appointment]:
    return db.query(models.Appointment).order_by(models.Appointment.appt_date.desc()).all()

def update_appointment(db: Session, appointment_id: int, update: schemas.AppointmentUpdate) -> Optional[models.Appointment]:
    appointment = get_appointment(db, appointment_id)
    
    if not appointment:
        return None
    
    data = update.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(appointment, key, value)
    
    db.commit()
    db.refresh(appointment)
    
    return appointment

def delete_appointment(db: Session, appointment_id: int) -> Optional[models.Appointment]:
    appointment = get_appointment(db, appointment_id)
    
    if not appointment:
        return None
    
    db.delete(appointment)
    db.commit()
    
    return appointment

#specialized cruds

def get_appointments_by_ratid(db: Session, rat_id: int) -> List[models.Appointment]:
    return db.query(models.Appointment).filter(
        models.Appointment.rat_id == rat_id
    ).order_by(models.Appointment.appt_date.desc()).all()

def get_scheduled_appointments(db: Session) -> List[models.Appointment]:
    return db.query(models.Appointment).filter(
        models.Appointment.status == StatusEnum.SCHEDULED
    ).order_by(models.Appointment.appt_date.asc()).all()

# money money money

def get_total_costs(db: Session) -> float:
    result = db.query(func.sum(models.Appointment.cost)).filter(
        models.Appointment.cost != None
    ).scalar()
    return float(result) if result else 0.0

def get_costs_by_ratid(db: Session, rat_id: int) -> float:
    result = db.query(func.sum(models.Appointment.cost)).filter(
        models.Appointment.rat_id == rat_id,
        models.Appointment.cost != None
    ).scalar()
    return float(result) if result else 0.0

def get_average_cost_per_rat(db: Session) -> float:
    # total costs / number of rats with appointments
    rat_count = db.query(func.count(func.distinct(models.Appointment.rat_id))).filter(
        models.Appointment.cost != None
    ).scalar()
    
    if not rat_count:
        return 0.0
    
    total_costs = get_total_costs(db)
    return round(total_costs / rat_count, 2)

# useful functions

def get_upcoming_appointments(db: Session, days: int = 7) -> List[models.Appointment]:
    end_date = date.today() + timedelta(days=days)
    
    return db.query(models.Appointment).filter(
        models.Appointment.appt_date >= datetime.now(),
        models.Appointment.appt_date <= end_date,
        models.Appointment.status == StatusEnum.SCHEDULED
    ).order_by(models.Appointment.appt_date.asc()).all()

def get_appointments_by_status(db: Session, status: StatusEnum) -> List[models.Appointment]:
    return db.query(models.Appointment).filter(
        models.Appointment.status == status
    ).order_by(models.Appointment.appt_date.desc()).all()

def get_appointments_this_month(db: Session) -> List[models.Appointment]:
    today = date.today()
    month_start = date(today.year, today.month, 1)
    month_end = date(today.year, today.month + 1, 1) if today.month < 12 else date(today.year + 1, 1, 1)
    
    return db.query(models.Appointment).filter(
        models.Appointment.appt_date >= month_start,
        models.Appointment.appt_date < month_end
    ).order_by(models.Appointment.appt_date.desc()).all()

def get_expensive_appointments(db: Session, min_cost: float = 50.0) -> List[models.Appointment]:
    return db.query(models.Appointment).filter(
        models.Appointment.cost >= min_cost
    ).order_by(models.Appointment.cost.desc()).all()

def get_rats_needing_followup(db: Session) -> List[models.Appointment]:
    return db.query(models.Appointment).filter(
        models.Appointment.follow_up_needed == True,
        models.Appointment.status == StatusEnum.COMPLETED
    ).order_by(models.Appointment.appt_date.desc()).all()


# statistics 

def count_appointments_by_status(db: Session) -> dict:
    result = {}
    for status in StatusEnum:
        count = db.query(models.Appointment).filter(
            models.Appointment.status == status
        ).count()
        result[status.value] = count
    
    return result

def get_appointment_summary(db: Session) -> dict:
    return {
        "total_appointments": db.query(models.Appointment).count(),
        "scheduled": db.query(models.Appointment).filter(models.Appointment.status == StatusEnum.SCHEDULED).count(),
        "completed": db.query(models.Appointment).filter(models.Appointment.status == StatusEnum.COMPLETED).count(),
        "cancelled": db.query(models.Appointment).filter(models.Appointment.status == StatusEnum.CANCELLED).count(),
        "upcoming_week": len(get_upcoming_appointments(db, 7)),
        "total_costs": get_total_costs(db),
        "average_cost_per_rat": get_average_cost_per_rat(db),
        "follow_ups_needed": len(get_rats_needing_followup(db))
    }