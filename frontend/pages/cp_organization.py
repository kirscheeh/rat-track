import streamlit as st
import requests
from datetime import date, datetime

from utils.common import load_living_rats, URL_BASE, add_weight, add_appointment, add_treatment, get_active_treatments_of_rat, update_treatment, get_appointment_history, update_appointment

st.set_page_config(page_title="Organization", page_icon="📋", layout="wide")
st.title("📋 Rat Organization")
st.divider()

living_rats = load_living_rats()
rat_options = {r["name"]: r for r in living_rats}

# Sidebar menu
menu = st.sidebar.radio(
    "What do you want to manage?",
    ["Weights",  "Treatments", "Appointments"]
)

if menu == "Weights":
    if not living_rats:
        st.info("No living rats found. Please add some first in the Mischief Manager.")
    else:
        st.subheader("Weights")
        with st.form("add_weight_form", clear_on_submit=True):
            w_rat = st.selectbox(
                "Rat *",
                options=["Select..."] + list(rat_options.keys()),
                index=0,
                key="weight_rat",
            )
            if w_rat == "Select...":
                w_rat = None

            c1, c2 = st.columns(2)
            with c1:
                w_date = st.date_input(
                    "Date *",
                    value=date.today(),
                    min_value=date(2018, 1, 1),
                    max_value=date.today(),
                    key="weight_at",
                )
            with c2:
                w_grams = st.number_input(
                    "Weight (grams) *",
                    min_value=1,
                    max_value=2000,
                    step=1,
                    key="weight_g",
                )

            w_notes = st.text_area("Notes", placeholder="e.g. after medication, before breakfast …", key="weight_notes")

            w_submitted = st.form_submit_button("⚖️ Save weight", use_container_width=True)

            if w_submitted:
                if not w_rat or w_rat == "Select...":
                    st.error("Please select a rat.")
                else:
                    rat = rat_options[w_rat]
                    data = {
                        "weighed_at": w_date.isoformat(),
                        "weight_g": w_grams,
                    }
                    if w_notes.strip():
                        data["notes"] = w_notes.strip()

                    try:
                        if add_weight(URL_BASE, rat['id'], data):
                            st.success(f"Added weight {w_grams}g at {w_date.isoformat()} for {rat['name']}.")
                    except Exception as e:
                        st.error(f"Connection error: {e}")

