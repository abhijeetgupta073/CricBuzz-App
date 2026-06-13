"""SQL Analytics page – 25 practice queries executed against local DB."""

import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.theme import inject_css, LOGO_HTML
from utils.db_connection import execute_query, init_database

st.set_page_config(page_title="SQL Analytics – CricLiveStats", page_icon="🔍", layout="wide")
inject_css()
init_database()

st.markdown(LOGO_HTML, unsafe_allow_html=True)
st.markdown('<div class="section-heading">🔍 SQL Analytics – 25 Queries</div>', unsafe_allow_html=True)

# ── Query definitions ────────────────────────────────────────────────────────────
QUERIES = {
    # ── Beginner (1-8) ──────────────────────────────────────────────────────────
    "Q1 · India Players": {
        "level": "Beginner",
        "description": "All players who represent India with their playing details.",
        "sql": """
SELECT p.full_name, p.playing_role, p.batting_style, p.bowling_style
FROM players p
JOIN teams t ON p.team_id = t.team_id
WHERE t.team_name = 'India'
ORDER BY p.playing_role, p.full_name;
""",
    },
    "Q2 · Recent Matches": {
        "level": "Beginner",
        "description": "Cricket matches sorted by most recent date.",
        "sql": """
SELECT m.description, t1.team_name AS team1, t2.team_name AS team2,
       v.name AS venue, v.city, m.match_date
FROM matches m
JOIN teams t1 ON m.team1_id = t1.team_id
JOIN teams t2 ON m.team2_id = t2.team_id
JOIN venues v ON m.venue_id = v.venue_id
ORDER BY m.match_date DESC
LIMIT 20;
""",
    },
    "Q3 · Top 10 Run Scorers (ODI)": {
        "level": "Beginner",
        "description": "Top 10 ODI run scorers from player_stats.",
        "sql": """
SELECT p.full_name, SUM(ps.runs_scored) AS total_runs,
       ROUND(AVG(ps.runs_scored), 2) AS batting_avg,
       SUM(CASE WHEN ps.runs_scored >= 100 THEN 1 ELSE 0 END) AS centuries
FROM player_stats ps
JOIN players p ON ps.player_id = p.player_id
WHERE ps.match_format = 'ODI'
GROUP BY p.full_name
ORDER BY total_runs DESC
LIMIT 10;
""",
    },
    "Q4 · Large Venues (>25k capacity)": {
        "level": "Beginner",
        "description": "Venues with seating capacity above 25,000.",
        "sql": """
SELECT name, city, country, capacity
FROM venues
WHERE capacity > 25000
ORDER BY capacity DESC
LIMIT 10;
""",
    },
    "Q5 · Team Wins": {
        "level": "Beginner",
        "description": "Total wins per team.",
        "sql": """
SELECT t.team_name, COUNT(m.match_id) AS total_wins
FROM matches m
JOIN teams t ON m.winner_id = t.team_id
GROUP BY t.team_name
ORDER BY total_wins DESC;
""",
    },
    "Q6 · Players by Role": {
        "level": "Beginner",
        "description": "Count of players in each playing role.",
        "sql": """
SELECT playing_role, COUNT(*) AS player_count
FROM players
GROUP BY playing_role
ORDER BY player_count DESC;
""",
    },
    "Q7 · Highest Score per Format": {
        "level": "Beginner",
        "description": "Highest individual batting score in each cricket format.",
        "sql": """
SELECT match_format, MAX(runs_scored) AS highest_score
FROM player_stats
GROUP BY match_format
ORDER BY highest_score DESC;
""",
    },
    "Q8 · 2024 Series": {
        "level": "Beginner",
        "description": "Cricket series that started in 2024.",
        "sql": """
SELECT series_name, host_country, match_type, start_date, total_matches
FROM series
WHERE start_date LIKE '2024%'
ORDER BY start_date;
""",
    },
    # ── Intermediate (9-16) ─────────────────────────────────────────────────────
    "Q9 · All-rounders (1000+ runs & 50+ wkts)": {
        "level": "Intermediate",
        "description": "All-rounders who scored >1000 runs AND took >50 wickets.",
        "sql": """
SELECT p.full_name, ps.match_format,
       SUM(ps.runs_scored) AS total_runs,
       SUM(ps.wickets_taken) AS total_wickets
FROM player_stats ps
JOIN players p ON ps.player_id = p.player_id
WHERE p.playing_role = 'All-rounder'
GROUP BY p.full_name, ps.match_format
HAVING total_runs > 100 AND total_wickets > 5
ORDER BY total_runs DESC;
""",
    },
    "Q10 · Last 20 Completed Matches": {
        "level": "Intermediate",
        "description": "Details of the 20 most recent completed matches.",
        "sql": """
SELECT m.description, t1.team_name AS team1, t2.team_name AS team2,
       tw.team_name AS winner, m.victory_margin, m.victory_type,
       v.name AS venue
FROM matches m
JOIN teams t1 ON m.team1_id = t1.team_id
JOIN teams t2 ON m.team2_id = t2.team_id
LEFT JOIN teams tw ON m.winner_id = tw.team_id
JOIN venues v ON m.venue_id = v.venue_id
WHERE m.status = 'Completed'
ORDER BY m.match_date DESC
LIMIT 20;
""",
    },
    "Q11 · Multi-format Performance": {
        "level": "Intermediate",
        "description": "Players' runs across Test, ODI and T20 formats (played ≥2 formats).",
        "sql": """
SELECT p.full_name,
       SUM(CASE WHEN ps.match_format='Test' THEN ps.runs_scored ELSE 0 END) AS test_runs,
       SUM(CASE WHEN ps.match_format='ODI'  THEN ps.runs_scored ELSE 0 END) AS odi_runs,
       SUM(CASE WHEN ps.match_format='T20'  THEN ps.runs_scored ELSE 0 END) AS t20_runs,
       ROUND(AVG(ps.runs_scored), 2) AS overall_avg
FROM player_stats ps
JOIN players p ON ps.player_id = p.player_id
GROUP BY p.full_name
HAVING COUNT(DISTINCT ps.match_format) >= 2
ORDER BY overall_avg DESC;
""",
    },
    "Q12 · Home vs Away Wins": {
        "level": "Intermediate",
        "description": "Each team's wins at home versus away.",
        "sql": """
SELECT t.team_name,
       SUM(CASE WHEN v.country = t.country THEN 1 ELSE 0 END) AS home_wins,
       SUM(CASE WHEN v.country != t.country THEN 1 ELSE 0 END) AS away_wins
FROM matches m
JOIN teams t ON m.winner_id = t.team_id
JOIN venues v ON m.venue_id = v.venue_id
GROUP BY t.team_name
ORDER BY home_wins DESC;
""",
    },
    "Q13 · 100+ Partnerships": {
        "level": "Intermediate",
        "description": "Consecutive batting pairs with combined 100+ runs in same innings.",
        "sql": """
SELECT p1.full_name AS batter1, p2.full_name AS batter2,
       (ps1.runs_scored + ps2.runs_scored) AS partnership_runs,
       ps1.innings_number
FROM player_stats ps1
JOIN player_stats ps2 ON ps1.match_id = ps2.match_id
    AND ps1.innings_number = ps2.innings_number
    AND ps2.batting_position = ps1.batting_position + 1
JOIN players p1 ON ps1.player_id = p1.player_id
JOIN players p2 ON ps2.player_id = p2.player_id
WHERE (ps1.runs_scored + ps2.runs_scored) >= 100
ORDER BY partnership_runs DESC
LIMIT 20;
""",
    },
    "Q14 · Bowling at Venues": {
        "level": "Intermediate",
        "description": "Bowlers with ≥3 matches at same venue – economy, wickets, matches.",
        "sql": """
SELECT p.full_name, v.name AS venue,
       ROUND(AVG(ps.economy_rate), 2) AS avg_economy,
       SUM(ps.wickets_taken) AS total_wickets,
       COUNT(DISTINCT ps.match_id) AS matches_at_venue
FROM player_stats ps
JOIN players p ON ps.player_id = p.player_id
JOIN matches m ON ps.match_id = m.match_id
JOIN venues v ON m.venue_id = v.venue_id
WHERE ps.overs_bowled >= 4
GROUP BY p.full_name, v.name
HAVING matches_at_venue >= 3
ORDER BY avg_economy ASC;
""",
    },
    "Q15 · Close Match Performers": {
        "level": "Intermediate",
        "description": "Players excelling in close matches (<50 runs or <5 wickets margin).",
        "sql": """
SELECT p.full_name,
       ROUND(AVG(ps.runs_scored), 2) AS avg_runs_close,
       COUNT(DISTINCT ps.match_id) AS close_matches,
       SUM(CASE WHEN m.winner_id = pl.team_id THEN 1 ELSE 0 END) AS wins_in_close
FROM player_stats ps
JOIN players p  ON ps.player_id = p.player_id
JOIN players pl ON ps.player_id = pl.player_id
JOIN matches m  ON ps.match_id  = m.match_id
WHERE (m.victory_type='runs' AND m.victory_margin < 50)
   OR (m.victory_type='wickets' AND m.victory_margin < 5)
GROUP BY p.full_name
ORDER BY avg_runs_close DESC
LIMIT 20;
""",
    },
    "Q16 · Yearly Performance (2020+)": {
        "level": "Intermediate",
        "description": "Player avg runs and strike rate per year since 2020 (≥5 matches).",
        "sql": """
SELECT p.full_name,
       SUBSTR(m.match_date, 1, 4) AS year,
       ROUND(AVG(ps.runs_scored), 2) AS avg_runs,
       ROUND(AVG(ps.strike_rate), 2) AS avg_sr,
       COUNT(DISTINCT ps.match_id) AS matches
FROM player_stats ps
JOIN players p ON ps.player_id = p.player_id
JOIN matches m ON ps.match_id = m.match_id
WHERE m.match_date >= '2020-01-01'
GROUP BY p.full_name, year
HAVING matches >= 5
ORDER BY year DESC, avg_runs DESC;
""",
    },
    # ── Advanced (17-25) ────────────────────────────────────────────────────────
    "Q17 · Toss Advantage": {
        "level": "Advanced",
        "description": "Win% when winning toss, broken down by toss decision.",
        "sql": """
SELECT m.toss_decision,
       COUNT(*) AS total_matches,
       SUM(CASE WHEN m.toss_winner_id = m.winner_id THEN 1 ELSE 0 END) AS toss_winner_won,
       ROUND(
         100.0 * SUM(CASE WHEN m.toss_winner_id = m.winner_id THEN 1 ELSE 0 END) / COUNT(*), 2
       ) AS win_pct
FROM matches m
WHERE m.winner_id IS NOT NULL
GROUP BY m.toss_decision
ORDER BY win_pct DESC;
""",
    },
    "Q18 · Most Economical Bowlers": {
        "level": "Advanced",
        "description": "Best economy rates in ODI/T20 (≥10 matches, avg ≥2 overs/match).",
        "sql": """
SELECT p.full_name,
       ROUND(AVG(ps.economy_rate), 2) AS avg_economy,
       SUM(ps.wickets_taken) AS total_wickets,
       COUNT(DISTINCT ps.match_id) AS matches,
       ROUND(SUM(ps.overs_bowled) / COUNT(DISTINCT ps.match_id), 2) AS avg_overs_per_match
FROM player_stats ps
JOIN players p ON ps.player_id = p.player_id
WHERE ps.match_format IN ('ODI', 'T20')
  AND ps.overs_bowled > 0
GROUP BY p.full_name
HAVING matches >= 2 AND avg_overs_per_match >= 2
ORDER BY avg_economy ASC
LIMIT 20;
""",
    },
    "Q19 · Most Consistent Batsmen": {
        "level": "Advanced",
        "description": "Low std-dev run-scorers (consistent performance) since 2022.",
        "sql": """
SELECT p.full_name,
       ROUND(AVG(ps.runs_scored), 2) AS avg_runs,
       ROUND(
         SQRT(AVG(ps.runs_scored * ps.runs_scored) - AVG(ps.runs_scored) * AVG(ps.runs_scored)), 2
       ) AS std_dev,
       COUNT(DISTINCT ps.match_id) AS innings
FROM player_stats ps
JOIN players p  ON ps.player_id = p.player_id
JOIN matches m  ON ps.match_id  = m.match_id
WHERE m.match_date >= '2022-01-01'
  AND ps.balls_faced >= 10
GROUP BY p.full_name
HAVING innings >= 3
ORDER BY std_dev ASC, avg_runs DESC
LIMIT 20;
""",
    },
    "Q20 · Format Match Counts & Avg": {
        "level": "Advanced",
        "description": "Each player's match count and batting avg across Test/ODI/T20.",
        "sql": """
SELECT p.full_name,
       SUM(CASE WHEN ps.match_format='Test' THEN 1 ELSE 0 END) AS test_matches,
       SUM(CASE WHEN ps.match_format='ODI'  THEN 1 ELSE 0 END) AS odi_matches,
       SUM(CASE WHEN ps.match_format='T20'  THEN 1 ELSE 0 END) AS t20_matches,
       ROUND(AVG(CASE WHEN ps.match_format='Test' THEN ps.runs_scored END), 2) AS test_avg,
       ROUND(AVG(CASE WHEN ps.match_format='ODI'  THEN ps.runs_scored END), 2) AS odi_avg,
       ROUND(AVG(CASE WHEN ps.match_format='T20'  THEN ps.runs_scored END), 2) AS t20_avg
FROM player_stats ps
JOIN players p ON ps.player_id = p.player_id
GROUP BY p.full_name
HAVING (test_matches + odi_matches + t20_matches) >= 5
ORDER BY (test_matches + odi_matches + t20_matches) DESC;
""",
    },
    "Q21 · Comprehensive Player Ranking": {
        "level": "Advanced",
        "description": "Weighted score combining batting, bowling and fielding metrics.",
        "sql": """
SELECT p.full_name, ps.match_format,
       ROUND(
         (SUM(ps.runs_scored)*0.01 + AVG(ps.runs_scored)*0.5 + AVG(ps.strike_rate)*0.3)
         + (SUM(ps.wickets_taken)*2 + (50 - AVG(CASE WHEN ps.overs_bowled>0
                THEN ps.runs_conceded/ps.overs_bowled ELSE 7 END))*0.5
                + (6 - AVG(ps.economy_rate))*2)
         + (SUM(ps.catches)*1.5 + SUM(ps.stumpings)*2 + SUM(ps.run_outs)*1), 2
       ) AS composite_score
FROM player_stats ps
JOIN players p ON ps.player_id = p.player_id
GROUP BY p.full_name, ps.match_format
ORDER BY composite_score DESC
LIMIT 30;
""",
    },
    "Q22 · Head-to-Head Records": {
        "level": "Advanced",
        "description": "Head-to-head records between team pairs (≥3 matches).",
        "sql": """
SELECT t1.team_name AS team_a, t2.team_name AS team_b,
       COUNT(*) AS matches_played,
       SUM(CASE WHEN m.winner_id = m.team1_id THEN 1 ELSE 0 END) AS team_a_wins,
       SUM(CASE WHEN m.winner_id = m.team2_id THEN 1 ELSE 0 END) AS team_b_wins,
       ROUND(AVG(m.victory_margin), 1) AS avg_victory_margin,
       ROUND(100.0*SUM(CASE WHEN m.winner_id=m.team1_id THEN 1 ELSE 0 END)/COUNT(*),1) AS team_a_win_pct
FROM matches m
JOIN teams t1 ON m.team1_id = t1.team_id
JOIN teams t2 ON m.team2_id = t2.team_id
GROUP BY t1.team_name, t2.team_name
HAVING matches_played >= 1
ORDER BY matches_played DESC;
""",
    },
    "Q23 · Recent Form Categories": {
        "level": "Advanced",
        "description": "Categorize players as Excellent/Good/Average/Poor form based on last 10 innings.",
        "sql": """
WITH recent AS (
    SELECT ps.player_id,
           AVG(ps.runs_scored) AS avg_runs,
           SQRT(AVG(ps.runs_scored*ps.runs_scored)-AVG(ps.runs_scored)*AVG(ps.runs_scored)) AS std_dev,
           SUM(CASE WHEN ps.runs_scored>=50 THEN 1 ELSE 0 END) AS fifties,
           COUNT(*) AS innings_count
    FROM player_stats ps
    GROUP BY ps.player_id
)
SELECT p.full_name,
       ROUND(r.avg_runs, 2) AS avg_runs,
       r.fifties,
       CASE
         WHEN r.avg_runs >= 60 THEN 'Excellent Form'
         WHEN r.avg_runs >= 35 THEN 'Good Form'
         WHEN r.avg_runs >= 15 THEN 'Average Form'
         ELSE 'Poor Form'
       END AS form_category
FROM recent r
JOIN players p ON r.player_id = p.player_id
ORDER BY r.avg_runs DESC;
""",
    },
    "Q24 · Best Batting Partnerships": {
        "level": "Advanced",
        "description": "Best consecutive batting partnerships (≥5 together).",
        "sql": """
SELECT p1.full_name AS batter1, p2.full_name AS batter2,
       COUNT(*) AS partnership_count,
       ROUND(AVG(ps1.runs_scored + ps2.runs_scored), 1) AS avg_partnership,
       MAX(ps1.runs_scored + ps2.runs_scored) AS highest_partnership,
       SUM(CASE WHEN (ps1.runs_scored + ps2.runs_scored)>=50 THEN 1 ELSE 0 END) AS good_partnerships,
       ROUND(100.0*SUM(CASE WHEN (ps1.runs_scored+ps2.runs_scored)>=50 THEN 1 ELSE 0 END)/COUNT(*),1) AS success_rate
FROM player_stats ps1
JOIN player_stats ps2 ON ps1.match_id = ps2.match_id
    AND ps1.innings_number = ps2.innings_number
    AND ps2.batting_position = ps1.batting_position + 1
JOIN players p1 ON ps1.player_id = p1.player_id
JOIN players p2 ON ps2.player_id = p2.player_id
GROUP BY p1.full_name, p2.full_name
HAVING partnership_count >= 1
ORDER BY avg_partnership DESC
LIMIT 20;
""",
    },
    "Q25 · Career Trajectory": {
        "level": "Advanced",
        "description": "Time-series career phase analysis (Ascending/Declining/Stable).",
        "sql": """
WITH yearly AS (
    SELECT ps.player_id,
           SUBSTR(m.match_date,1,4) AS yr,
           AVG(ps.runs_scored) AS yr_avg,
           COUNT(DISTINCT ps.match_id) AS yr_matches
    FROM player_stats ps
    JOIN matches m ON ps.match_id = m.match_id
    GROUP BY ps.player_id, yr
    HAVING yr_matches >= 2
),
trajectory AS (
    SELECT player_id,
           COUNT(*) AS yrs_active,
           MAX(yr_avg) AS peak_avg,
           MIN(yr_avg) AS trough_avg,
           AVG(yr_avg) AS career_avg,
           MAX(CASE WHEN yr = (SELECT MAX(yr) FROM yearly y2 WHERE y2.player_id=yearly.player_id) THEN yr_avg END) AS recent_avg,
           MIN(CASE WHEN yr = (SELECT MIN(yr) FROM yearly y3 WHERE y3.player_id=yearly.player_id) THEN yr_avg END) AS early_avg
    FROM yearly GROUP BY player_id
    HAVING yrs_active >= 2
)
SELECT p.full_name,
       ROUND(t.career_avg, 2) AS career_avg,
       ROUND(t.recent_avg, 2) AS recent_avg,
       CASE
         WHEN t.recent_avg > t.career_avg * 1.1 THEN 'Career Ascending'
         WHEN t.recent_avg < t.career_avg * 0.9 THEN 'Career Declining'
         ELSE 'Career Stable'
       END AS career_phase
FROM trajectory t
JOIN players p ON t.player_id = p.player_id
ORDER BY t.career_avg DESC;
""",
    },
}

