"""Player Stats page – search for any player, view profile & career stats, plus ICC rankings."""

import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.theme import inject_css, LOGO_HTML
from utils.api_helper import (
    search_player, get_player_info, get_player_batting, get_player_bowling,
    get_icc_rankings,
)
from utils.parsers import parse_player_search, parse_player_info, parse_career_stats, parse_rankings

st.set_page_config(page_title="Player Stats – Cricbuzz LiveStats", page_icon="👤", layout="wide")
inject_css()

st.markdown(LOGO_HTML, unsafe_allow_html=True)
st.markdown('<div class="section-heading">👤 Cricket Player Statistics</div>', unsafe_allow_html=True)

tab_search, tab_rankings = st.tabs(["🔍 Player Search", "🏆 ICC Rankings"])


def render_stats_table(stats: dict, key_order: list[str] = None):
    """Render a career-stats dict {format: {stat: value}} as a styled HTML table."""
    if not stats:
        st.info("No stats available.")
        return

    formats = list(stats.keys())
    all_keys = set()
    for fmt_stats in stats.values():
        all_keys.update(fmt_stats.keys())

    if key_order:
        ordered = [k for k in key_order if k in all_keys]
        ordered += sorted(k for k in all_keys if k not in key_order)
    else:
        ordered = sorted(all_keys)

    html = "<table class='styled-table'><thead><tr><th>Stat</th>"
    for fmt in formats:
        html += f"<th style='text-align:center;'>{fmt}</th>"
    html += "</tr></thead><tbody>"

    for key in ordered:
        html += f"<tr><td style='font-weight:600;color:#94a3b8;'>{key}</td>"
        for fmt in formats:
            val = stats[fmt].get(key, "–")
            html += f"<td style='text-align:center;'>{val}</td>"
        html += "</tr>"
    html += "</tbody></table>"

    st.markdown(html, unsafe_allow_html=True)


def render_rankings_card(rankings: dict):
    """Render ICC ranking dict as metric tiles instead of raw JSON."""
    if not rankings:
        return

    label_map = {
        "testRank": "Test Rank", "testBestRank": "Test Best",
        "odiRank": "ODI Rank", "odiBestRank": "ODI Best",
        "t20Rank": "T20I Rank", "t20BestRank": "T20I Best",
    }
    section_titles = {"bat": "🏏 Batting Rankings", "bowl": "🎯 Bowling Rankings", "all": "⭐ All-rounder Rankings"}

    for section, ranks in rankings.items():
        if not ranks:
            continue
        st.markdown(
            f"<div style='font-family:Rajdhani,sans-serif;font-size:1.05rem;"
            f"font-weight:600;color:#00d4ff;margin:.75rem 0 .5rem;'>{section_titles.get(section, section.title())}</div>",
            unsafe_allow_html=True,
        )
        tiles = [k for k in ranks.keys() if k in label_map]
        if not tiles:
            continue
        cols = st.columns(len(tiles))
        for col, key in zip(cols, tiles):
            val = ranks[key]
            color = "#fbbf24" if val and str(val).isdigit() and int(val) <= 3 else "#00d4ff"
            col.markdown(
                f"""<div class="metric-tile">
                    <div class="val" style="color:{color};">{val if val else '–'}</div>
                    <div class="lbl">{label_map[key]}</div>
                </div>""",
                unsafe_allow_html=True,
            )