elif menu == "Appointments":
    if not living_rats:
        st.info("No living rats found. Please add some first in the Mischief Manager.")
    else:
        st.subheader("Appointments")

        appt_action = st.radio(
            'What do you want to do?',
            ['add new appointment', 'update existing appointment'],
            horizontal=True,
            label_visibility="collapsed",
            key="appt_action"
        )
        if appt_action == "add new appointment":
            with st.form("add_appointment_form", clear_on_submit=False):
                a_rat = st.selectbox(
                    "Rat *",
                    options=["Select..."] + list(rat_options.keys()),
                    index=0,
                    key="appt_rat",
                )

                if a_rat == "Select...":
                    a_rat = None

                c1, c2 = st.columns(2)
                with c1:
                    a_date = st.date_input(
                        "Date *",
                        value=date.today(),
                        min_value=date.today(),
                        key="appt_date",
                    )
                with c2:
                    a_time = st.time_input("Time *", value=None, key="appt_time")

                a_vet = st.text_input("Vet/Clinic *", placeholder="e.g. Tierklinik München", key="appt_vet")

                a_reason = st.text_input("Reason of Visit *", placeholder = "e.g. respiratory issues", key="appt_reason")

                a_notes = st.text_input("Notes", placeholder="Things to mention …", key="appt_notes")

                a_submitted = st.form_submit_button("save appointment", use_container_width=True)

                if a_submitted:
                    rat = rat_options[a_rat]
                    if not a_rat or not a_date or not a_vet or not a_reason or not a_time:
                        if not a_rat:
                            st.error("Please select a rat.")
                        if not a_date:
                            st.error("Please select a date.")
                        if not a_time:
                            st.error("Please select a time.")
                        if not a_vet:
                            st.error("Please enter the vet/clinic.")
                        if not a_reason:
                            st.error("Please enter the reason.")
                    else:
                        appt_datetime = datetime.combine(a_date, a_time)
                        data = {
                            "appt_date": appt_datetime.strftime("%Y-%m-%d %H:%M:%S"),
                            "reason": a_reason,
                            "vet_clinic": a_vet,
                            "status": "scheduled"
                        }
                        if a_notes.strip():
                            data["notes"] = a_notes.strip()
                        try:
                            add_appointment(URL_BASE, rat['id'], data)
                            st.success(f"Appointment added for {rat['name']} on {data['appt_date']}")
                        except Exception as e:
                            st.error(e)
        else:
            ua_rat = st.selectbox(
                "Select Rat",
                options=["Select..."] + list(rat_options.keys()),
                index=0,
                key="update_appt_rat",
            )
            if ua_rat == "Select...":
                st.info("Select a rat to update appointments.")
                st.stop()

            try:
                appointments = get_appointment_history(URL_BASE, rat_options[ua_rat]['id'])
            except Exception as e:
                st.error(f"Could not load appointments: {e}")
                st.stop()

            if not appointments:
                st.info("No appointments found for this rat.")
                st.stop()

            appt_map = {
                f"{a['reason']} – {a['appt_date']} ({a.get('status', '?')})": a
                for a in appointments
            }
            ua_appt_key = st.selectbox(
                "Select Appointment",
                options=["Select..."] + list(appt_map.keys()),
                index=0,
                key="update_appt_select",
            )
            if ua_appt_key == "Select...":
                st.info("Select an appointment to update.")
                st.stop()

            appt = appt_map[ua_appt_key]

            try:
                appt_dt = datetime.strptime(appt["appt_date"], "%Y-%m-%d %H:%M:%S")
            except ValueError:
                appt_dt = datetime.fromisoformat(appt["appt_date"])

            is_future = appt_dt.date() >= date.today() and appt.get("status") not in ("completed", "cancelled")
            is_completed = appt.get("status") == "completed"
            is_cancelled = appt.get("status") == "cancelled"

            if is_cancelled:
                st.caption("🚫 This appointment was cancelled – you can only update the notes.")

                with st.form("update_appt_cancelled_form"):
                    ua_notes = st.text_area(
                        "Notes",
                        value=appt.get("notes", "") or "",
                        placeholder="Reason for cancellation, rescheduling info …",
                        key="ua_cancelled_notes",
                    )

                    ua_submitted = st.form_submit_button("💾 Update notes", use_container_width=True)

                if ua_submitted:
                    update_data = {}
                    if ua_notes.strip():
                        update_data["notes"] = ua_notes.strip()

                    try:
                        update_appointment(URL_BASE, appt['id'], update_data)

                        st.success("Notes updated. ✅")

                    except Exception as e:
                        st.error(f"Update failed: {e}")

            elif is_completed:
                st.caption("✅ This appointment is completed – you can add clinical details.")

                with st.form("update_appt_completed_form"):
                    ua_vet_name = st.text_input(
                        "Vet name",
                        value=appt.get("vet_name", "") or "",
                        placeholder="e.g. Dr. Schmidt",
                        key="ua_completed_vet_name",
                    )

                    ua_diagnosis = st.text_area(
                        "Diagnosis",
                        value=appt.get("diagnosis", "") or "",
                        placeholder="e.g. upper respiratory infection, mycoplasma flare-up …",
                        key="ua_completed_diagnosis",
                    )

                    ua_treatment_plan = st.text_area(
                        "Treatment plan",
                        value=appt.get("treatment_plan", "") or "",
                        placeholder="e.g. Baytril 0.2ml 2x daily for 14 days, follow-up in 2 weeks …",
                        key="ua_completed_treatment_plan",
                    )

                    ua_follow_up = st.checkbox(
                        "Follow-up needed?",
                        value=appt.get("follow_up_needed", False) or False,
                        key="ua_completed_follow_up",
                    )

                    ua_notes = st.text_area(
                        "Notes",
                        value=appt.get("notes", "") or "",
                        placeholder="Additional observations …",
                        key="ua_completed_notes",
                    )

                    ua_submitted = st.form_submit_button("💾 Update appointment", use_container_width=True)

                if ua_submitted:
                    update_data = {}
                    if ua_vet_name.strip():
                        update_data["vet_name"] = ua_vet_name.strip()
                    if ua_diagnosis.strip():
                        update_data["diagnosis"] = ua_diagnosis.strip()
                    if ua_treatment_plan.strip():
                        update_data["treatment_plan"] = ua_treatment_plan.strip()
                    update_data["follow_up_needed"] = ua_follow_up
                    if ua_notes.strip():
                        update_data["notes"] = ua_notes.strip()

                    try:
                        update_appointment(URL_BASE, appt['id'], update_data)

                        st.success("Appointment details updated. ✅")
                    except Exception as e:
                        st.error(f"Update failed: {e}")

            elif is_future:
                st.caption("📅 This appointment is upcoming – you can reschedule, cancel, or mark as completed.")

                # Status selector OUTSIDE the form – reacts immediately
                status_options = ["scheduled", "completed", "cancelled"]
                current_status = appt.get("status", "scheduled")
                status_idx = status_options.index(current_status) if current_status in status_options else 0
                ua_status = st.selectbox(
                    "Status",
                    options=status_options,
                    index=status_idx,
                    key="ua_future_status",
                )

                with st.form("update_appt_future_form"):
                    c1, c2 = st.columns(2)
                    with c1:
                        ua_date = st.date_input(
                            "Date *",
                            value=appt_dt.date(),
                            min_value=date.today(),
                            key="ua_future_date",
                        )
                    with c2:
                        ua_time = st.time_input(
                            "Time *",
                            value=appt_dt.time(),
                            key="ua_future_time",
                        )

                    ua_notes = st.text_area(
                        "Notes",
                        value=appt.get("notes", "") or "",
                        placeholder="Things to mention, preparation …",
                        key="ua_future_notes",
                    )

                    # Clinical fields only appear when "completed" is selected
                    if ua_status == "completed":
                        st.divider()
                        st.caption("📋 Clinical details:")

                        ua_vet_name = st.text_input(
                            "Vet name *",
                            value=appt.get("vet_name", "") or "",
                            placeholder="e.g. Dr. Schmidt",
                            key="ua_future_vet_name",
                        )

                        ua_costs = st.number_input(
                            "Costs (€) *",
                            value=appt.get("cost", 0.0) or 0.0,
                            min_value=0.0,
                            step=0.5,
                            format="%.2f",
                            key="ua_future_costs",
                        )

                        ua_diagnosis = st.text_area(
                            "Diagnosis",
                            value=appt.get("diagnosis", "") or "",
                            placeholder="e.g. upper respiratory infection …",
                            key="ua_future_diagnosis",
                        )

                        ua_treatment_plan = st.text_area(
                            "Treatment plan",
                            value=appt.get("treatment_plan", "") or "",
                            placeholder="e.g. Baytril 0.2ml 2x daily for 14 days …",
                            key="ua_future_treatment_plan",
                        )

                        ua_follow_up = st.checkbox(
                            "Follow-up needed?",
                            value=appt.get("follow_up_needed", False) or False,
                            key="ua_future_follow_up",
                        )

                    ua_submitted = st.form_submit_button("💾 Update appointment", use_container_width=True)

                if ua_submitted:
                    new_dt = datetime.combine(ua_date, ua_time)
                    update_data = {
                        "appt_date": new_dt.strftime("%Y-%m-%d %H:%M:%S"),
                        "status": ua_status,
                    }
                    if ua_notes.strip():
                        update_data["notes"] = ua_notes.strip()

                    if ua_status == "completed":
                        if not ua_vet_name.strip() or not ua_costs:
                            if not ua_vet_name.strip():
                                st.warning("Please add vet's name!")
                            if not ua_costs:
                                st.warning("Please add costs!")
                            st.stop()
                        update_data["vet_name"] = ua_vet_name.strip()
                        update_data["cost"] = ua_costs
                        if ua_diagnosis.strip():
                            update_data["diagnosis"] = ua_diagnosis.strip()
                        if ua_treatment_plan.strip():
                            update_data["treatment_plan"] = ua_treatment_plan.strip()
                        update_data["follow_up_needed"] = ua_follow_up

                    try:
                        update_appointment(URL_BASE, appt['id'], update_data)
                        st.success("Appointment updated. ✅")
                    except Exception as e:
                        st.error(f"Update failed: {e}")

            else:
                # ── Past but not completed/cancelled ──
                st.caption(f"⚠️ This appointment is in the past but has status **{appt.get('status', 'unknown')}** – you can mark it as completed or update it.")

                status_options = ["scheduled", "completed", "cancelled"]
                current_status = appt.get("status", "scheduled")
                status_idx = status_options.index(current_status) if current_status in status_options else 0
                ua_status = st.selectbox(
                    "Status",
                    options=status_options,
                    index=status_idx,
                    key="ua_other_status",
                    help="Set to 'completed' if the appointment took place.",
                )

                with st.form("update_appt_other_form"):
                    ua_notes = st.text_area(
                        "Notes",
                        value=appt.get("notes", "") or "",
                        key="ua_other_notes",
                    )

                    if ua_status == "completed":
                        st.divider()
                        st.caption("📋 Clinical details:")

                        ua_vet_name = st.text_input(
                            "Vet name *",
                            value=appt.get("vet_name", "") or "",
                            placeholder="e.g. Dr. Schmidt",
                            key="ua_other_vet_name",
                        )

                        ua_costs = st.number_input(
                            "Costs (€) *",
                            value=appt.get("cost", 0.0) or 0.0,
                            min_value=0.0,
                            step=0.5,
                            format="%.2f",
                            key="ua_other_costs",
                        )

                        ua_diagnosis = st.text_area(
                            "Diagnosis",
                            value=appt.get("diagnosis", "") or "",
                            placeholder="e.g. upper respiratory infection …",
                            key="ua_other_diagnosis",
                        )

                        ua_treatment_plan = st.text_area(
                            "Treatment plan",
                            value=appt.get("treatment_plan", "") or "",
                            placeholder="e.g. Baytril 0.2ml 2x daily for 14 days …",
                            key="ua_other_treatment_plan",
                        )

                        ua_follow_up = st.checkbox(
                            "Follow-up needed?",
                            value=appt.get("follow_up_needed", False) or False,
                            key="ua_other_follow_up",
                        )

                    ua_submitted = st.form_submit_button("💾 Update appointment", use_container_width=True)

                if ua_submitted:
                    update_data = {"status": ua_status}
                    if ua_notes.strip():
                        update_data["notes"] = ua_notes.strip()

                    if ua_status == "completed":
                        if not ua_vet_name.strip() or not ua_costs:
                            if not ua_vet_name.strip():
                                st.warning("Please add vet's name!")
                            if not ua_costs:
                                st.warning("Please add costs!")
                            st.stop()
                        update_data["vet_name"] = ua_vet_name.strip()
                        update_data["cost"] = ua_costs
                        if ua_diagnosis.strip():
                            update_data["diagnosis"] = ua_diagnosis.strip()
                        if ua_treatment_plan.strip():
                            update_data["treatment_plan"] = ua_treatment_plan.strip()
                        update_data["follow_up_needed"] = ua_follow_up

                    try:
                        update_appointment(URL_BASE, appt['id'], update_data)
                        st.success("Appointment updated. ✅")
                    except Exception as e:
                        st.error(f"Update failed: {e}")

