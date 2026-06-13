"""Shared CSS injected into every page."""

THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&family=Exo+2:ital,wght@0,300;0,400;0,600;0,700;1,400&display=swap');

/* ── Root palette ─────────────────────────────────────────────────────────── */
:root {
    --bg:        #0a0d14;
    --surface:   #111827;
    --surface2:  #1a2236;
    --border:    #1e3a5f;
    --accent:    #00d4ff;
    --accent2:   #ff6b35;
    --accent3:   #7c3aed;
    --gold:      #fbbf24;
    --green:     #10b981;
    --red:       #ef4444;
    --text:      #e2e8f0;
    --muted:     #64748b;
    --font-head: 'Rajdhani', sans-serif;
    --font-body: 'Exo 2', sans-serif;
}

/* ── Base ─────────────────────────────────────────────────────────────────── */
html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: var(--font-body) !important;
}
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }
h1,h2,h3,h4,h5,h6 { font-family: var(--font-head) !important; }

/* hide default header / footer */
header[data-testid="stHeader"] { display:none; }
footer { display:none; }
#MainMenu { display:none; }

/* ── Cards ────────────────────────────────────────────────────────────────── */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    transition: border-color .2s, transform .2s;
}
.card:hover { border-color: var(--accent); transform: translateY(-2px); }

.card-accent {
    border-left: 3px solid var(--accent);
}
.card-gold   { border-left: 3px solid var(--gold); }
.card-orange { border-left: 3px solid var(--accent2); }
.card-purple { border-left: 3px solid var(--accent3); }

/* ── Metric tile ──────────────────────────────────────────────────────────── */
.metric-tile {
    background: linear-gradient(135deg, var(--surface) 0%, var(--surface2) 100%);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1rem 1.25rem;
    text-align: center;
}
.metric-tile .val {
    font-family: var(--font-head);
    font-size: 2rem;
    font-weight: 700;
    color: var(--accent);
}
.metric-tile .lbl { font-size: .8rem; color: var(--muted); margin-top: .25rem; }

/* ── Live badge ───────────────────────────────────────────────────────────── */
.live-badge {
    display: inline-block;
    background: var(--red);
    color: #fff;
    font-size: .7rem;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 4px;
    letter-spacing: .08em;
    animation: pulse 1.5s infinite;
}
@keyframes pulse {
    0%,100% { opacity:1; }
    50% { opacity:.5; }
}

/* ── Tables ───────────────────────────────────────────────────────────────── */
.styled-table { width:100%; border-collapse:collapse; font-size:.9rem; }
.styled-table th {
    background: var(--surface2);
    color: var(--accent);
    font-family: var(--font-head);
    font-weight: 600;
    letter-spacing: .05em;
    padding: .6rem .8rem;
    text-align: left;
    border-bottom: 2px solid var(--border);
}
.styled-table td {
    padding: .55rem .8rem;
    border-bottom: 1px solid rgba(30,58,95,.4);
    color: var(--text);
}
.styled-table tr:hover td { background: rgba(0,212,255,.04); }
.styled-table tr:first-child td { border-top: none; }

/* ── Inputs ───────────────────────────────────────────────────────────────── */
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea,
[data-baseweb="select"] div {
    background: var(--surface2) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
}

/* ── Streamlit overrides ──────────────────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent3) 100%) !important;
    color: #000 !important;
    font-family: var(--font-head) !important;
    font-weight: 700 !important;
    letter-spacing: .06em !important;
    border: none !important;
    border-radius: 8px !important;
    padding: .5rem 1.5rem !important;
    transition: opacity .2s !important;
}
.stButton > button:hover { opacity: .85 !important; }

.stDataFrame { background: var(--surface) !important; border-radius:10px; }

/* scrollbar */
::-webkit-scrollbar { width:6px; height:6px; }
::-webkit-scrollbar-track { background: var(--surface); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius:3px; }

/* ── Section heading ──────────────────────────────────────────────────────── */
.section-heading {
    font-family: var(--font-head);
    font-size: 1.6rem;
    font-weight: 700;
    color: var(--accent);
    letter-spacing: .04em;
    border-bottom: 2px solid var(--border);
    padding-bottom: .4rem;
    margin-bottom: 1rem;
}

/* ── Player card ──────────────────────────────────────────────────────────── */
.player-card {
    background: linear-gradient(135deg, var(--surface) 0%, var(--surface2) 100%);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.1rem;
    margin-bottom: .75rem;
}
.player-rank {
    font-family: var(--font-head);
    font-size: 2.2rem;
    font-weight: 700;
    color: var(--gold);
    line-height: 1;
}
.player-name {
    font-family: var(--font-head);
    font-size: 1.15rem;
    font-weight: 600;
    color: var(--text);
}
.player-team { font-size: .8rem; color: var(--muted); }

/* ── Match card ───────────────────────────────────────────────────────────── */
.match-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
    position: relative;
    overflow: hidden;
}
.match-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    background: linear-gradient(180deg, var(--accent), var(--accent3));
}
.team-score {
    font-family: var(--font-head);
    font-size: 1.4rem;
    font-weight: 700;
}
.score-runs { color: var(--accent); }
.score-overs { color: var(--muted); font-size: .9rem; }

/* tabs */
[data-baseweb="tab-list"] {
    background: var(--surface) !important;
    border-radius: 10px;
    padding: 4px !important;
    gap: 4px !important;
}
[data-baseweb="tab"] {
    background: transparent !important;
    color: var(--muted) !important;
    border-radius: 8px !important;
    font-family: var(--font-head) !important;
    font-size: 1rem !important;
}
[aria-selected="true"][data-baseweb="tab"] {
    background: var(--surface2) !important;
    color: var(--accent) !important;
}

/* success / error pills */
.pill-success { background: rgba(16,185,129,.15); color: var(--green); border:1px solid var(--green); padding:2px 10px; border-radius:20px; font-size:.8rem; }
.pill-error   { background: rgba(239,68,68,.15);  color: var(--red);   border:1px solid var(--red);   padding:2px 10px; border-radius:20px; font-size:.8rem; }
</style>
"""


def inject_css():
    import streamlit as st
    st.markdown(THEME_CSS, unsafe_allow_html=True)


LOGO_HTML = """
<div style="
  font-family: 'Rajdhani', sans-serif;
  font-size: 2.4rem;
  font-weight: 700;
  letter-spacing: .06em;
  background: linear-gradient(90deg, #00d4ff, #7c3aed);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: .5rem;
">🏏 CricLive<span style="color:#ff6b35;-webkit-text-fill-color:#ff6b35">Stats</span></div>
"""
