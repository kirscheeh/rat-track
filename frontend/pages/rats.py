import streamlit as st 

from utils.common import get_rats, rat_profile

URL_BASE="http://localhost:9103"

opt = ["🏠 Active Members of the Chaos", "🌈 Rainbow Bridge Embassadors"]
st.title("Mischief")

view_mode = st.sidebar.radio(
    "Who do you want to see?",
    opt
)

if view_mode == opt[0]:
    displayed_rats = get_rats(URL_BASE, 'alive')
else:
    displayed_rats = get_rats(URL_BASE, 'dead')

if not displayed_rats:
    st.info("No rats found!")
else:
    rat_names = [rat.get('name') for rat in displayed_rats]
    tabs = st.tabs(rat_names)

    for i, tab in enumerate(tabs):
        with tab:
            rat_profile(displayed_rats[i])
