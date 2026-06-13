"""
🏏 Cricbuzz LiveStats – Main entry point.
Run: streamlit run app.py
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from utils.theme import inject_css, LOGO_HTML
from utils.db_connection import init_database

st.set_page_config(
    page_title="Cricbuzz LiveStats",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()
init_database()

# ── Sidebar ──────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(LOGO_HTML, unsafe_allow_html=True)
    st.markdown(
        "<div style='color:#64748b;font-size:.82rem;margin-top:-.4rem;margin-bottom:1rem;'>"
        "Real-Time Cricket Insights & SQL Analytics"
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    st.markdown(
        "<div style='color:#64748b;font-size:.8rem;'>Use the page list above ☝️ to navigate.</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown(
        "<div style='color:#334155;font-size:.75rem;text-align:center;'>"
        "GUVI × HCL Capstone Project</div>",
        unsafe_allow_html=True,
    )

# ── Main / Home content ─────────────────────────────────────────────────────────
st.markdown(LOGO_HTML, unsafe_allow_html=True)
st.markdown(
    "<p style='color:#64748b;font-size:1.05rem;margin-top:-.5rem;'>"
    "Real-Time Cricket Insights & SQL-Based Analytics Dashboard</p>",
    unsafe_allow_html=True,
)
st.markdown("---")

col1, col2, col3, col4 = st.columns(4)
tiles = [
    ("📡", "Live Matches", "Live scores, recent & upcoming matches with full scorecards.", "#00d4ff"),
    ("👤", "Player Stats", "Search any player & view career batting/bowling stats + ICC rankings.", "#fbbf24"),
    ("🔍", "SQL Analytics", "25 SQL queries from Beginner to Advanced, run live on local DB.", "#7c3aed"),
    ("⚙️", "CRUD Operations", "Create, Read, Update, Delete player records.", "#ff6b35"),
]

for col, (icon, title, desc, color) in zip([col1, col2, col3, col4], tiles):
    col.markdown(
        f"""<div class="card card-accent" style="border-left-color:{color}; min-height:160px;">
            <div style="font-size:2rem;">{icon}</div>
            <div style="font-family:'Rajdhani',sans-serif;font-size:1.25rem;font-weight:700;color:{color};">{title}</div>
            <div style="font-size:.875rem;color:#94a3b8;margin-top:.4rem;">{desc}</div>
        </div>""",
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

from utils.db_connection import execute_query
p_rows, _ = execute_query("SELECT COUNT(*) AS cnt FROM players")
m_rows, _ = execute_query("SELECT COUNT(*) AS cnt FROM matches")
p_count = p_rows[0]["cnt"] if p_rows else 0
m_count = m_rows[0]["cnt"] if m_rows else 0

left, mid, right = st.columns(3)
for col, (val, lbl) in zip(
    [left, mid, right],
    [(p_count, "Players in DB"), (m_count, "Matches in DB"), (25, "SQL Queries")],
):
    col.markdown(
        f"<div class='metric-tile'><div class='val'>{val}</div><div class='lbl'>{lbl}</div></div>",
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)




st.markdown(
    "<div style='text-align:center;color:#334155;font-size:.85rem;margin-top:2rem;'>"
    "Built with ❤️ using Python · Streamlit · SQLite · Cricbuzz RapidAPI"
    "</div>",
    unsafe_allow_html=True,
)
