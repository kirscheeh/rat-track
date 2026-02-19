from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

import models
import schemas
from database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)    

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/rats/", response_model=schemas.Rat, tags=['Rats'])
def add_new_rat(rat_data: schemas.RatCreate, db: Session = Depends(get_db)):
    existing_living_rat = db.query(models.Rat).filter(models.Rat.name == rat_data.name, models.Rat.deathday == None).first()
    
    if existing_living_rat:
        raise HTTPException(status_code = 400, detail = f"Mischief already contains a {rat_data.name}. There cannot be two!")
    
    new_rat = models.Rat(name=rat_data.name, birthday = rat_data.birthday, sex=rat_data.sex, deathday=rat_data.deathday)

    db.add(new_rat)
    db.commit()
    db.refresh(new_rat)

    return new_rat

@app.get("/rats", response_model = List[schemas.Rat], tags=['Rats'])
def get_rats(db: Session = Depends(get_db)):
    rats = db.query(models.Rat).all()
    return rats

@app.get("/rats/{rat_id}", response_model=schemas.Rat, tags=['Rats'])
def get_rat(rat_id: int, db: Session = Depends(get_db)):
    db_rat = db.query(models.Rat).filter(models.Rat.id == rat_id).first()

    if db_rat is None:
        raise HTTPException(status_code=404, detail="Mischief does not contain this rat. Time to add it?")
    
    return db_rat

@app.patch("/rats/{rat_id}", response_model=schemas.Rat, tags=['Rats'])
def update_rat(rat_id: int, update_data: schemas.RatUpdate, db: Session = Depends(get_db)):
    db_rat = db.query(models.Rat).filter(models.Rat.id == rat_id).first()
    
    if not db_rat:
        raise HTTPException(status_code=404, detail="Rat not found")
    
    data = update_data.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(db_rat, key, value)

    db.commit()
    db.refresh(db_rat)
    return db_rat

@app.delete("/rats/{rat_id}", tags=['Rats'])
def delete_rat(rat_id: int, db: Session = Depends(get_db)):
    db_rat = db.query(models.Rat).filter(models.Rat.id == rat_id).first()
    if not db_rat:
        raise HTTPException(status_code=404, detail="Rat not found")
    
    db.delete(db_rat)
    db.commit()
    return {"message": f"Rat {db_rat.name} and all associated data deleted."}

@app.post("/rats/{rat_id}/weights", response_model=schemas.Weight, tags=['Rats', 'Weights'])
def add_weight(rat_id: int, weight_data: schemas.WeightCreate, db: Session = Depends(get_db)):
    # Prüfen, ob Ratte existiert
    db_rat = db.query(models.Rat).filter(models.Rat.id == rat_id).first()
    if not db_rat:
        raise HTTPException(status_code=404, detail="Rat not found")

    # Neues Objekt erstellen: 
    # Daten aus dem Body + rat_id aus der URL
    new_weight = models.Weight(
        **weight_data.model_dump(), 
        rat_id=rat_id
    )

    db.add(new_weight)
    db.commit()
    db.refresh(new_weight)
    return new_weight

@app.post("/rats/{rat_id}/appointments", response_model=schemas.Appointment, tags=['Rats', 'Appointments'])
def add_appointment(rat_id: int, appointment_data: schemas.AppointmentCreate, db: Session = Depends(get_db)):
    db_rat = db.query(models.Rat).filter(models.Rat.id == rat_id).first()
    if db_rat is None:
        raise HTTPException(status_code=404, detail="Rat not found")
    
    # Sicherste Methode: Das Schema in ein Dictionary umwandeln 
    # und der rat_id aus der URL zuweisen
    new_appointment = models.Appointment(
        **appointment_data.model_dump(),
        rat_id=rat_id
    )
    
    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)
    return new_appointment

@app.patch("/weights/{weight_id}", response_model=schemas.Weight, tags=['Weights'])
def update_weight(weight_id: int, update_data: schemas.WeightUpdate, db: Session = Depends(get_db)):
    db_weight = db.query(models.Weight).filter(models.Weight.id == weight_id).first()
    if not db_weight:
        raise HTTPException(status_code=404, detail="Weight entry not found")
    
    for key, value in update_data.model_dump(exclude_unset=True).items():
        setattr(db_weight, key, value)
    
    db.commit()
    db.refresh(db_weight)
    return db_weight

