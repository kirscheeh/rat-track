import streamlit as st
import requests
import pandas as pd
from datetime import datetime, date
from PIL import Image
from pathlib import Path

from utils.common import (
    URL_BASE,
    get_rats,
    get_happening_overview,
    get_rats_needing_weighing,
    get_active_treatments,
    get_upcoming_appointments,
    get_latest_weight,
    make_diashow,
    get_rat_name_by_id,
    get_total_costs,
    get_yearly_cost,
    get_all_appointments
)

st.title("🏠 Dashboard")

# ── Row 1: Metrics ─────────────────────────────────────────

try:
    alive_rats = get_rats(URL_BASE, "alive") or []
    dead_rats = get_rats(URL_BASE, "dead") or []
except requests.exceptions.RequestException:
    st.error("Can't communicate with backend. Is it active?")
    st.stop()

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("🐀 Active Rats", len(alive_rats))
with col2:
    st.metric("🌈 Passed Rats", len(dead_rats))
with col3:
    try:
        active_treatments = get_active_treatments()
        st.metric("💊 Active Treatments", len(active_treatments))
    except Exception:
        st.metric("💊 Active Treatments", "–")
        active_treatments = []
with col4:
    try:
        upcoming = get_upcoming_appointments()
        num_total_appts = len(get_all_appointments())
        st.metric("🩺 Upcoming Appointments", len(upcoming), delta_color="off", delta=f"All Appointments: {num_total_appts}")
    except Exception:
        st.metric("🩺 Upcoming Appointments", "–")
        upcoming = []

with col5:
    try:
        costs_total = get_total_costs()
        year_costs = get_yearly_cost(year:=date.today().year)
        st.metric("💸 Total Vet Costs:", f"{costs_total:.2f} €", delta_color="off", delta=f"{year}: {year_costs:.2f} €")
    except Exception:
        st.metric("💸 Upcoming Costs", "–")
        upcoming = []

st.divider()

left, right = st.columns([2, 1])

with left:
    # image drop zone
    uploaded_file = st.file_uploader("Add pictures to the diashow. Make them square for best results.",type=["jpg", "jpeg"],accept_multiple_files=False)

    if uploaded_file is not None:
        # Optional: sanitize filename to avoid path traversal
        safe_name = Path(uploaded_file.name).name
        save_path = Path("/images/uploaded/") / safe_name

        save_path.write_bytes(uploaded_file.getbuffer())

        st.success(f"Saved to `{save_path}`")
        #st.image(uploaded_file, caption=safe_name, use_container_width=True)

    st.subheader("💊 Active Treatments")
    if active_treatments:
        for t in active_treatments:
            with st.container(border=True):
                c1, c2 = st.columns([2, 1])
                with c1:
                    st.markdown(f"**{get_rat_name_by_id(t['rat_id'])}: {t['medication_name']}**")
                    st.caption(f"💉 {t['dosage']} · 🔁 {t['frequency']}")
                    if t.get("notes"):
                        st.caption(f"📝 {t['notes']}")
                with c2:
                    start = datetime.strptime(t["start_date"], "%Y-%m-%d").strftime("%d.%m.%Y")
                    if t.get("end_date"):
                        end = datetime.strptime(t["end_date"], "%Y-%m-%d").strftime("%d.%m.%Y")
                        st.caption(f"📅 {start} → {end}")
                    else:
                        st.caption(f"📅 {start} → ongoing")
    else:
        st.info("No active treatments 🎉")

    st.subheader("🩺 Upcoming Vet Appointments")
    if upcoming:
        for appt in upcoming[:5]:
            appt_date_obj = datetime.fromisoformat(appt["appt_date"])
            appt_date = appt_date_obj.strftime("%d.%m.%Y")
            days_until = (appt_date_obj.date() - date.today()).days

            if days_until == 0:
                badge = "🔴 Today"
            elif days_until == 1:
                badge = "🟠 Tomorrow"
            elif days_until <= 7:
                badge = f"🟡 In {days_until} days"
            else:
                badge = f"🟢 In {days_until} days"

            with st.container(border=True):
                st.markdown(f"**{appt_date}** — {badge}")
                st.caption(f"📝 {appt.get('reason', 'No reason given')}")
    else:
        st.info("No upcoming appointments 🎉")

