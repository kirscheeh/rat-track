import requests
from datetime import datetime, date
import glob
import os
from pathlib import Path

import streamlit as st
import random

URL_BASE = os.getenv("URL_BASE", "http://api:180")

def get_rats(url_base: str, type:str) -> list[dict] | None:
    if not type in ['dead', 'alive', 'all']:
        return None

    response = requests.get(f"{url_base}/rats/{type}")
    
    response.raise_for_status()

    return response.json()

def get_age_and_transform(url_base: str, rat_id: int) -> str:
    response = requests.get(f"{url_base}/rats/{rat_id}/age")

    response.raise_for_status()

    months = response.json()["age_months"]

    years = months // 12
    remaining_months = months % 12

    if years > 0:
        age_str = f"{years} year{'s' if years > 1 else ''}"
        if remaining_months > 0:
            age_str += f" {remaining_months} month{'s' if remaining_months > 1 else ''}"
    else:
        age_str = f"{remaining_months} month{'s' if remaining_months != 1 else ''}"

    return age_str

def get_latest_happening(url_base: str, rat_id: int) -> list[dict] | None:
    response = requests.get(f"{url_base}/happenings/rat/{rat_id}/latest")

    response.raise_for_status()

    return response.json()

def write_happening(happening: dict) -> None:
    st.markdown("""
        <style>
            div[data-testid="stColumn"] > div > div[data-testid="stVerticalBlockBorderWrapper"] {
                background-color: rgba(254, 249, 195, 0.8); 
                border-radius: 10px;
                min-height: 220px; /* Einheitliche Mindesthöhe */
                max-height: 220px;
                overflow: hidden;
                padding: 5px;
                border-left: 5px solid #facc15;
            }
            
            .pin-date {
                font-weight: bold;
                color: #b392f0;
                margin-bottom: 10px;
                display: block;
            }
        </style>
        """, unsafe_allow_html=True)  
    
    with st.container(border=True):
        data = datetime.fromisoformat(happening['written_at']).strftime('%Y-%m-%d, %H:%M')
        st.markdown(f'<span class="pin-date">{data}</span>', unsafe_allow_html=True)
        st.write(happening["note"]) 

def get_upcoming_appointment(url_base: str, rat_id: int) -> dict | None:
    response = requests.get(f"{url_base}/appointments/rat/{rat_id}/upcoming")
    response.raise_for_status()

    return response.json()

def get_current_treatment(url_base: str, rat_id: int) -> list[str] | None:
    response = requests.get(f"{url_base}/treatments/rat/{rat_id}/active")
    response.raise_for_status()

    if not response.json():
        return None
    else:
        results = []
        for treatment in response.json():
            title = f"**{treatment.get('medication_name', '')}**\n\n {treatment.get('frequency', '')}, {treatment.get('dosage', '')}"
            note = treatment.get('notes')
            # Prepare end date string
            end_date = treatment.get('end_date')
            end_date_str = f"**Treatment ends**: {end_date}" if end_date else "No end date"
            
            if note:
                results.append(f"{title}\n\n{note}\n\n{end_date_str}")
            else:
                results.append(f"{title}\n\n{end_date_str}")
 
        return results