# ── PLAYER SEARCH ────────────────────────────────────────────────────────────────
with tab_search:
    st.markdown("##### 🔍 Search for a Player")

    show_debug = st.checkbox("🐛 Show raw API response (debug)", value=False)

    search_col, btn_col = st.columns([3, 1])
    with search_col:
        player_name = st.text_input(
            "Enter player name:",
            value="MS Dhoni",
            placeholder="e.g. MS Dhoni, Virat Kohli, Steve Smith…",
            key="player_search_input",
        )
    with btn_col:
        st.markdown("<br>", unsafe_allow_html=True)
        do_search = st.button("🔍 Search", use_container_width=True)

    if do_search or "player_search_data" not in st.session_state:
        query = player_name.strip() or "MS Dhoni"
        with st.spinner("Searching…"):
            raw_data, err = search_player(query)

        st.session_state["player_search_query"] = query
        st.session_state["player_search_raw"] = raw_data
        st.session_state["player_search_err"] = err
        st.session_state["player_search_data"] = parse_player_search(raw_data) if not err else []

    err = st.session_state.get("player_search_err")
    raw_data = st.session_state.get("player_search_raw")
    results = st.session_state.get("player_search_data", [])
    used_query = st.session_state.get("player_search_query", "")

    if show_debug:
        with st.expander("🐛 Raw search response", expanded=False):
            st.markdown("**Query sent:** `" + used_query + "`")
            st.json(raw_data if raw_data is not None else {"error": err})

    if err:
        st.error(f"⚠️ {err}")
        if "key" in err.lower():
            st.info("Add your **RapidAPI key** to `.streamlit/secrets.toml` to search players.")
        st.stop()

    if not results:
        st.info(f"No players found for '{used_query}'. Try a different name.")
        st.stop()

    if len(results) == 1:
        chosen = results[0]
        st.markdown(f"<div class='pill-success'>✓ Found player: <strong>{chosen['name']}</strong></div><br>", unsafe_allow_html=True)
    else:
        options = {f"{r['name']} ({r['team_name']})": r for r in results[:10]}
        chosen_label = st.selectbox("Multiple players found — choose one:", list(options.keys()))
        chosen = options[chosen_label]

    with st.spinner("Loading player profile…"):
        info_data, info_err = get_player_info(chosen["id"])

    if info_err:
        st.error(f"Could not load profile: {info_err}")
    else:
        if show_debug:
            with st.expander("🐛 Raw profile response"):
                st.json(info_data)

        profile = parse_player_info(info_data)

        # ── Profile Card ──────────────────────────────────────────────────────────
        nickname_html = ""
        if profile.get("nickname"):
            nick = profile["nickname"].replace('"', "&quot;")
            nickname_html = f'&ldquo;{nick}&rdquo; &middot; '

        team_html = profile.get("intl_team", "") or ""

        profile_card_html = (
            '<div class="card card-gold" style="margin-top:.5rem;">'
            '<div style="display:flex;align-items:center;gap:1.25rem;flex-wrap:wrap;">'
            '<div style="font-size:3rem;">🏏</div>'
            '<div>'
            f'<div style="font-family:\'Rajdhani\',sans-serif;font-size:1.8rem;font-weight:700;color:#fbbf24;">{profile.get("name","—")}</div>'
            f'<div style="color:#94a3b8;font-size:.9rem;">{nickname_html}{team_html}</div>'
            '</div>'
            '</div>'
            '</div>'
        )
        st.markdown(profile_card_html, unsafe_allow_html=True)

        # ── Quick info tiles ──────────────────────────────────────────────────────
        info_items = [
            ("🎯", "Role", profile.get("role", "–")),
            ("🏏", "Batting", profile.get("bat", "–")),
            ("🎳", "Bowling", profile.get("bowl") or "–"),
            ("🎂", "DOB", profile.get("dob", "–")),
        ]
        icols = st.columns(4)
        for col, (icon, label, val) in zip(icols, info_items):
            col.markdown(
                f"""<div class="card" style="text-align:center;padding:.9rem;">
                    <div style="font-size:1.4rem;">{icon}</div>
                    <div style="color:#64748b;font-size:.75rem;margin-top:.2rem;">{label}</div>
                    <div style="color:#e2e8f0;font-weight:600;font-size:.95rem;margin-top:.15rem;">{val}</div>
                </div>""",
                unsafe_allow_html=True,
            )

        if profile.get("birthplace") or profile.get("height"):
            extra_cols = st.columns(2)
            if profile.get("birthplace"):
                extra_cols[0].markdown(
                    f"<div style='color:#64748b;font-size:.85rem;margin-top:.5rem;'>📍 <strong style='color:#e2e8f0;'>Birthplace:</strong> {profile['birthplace']}</div>",
                    unsafe_allow_html=True,
                )
            if profile.get("height"):
                extra_cols[1].markdown(
                    f"<div style='color:#64748b;font-size:.85rem;margin-top:.5rem;'>📏 <strong style='color:#e2e8f0;'>Height:</strong> {profile['height']}</div>",
                    unsafe_allow_html=True,
                )

        if profile.get("bio"):
            with st.expander("📖 Biography"):
                st.write(profile["bio"])

        # ── Career Stats ──────────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown('<div class="section-heading" style="font-size:1.2rem;">📊 Career Statistics</div>', unsafe_allow_html=True)

        stat_tab_bat, stat_tab_bowl = st.tabs(["🏏 Batting Stats", "🎯 Bowling Stats"])

        bat_key_order = ["Matches", "Innings", "Runs", "Highest Score", "Average",
                         "Balls Faced", "Strike Rate", "Not Outs", "Hundreds",
                         "Fifties", "Fours", "Sixes", "Ducks"]

        bowl_key_order = ["Matches", "Innings", "Balls", "Runs", "Wickets",
                          "Best Bowling Innings", "Best Bowling Match", "Average",
                          "Economy", "Strike Rate", "4 Wickets", "5 Wickets", "10 Wickets"]

        with stat_tab_bat:
            with st.spinner("Loading batting career stats…"):
                bat_data, bat_err = get_player_batting(chosen["id"])
            if bat_err:
                st.error(bat_err)
            else:
                if show_debug:
                    with st.expander("🐛 Raw batting response"):
                        st.json(bat_data)
                bat_stats = parse_career_stats(bat_data)
                render_stats_table(bat_stats, bat_key_order)

        with stat_tab_bowl:
            with st.spinner("Loading bowling career stats…"):
                bowl_data, bowl_err = get_player_bowling(chosen["id"])
            if bowl_err:
                st.error(bowl_err)
            else:
                if show_debug:
                    with st.expander("🐛 Raw bowling response"):
                        st.json(bowl_data)
                bowl_stats = parse_career_stats(bowl_data)
                if bowl_stats and any(bowl_stats.values()):
                    render_stats_table(bowl_stats, bowl_key_order)
                else:
                    st.info("🎯 No bowling stats available — specialist batsman.")

        # ── ICC Rankings ──────────────────────────────────────────────────────────
        if profile.get("rankings"):
            st.markdown("---")
            st.markdown('<div class="section-heading" style="font-size:1.2rem;">🏆 ICC Rankings</div>', unsafe_allow_html=True)
            if show_debug:
                with st.expander("🐛 Raw rankings"):
                    st.json(profile["rankings"])
            render_rankings_card(profile["rankings"])


