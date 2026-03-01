import streamlit as st

pg = st.navigation({
    "Overview": [
        st.Page("pages/dashboard.py", title="Dashoard of Mischief", icon="🏴‍☠️"),
        st.Page("pages/happenings.py", title="What happened last?", icon="📋"),
        st.Page("pages/rats.py", title="Mischief of Chaos", icon="🐀"),
        st.Page("pages/health.py", title="Health Monitor", icon="🧬"),
    ],
    "Control Panel": [
        st.Page("pages/cp_mischief.py", title="Master of Mischief", icon="⚙"),
        st.Page("pages/cp_organization.py", title="Project Planing for Mischief", icon="📗"),
    ]
})






#[dashboard, happenings,  rats, health]

st.set_page_config(
    page_title="Rat Track",
    page_icon="💾",
    layout="wide"
)

pg.run()