"""
Database connection utility for Cricbuzz LiveStats.
Supports PostgreSQL, MySQL, and SQLite.
"""

import sqlite3
import os
import streamlit as st

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "cricbuzz_livestats.db")


def get_connection():
    """Get SQLite database connection."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize database with schema and sample data."""
    conn = get_connection()
    cursor = conn.cursor()

    # ── Teams ──────────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            team_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            team_name TEXT NOT NULL,
            country   TEXT NOT NULL,
            team_type TEXT DEFAULT 'International'
        )
    """)

    # ── Venues ─────────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS venues (
            venue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT NOT NULL,
            city     TEXT NOT NULL,
            country  TEXT NOT NULL,
            capacity INTEGER DEFAULT 0
        )
    """)

    # ── Players ────────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            player_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name     TEXT NOT NULL,
            team_id       INTEGER REFERENCES teams(team_id),
            playing_role  TEXT,
            batting_style TEXT,
            bowling_style TEXT,
            date_of_birth TEXT,
            nationality   TEXT
        )
    """)

    # ── Series ─────────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS series (
            series_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            series_name  TEXT NOT NULL,
            host_country TEXT,
            match_type   TEXT,
            start_date   TEXT,
            end_date     TEXT,
            total_matches INTEGER DEFAULT 0
        )
    """)

    # ── Matches ────────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS matches (
            match_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            series_id      INTEGER REFERENCES series(series_id),
            description    TEXT,
            team1_id       INTEGER REFERENCES teams(team_id),
            team2_id       INTEGER REFERENCES teams(team_id),
            venue_id       INTEGER REFERENCES venues(venue_id),
            match_date     TEXT,
            match_format   TEXT,
            status         TEXT DEFAULT 'Completed',
            toss_winner_id INTEGER REFERENCES teams(team_id),
            toss_decision  TEXT,
            winner_id      INTEGER REFERENCES teams(team_id),
            victory_margin INTEGER,
            victory_type   TEXT
        )
    """)

    # ── Player Stats ───────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS player_stats (
            stat_id         INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id       INTEGER REFERENCES players(player_id),
            match_id        INTEGER REFERENCES matches(match_id),
            match_format    TEXT,
            innings_number  INTEGER DEFAULT 1,
            runs_scored     INTEGER DEFAULT 0,
            balls_faced     INTEGER DEFAULT 0,
            fours           INTEGER DEFAULT 0,
            sixes           INTEGER DEFAULT 0,
            is_out          INTEGER DEFAULT 1,
            batting_position INTEGER DEFAULT 1,
            strike_rate     REAL DEFAULT 0.0,
            wickets_taken   INTEGER DEFAULT 0,
            overs_bowled    REAL DEFAULT 0.0,
            runs_conceded   INTEGER DEFAULT 0,
            economy_rate    REAL DEFAULT 0.0,
            catches         INTEGER DEFAULT 0,
            stumpings       INTEGER DEFAULT 0,
            run_outs        INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    _seed_data(conn)
    conn.close()


def _seed_data(conn):
    """Insert sample data if tables are empty."""
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM teams")
    if cursor.fetchone()[0] > 0:
        return  # already seeded

    # Teams
    teams = [
        ("India", "India"), ("Australia", "Australia"), ("England", "England"),
        ("Pakistan", "Pakistan"), ("South Africa", "South Africa"),
        ("New Zealand", "New Zealand"), ("West Indies", "West Indies"),
        ("Sri Lanka", "Sri Lanka"), ("Bangladesh", "Bangladesh"),
        ("Afghanistan", "Afghanistan"), ("Zimbabwe", "Zimbabwe"),
        ("Ireland", "Ireland"),
    ]
    cursor.executemany("INSERT INTO teams (team_name, country) VALUES (?,?)", teams)

    # Venues
    venues = [
        ("Wankhede Stadium", "Mumbai", "India", 33108),
        ("Eden Gardens", "Kolkata", "India", 66349),
        ("M. Chinnaswamy Stadium", "Bengaluru", "India", 40000),
        ("Narendra Modi Stadium", "Ahmedabad", "India", 132000),
        ("MA Chidambaram Stadium", "Chennai", "India", 50000),
        ("Lords Cricket Ground", "London", "England", 30000),
        ("The Oval", "London", "England", 25500),
        ("Melbourne Cricket Ground", "Melbourne", "Australia", 100024),
        ("Sydney Cricket Ground", "Sydney", "Australia", 48000),
        ("Adelaide Oval", "Adelaide", "Australia", 53583),
        ("Gaddafi Stadium", "Lahore", "Pakistan", 27000),
        ("National Stadium", "Karachi", "Pakistan", 34228),
        ("Newlands Cricket Ground", "Cape Town", "South Africa", 25000),
        ("SuperSport Park", "Centurion", "South Africa", 22000),
        ("Eden Park", "Auckland", "New Zealand", 42000),
        ("Basin Reserve", "Wellington", "New Zealand", 11600),
        ("Kensington Oval", "Bridgetown", "West Indies", 28000),
    ]
    cursor.executemany(
        "INSERT INTO venues (name, city, country, capacity) VALUES (?,?,?,?)", venues
    )

    # Players
    players = [
        ("Virat Kohli", 1, "Batsman", "Right-handed", "Right-arm medium", "1988-11-05", "Indian"),
        ("Rohit Sharma", 1, "Batsman", "Right-handed", "Right-arm off-break", "1987-04-30", "Indian"),
        ("Jasprit Bumrah", 1, "Bowler", "Right-handed", "Right-arm fast", "1993-12-06", "Indian"),
        ("Ravindra Jadeja", 1, "All-rounder", "Left-handed", "Slow left-arm orthodox", "1988-12-06", "Indian"),
        ("KL Rahul", 1, "Batsman", "Right-handed", "Right-arm off-break", "1992-04-18", "Indian"),
        ("Hardik Pandya", 1, "All-rounder", "Right-handed", "Right-arm fast-medium", "1993-10-11", "Indian"),
        ("Shubman Gill", 1, "Batsman", "Right-handed", "Right-arm off-break", "1999-09-08", "Indian"),
        ("Mohammed Siraj", 1, "Bowler", "Right-handed", "Right-arm fast-medium", "1994-03-13", "Indian"),
        ("Shreyas Iyer", 1, "Batsman", "Right-handed", "Right-arm leg-break", "1994-12-06", "Indian"),
        ("Rishabh Pant", 1, "Wicket-keeper", "Left-handed", "Right-arm medium", "1997-10-04", "Indian"),
        ("Steve Smith", 2, "Batsman", "Right-handed", "Right-arm leg-break", "1989-06-02", "Australian"),
        ("Pat Cummins", 2, "All-rounder", "Right-handed", "Right-arm fast", "1993-05-08", "Australian"),
        ("David Warner", 2, "Batsman", "Left-handed", "Right-arm off-break", "1986-10-27", "Australian"),
        ("Mitchell Starc", 2, "Bowler", "Left-handed", "Left-arm fast", "1990-01-30", "Australian"),
        ("Travis Head", 2, "Batsman", "Left-handed", "Right-arm off-break", "1993-12-29", "Australian"),
        ("Joe Root", 3, "Batsman", "Right-handed", "Right-arm off-break", "1990-12-30", "English"),
        ("Ben Stokes", 3, "All-rounder", "Left-handed", "Right-arm fast-medium", "1991-06-04", "English"),
        ("Jofra Archer", 3, "Bowler", "Right-handed", "Right-arm fast", "1995-04-01", "English"),
        ("Babar Azam", 4, "Batsman", "Right-handed", "Right-arm off-break", "1994-10-15", "Pakistani"),
        ("Shaheen Afridi", 4, "Bowler", "Left-handed", "Left-arm fast", "2000-04-06", "Pakistani"),
        ("Temba Bavuma", 5, "Batsman", "Right-handed", "Right-arm medium", "1990-05-17", "South African"),
        ("Kagiso Rabada", 5, "Bowler", "Right-handed", "Right-arm fast", "1995-05-25", "South African"),
        ("Kane Williamson", 6, "Batsman", "Right-handed", "Right-arm off-break", "1990-08-08", "New Zealander"),
        ("Trent Boult", 6, "Bowler", "Left-handed", "Left-arm fast-medium", "1989-07-22", "New Zealander"),
        ("Chris Gayle", 7, "Batsman", "Left-handed", "Right-arm off-break", "1979-09-21", "Jamaican"),
    ]
    cursor.executemany(
        "INSERT INTO players (full_name, team_id, playing_role, batting_style, bowling_style, date_of_birth, nationality) VALUES (?,?,?,?,?,?,?)",
        players,
    )

    # Series
    import random, datetime
    series_list = [
        ("India vs Australia Test Series 2024", "India", "Test", "2024-11-22", "2024-12-30", 5),
        ("ICC Cricket World Cup 2023", "India", "ODI", "2023-10-05", "2023-11-19", 48),
        ("India vs England T20 Series 2024", "India", "T20", "2024-01-26", "2024-02-04", 5),
        ("The Ashes 2023", "England", "Test", "2023-06-16", "2023-07-31", 5),
        ("IPL 2024", "India", "T20", "2024-03-22", "2024-05-26", 74),
        ("Asia Cup 2023", "Pakistan", "ODI", "2023-08-30", "2023-09-17", 13),
        ("Pakistan vs New Zealand ODI 2024", "Pakistan", "ODI", "2024-04-12", "2024-04-24", 5),
        ("South Africa vs West Indies T20 2024", "South Africa", "T20", "2024-03-28", "2024-04-02", 4),
    ]
    cursor.executemany(
        "INSERT INTO series (series_name, host_country, match_type, start_date, end_date, total_matches) VALUES (?,?,?,?,?,?)",
        series_list,
    )

    # Matches (sample)
    matches = [
        (1, "1st Test - India vs Australia", 1, 2, 4, "2024-11-22", "Test", "Completed", 1, "bat", 2, 295, "runs"),
        (1, "2nd Test - India vs Australia", 1, 2, 1, "2024-12-06", "Test", "Completed", 2, "bowl", 1, 7, "wickets"),
        (1, "3rd Test - India vs Australia", 1, 2, 8, "2024-12-14", "Test", "Completed", 1, "bat", 1, 184, "runs"),
        (2, "Final - India vs Australia ODI WC", 1, 2, 4, "2023-11-19", "ODI", "Completed", 2, "bowl", 1, 6, "wickets"),
        (3, "1st T20I - India vs England", 1, 3, 3, "2024-01-26", "T20", "Completed", 1, "bat", 1, 28, "runs"),
        (3, "2nd T20I - India vs England", 1, 3, 5, "2024-01-28", "T20", "Completed", 3, "bat", 3, 45, "runs"),
        (4, "1st Ashes Test", 2, 3, 6, "2023-06-16", "Test", "Completed", 3, "bat", 2, 2, "wickets"),
        (4, "2nd Ashes Test", 2, 3, 7, "2023-06-28", "Test", "Completed", 2, "bowl", 2, 43, "runs"),
        (6, "Asia Cup Final - India vs Pakistan", 1, 4, 11, "2023-09-17", "ODI", "Completed", 1, "bat", 1, 7, "wickets"),
        (7, "1st ODI - Pakistan vs New Zealand", 4, 6, 11, "2024-04-12", "ODI", "Completed", 6, "bat", 4, 21, "runs"),
    ]
    cursor.executemany(
        """INSERT INTO matches
           (series_id, description, team1_id, team2_id, venue_id, match_date, match_format,
            status, toss_winner_id, toss_decision, winner_id, victory_margin, victory_type)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        matches,
    )

    # Player Stats (bulk sample)
    random.seed(42)
    formats = ["Test", "ODI", "T20"]
    stat_rows = []
    for pid in range(1, 26):
        for mid in range(1, 11):
            fmt = random.choice(formats)
            runs = random.randint(0, 150)
            balls = max(runs, random.randint(10, 180))
            sr = round(runs / balls * 100, 2) if balls > 0 else 0
            wkts = random.randint(0, 5)
            ovrs = round(random.uniform(2, 10), 1)
            runs_c = random.randint(20, 80)
            eco = round(runs_c / ovrs, 2) if ovrs > 0 else 0
            stat_rows.append((
                pid, mid, fmt, 1,
                runs, balls, random.randint(0, 15), random.randint(0, 6),
                1, random.randint(1, 8), sr,
                wkts, ovrs, runs_c, eco,
                random.randint(0, 2), 0, random.randint(0, 1),
            ))
    cursor.executemany(
        """INSERT INTO player_stats
           (player_id, match_id, match_format, innings_number,
            runs_scored, balls_faced, fours, sixes, is_out, batting_position, strike_rate,
            wickets_taken, overs_bowled, runs_conceded, economy_rate,
            catches, stumpings, run_outs)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        stat_rows,
    )

    conn.commit()


def execute_query(query: str, params=()):
    """Execute a SELECT query and return results as a list of dicts."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        cols = [d[0] for d in cursor.description]
        rows = [dict(zip(cols, row)) for row in cursor.fetchall()]
        return rows, None
    except Exception as e:
        return [], str(e)
    finally:
        conn.close()


def execute_write(query: str, params=()):
    """Execute INSERT / UPDATE / DELETE and return (success, error)."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return True, None
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()
