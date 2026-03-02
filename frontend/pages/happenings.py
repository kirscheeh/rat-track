import streamlit as st
from datetime import datetime
import requests

from utils.common import get_happening_overview, get_rat_names, add_new_happening, URL_BASE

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

st.title("What has been going on?")

try:
    happenings = get_happening_overview(URL_BASE)
except requests.exceptions.ConnectionError:
    st.error("Cannot reach backend!")
except requests.exceptions.HTTPError as e:
    st.error(f"Error: {e}") 

try:
    rats = get_rat_names(URL_BASE)
except requests.exceptions.ConnectionError:
    st.error("Cannot reach backend!")
except requests.exceptions.HTTPError as e:
    st.error(f"Error: {e}") 

if 'notes' not in st.session_state:
        st.session_state.notes = happenings
if 'rats' not in st.session_state:
    st.session_state.rats = rats

cols = st.columns(3)

with cols[0]:
    with st.container(border=True):
        st.markdown('<span class="pin-date">New Happening</span>', unsafe_allow_html=True)
        selected_rats = st.multiselect(
            "Rat Name(s)",
            options=list(st.session_state.rats.keys()),
            key="happenings_rat_names",
            label_visibility="collapsed",
            placeholder="Select rat(s)"
        )
        new_text = st.text_area("Content", key=f"happenings_overview", height=70, label_visibility="collapsed", placeholder="Text here...")
        st.write(selected_rats)
        if st.button("Add", use_container_width=True, key=f"happenings_overview_button"):
            if new_text:
                for rat_name in selected_rats:
                    new_data = {
                        "written_at": datetime.now().strftime("%Y-%m-%d, %H:%M"),
                        "note": new_text,
                        "rat_name": rat_name
                    }
                    st.session_state.notes.append(new_data)
                    
                    try:
                        add_new_happening(URL_BASE, st.session_state.rats[rat_name], new_data)
                    
                    except requests.exceptions.ConnectionError:
                        st.error("Cannot reach backend!")
                    except requests.exceptions.HTTPError as e:
                        st.error(f"Error: {e}") 

                st.rerun()

sorted_notes = sorted(st.session_state.notes, key=lambda x: datetime.strptime(x['written_at'], "%Y-%m-%d, %H:%M"), reverse=True)

# Happenings gruppieren: gleicher Zeitpunkt + gleicher Text = eine Karte
grouped_notes = {}
for entry in sorted_notes:
    key = (entry["written_at"], entry["note"])
    if key not in grouped_notes:
        grouped_notes[key] = {
            "written_at": entry["written_at"],
            "note": entry["note"],
            "rat_names": []
        }
    grouped_notes[key]["rat_names"].append(entry["rat_name"])

grouped_list = list(grouped_notes.values())

for i, entry in enumerate(grouped_list):
    col_index = (i + 1) % 3
    rat_label = " & ".join(entry["rat_names"])
    with cols[col_index]:
        with st.container(border=True):
            st.markdown(f'<span class="pin-date">{entry["written_at"]}<br>{rat_label}</span>', unsafe_allow_html=True)
            
            if len(entry["note"]) > 60:
                st.write(entry["note"][:80] + "...")
                with st.expander("More"):
                    st.write(entry["note"])
            else:
                st.write(entry["note"])