🏏 Cricbuzz LiveStats: Real-Time Cricket Insights & SQL-Based Analytics

📌 Table of Contents


Problem Statement
Project Structure
Features
Tech Stack
Database Schema
Setup & Installation
API Key Configuration
SQL Practice Queries
Screenshots
Author



🎯 Problem Statement

Build a comprehensive cricket analytics dashboard that integrates live data from the Cricbuzz API with a SQL database to create an interactive web application. The platform delivers:


⚡ Real-time match updates
📊 Detailed player statistics
🔍 SQL-driven analytics (25 queries)
🛠️ Full CRUD operations for data management



🗂️ Project Structure

cricbuzz_v2/
│
├── app.py                    # 🚀 Main entry point (Streamlit app)
├── requirements.txt          # 📦 Python dependencies
├── README.md                 # 📖 This file
│
├── utils/
│   └── db_connection.py      # 🗄️ DB connection, schema creation, mock data seeder
│
└── pages/
    ├── home.py               # 🏠 Project overview & navigation guide
    ├── live_matches.py       # 📺 Live scorecards & match cards
    ├── top_stats.py          # 📊 Top batting & bowling statistics
    ├── sql_queries.py        # 🗄️ 25 SQL practice queries (Beginner → Advanced)
    └── crud_operations.py    # 🛠️ Full CRUD on players & matches


✨ Features

📺 Live Matches Page


Filter by status (Live / Completed / Upcoming), format, and team
Beautiful match cards with score, overs, run rate, and venue
Drill-down scorecard (batting + bowling) for any match


📊 Top Player Stats Page


Top run scorers with career stats
Top wicket takers and economy leaders
Boundary kings (fours vs sixes grouped bar chart)
Strike rate leaders with scatter plot (Runs vs SR)
Country-wise stats with pie chart


🗄️ SQL Analytics Page


25 pre-built SQL queries across 3 levels:

🟢 Beginner (Q1–Q8): SELECT, WHERE, GROUP BY, ORDER BY
🟡 Intermediate (Q9–Q16): JOINs, subqueries, aggregates
🔴 Advanced (Q17–Q25): Window functions, CTEs, statistical analysis



Each query shows the SQL code + a Run button to see live results
Custom SQL editor to write and execute your own queries


🛠️ CRUD Operations Page


Players: Add, View (with filters), Update stats, Delete
Matches: Add, View, Update result, Delete
Form-based UI — no SQL knowledge needed



🛠️ Tech Stack

LayerTechnologyPurposeLanguagePython 3.10+Core logic, API calls, data processingDatabaseSQLite (via sqlite3)Embedded SQL database, no setup requiredWeb APIRapidAPI — CricbuzzLive cricket match dataDashboardStreamlitMulti-page interactive web applicationChartsPlotly Express + Graph ObjectsBar, pie, scatter, grouped chartsDataPandasDataFrame operations and analytics


🗄️ Database Schema

sqlteams              → team_id, name, country, wins, losses, draws
venues             → venue_id, name, city, country, capacity
series             → series_id, name, host_country, match_type, start_date, total_matches
players            → player_id, name, country, role, batting_style, bowling_style,
                     total_runs, total_wickets, matches_played, batting_avg, bowling_avg, strike_rate
matches            → match_id, series_id, team1, team2, match_type, venue_id,
                     match_date, status, toss_winner, toss_decision,
                     winner, win_margin, win_type, description
innings            → match_id, team, innings_no, runs, wickets, overs, run_rate, extras
batting_scorecard  → match_id, player_name, team, runs, balls, fours, sixes,
                     strike_rate, dismissed, bat_position, match_date, match_type
bowling_scorecard  → match_id, player_name, team, overs, runs_given, wickets,
                     economy, maidens, match_date, match_type


⚙️ Setup & Installation

1. Clone the repository

bashgit clone https://github.com/your-username/cricbuzz-livestats.git
cd cricbuzz-livestats

2. Install dependencies

bashpip install -r requirements.txt

3. Run the app

bashstreamlit run app.py

Open your browser at http://localhost:8501 🎉


✅ No API key needed to run! Rich mock data (10 teams × 12 players × 30 matches) is auto-loaded on first run.




🔑 API Key Configuration

To get live Cricbuzz data, get a free key from RapidAPI Cricbuzz.

Option 1 — Easiest: hardcode in utils/db_connection.py

pythonRAPIDAPI_KEY = "your_actual_key_here"

Option 2 — Environment variable

bash# Windows
set RAPIDAPI_KEY=your_actual_key_here

# Mac / Linux
export RAPIDAPI_KEY=your_actual_key_here

Then run streamlit run app.py in the same terminal.


🧮 SQL Practice Queries

🟢 Beginner (Q1–Q8)

#QueryQ1Find all players who represent IndiaQ2Show matches played in the last 30 daysQ3Top 10 highest run scorersQ4Venues with capacity > 25,000Q5Matches won by each teamQ6Player count by playing roleQ7Highest score by cricket formatQ8All series that started in 2024

🟡 Intermediate (Q9–Q16)

#QueryQ9All-rounders with 1000+ runs AND 50+ wicketsQ10Last 20 completed matches with resultsQ11Player performance comparison across formatsQ12Home vs Away win analysis per teamQ13Batting partnerships ≥ 100 runsQ14Bowler economy rate by venueQ15Player performance in close matchesQ16Year-wise batting trends since 2020

🔴 Advanced (Q17–Q25)

#QueryQ17Toss advantage analysis (win % by toss decision)Q18Most economical bowlers in limited-overs cricketQ19Batting consistency using standard deviationQ20Format-wise match count and batting averageQ21Composite performance ranking (weighted score)Q22Head-to-head win records between all teamsQ23Recent form analysis: Excellent / Good / Average / PoorQ24Best batting partnerships (avg, best, 50+ count)Q25Career phase analysis: Ascending / Stable / Declining


📦 Requirements

streamlit>=1.32.0
pandas>=2.0.0
plotly>=5.18.0
requests>=2.31.0


💼 Business Use Cases

DomainUse📺 Sports Media & BroadcastingReal-time updates for commentary teams🎮 Fantasy Cricket PlatformsPlayer form analysis, head-to-head stats📈 Cricket Analytics FirmsStatistical modeling, trend analysis🎓 Educational InstitutionsTeaching SQL with real-world cricket data🎲 Sports PredictionHistorical performance for odds calculation


👤 Author

Abhijeet Gupta
AIML Student — GUVI × HCL


Project built as part of the AIML Capstone: Cricbuzz LiveStats — Real-Time Cricket Insights & SQL-Based Analytics




<div align="center">
⭐ Star this repo if you found it helpful!
</div>