elif menu == "Treatments":
    if not living_rats:
        st.info("No living rats found. Please add some first in the Mischief Manager.")
    else:
        st.subheader("Treatments")
        treatment_action = st.radio('What do you want to do?', ['add new treatment', 'update existing treatment'], horizontal=True, label_visibility="collapsed", key="treatment_action")

        if treatment_action == "add new treatment":

            with st.form("add_treatment_form"):
                t_rat = st.selectbox(
                    "Rat *",
                    options=["Select..."] + list(rat_options.keys()),
                    index=0,
                    key="appt_rat",
                )

                t_name = st.text_input("Treatment name *", placeholder="e.g. Baytril, Metacam, Ivermectin …", key="treatment_name")

                c1, c2 = st.columns(2)
                with c1:
                    t_start = st.date_input(
                        "Start date *",
                        value=date.today(),
                        min_value=date(2018, 1, 1),
                        max_value=date.today(),
                        key="treatment_start",
                    )
                with c2:
                    t_end = st.date_input(
                        "End date",
                        value=None,
                        min_value=date(2018, 1, 1),
                        key="treatment_end",
                    )

                c3, c4 = st.columns(2)
                with c3:
                    t_dosage = st.text_input("Dosage *", placeholder="e.g. 0.2 ml twice daily", key="treatment_dosage")
                with c4:
                    t_frequency = st.selectbox(
                        "Frequency *",
                        options=["", "once daily", "twice daily", "every 12h", "every 8h", "weekly", "as needed", "other (see notes)"],
                        index=0,
                        key="treatment_freq",
                    )

                t_notes = st.text_area("Notes", placeholder="Side effects, observations …", key="treatment_notes")

                t_submitted = st.form_submit_button("💊 Save treatment", use_container_width=True)

                if t_submitted:
                    if not t_rat or not t_name or not t_start or not t_dosage or not t_frequency or not t_name.strip() or (t_frequency == "other (see notes)" and not t_notes):
                        if not t_rat or not t_name.strip():
                            st.error("Please select a rat.")
                        if not t_name:
                            st.error("Please enter treatment/drug name.")
                        if not t_dosage:
                            st.error("Please enter dosage.")
                        if not t_frequency:
                            st.error("Please enter frequncy.")
                        if not t_start:
                            st.error("Please enter start date.")
                        if t_frequency == "other (see notes)" and not t_notes:
                            st.error("Please add medication frequency notes!")
                    else:
                        rat = rat_options[t_rat]
                        data = {
                            "name": t_name.strip(),
                            "start_date": t_start.isoformat(),
                            "medication_name": t_name,
                            "dosage": t_dosage,
                            "frequency": t_frequency,
                        }
                        if t_end:
                            data["end_date"] = t_end.isoformat()
                        if t_notes.strip():
                            data["notes"] = t_notes.strip()

                        try:
                            add_treatment(URL_BASE, rat['id'], data)
                            st.success(f"Treatment added for {rat['name']}.")
                        except Exception as e:
                            st.error(e)
        else:
            u_rat = st.selectbox(
                "Select Rat",
                options=["Select..."] + list(rat_options.keys()),
                index=0,
                key="update_treatment_rat",
            )
            if u_rat == "Select...":
                st.info("Select a rat to update treatments.")
                st.stop()

            # Fetch treatments for selected rat
            try:
                treatments = get_active_treatments_of_rat(URL_BASE, rat_options[u_rat].get('id'))
            except Exception as e:
                st.error(f"Could not load treatments: {e}")
                st.stop()
           
            if not treatments:
                st.info("No treatments found for this rat.")
                st.stop()

            treatment_map = {f"{t['medication_name']} ({t['start_date']})": t for t in treatments}
            u_treatment_key = st.selectbox(
                "Active Treatments:",
                options=["Select..."] + list(treatment_map.keys()),
                index=0,
                key="update_treatment_select",
            )
            if u_treatment_key == "Select...":
                st.info("Select a treatment to update.")
                st.stop()

            with st.form("update_treatment_form"):

                treatment = treatment_map[u_treatment_key]

                u_end_date = st.date_input(
                    "End date",
                    value=date.fromisoformat(treatment["end_date"]) if treatment.get("end_date") else None,
                    min_value=date(2018, 1, 1),
                    key="update_treatment_end",
                )

                u_notes = st.text_area(
                    "Notes",
                    value=treatment.get("notes", ""),
                    placeholder="Side effects, observations …",
                    key="update_treatment_notes"
                )

                u_submitted = st.form_submit_button("Update treatment", use_container_width=True)

                if u_submitted:
                    update_data = {}
                    if u_end_date:
                        update_data["end_date"] = u_end_date.isoformat()
                    if u_notes:
                        update_data["notes"] = u_notes.strip()
                    st.write(update_data)
                    try:
                        update_treatment(URL_BASE, treatment['id'], update_data)
                        st.success("Treatment updated.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Update failed: {e}")