def rat_profile(rat: dict):
    if 'add_rat_counter' not in st.session_state:
        st.session_state.add_rat_counter = 0

    data, image = st.columns([2 , 1])  
    
    with image:
        image_url = f"/images/rats/{rat.get('name')}.jpg"
        try:
            st.image(image_url, width=300)
        except Exception as e:
            st.info("No picture available.")
            uploaded_file = st.file_uploader("Want to upload?",type=["jpg", "jpeg"], accept_multiple_files=False, key=f'uploader_{rat.get('name')}')
            if uploaded_file is not None: 
                save_path = Path("/images/rats/") / f"{rat.get('name')}.jpg"
                save_path.write_bytes(uploaded_file.getbuffer())

        if not rat.get('deathday'):
            upcoming_appointment = get_upcoming_appointment(URL_BASE, rat.get('id'))
            if upcoming_appointment:
                st.write(upcoming_appointment)
            else:
                st.info("No upcoming appointments. Yay!")

        
    with data:
        st.subheader(f"📋 {rat.get('name')}")
        st.write(f"Adopted at {rat.get('adopted_at')} from {rat.get('adopted_from')}")

        st.write(f"**Birthday:** {rat.get('birthday', 'N/A')}")
        st.write(f"**Colors:** {rat.get('color', 'N/A')}")
        if rat.get('deathday', None):
            st.write(f"**Death:** {rat.get('deathday')} ({get_age_and_transform(URL_BASE, rat.get('id', 0))})")
        else:
            st.write(f"**Age**: {get_age_and_transform(URL_BASE, rat.get('id', 0))}")
        st.write(f"**Characteristics**: {rat.get('characteristics', '/)')}")
        if rat.get('notes', None):
            st.write(f"**Notes**: {rat.get('notes', '/')}")

        if not rat.get('deathday'):
            current_treatments = get_current_treatment(URL_BASE, rat.get('id'))
            if current_treatments:
                for treatment in current_treatments:
                    st.success(treatment)
            else:
                st.info("No active treatments. Yay!")

    latest_happening = get_latest_happening(URL_BASE, rat.get('id', 0))
    if latest_happening:
        write_happening(latest_happening)
    else:
        if not rat.get('deathday'):
            st.info("No happenings so far.")
        else:
            st.info("Unfortunately, no happenings.")

def get_happening_overview(url_base: str) -> list[dict[str,str]]:
    response = requests.get(f"{url_base}/happenings/all")
    response.raise_for_status()

    data = []
    for note in response.json():
        note['written_at'] = datetime.fromisoformat(note['written_at']).strftime("%Y-%m-%d, %H:%M")
        del note['id']
        del note['rat_id']
        data.append(note)
    return data

def get_rat_names(url_base: str) -> list[dict[str, int]]:
    response = requests.get(f"{url_base}/rats/alive")

    response.raise_for_status()

    data = {}

    for rat in response.json():
        data[rat['name']] = rat['id']

    return data

def add_new_happening(url_base: str, rat_id: int, data: dict):
    update = data.copy()
    del update['rat_name']

    # Format the 'written_at' field back into the original ISO format string
    if 'written_at' in update and isinstance(update['written_at'], str):
        try:
            dt = datetime.strptime(update['written_at'], "%Y-%m-%d, %H:%M")
            update['written_at'] = dt.strftime("%Y-%m-%dT%H:%M:%S")
        except ValueError:
            pass

    response = requests.post(f"{url_base}/happenings/rat/{rat_id}", json=update)

    response.raise_for_status()

def get_weight_history(url_base: str, rat_id: int) -> list[dict] | None:
    response = requests.get(f"{url_base}/weights/rat/{rat_id}/history")
    response.raise_for_status()
    return response.json()

def get_treatment_history(url_base:str, rat_id: int):
    response = requests.get(f"{url_base}/treatments/rat/{rat_id}/history")
    response.raise_for_status()
    return response.json()

def get_appointment_history(url_base:str, rat_id: int):
    response = requests.get(f"{url_base}/appointments/rat/{rat_id}/history")
    response.raise_for_status()
    return response.json()


def get_rats_needing_weighing(rats: list[dict], threshold_days: int = 7) -> list[tuple]:
    today = date.today()
    to_weigh = []

    for rat in rats:
        if rat['deathday']:
            continue
  
        try:
            weights = get_weight_history(URL_BASE, rat["id"])
            if weights:
                last_date = max(
                    datetime.strptime(w["weighed_at"], "%Y-%m-%d").date()
                    for w in weights
                )
                days_since = (today - last_date).days
                if days_since >= threshold_days:
                    to_weigh.append((rat["name"], f"{days_since} days ago"))
            else:
                to_weigh.append((rat["name"], "Never"))
        except Exception as e:
            st.write(e)
            to_weigh.append((rat["name"], "Error fetching"))

    return to_weigh

