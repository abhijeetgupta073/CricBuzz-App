"""Live Matches page – select match from dropdown, see live score & full scorecard."""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.theme import inject_css, LOGO_HTML
from utils.api_helper import get_live_matches, get_recent_matches, get_upcoming_matches, get_match_scorecard
from utils.parsers import parse_matches_response, parse_match_score, parse_scorecard

st.set_page_config(page_title="Live Matches – Cricbuzz LiveStats", page_icon="📡", layout="wide")
inject_css()

st.markdown(LOGO_HTML, unsafe_allow_html=True)
st.markdown(
    "<div class='section-heading'>📡 Cricbuzz Live Match Dashboard "
    "<span class='live-badge'>LIVE</span></div>",
    unsafe_allow_html=True,
)

# ── Source selector ───────────────────────────────────────────────────────────
src_col, ref_col = st.columns([3, 1])
with src_col:
    source = st.radio(
        "Match feed",
        ["🔴 Live", "🕐 Recent", "📅 Upcoming"],
        horizontal=True,
        label_visibility="collapsed",
    )
with ref_col:
    if st.button("🔄 Refresh"):
        st.cache_data.clear()
        st.rerun()


@st.cache_data(ttl=60, show_spinner=False)
def _fetch(source_label):
    if source_label.startswith("🔴"):
        return get_live_matches()
    elif source_label.startswith("🕐"):
        return get_recent_matches()
    else:
        return get_upcoming_matches()


with st.spinner("Fetching matches…"):
    raw_data, err = _fetch(source)

if err:
    st.error(f"⚠️ {err}")
    st.info(
        "Add your **RapidAPI key** to `.streamlit/secrets.toml` to load live data. "
        "Get a free key at [rapidapi.com](https://rapidapi.com) → search *Cricbuzz Cricket*."
    )
    st.stop()

matches = parse_matches_response(raw_data)

if not matches:
    st.warning(f"No {source.split(' ')[1].lower()} matches found right now.")
    st.stop()

st.markdown("##### 🎯 Select a Match")
labels = [m["label"] for m in matches]
selected_label = st.selectbox("Available Matches:", labels, label_visibility="visible")
selected = next(m for m in matches if m["label"] == selected_label)

st.markdown("---")

# ── Match Details ────────────────────────────────────────────────────────────
st.markdown(f"### 🏏 {selected['team1']} vs {selected['team2']}")

dcol1, dcol2 = st.columns([2, 1])
with dcol1:
    st.markdown(f"📋 **Match:** {selected['match_desc']}")
    st.markdown(f"🏆 **Format:** {selected['match_format']}")
    st.markdown(f"🏟️ **Venue:** {selected['venue_ground']}")
    st.markdown(f"📍 **City:** {selected['venue_city']}")
    st.markdown(f"🚩 **Status:** {selected['status']}")
    st.markdown(f"⏱️ **State:** {selected['state']}")
with dcol2:
    st.markdown(
        f"""<div class="card card-purple">
            <div style="font-size:.8rem;color:#64748b;">Series</div>
            <div style="font-weight:700;color:#7c3aed;font-size:1.05rem;">{selected['series_name']}</div>
        </div>""",
        unsafe_allow_html=True,
    )

# ── Current Score ────────────────────────────────────────────────────────────
st.markdown("##### 📊 Current Score")
score = parse_match_score(selected["raw"])

scol1, scol2 = st.columns(2)
for col, team_data in zip([scol1, scol2], [score["team1"], score["team2"]]):
    if team_data["innings"]:
        inn_html = ""
        for i, inn in enumerate(team_data["innings"], 1):
            inn_html += (
                f"<div style='margin-top:.25rem;'>Innings {i}: "
                f"<span class='score-runs' style='font-weight:700;'>{inn['runs']}/{inn['wickets']}</span> "
                f"<span class='score-overs'>({inn['overs']} overs)</span></div>"
            )
        col.markdown(
            f"""<div class="card card-accent">
                <div style="font-weight:700;font-family:'Rajdhani',sans-serif;font-size:1.1rem;">{team_data['name']}</div>
                {inn_html}
            </div>""",
            unsafe_allow_html=True,
        )
    else:
        col.markdown(
            f"""<div class="card">
                <div style="font-weight:700;font-family:'Rajdhani',sans-serif;font-size:1.1rem;">{team_data['name']}</div>
                <div style="color:#64748b;margin-top:.25rem;">No score information available yet.</div>
            </div>""",
            unsafe_allow_html=True,
        )

# ── Detailed Scorecard ───────────────────────────────────────────────────────
st.markdown("---")
st.markdown("##### 📋 Detailed Scorecard")

if selected["match_id"]:
    if st.button("🚀 Load Full Scorecard"):
        with st.spinner("Loading full scorecard…"):
            sc_data, sc_err = get_match_scorecard(selected["match_id"])

        if sc_err:
            st.error(f"Could not load scorecard: {sc_err}")
        else:
            innings = parse_scorecard(sc_data)
            if not innings:
                st.info("Scorecard not available for this match yet.")
            else:
                import pandas as pd

                for inn in innings:
                    st.markdown(
                        f"#### 🏏 Innings {inn['innings_number']}: "
                        f"<span style='color:#00d4ff;'>{inn['batting_team']}</span>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"**Bowling:** {inn['bowling_team']}")

                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Score", f"{inn['score']}/{inn['wickets']}")
                    m2.metric("Overs", inn["overs"])
                    m3.metric("Run Rate", inn["run_rate"])
                    m4.metric("Extras", inn["extras"])

                    if inn["batsmen"]:
                        st.markdown("**🏏 Batting Scorecard**")
                        bat_df = pd.DataFrame(inn["batsmen"])
                        bat_df.columns = ["Batsman", "Runs", "Balls", "4s", "6s", "Strike Rate", "Status"]
                        st.dataframe(bat_df, use_container_width=True, hide_index=True)

                    if inn["bowlers"]:
                        st.markdown("**🎯 Bowling Figures**")
                        bowl_df = pd.DataFrame(inn["bowlers"])
                        bowl_df.columns = ["Bowler", "Overs", "Maidens", "Runs", "Wickets", "Economy"]
                        st.dataframe(bowl_df, use_container_width=True, hide_index=True)

                    st.markdown("---")
else:
    st.info("No match ID available for this entry — cannot load detailed scorecard.")
