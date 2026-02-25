import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import os
import uuid
from datetime import datetime
from api_client import rat_api, weight_api
st.set_page_config(page_title="Rat Tracker Pro 🐀", layout="wide")

def show_weight_data(rat, tab):
    with tab:
        weights = weight_api.get_weights(rat['id'])

        if not rat.get('deathday', None):
            with st.expander("add new weight"):
                st.text_input("Weight (g)", key=f"{rat['id']}_weight")
                st.date_input("Weighed at", key=f"{rat['id']}_weighed_at")
                st.text_input("Notes", key=f"{rat['id']}_notes")
            
                if st.button("add weight", use_container_width=True, key=f"weight_add_{rat['id']}"):
                    weight = st.session_state.get(f"{rat['id']}_weight", "")
                    weighed_at = st.session_state.get(f"{rat['id']}_weighed_at", "")
                    notes = st.session_state.get(f"{rat['id']}_notes", "")
                    
                    if weight and weighed_at:
                        weight_data = {
                            "weight_g": weight,
                            "weighed_at": str(weighed_at),
                            "notes": notes
                        }
                        weight_api.add_weight(rat['id'], weight_data)
                        st.rerun()

        if weights:
            df = pd.DataFrame(weights)
            df['weighed_at'] = pd.to_datetime(df['weighed_at'])
            df = df.sort_values('weighed_at')
            fig_all_w = px.line(
                df, x='weighed_at', y='weight_g', 
                line_shape="spline", markers=True,
                template="plotly_white"
            )
            fig_all_w.update_traces(marker=dict(color='green'), line=dict(color="green"))
            fig_all_w.update_xaxes(
                rangeslider_visible=True,
                tickformat='%Y-%m-%d',
                title_text="Date"
            )
            fig_all_w.update_yaxes(
                title_text="Weight (g)"
            )
            st.plotly_chart(fig_all_w, use_container_width=True)
        else:
            st.info("No weight data available.")

def show_overall_notes(rat, tab):
# CSS für einheitliche Höhe und die Farbe
    with tab:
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

        if 'notes' not in st.session_state:
            st.session_state.notes = [
                {"datum": "2026-02-23, 22:06", "text": "Kurze Notiz."},
                {"datum": "2026-02-22, 23:14", "text": "Dies ist ein sehr langer Text, der zeigt, wie der Expander innerhalb der festen Box funktioniert, ohne das Layout zu zerstören."}
            ]

        cols = st.columns(3)

        # 1. Input Feld
        with cols[0]:
            with st.container(border=True):
                st.markdown('<span class="pin-date">Neue Notiz</span>', unsafe_allow_html=True)
                new_text = st.text_area("Inhalt", key=f"main_input_{rat['id']}", height=70, label_visibility="collapsed", placeholder="Text hier...")
                if st.button("Hinzufügen", use_container_width=True, key=f"main_button_{rat['id']}"):
                    if new_text:
                        st.session_state.notes.append({
                            "datum": datetime.now().strftime("%Y-%m-%d, %H:%M"),
                            "text": new_text
                        })
                        st.rerun()

        # 2. Notizen sortieren und anzeigen
        sorted_notes = sorted(st.session_state.notes, key=lambda x: datetime.strptime(x['datum'], "%Y-%m-%d, %H:%M"), reverse=True)

        for i, entry in enumerate(sorted_notes):
            col_index = (i + 1) % 3
            with cols[col_index]:
                # Hier nutzen wir border=True, das wir oben per CSS gelb gefärbt haben
                with st.container(border=True):
                    st.markdown(f'<span class="pin-date">{entry["datum"]}</span>', unsafe_allow_html=True)
                    
                    # Text-Vorschau
                    if len(entry["text"]) > 60:
                        st.write(entry["text"][:60] + "...")
                        with st.expander("Mehr anzeigen"):
                            st.write(entry["text"])
                    else:
                        st.write(entry["text"])


