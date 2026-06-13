"""CRUD Operations page – Create, Read, Update, Delete player records."""

import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.theme import inject_css, LOGO_HTML
from utils.db_connection import execute_query, execute_write, init_database

st.set_page_config(page_title="CRUD Operations – Cricbuzz LiveStats", page_icon="⚙️", layout="wide")
inject_css()
init_database()

st.markdown(LOGO_HTML, unsafe_allow_html=True)
st.markdown('<div class="section-heading">⚙️ CRUD Operations</div>', unsafe_allow_html=True)
st.markdown("##### 📝 Create, Read, Update, Delete Player Records")

operation = st.selectbox(
    "Choose an operation:",
    ["Read (View Players)", "Create (Add Player)", "Update (Edit Player)", "Delete (Remove Player)"],
)


def _success(msg):
    st.markdown(f"<div class='pill-success'>✅ {msg}</div><br>", unsafe_allow_html=True)

def _error(msg):
    st.markdown(f"<div class='pill-error'>❌ {msg}</div><br>", unsafe_allow_html=True)


# We use the existing `player_stats` aggregate (runs, matches, average) joined
# with players, presenting a simplified "career summary" record per player —
# matching the simple Player Name / Runs / Matches / Average UI from the demo.

def _get_player_summary_rows():
    rows, _ = execute_query("""
        SELECT p.player_id, p.full_name,
               COALESCE(SUM(ps.runs_scored), 0) AS total_runs,
               COUNT(DISTINCT ps.match_id) AS total_matches,
               ROUND(AVG(ps.runs_scored), 2) AS batting_avg
        FROM players p
        LEFT JOIN player_stats ps ON p.player_id = ps.player_id
        GROUP BY p.player_id, p.full_name
        ORDER BY p.full_name
    """)
    return rows


# ── READ ──────────────────────────────────────────────────────────────────────
if operation == "Read (View Players)":
    st.markdown("##### 📖 All Players")
    rows = _get_player_summary_rows()
    if rows:
        df = pd.DataFrame(rows)
        df.columns = ["Player ID", "Player Name", "Runs", "Matches", "Average"]
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.markdown(
            f"<div class='pill-success'>📊 {len(rows)} players in database</div>",
            unsafe_allow_html=True,
        )
    else:
        st.info("No players found.")


# ── CREATE ────────────────────────────────────────────────────────────────────
elif operation == "Create (Add Player)":
    st.markdown("##### ➕ Add New Player")

    team_rows, _ = execute_query("SELECT team_id, team_name FROM teams ORDER BY team_name")
    team_map = {r["team_name"]: r["team_id"] for r in team_rows}

    col1, col2 = st.columns(2)
    with col1:
        player_name = st.text_input("Player Name", placeholder="e.g. Vinodhini")
        matches = st.number_input("Matches", min_value=0, value=0, step=1)
    with col2:
        runs = st.number_input("Runs", min_value=0, value=0, step=1)
        average = st.number_input("Average", min_value=0.0, value=0.0, step=0.01, format="%.2f")

    col3, col4 = st.columns(2)
    with col3:
        team_choice = st.selectbox("Team", list(team_map.keys()) if team_map else ["—"])
    with col4:
        role = st.selectbox("Playing Role", ["Batsman", "Bowler", "All-rounder", "Wicket-keeper"])

    if st.button("➕ Add Player", use_container_width=False):
        if not player_name.strip():
            _error("Player name is required.")
        else:
            # 1. Insert into players table
            ok, err = execute_write(
                "INSERT INTO players (full_name, team_id, playing_role, batting_style) VALUES (?,?,?,?)",
                (player_name.strip(), team_map.get(team_choice), role, "Right-handed"),
            )
            if not ok:
                _error(f"DB Error: {err}")
            else:
                # 2. Insert a single summary player_stats row reflecting runs/matches/average
                new_id_rows, _ = execute_query(
                    "SELECT player_id FROM players WHERE full_name=? ORDER BY player_id DESC LIMIT 1",
                    (player_name.strip(),),
                )
                if new_id_rows:
                    pid = new_id_rows[0]["player_id"]
                    # distribute runs across `matches` sample innings for the summary to work
                    if matches > 0:
                        per_match_runs = round(runs / matches, 2)
                        for i in range(int(matches)):
                            execute_write(
                                """INSERT INTO player_stats
                                   (player_id, match_id, match_format, innings_number, runs_scored, balls_faced, strike_rate)
                                   VALUES (?,?,?,?,?,?,?)""",
                                (pid, 1, "ODI", 1, per_match_runs, max(int(per_match_runs), 1), 100.0),
                            )
                _success(f"Player '{player_name}' added successfully!")
                st.rerun()


# ── UPDATE ────────────────────────────────────────────────────────────────────
elif operation == "Update (Edit Player)":
    st.markdown("##### ✏️ Update Player")

    rows = _get_player_summary_rows()
    if not rows:
        st.info("No players to update.")
    else:
        player_map = {f"{r['player_id']} – {r['full_name']}": r for r in rows}
        selected_label = st.selectbox("Select Player", list(player_map.keys()))
        sel = player_map[selected_label]

        col1, col2 = st.columns(2)
        with col1:
            new_name = st.text_input("Player Name", value=sel["full_name"])
            new_matches = st.number_input("Matches", min_value=0, value=int(sel["total_matches"] or 0), step=1)
        with col2:
            new_runs = st.number_input("Runs", min_value=0, value=int(sel["total_runs"] or 0), step=1)
            new_avg = st.number_input("Average", min_value=0.0,
                                       value=float(sel["batting_avg"] or 0.0), step=0.01, format="%.2f")

        if st.button("💾 Update Player"):
            ok, err = execute_write(
                "UPDATE players SET full_name=? WHERE player_id=?",
                (new_name.strip(), sel["player_id"]),
            )
            if ok:
                # Update the player's stats: replace with a single row reflecting new totals
                execute_write("DELETE FROM player_stats WHERE player_id=?", (sel["player_id"],))
                if new_matches > 0:
                    per_match_runs = round(new_runs / new_matches, 2)
                    for i in range(int(new_matches)):
                        execute_write(
                            """INSERT INTO player_stats
                               (player_id, match_id, match_format, innings_number, runs_scored, balls_faced, strike_rate)
                               VALUES (?,?,?,?,?,?,?)""",
                            (sel["player_id"], 1, "ODI", 1, per_match_runs, max(int(per_match_runs), 1), 100.0),
                        )
                _success(f"Player '{new_name}' updated successfully!")
                st.rerun()
            else:
                _error(f"DB Error: {err}")


# ── DELETE ────────────────────────────────────────────────────────────────────
elif operation == "Delete (Remove Player)":
    st.markdown("##### 🗑️ Delete Player")

    rows = _get_player_summary_rows()
    if not rows:
        st.info("No players to delete.")
    else:
        player_map = {f"{r['player_id']} – {r['full_name']}": r["player_id"] for r in rows}
        selected_label = st.selectbox("Select Player to Delete", list(player_map.keys()))
        sel_id = player_map[selected_label]

        st.warning(f"⚠️ This will permanently delete **{selected_label}** and all related stats.")

        if st.button("🗑️ Delete Player", type="primary"):
            execute_write("DELETE FROM player_stats WHERE player_id=?", (sel_id,))
            ok, err = execute_write("DELETE FROM players WHERE player_id=?", (sel_id,))
            if ok:
                _success("Player deleted successfully!")
                st.rerun()
            else:
                _error(f"DB Error: {err}")