# ── ICC RANKINGS TAB ─────────────────────────────────────────────────────────────
with tab_rankings:
    st.markdown("##### 🏆 ICC Player Rankings")

    rcol1, rcol2 = st.columns(2)
    with rcol1:
        category = st.selectbox(
            "Category",
            ["batsmen", "bowlers", "allrounders"],
            format_func=lambda x: x.title(),
        )
    with rcol2:
        fmt = st.selectbox("Format", ["test", "odi", "t20"], format_func=lambda x: x.upper())

    with st.spinner("Loading rankings…"):
        rank_data, rank_err = get_icc_rankings(category, fmt)

    if rank_err:
        st.error(f"⚠️ {rank_err}")
    else:
        ranks = parse_rankings(rank_data)
        if not ranks:
            st.info("No ranking data available.")
        else:
            # Top 3 as highlight cards
            top3 = ranks[:3]
            if top3:
                cols = st.columns(3)
                medal = ["🥇", "🥈", "🥉"]
                for col, r, m in zip(cols, top3, medal):
                    col.markdown(
                        f"""<div class="card card-gold" style="text-align:center;">
                            <div style="font-size:1.8rem;">{m}</div>
                            <div style="font-family:'Rajdhani',sans-serif;font-size:1.15rem;font-weight:700;color:#fbbf24;margin-top:.25rem;">
                                {r['name']}
                            </div>
                            <div style="color:#64748b;font-size:.8rem;">{r['team']}</div>
                            <div style="color:#00d4ff;font-weight:700;font-size:1.4rem;margin-top:.5rem;">{r['rating']}</div>
                            <div style="color:#64748b;font-size:.75rem;">Rating</div>
                        </div>""",
                        unsafe_allow_html=True,
                    )
                st.markdown("<br>", unsafe_allow_html=True)

            # Full table for the rest
            df = pd.DataFrame(ranks)[["rank", "name", "team", "rating", "points"]]
            df.columns = ["Rank", "Player", "Team", "Rating", "Points"]

            html = "<table class='styled-table'><thead><tr>"
            for col in df.columns:
                html += f"<th>{col}</th>"
            html += "</tr></thead><tbody>"
            for _, row in df.iterrows():
                rank_val = row["Rank"]
                rank_color = {1: "#fbbf24", 2: "#94a3b8", 3: "#b45309"}.get(
                    int(rank_val) if str(rank_val).isdigit() else 99, "#e2e8f0"
                )
                html += "<tr>"
                for i, val in enumerate(row):
                    if i == 0:
                        html += f"<td style='color:{rank_color};font-weight:700;'>{val}</td>"
                    else:
                        html += f"<td>{val}</td>"
                html += "</tr>"
            html += "</tbody></table>"
            st.markdown(html, unsafe_allow_html=True)