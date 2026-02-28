import streamlit as st


dashboard = st.Page("pages/dashboard.py", title="Dashoard of Mischief", icon="🏴‍☠️")
rats = st.Page("pages/rats.py", title="Mischief of Chaos", icon="🐀")
happenings = st.Page("pages/happenings.py", title="What happened last?", icon="📋")
health = st.Page("pages/health.py", title="Health Monitor", icon="🧬")

pg = st.navigation([dashboard, happenings,  rats, health])


st.set_page_config(
    page_title="Rat Track",
    page_icon="💾",
)


pg.run()