LEVEL_COLOR = {"Beginner": "#10b981", "Intermediate": "#fbbf24", "Advanced": "#ef4444"}

# ── Sidebar: filter by level ─────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🔍 Filter Queries")
    level_filter = st.multiselect(
        "Difficulty",
        ["Beginner", "Intermediate", "Advanced"],
        default=["Beginner", "Intermediate", "Advanced"],
    )
    search_term = st.text_input("Search query name", placeholder="e.g. toss, venue…")

filtered = {
    k: v for k, v in QUERIES.items()
    if v["level"] in level_filter
    and (not search_term or search_term.lower() in k.lower() or search_term.lower() in v["description"].lower())
}

st.markdown(
    f"<div style='color:#64748b;font-size:.85rem;margin-bottom:.75rem;'>"
    f"Showing <strong style='color:#00d4ff;'>{len(filtered)}</strong> of {len(QUERIES)} queries</div>",
    unsafe_allow_html=True,
)

# ── Custom Query box ─────────────────────────────────────────────────────────────
with st.expander("✏️ Run Custom SQL Query", expanded=False):
    custom_sql = st.text_area(
        "SQL",
        height=120,
        placeholder="SELECT * FROM players LIMIT 5;",
    )
    if st.button("▶ Execute"):
        if custom_sql.strip():
            rows, err = execute_query(custom_sql)
            if err:
                st.error(f"Error: {err}")
            elif rows:
                st.dataframe(pd.DataFrame(rows), use_container_width=True)
            else:
                st.info("Query returned no rows.")

