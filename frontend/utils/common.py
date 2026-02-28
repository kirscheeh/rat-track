import requests
from datetime import datetime
import streamlit as st

URL_BASE="http://localhost:9103"

# rat section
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

def write_happening(happening:str) -> None:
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
        data = datetime.strptime(happening['written_at'], '%Y-%m-%dT%H:%M:%S').strftime('%Y-%m-%d, %H:%M')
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

    st.subheader(f"📋 {rat.get('name')}")
    st.write(f"Adopted at {rat.get('adopted_at')} from {rat.get('adopted_from')}")

    data, image = st.columns([1, 1])  
    
    with image:
        image_url = f"images/rats/{rat.get('name')}.jpg"
        try:
            st.image(image_url, width=300)
        except Exception as e:
            st.info("No picture available.")

        if not rat.get('deathday'):
            upcoming_appointment = get_upcoming_appointment(URL_BASE, rat.get('id'))
            if upcoming_appointment:
                st.write(upcoming_appointment)
            else:
                st.info("No upcoming appointments. Yay!")

        
    with data:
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

    # transformation for nicer presentation
    for note in response.json():
        note['written_at'] = datetime.strptime(note['written_at'], "%Y-%m-%dT%H:%M:%S").strftime("%Y-%m-%d, %H:%M")
        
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