def get_all_appointments() -> list[dict]:
    response = requests.get(f"{URL_BASE}/appointments/all")
    response.raise_for_status()
    return response.json()


def get_upcoming_appointments() -> list[dict]:
    appointments = get_all_appointments()
    today = date.today()
    upcoming = []
    for a in appointments:
        try:
            appt_date = datetime.fromisoformat(a["appt_date"]).date()
            if appt_date >= today and a['status'] == "scheduled":
                upcoming.append(a)
        except Exception as e:
            st.write(e)
    upcoming.sort(key=lambda a: datetime.fromisoformat(a["appt_date"]))
    return upcoming


def get_all_treatments() -> list[dict]:
    response = requests.get(f"{URL_BASE}/treatments/all")
    response.raise_for_status()
    return response.json()


def get_active_treatments() -> list[dict]:
    treatments = get_all_treatments()
    today = date.today()
    return [
        t for t in treatments
        if t.get("end_date") is None
        or datetime.strptime(t["end_date"], "%Y-%m-%d").date() >= today
    ]

def get_latest_weight(url_base: str, rat_id: int):
    response = requests.get(f"{url_base}/weights/rat/{rat_id}/latest")
    response.raise_for_status()
    return response.json()

@st.fragment(run_every=10)
def make_diashow():
    images = glob.glob("/images/*/*jp*g")
    if images:
        img = random.choice(images)
        st.image(img, use_container_width=True)
        return

def get_rat_name_by_id(rat_id: int) -> str:
    response = requests.get(f"{URL_BASE}/rats/{rat_id}")
    response.raise_for_status()

    return response.json().get('name')

def get_total_costs() -> float:
    response = requests.get(f"{URL_BASE}/appointments/total-costs")
    response.raise_for_status()
    return response.json()

def get_yearly_cost(year: int = date.today().year) -> float:
    response = requests.get(f"{URL_BASE}/appointments/all")
    response.raise_for_status()

    costs = 0
    for appt in response.json():
        if datetime.fromisoformat(appt['appt_date']).year == int(year):
            costs += 0 if not appt['cost'] else float(appt.get('cost', 0))
    return costs

@st.cache_data(ttl=10)
def load_living_rats():
    try:
        resp = requests.get(f"{URL_BASE}/rats/alive")
        resp.raise_for_status()
        rats = resp.json()
        return rats
    except Exception as e:
        st.error(f"Error: {e}")
        return []
    

def add_rat(url_base: str, data: dict):
    response = requests.post(f"{url_base}/rats/", json=data)
    response.raise_for_status()

    return response.json()

def update_rat(url_base: str, rat_id: int, data: dict):
    response = requests.patch(f"{url_base}/rats/{rat_id}", json=data)
    response.raise_for_status()

    return response.json()

def add_weight(url_base: str, rat_id: int, data: dict):
    response = requests.post(f"{url_base}/weights/rat/{rat_id}", json=data)
    response.raise_for_status()

    return response.json()


def add_appointment(url_base: str, rat_id: int, data:dict):
    response = requests.post(f"{url_base}/appointments/rat/{rat_id}", json=data)
    response.raise_for_status()

    return response.json()

def add_treatment(url_base: str, rat_id: int, data:dict):
    response = requests.post(f"{url_base}/treatments/rat/{rat_id}", json=data)
    response.raise_for_status()

    return response.json()

def update_treatment(url_base: str, treatment_id: int, data:dict):
    response = requests.patch(f"{url_base}/treatments/{treatment_id}", json=data)
    response.raise_for_status()

    return response.json()

def get_active_treatments_of_rat(url_base:str, rat_id: int):
    response = requests.get(f"{url_base}/treatments/rat/{rat_id}/active")
    response.raise_for_status()

    return response.json()

def update_appointment(url_base: str, appointment_id: int, data:dict):
    response = requests.patch(f"{url_base}/appointments/{appointment_id}", json=data)
    response.raise_for_status()

    return response.json()