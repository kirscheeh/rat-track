import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import os
from datetime import datetime

# Konfiguration
API_BASE_URL = os.getenv("API_URL", "http://api:180")

st.set_page_config(page_title="Rat Tracker Pro 🐀", layout="wide")

# --- HILFSFUNKTIONEN ---
def fetch_data(endpoint):
    try:
        response = requests.get(f"{API_BASE_URL}/{endpoint}")
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"Verbindung zur API fehlgeschlagen: {e}")
        return []

# --- DATEN LADEN ---
all_rats = fetch_data("rats")

# --- SIDEBAR NAVIGATION ---
st.sidebar.title("🐀 Rat Tracker")
main_mode = st.sidebar.selectbox("Hauptbereich wählen:", ["🏠 Bewohner des Chaos", "📊 Gesamt-Statistiken"])

# --- MODUS 1: GESAMT-STATISTIKEN ---
if main_mode == "📊 Gesamt-Statistiken":
    st.title("Gesamtübersicht & Analyse")
    
    show_all_stats = st.toggle("Auch verstorbene Ratten einbeziehen", value=False)
    stats_rats = all_rats if show_all_stats else [r for r in all_rats if r['deathday'] is None]

    if not stats_rats:
        st.info("Noch keine Daten für die Statistiken verfügbar.")
    else:
        tab_costs, tab_weights_all = st.tabs(["💰 Tierarztkosten", "⚖️ Gewichtsvergleich"])

        with tab_costs:
            all_appts = []
            for r in stats_rats:
                for a in r.get('appointments', []):
                    a_copy = a.copy()
                    a_copy['rat_name'] = r['name']
                    all_appts.append(a_copy)
            
            if all_appts:
                df_appts = pd.DataFrame(all_appts)
                df_appts['appt_date'] = pd.to_datetime(df_appts['appt_date'])
                fig_costs = px.bar(
                    df_appts, x='appt_date', y='cost', color='rat_name',
                    title="Kostenverteilung über die Zeit",
                    labels={'cost': 'Euro (€)', 'appt_date': 'Datum', 'rat_name': 'Ratte'},
                    barmode='stack', template="plotly_white"
                )
                fig_costs.update_xaxes(rangeslider_visible=True)
                st.plotly_chart(fig_costs, use_container_width=True)
                st.metric("Gesamtausgaben", f"{df_appts['cost'].sum():.2f} €")
            else:
                st.info("Keine Kostendaten vorhanden.")

        with tab_weights_all:
            all_weights = []
            for r in stats_rats:
                for w in r.get('weights', []):
                    w_copy = w.copy()
                    w_copy['rat_name'] = r['name']
                    all_weights.append(w_copy)
            
            if all_weights:
                df_all_w = pd.DataFrame(all_weights)
                df_all_w['weighed_at'] = pd.to_datetime(df_all_w['weighed_at'])
                df_all_w = df_all_w.sort_values('weighed_at')
                # Hier ist der schöne Multi-Plot wieder
                fig_all_w = px.line(
                    df_all_w, x='weighed_at', y='weight_g', color='rat_name',
                    title="Gewichtsvergleich (alle)", line_shape="spline", markers=True,
                    template="plotly_white"
                )
                fig_all_w.update_xaxes(rangeslider_visible=True)
                st.plotly_chart(fig_all_w, use_container_width=True)
            else:
                st.info("Keine Gewichtsdaten vorhanden.")