def show_rat_profile(rat):
    col1, col2 = st.columns([1, 2])  

    with col1:
        st.subheader(f"📋 {rat.get('name')}")

        col1a, col1b = st.columns(2)

        with col1a:
            image_url = f"images/rats/{rat.get('name')}.jpg"
            
            try:
                st.image(image_url, width=150, caption=rat['name'])
            except Exception as e:
                st.info("No picture available.")

        with col1b:
            st.write(f"**Birthday:** {rat.get('birthday', 'N/A')}")
            st.write(f"**Colors:** {rat.get('color', 'N/A')}")
            if rat.get('deathday', None):
                st.write(f"**Death:** {rat.get('deathday')} ({rat_api.get_age(rat.get('id', 0))})")
            else:
                st.write(f"**Age**: {rat_api.get_age(rat.get('id', 0))}")
        
        st.write(f"Adopted at {rat.get('adopted_at')} from {rat.get('adopted_from')}")
        st.write(f"**Characteristics**: {rat.get('characteristics', '/)')}")
        if rat.get('notes', None):
            st.write(f"**Notes**: {rat.get('notes', '/')}")

        if not rat.get('deathday', None):
        
        
            with st.expander("update profile"):
                u_name = st.text_input(
                    "name",
                    key=f"{rat['id']}_update_profile_name",
                    value=rat.get('name', None),
                )
                is_deceased = st.checkbox("Is this rat deceased?", value=False, key=f"{rat['id']}_is_dead")

                if is_deceased:
                    u_dday = st.date_input("Date of passing", value=None)
                else:
                    u_dday = None
                color = st.text_input("color", key=f"{rat['id']}_update_profile_color")
                eyes = st.text_input("eye color", key=f"{rat['id']}_update_profile_eye_color")
                character = st.text_input("characteristics", key=f"{rat['id']}_update_profile_characteristics")
            
                notes = st.text_input("additional information", key=f"{rat['id']}_update_profile_notes")

                if st.button("update profile", use_container_width=True, key=f"update_profile_{rat['id']}"):
                    
                    updated_data = {}

                    if u_name and u_name != rat.get('name'):
                        updated_data['name'] = u_name
                    if u_dday:
                        updated_data['deathday'] = u_dday.isoformat() if u_dday else None
                    if color and color != rat.get('color'):
                        updated_data['color'] = color
                    if eyes and eyes != rat.get('eye_color'):
                        updated_data['eye_color'] = eyes
                    if character and character != rat.get('characteristics'):
                        updated_data['characteristics'] = character
                    if notes and notes != rat.get('notes'):
                        updated_data['notes'] = notes

                    if updated_data:
                        rat_api.update_rat(rat['id'], updated_data)
                        st.success("Profile updated!")
                        st.rerun()

            # current medication

    with col2:
        st.subheader("🩺 Health Monitor")
        tabs = st.tabs(["Weight History", "Happenings", "Previous Treatments"])
        
        show_weight_data(rat, tabs[0])
        show_overall_notes(rat, tabs[1])


def show_rat_pages():

    if 'add_rat_counter' not in st.session_state:
        st.session_state.add_rat_counter = 0

    st.sidebar.divider()

    view_mode = st.sidebar.radio("Who do you want to see?", ["🏠 Current Mischief", "🌈 Rainbow Bridge"])

    all_rats = rat_api.get_rats()

    # get rats to display
    if view_mode == "🏠 Current Mischief":
        st.title("🐀 Members")
        with st.expander("add new troublemaker"):
           
            with st.form(f"add_rat_{st.session_state.add_rat_counter}",  clear_on_submit=True):
                col1, col2 = st.columns([1,1])
                with col1:
                    rat_name = st.text_input("Rat name", key=f"add_rat_name_{st.session_state.add_rat_counter}")
                    rat_birth = st.date_input("Birthday", key=f"add_rat_birthday_{st.session_state.add_rat_counter}")
                    rat_adoption_place = st.text_input("Rat adopted from", key=f"add_rat_adoption_place_{st.session_state.add_rat_counter}")
                    rat_adoption_date = st.date_input("Adopted at", key=f"add_rat_adoptin_date_{st.session_state.add_rat_counter}")
                    rat_sex = st.radio("Sex", options=["m", "f"], horizontal=True, key=f"add_rat_sex_{st.session_state.add_rat_counter}")

                with col2:
                    rat_color = st.text_input("Coat color", key=f"add_rat_color_{st.session_state.add_rat_counter}")
                    rat_eye = st.text_input("Eye color", key=f"add_rat_eye_color_{st.session_state.add_rat_counter}")
                    rat_char = st.text_input("Character", key=f"add_rat_character_{st.session_state.add_rat_counter}")
                    rat_notes = st.text_input("Additional information", key=f"add_rat_notes_{st.session_state.add_rat_counter}")

                if st.form_submit_button("add new rat", key=f"add_new_troublemaker_{st.session_state.add_rat_counter}"):
                    
                    if not rat_name.strip():
                        st.error("A rat needs a name to join the mischief!")
                    elif not rat_adoption_place.strip():
                        st.error("Please specify where the rat was adopted from!")
                    else:
                        # 2. Preparation: Clean up empty strings to be None (null)
                        rat_info = {
                            'name': rat_name, 
                            'birthday': rat_birth.isoformat(),
                            'adopted_at': rat_adoption_date.isoformat(), # The date object
                            'adopted_from': rat_adoption_place if rat_adoption_place.strip() else None, # The text
                            'sex': rat_sex,
                            'color': rat_color if rat_color.strip() else None,
                            'eye_color': rat_eye if rat_eye.strip() else None,
                            'characteristics': rat_char if rat_char.strip() else None,
                            'notes': rat_notes if rat_notes.strip() else None,
                            'deathday': None,
                        }
                        
                        # 3. Send to API
                        success = rat_api.add_rat(rat_info)
                        if success:
                            st.success(f"{rat_name} added successfully!")
                            st.rerun()


        display_rats = [rat for rat in all_rats if rat.get('deathday') is None]
    else:
        st.title("🐀 Previous Members")
        display_rats =  [rat for rat in all_rats if rat.get('deathday') is not None]

    if not display_rats:
        st.info("No rats found!")
        return 
    
    # create tabs for rats
    rat_names = [rat.get('name') for rat in display_rats]
    tabs = st.tabs(rat_names)

    for i, tab in enumerate(tabs):
        with tab:
            show_rat_profile(display_rats[i])
    

show_rat_pages()