@app.delete("/weights/{weight_id}", tags=['Weights'])
def delete_weight(weight_id: int, db: Session = Depends(get_db)):
    db_weight = db.query(models.Weight).filter(models.Weight.id == weight_id).first()
    if not db_weight:
        raise HTTPException(status_code=404, detail="Weight entry not found")
    db.delete(db_weight)
    db.commit()
    return {"message": "Weight entry deleted"}

@app.patch("/appointments/{appt_id}", response_model=schemas.Appointment, tags = ['Appointments'])
def update_appointment(appt_id: int, update_data: schemas.AppointmentUpdate, db: Session = Depends(get_db)):
    db_appt = db.query(models.Appointment).filter(models.Appointment.id == appt_id).first()
    if not db_appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    for key, value in update_data.model_dump(exclude_unset=True).items():
        setattr(db_appt, key, value)
    
    db.commit()
    db.refresh(db_appt)
    return db_appt

@app.delete("/appointments/{appt_id}", tags = ['Appointments'])
def delete_appointment(appt_id: int, db: Session = Depends(get_db)):
    db_appt = db.query(models.Appointment).filter(models.Appointment.id == appt_id).first()
    if not db_appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    db.delete(db_appt)
    db.commit()
    return {"message": "Appointment deleted"}

@app.post("/weights/by-name/{rat_name}", response_model=schemas.Weight, tags=['Weights', 'By Name'])
def add_weight_by_name(rat_name: str, weight_data: schemas.WeightBase, db: Session = Depends(get_db)):
    # Wir suchen die lebende Ratte
    db_rat = db.query(models.Rat).filter(models.Rat.name == rat_name).first() #, models.Rat.deathday == None
    if not db_rat:
        raise HTTPException(status_code=404, detail=f"No living rat named '{rat_name}' found.")
    
    # Neues Gewicht mit der gefundenen ID anlegen
    new_weight = models.Weight(**weight_data.model_dump(), rat_id=db_rat.id)
    db.add(new_weight)
    db.commit()
    db.refresh(new_weight)
    return new_weight

@app.post("/appointments/by-name/{rat_name}", response_model=schemas.Appointment, tags = ['Appointments', 'By Name'])
def add_appointment_by_name(rat_name: str, appt_data: schemas.AppointmentBase, db: Session = Depends(get_db)):
    db_rat = db.query(models.Rat).filter(models.Rat.name == rat_name, models.Rat.deathday == None).first()
    if not db_rat:
        raise HTTPException(status_code=404, detail=f"No living rat named '{rat_name}' found.")
    
    new_appt = models.Appointment(**appt_data.model_dump(), rat_id=db_rat.id)
    db.add(new_appt)
    db.commit()
    db.refresh(new_appt)
    return new_appt

@app.patch("/rats/by-name/{rat_name}", response_model=schemas.Rat, tags = ['Rats','By Name'])
def update_rat_by_name(rat_name: str, update_data: schemas.RatUpdate, db: Session = Depends(get_db)):
    db_rat = db.query(models.Rat).filter(models.Rat.name == rat_name, models.Rat.deathday == None).first()
    if not db_rat:
        raise HTTPException(status_code=404, detail=f"No living rat named '{rat_name}' found.")
    data = update_data.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(db_rat, key, value)
    db.commit()
    db.refresh(db_rat)
    return db_rat

@app.patch("/weights/by-name/{rat_name}", response_model=schemas.Weight, tags=['Weights', 'By Name'])
def update_weight_by_name(rat_name: str, update_data: schemas.WeightUpdate, db: Session = Depends(get_db)):
    db_rat = db.query(models.Rat).filter(models.Rat.name == rat_name, models.Rat.deathday == None).first()
    if not db_rat:
        raise HTTPException(status_code=404, detail=f"No living rat named '{rat_name}' found.")
    db_weight = db.query(models.Weight).filter(models.Weight.rat_id == db_rat.id).order_by(models.Weight.date.desc()).first()
    if not db_weight:
        raise HTTPException(status_code=404, detail=f"No weight entry found for '{rat_name}'.")
    for key, value in update_data.model_dump(exclude_unset=True).items():
        setattr(db_weight, key, value)
    db.commit()
    db.refresh(db_weight)
    return db_weight

