import streamlit as st 
import plotly.express as px
import pandas as pd

from utils.common import get_rats, URL_BASE, get_appointment_history, get_weight_history, get_treatment_history, get_rats_needing_weighing
import datetime

opt = ["⚖ Weight History", "💉 Treatments", "🩺 Vet Appointments"]
main_mode = st.sidebar.radio(
    "What do you want to see?",
    opt
)

if main_mode == opt[0]:
    st.title("Weight History of the 'Ton") # too much bridgerton influence
    show_all_stats = st.toggle("Also show dead rat data", value=False)

    stats_rats = get_rats(URL_BASE, 'all') if show_all_stats else get_rats(URL_BASE, 'alive')
    
    if not stats_rats:
        st.info("No rats yet.")

    rats_to_weigh = get_rats_needing_weighing(stats_rats)

    if rats_to_weigh:
        resp = ""
        for name, days in rats_to_weigh:
            resp += f"- {name} (last weighed: {days} days ago)\n"
        st.warning(f"The following rats need to be weighed:\n\n{resp}")

    weight_data = []
    for rat in stats_rats:
        rat_weights = get_weight_history(URL_BASE, rat.get('id'))
        for item in rat_weights:
            item_with_name = item.copy()
            item_with_name['rat_name'] = rat.get('name')
            weight_data.append(item_with_name)

    if weight_data:
        df = pd.DataFrame(weight_data)
        if not df.empty:
            df['date'] = pd.to_datetime(df['weighed_at'])
            df = df.sort_values('date')
            fig = px.line(
                df,
                x='weighed_at',
                y='weight_g',
                color='rat_name',
                markers=True,
                labels={'weighed_at': 'Date', 'weight_g': 'Weight (g)', 'rat_name': 'Rat'},
                title='Weight History by Rat',
                line_shape="spline",
                template="plotly_white"
            )
            fig.update_xaxes(rangeslider_visible=True)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No weight data available.")
    else:
        st.info("No weight data available.")
elif main_mode == opt[1]:
    st.title("Treatments")

    show_active_only = st.toggle("Show only active treatments", value=True)
    treatments = []
    alive_rats = get_rats(URL_BASE, 'alive')
    for rat in alive_rats:
        rat_treatments = get_treatment_history(URL_BASE, rat.get('id'))
        for t in rat_treatments:
            t_with_name = t.copy()
            t_with_name['rat_name'] = rat.get('name')
            treatments.append(t_with_name)

    if not treatments:
        st.info("No treatments found.")
    else:
        # Prepare data for DataFrame
        today = datetime.datetime.now().date()
        def is_active(t):
            end = t.get('end_date')
            return not end or pd.to_datetime(end).date() >= today

        treatments_data = []
        for t in treatments:
            treatments_data.append({
                "Rat Name": t.get('rat_name', 'Unknown'),
                "Medication": t.get('medication_name', 'Unknown'),
                "Dosage": t.get('dosage', ''),
                "Frequency": t.get('frequency', ''),
                "Start Date": t.get('start_date', ''),
                "End Date": t.get('end_date', ''),
                "Status": "❇️ Active" if is_active(t) else "Done"
            })

        if treatments_data:
            df = pd.DataFrame(treatments_data)
            # Sort: active first, then by start date descending
            df['Start Date'] = pd.to_datetime(df['Start Date'], errors='coerce')
            df['End Date'] = pd.to_datetime(df['End Date'], errors='coerce')
            df['Status_sort'] = df['Status'] != "❇️ Active"  # False (Active) sorts before True (Ended)
            df = df.sort_values(['Status_sort', 'Start Date'], ascending=[True, False])
            df = df.drop(columns=['Status_sort'])

            if show_active_only:
                df = df[df['Status'] == "❇️ Active"]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No treatments found.")

elif main_mode == opt[2]:
    st.title('Vet Appointments')
    appointments = []
    alive_rats = get_rats(URL_BASE, 'all')
    for rat in alive_rats:
        rat_appointments = get_appointment_history(URL_BASE, rat.get('id'))
        for app in rat_appointments:
            app_with_name = app.copy()
            app_with_name['rat_name'] = rat.get('name')
            appointments.append(app_with_name)

    if not appointments:
        st.info("No vet appointments found.")
    else:
        tab1, tab2 = st.tabs(["Costs", "History of Vet Adventures"])

        with tab1:
            cost_data = []
            for app in appointments:
                if app.get('cost') is not None and app.get('appt_date'):
                    cost_data.append({
                        'date': app.get('appt_date'),
                        'cost': app.get('cost'),
                        'rat_name': app.get('rat_name', 'Unknown')
                    })
            if cost_data:
                df = pd.DataFrame(cost_data)
                df['date'] = pd.to_datetime(df['date'])
                df = df.sort_values('date')

                # Monat extrahieren
                df['month'] = df['date'].dt.to_period('M').dt.to_timestamp()

                # Kosten auf 2 Nachkommastellen runden
                df['cost'] = pd.to_numeric(df['cost'], errors='coerce').round(2)

                # Gesamtkosten berechnen
                total_cost = df['cost'].sum()

                # Zeige Gesamtkosten an
                st.metric("Total Vet Costs", f"{total_cost:.2f} €")

                # Plot: Kosten pro Monat und Ratte (gestapelte Balken)
                fig = px.bar(
                    df,
                    x='month',
                    y='cost',
                    color='rat_name',
                    labels={'month': 'Month', 'cost': 'Cost (€)', 'rat_name': 'Rat'},
                    title='Vet Costs per Monts',
                    template="plotly_white",
                    barmode='stack'
                )
                fig.update_xaxes(dtick="M1", tickformat="%b\n%Y")
                fig.update_yaxes(tickformat=".2f")
                st.plotly_chart(fig, use_container_width=True)

            else:
                st.info("No cost data available.")

        with tab2:
            appt_data = []
            for app in appointments:
                appt_data.append({
                    "Rat Name": app.get('rat_name', 'Unknown'),
                    "Date": app.get('appt_date', ''),
                    "Reason": app.get('reason', ''),
                    "Cost (€)": app.get('cost', ''),
                    "Vet": app.get('vet_name', ''),
                    "Clinic": app.get('vet_clinic', '')
                })
            if appt_data:
                df = pd.DataFrame(appt_data)
                df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
                df = df.sort_values('Date', ascending=False)
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info("No appointment data available.")