# --- MODUS 2: EINZEL-PROFILE ---
else:
    st.sidebar.divider()
    view_submode = st.sidebar.radio("Filter:", ["Aktuelles Mischief", "Regenbogenbrücke"])
    
    if view_submode == "Aktuelles Mischief":
        display_rats = [r for r in all_rats if r['deathday'] is None]
        st.title("🏠 Aktuelle Bewohner")
    else:
        display_rats = [r for r in all_rats if r['deathday'] is not None]
        st.title("🌈 Regenbogenbrücke")

    if not display_rats:
        st.info("Keine Ratten gefunden.")
    else:
        rat_names = [r['name'] for r in display_rats]
        tabs = st.tabs(rat_names)

        for i, tab in enumerate(tabs):
            with tab:
                rat = display_rats[i]
                today = datetime.now().date()
                col1, col2 = st.columns([1, 2])

                with col1:
                    st.subheader("📋 Steckbrief")
                    st.write(f"**Name:** {rat['name']} ({rat['sex']})")
                    st.write(f"**Geburtstag:** {rat['birthday']}")
                    st.write(f"**Farbe:** {rat['color'] or 'N/A'}")
                    
                    bday = datetime.strptime(rat['birthday'], "%Y-%m-%d").date()
                    if rat['deathday']:
                        dday = datetime.strptime(rat['deathday'], "%Y-%m-%d").date()
                        delta = dday - bday
                        st.write(f"**Todestag:** {rat['deathday']}")
                    else:
                        delta = today - bday
                    
                    st.write(f"**Alter:** {delta.days // 365} J, {(delta.days % 365) // 30} M")

                    st.divider()
                    st.write("**💊 Medikamente**")
                    active_t = []
                    for t in rat.get('treatments', []):
                        s = datetime.strptime(t['from_date'], "%Y-%m-%d").date()
                        e = datetime.strptime(t['until_date'], "%Y-%m-%d").date()
                        if s <= today <= e: active_t.append(t)
                    
                    if active_t:
                        for treat in active_t:
                            st.error(f"{treat['name']}: {treat['how_often']}\n\n vom {treat['from_date']} bis {treat['until_date']}\n\n Notiz: {treat['notes']}")
                    else:
                        st.success("Keine Meds fällig.")

                    with st.expander("📝 Stammdaten & Meds"):
                        with st.form(f"f_t_{rat['id']}"):
                            t_n = st.text_input("Medikament")
                            t_f = st.date_input("Start")
                            t_u = st.date_input("Ende")
                            t_o = st.text_input("Dosis")
                            if st.form_submit_button("Medikament Speichern"):
                                requests.post(f"{API_BASE_URL}/treatments/by-name/{rat['name']}", 
                                              json={"name":t_n, "from_date":str(t_f), "until_date":str(t_u), "how_often":t_o})
                                st.rerun()

                with col2:
                    st.subheader("📈 Gewicht")
                    if rat.get('weights'):
                        df_sw = pd.DataFrame(rat['weights'])
                        df_sw['weighed_at'] = pd.to_datetime(df_sw['weighed_at'])
                        df_sw = df_sw.sort_values('weighed_at')
                        # Einzelplot wieder mit Spline und Markern
                        fig_single = px.line(
                            df_sw, x='weighed_at', y='weight_g', markers=True, 
                            line_shape="spline", template="plotly_white"
                        )
                        fig_single.update_xaxes(rangeslider_visible=True)
                        st.plotly_chart(fig_single, use_container_width=True)
                    
                    with st.expander("⚖️ Wiegen"):
                        with st.form(f"f_w_{rat['id']}"):
                            w_v = st.number_input("Gewicht in Gramm", min_value=0)
                            w_d = st.date_input("Wiegedatum", value=today)
                            if st.form_submit_button("Gewicht speichern"):
                                requests.post(f"{API_BASE_URL}/weights/by-name/{rat['name']}", 
                                              json={"weight_g": w_v, "weighed_at": str(w_d)})
                                st.rerun()

                    st.divider()
                    st.subheader("🩺 Tierarzt")
                    if rat.get('appointments'):
                        df_app = pd.DataFrame(rat['appointments'])
                        st.dataframe(df_app[['appt_date','reason','cost','notes']], use_container_width=True)
                        st.metric("Gesamtkosten", f"{sum(a['cost'] for a in rat['appointments']):.2f} €")
                    
                    with st.expander("➕ Termin eintragen"):
                        with st.form(f"f_a_{rat['id']}"):
                            a_d = st.date_input("Datum", value=today)
                            a_r = st.text_input("Grund")
                            a_c = st.number_input("Kosten", min_value=0.0)
                            if st.form_submit_button("Termin speichern"):
                                requests.post(f"{API_BASE_URL}/appointments/by-name/{rat['name']}", 
                                              json={"appt_date": str(a_d), "reason": a_r, "cost": a_c})
                                st.rerun()