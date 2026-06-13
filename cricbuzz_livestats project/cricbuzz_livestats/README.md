# 🏏 Cricbuzz LiveStats – Real-Time Cricket Insights & SQL Analytics

A cricket analytics dashboard built with **Python · Streamlit · SQLite · Cricbuzz RapidAPI**.

## 📁 Project Structure

```
cricbuzz_livestats/
├── app.py                          # Main entry point
├── requirements.txt
├── .streamlit/
│   └── secrets.toml                # ← Put your RAPIDAPI_KEY here
├── pages/
│   ├── 1_📡_Live_Matches.py        # Live / recent / upcoming matches + scorecards
│   ├── 2_👤_Player_Stats.py        # Player search + career stats + ICC rankings
│   ├── 3_🔍_SQL_Analytics.py       # 25 SQL practice queries
│   └── 4_⚙️_CRUD_Operations.py    # Create/Read/Update/Delete player records
├── utils/
│   ├── api_helper.py               # Cricbuzz REST API calls
│   ├── parsers.py                  # Convert raw API JSON → clean DataFrames
│   ├── db_connection.py            # SQLite database + seed data
│   └── theme.py                    # CSS design system
└── notebooks/
    └── data_fetching.ipynb         # Sandbox: test API calls & push to DB
```

## ⚡ Quick Start

```bash
pip install -r requirements.txt
```

Add your RapidAPI key to `.streamlit/secrets.toml`:
```toml
RAPIDAPI_KEY = "your_key_here"
```

> Get a free key at https://rapidapi.com → search **"Cricbuzz Cricket API"**, subscribe to the free tier.

Run:
```bash
streamlit run app.py
```

You can also paste the key directly in the app's **sidebar** — no file edits needed.

## 📌 Pages

| Page | What it does |
|---|---|
| 📡 Live Matches | Pulls live/recent/upcoming matches, lets you pick one from a dropdown, shows current score and a **Load Full Scorecard** button for ball-by-ball batting/bowling tables |
| 👤 Player Stats | Search any player by name (e.g. "MS Dhoni"), view profile, batting & bowling career stats by format, plus ICC rankings (batsmen/bowlers/all-rounders) |
| 🔍 SQL Analytics | All **25 SQL queries** (Beginner → Advanced) executable directly against the local SQLite DB |
| ⚙️ CRUD Operations | Read / Create / Update / Delete player records (Player Name, Runs, Matches, Average) |

## 🗄️ Database

SQLite file `cricbuzz_livestats.db` auto-created on first run with sample
players, teams, venues, series, matches and player_stats so SQL Analytics
works out of the box even without an API key.

## 🔑 RapidAPI Endpoints Used

| Feature | Endpoint |
|---|---|
| Live matches | `GET /matches/v1/live` |
| Recent matches | `GET /matches/v1/recent` |
| Upcoming matches | `GET /matches/v1/upcoming` |
| Match scorecard | `GET /mcenter/v1/{id}/hscard` |
| Player search | `GET /stats/v1/player/search?plrN={name}` |
| Player profile | `GET /stats/v1/player/{id}` |
| Batting career | `GET /stats/v1/player/{id}/batting` |
| Bowling career | `GET /stats/v1/player/{id}/bowling` |
| Rankings | `GET /stats/v1/rankings/{batsmen|bowlers|allrounders}?formatType={test|odi|t20}` |

## 🧪 Notebook

`notebooks/data_fetching.ipynb` is a sandbox for testing the same API
helpers/parsers used by the app, and shows how to push fetched data into
the SQLite DB.

---
*GUVI × HCL Capstone Project – Cricbuzz LiveStats*
