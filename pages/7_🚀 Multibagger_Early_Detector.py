import streamlit as st

from ui_theme import apply_theme, render_navigation, render_hero

st.set_page_config(page_title="Multibagger Early Detector", page_icon="🌱", layout="wide")
apply_theme()
render_navigation()
render_hero("🌱 MULTIBAGGER EARLY DETECTOR", "A dedicated full-NSE early-stage screening workspace")

st.info("This page is currently a placeholder in the supplied project. No multibagger detection engine or screening rules were present in the uploaded source, so no results are fabricated here.")
st.markdown("### Planned modules")
st.markdown("- NSE-wide universe and liquidity filters\n- Sales, profit and cash-flow growth screening\n- Return on capital and balance-sheet quality\n- Relative strength and price-base analysis\n- Ranked shortlist with transparent scoring")