@app.patch("/appointments/by-name/{rat_name}", response_model=schemas.Appointment, tags = ['Appointments', 'By Name'])
def update_appointment_by_name(rat_name: str, update_data: schemas.AppointmentUpdate, db: Session = Depends(get_db)):
    db_rat = db.query(models.Rat).filter(models.Rat.name == rat_name, models.Rat.deathday == None).first()
    if not db_rat:
        raise HTTPException(status_code=404, detail=f"No living rat named '{rat_name}' found.")
    db_appt = db.query(models.Appointment).filter(models.Appointment.rat_id == db_rat.id).order_by(models.Appointment.date.desc()).first()
    if not db_appt:
        raise HTTPException(status_code=404, detail=f"No appointment found for '{rat_name}'.")
    for key, value in update_data.model_dump(exclude_unset=True).items():
        setattr(db_appt, key, value)
    db.commit()
    db.refresh(db_appt)
    return db_appt

@app.get("/rats/by-name/{rat_name}", response_model=schemas.Rat, tags=["Rats", "By Name"])
def get_rat_by_name(rat_name: str, db: Session = Depends(get_db)):
    """
    Holt alle Daten einer lebenden Ratte inklusive Gewichtsverlauf 
    und Terminen anhand des Namens.
    """
    db_rat = db.query(models.Rat).filter(
        models.Rat.name == rat_name, 
        models.Rat.deathday == None
    ).first()

    if not db_rat:
        raise HTTPException(
            status_code=404, 
            detail=f"Mischief does not contain a living rat named {rat_name}."
        )
    
    return db_rat

@app.post("/treatments/by-name/{rat_name}", response_model=schemas.Treatment, tags=["Treatments", "By Name"])
def add_treatment_by_name(rat_name: str, t_data: schemas.TreatmentCreate, db: Session = Depends(get_db)):
    db_rat = db.query(models.Rat).filter(models.Rat.name == rat_name).first()
    if not db_rat:
        raise HTTPException(status_code=404, detail=f"Ratte '{rat_name}' nicht gefunden.")
    
    new_treatment = models.Treatment(**t_data.model_dump(), rat_id=db_rat.id)
    db.add(new_treatment)
    db.commit()
    db.refresh(new_treatment)
    return new_treatment

@app.patch("/treatments/{t_id}", response_model=schemas.Treatment, tags=["Treatments"])
def update_treatment(t_id: int, t_data: schemas.TreatmentUpdate, db: Session = Depends(get_db)):
    """Bearbeitet eine bestehende Behandlung per ID."""
    db_t = db.query(models.Treatment).filter(models.Treatment.id == t_id).first()
    if not db_t:
        raise HTTPException(status_code=404, detail="Behandlung nicht gefunden.")
    
    update_dict = t_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(db_t, key, value)
    
    db.commit()
    db.refresh(db_t)
    return db_t

@app.delete("/treatments/{t_id}", tags=["Treatments"])
def delete_treatment(t_id: int, db: Session = Depends(get_db)):
    """Löscht eine Behandlung."""
    db_t = db.query(models.Treatment).filter(models.Treatment.id == t_id).first()
    if not db_t:
        raise HTTPException(status_code=404, detail="Behandlung nicht gefunden.")
    db.delete(db_t)
    db.commit()
    return {"message": "Behandlung gelöscht."}

@app.post("/rats/{rat_id}/treatment", response_model=schemas.Treatment, tags=["Rats", "Treatments"])
def add_treatment(rat_id: int, t_data: schemas.TreatmentCreate, db: Session = Depends(get_db)):
    db_rat = db.query(models.Rat).filter(models.Rat.id == rat_id).first()
    if not db_rat:
        raise HTTPException(status_code=404, detail="Rat not found.")
    new_treatment = models.Treatment(**t_data.model_dump(), rat_id=rat_id)
    db.add(new_treatment)
    db.commit()
    db.refresh(new_treatment)
    return new_treatment

@app.get("/treatments/{t_id}", response_model=schemas.Treatment, tags=["Treatments"])
def get_treatment(t_id: int, db: Session = Depends(get_db)):
    db_t = db.query(models.Treatment).filter(models.Treatment.id == t_id).first()
    if not db_t:
        raise HTTPException(status_code=404, detail="Behandlung nicht gefunden.")
    return db_t

@app.get("/treatments", response_model=List[schemas.Treatment], tags=["Treatments"])
def get_all_treatments(db: Session = Depends(get_db)):
    treatments = db.query(models.Treatment).all()
    return treatments