with right:
    make_diashow()

st.divider()

left2, right2 = st.columns(2)

with left2:
    st.subheader("⚖️ Weigh-in Reminders")
    rats_to_weigh = get_rats_needing_weighing(alive_rats)
    strg_to_print = ""
    if rats_to_weigh:
        for name, last in rats_to_weigh:
            strg_to_print += f"- **{name}** — last weighed: {last}\n"
        st.warning(strg_to_print)
    else:
        st.success("All rats are up to date! ✅")

with right2:
    st.subheader("📅 Calendar")
    if upcoming or len(rats_to_weigh) >= 1:
        cal_data = []
        for appt in upcoming:
            cal_data.append({
                "Date": datetime.fromisoformat(appt["appt_date"]).date(),
                "Event": f"🩺 {appt.get('reason', 'Vet appointment')}",
            })
        for t in active_treatments:
            if t.get("end_date"):
                cal_data.append({
                    "Date": datetime.strptime(t["end_date"], "%Y-%m-%d").date(),
                    "Event": f"💊 {t['medication_name']} ends",
                })

        for rat in alive_rats:
            last_weigh = get_latest_weight(URL_BASE, rat['id'])
            if last_weigh:
                try:
                    last_weigh_date = datetime.fromisoformat(last_weigh['weighed_at']).date()
                    next_weigh_date = last_weigh_date + pd.Timedelta(days=7)
                    cal_data.append({
                        "Date": next_weigh_date,
                        "Event": f"⚖️ {rat['name']} weigh-in"
                    })
                except Exception:
                    pass

        if cal_data:
            cal_df = pd.DataFrame(cal_data).sort_values("Date")
            st.dataframe(cal_df, use_container_width=True, hide_index=True)
        else:
            st.info("Nothing scheduled")
    else:
        st.info("Nothing scheduled")

st.divider()

st.subheader("📝 Recent Happenings")

try:
    happenings = get_happening_overview(URL_BASE)
except Exception:
    happenings = []

grouped_happenings = {}
for h in happenings:
    key = (h.get("written_at", ""), h.get("note", ""))
    if key not in grouped_happenings:
        grouped_happenings[key] = {
            "written_at": h.get("written_at", ""),
            "note": h.get("note", ""),
            "rat_names": []
        }
    grouped_happenings[key]["rat_names"].append(h.get("rat_name", "Unknown"))

grouped_happenings_list = list(grouped_happenings.values())

if grouped_happenings_list:
    st.markdown("""
        <style>
            .happenings-scroll {
                display: flex;
                overflow-x: auto;
                gap: 1rem;
                padding: 1rem 0;
                scroll-snap-type: x mandatory;
            }
            .happening-card {
                min-width: 250px;
                max-width: 280px;
                background: rgba(194, 255, 220, 0.35);
                border-left: 5px solid #C2FFDC;
                border-radius: 10px;
                padding: 1rem;
                scroll-snap-align: start;
                flex-shrink: 0;
            }
            .happening-card .date {
                font-weight: bold;
                color: #b392f0;
                margin-bottom: 0.5rem;
            }
            .happening-card .rat {
                font-weight: bold;
                color: #f97316;
                font-size: 0.85rem;
            }
            .happening-card .note {
                font-size: 0.9rem;
                color: #fff;
                margin-top: 0.5rem;
            }
        </style>
    """, unsafe_allow_html=True)

    cards_html = '<div class="happenings-scroll">'
    for h in grouped_happenings_list[:15]:
        rat_label = " & ".join(h["rat_names"])
        cards_html += (
            f'<div class="happening-card">'
            f'<div class="date">{h["written_at"]}</div>'
            f'<div class="rat">🐀 {rat_label}</div>'
            f'<div class="note">{h["note"]}</div>'
            f'</div>'
        )
    cards_html += '</div>'

    st.markdown(cards_html, unsafe_allow_html=True)
else:
    st.info("No happenings recorded yet.")