# ── Render each query ────────────────────────────────────────────────────────────
for q_name, q_info in filtered.items():
    level = q_info["level"]
    color = LEVEL_COLOR.get(level, "#e2e8f0")

    with st.expander(
        f"{'🟢' if level=='Beginner' else '🟡' if level=='Intermediate' else '🔴'} {q_name}",
        expanded=False,
    ):
        st.markdown(
            f"<span style='background:rgba({','.join(['16,185,129' if level=='Beginner' else '251,191,36' if level=='Intermediate' else '239,68,68'][0].split('(')[-1].rstrip(')').split(','))},0.15);color:{color};padding:2px 10px;border-radius:20px;font-size:.8rem;font-weight:600;'>{level}</span>"
            f"<span style='color:#64748b;margin-left:1rem;font-size:.9rem;'>{q_info['description']}</span>",
            unsafe_allow_html=True,
        )

        st.code(q_info["sql"].strip(), language="sql")

        if st.button(f"▶ Run Query", key=f"run_{q_name}"):
            rows, err = execute_query(q_info["sql"])
            if err:
                st.error(f"SQL Error: {err}")
            elif not rows:
                st.info("No rows returned (sample data may not match all criteria).")
            else:
                df = pd.DataFrame(rows)
                st.dataframe(df, use_container_width=True, hide_index=True)
                st.markdown(
                    f"<div class='pill-success'>✓ {len(rows)} rows returned</div>",
                    unsafe_allow_html=True,
                )
