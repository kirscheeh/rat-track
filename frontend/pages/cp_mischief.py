import streamlit as st
import requests
from datetime import date, datetime

from utils.common import load_living_rats, URL_BASE, add_rat, update_rat

API_URL = "http://localhost:8000/api/rats"

st.set_page_config(page_title="Mischief Manager", page_icon="🐀", layout="wide")
st.title("🐀 Rat Mischief Manager")


tab_add, tab_update = st.tabs(["add new rat", "update rat profile"])
st.divider()
with tab_add:
    with st.form("add_rat_form", clear_on_submit=False):
        name = st.text_input("Name *", placeholder="e.g. Remy")
        

        c1, c2 = st.columns(2)
        with c1:
            date_of_birth = st.date_input(
                "Birthday *",
                value=None,
                min_value=date(2018, 1, 1),
                max_value=date.today(),
            )
            fur_color = st.text_input("Fur color", placeholder="e.g. Agouti")
        with c2:
            sex = st.radio("Sex *", options=["m", "f"], index=0, format_func=lambda x: "male" if x == "m" else "female", horizontal=True)
            eye_color = st.text_input("Eye color", placeholder="e.g. red")
        c3, c4 = st.columns(2)
        with c3:
            neutered = st.radio("Neutered", options=["", "neutered;"], format_func=lambda x: "yes" if x == "neutered;" else "no", horizontal=True)
        with c4:
            adoption_date = st.date_input(
                "Adoption date *",
                value=None,
                min_value=date(2018, 1, 1),
                max_value=date.today(),
            )

        adopted_from = st.text_input("Adoptem from *", placeholder="e.g. Tierheim München, Züchter XY …")

        notes = st.text_area("Notes", placeholder="Quirks, character, ...")

        submitted = st.form_submit_button("add new troublemaker", use_container_width=True)

        if submitted:
            if not name.strip() or not date_of_birth or not adoption_date or not adopted_from:
                if not name.strip():
                    st.error("A rat needs to have a name!")
                if not date_of_birth:
                    st.error("Everyone has to be born at some point, please add a date!")
                if not adoption_date:
                    st.error("Please enter adoption date.")
                if not adopted_from:
                    st.error("Please enter adoption place.")
            else:
                data = {"name": name.strip(), 'birthday': date_of_birth.isoformat(), 'adopted_at': adoption_date.isoformat(), 'adopted_from': adopted_from.strip(), 'sex': sex}
                if fur_color.strip():
                    data["color"] = fur_color.strip()
                if eye_color.strip():
                    data["eye_color"] = eye_color.strip()
                if notes.strip() or neutered:
                    data["notes"] = f"{neutered} " + notes.strip() 

                try:
                    st.write(data)
                    result = add_rat(URL_BASE, data)
                    if result:  # assuming add_rat returns something truthy on success
                        load_living_rats.clear()
                        st.success(f"**{name}** was added! ✅")
                    else:
                        st.error("Failed to add rat. Please try again.")
                except Exception as e:
                    st.error(f"Error: {e}")

with tab_update:
    living_rats = load_living_rats()

    if not living_rats:
        st.info("Found no living rats to update, please enter some first.")
    else:
        rat_options = {f"{r['name']}": r for r in living_rats}
        selected_label = st.selectbox(
            "Choose rat",
            options=list(rat_options.keys()),
            index=0,
            placeholder="Choose a rat...",
        )

        if selected_label:
            rat = rat_options[selected_label]

            with st.form("update_rat_form"):
                u_fur_color = st.text_input("Fur color", value=rat.get("color", "") or "")
                u_eye_color = st.text_input("Eye color", value=rat.get("eye_color", "") or "")

                c3, c4 = st.columns(2)
                with c3:
                    u_neutered = st.radio(
                        "Neutered",
                        options=["", "neutered;"],
                        index=1 if "neutered;" in (rat.get("notes") or "").lower() else 0,
                        format_func=lambda x: "yes" if x == "neutered;" else "no",
                        horizontal=True
                    )
                with c4:
                    dod_val = None
                    if rat.get("date_of_death"):
                        dod_val = datetime.fromisoformat(rat["date_of_death"]).date()
                    u_dod = st.date_input(
                        "Date of Rainbow Bridge Crossing",
                        value=dod_val,
                        min_value=date(2018, 1, 1),
                        max_value=date.today(),
                    )

                u_notes = st.text_area("Notes and characteristics", value=rat.get("notes", "") or f"{u_neutered}")

                update_clicked = st.form_submit_button("update troublemaker", use_container_width=True)                    

                if update_clicked:
                    data = {
                        "color": u_fur_color.strip() or None,
                        "neutered": u_neutered,
                        "deathday": u_dod.isoformat() if u_dod else None,
                        "notes": f"{u_neutered}" + u_notes.strip() or None,
                        "eye_color": u_eye_color.strip() or None
                    }
                    st.write(data)
                    try:
                        if update_rat(URL_BASE, rat['id'], data):
                            st.success(f"Updated {rat['name']}.")
                            st.rerun()
                        else:
                            st.error("Something went wrong.")
                    except Exception as e:
                        st.error(f"Verbindungsfehler: {e}")
