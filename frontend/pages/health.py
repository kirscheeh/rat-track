import streamlit as st 

main_mode = st.sidebar.radio(
    "Chose:",
    ["⚖ Weight History", "💉 Treatments", "🩺 Vet Appointments"]
)

#if main_mode == ""