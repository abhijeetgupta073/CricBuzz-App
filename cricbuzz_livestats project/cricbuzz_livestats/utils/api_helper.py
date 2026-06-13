"""
Cricbuzz Cricket API helper (via RapidAPI).
All functions return (data, error). data is the parsed JSON or None.
"""

import requests
import streamlit as st

BASE_URL = "https://cricbuzz-cricket.p.rapidapi.com"


def get_api_key():
    """Resolve the RapidAPI key from .streamlit/secrets.toml."""
    return st.secrets.get("RAPIDAPI_KEY", "").strip()


def _headers():
    return {
        "X-RapidAPI-Key": get_api_key(),
        "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com",
    }


def _get(endpoint: str, params: dict = None):
    key = get_api_key()
    if not key:
        return None, "No RapidAPI key configured. Add RAPIDAPI_KEY to .streamlit/secrets.toml"

    url = f"{BASE_URL}/{endpoint}"
    try:
        r = requests.get(url, headers=_headers(), params=params or {}, timeout=15)
        if r.status_code == 403:
            return None, "403 Forbidden – check your RapidAPI key & subscription."
        if r.status_code == 429:
            return None, "429 Too Many Requests – API rate limit reached."
        r.raise_for_status()
        return r.json(), None
    except requests.exceptions.Timeout:
        return None, "Request timed out."
    except requests.exceptions.HTTPError as e:
        return None, f"HTTP error: {e}"
    except Exception as e:
        return None, str(e)


# ── Matches ───────────────────────────────────────────────────────────────────

def get_live_matches():
    return _get("matches/v1/live")


def get_recent_matches():
    return _get("matches/v1/recent")


def get_upcoming_matches():
    return _get("matches/v1/upcoming")


def get_match_scorecard(match_id):
    return _get(f"mcenter/v1/{match_id}/hscard")


def get_match_info(match_id):
    return _get(f"mcenter/v1/{match_id}")


# ── Players / Stats ───────────────────────────────────────────────────────────

def search_player(name: str):
    return _get("stats/v1/player/search", {"plrN": name})


def get_player_info(player_id):
    return _get(f"stats/v1/player/{player_id}")


def get_player_career(player_id):
    return _get(f"stats/v1/player/{player_id}/career")


def get_player_batting(player_id):
    return _get(f"stats/v1/player/{player_id}/batting")


def get_player_bowling(player_id):
    return _get(f"stats/v1/player/{player_id}/bowling")


# ── Rankings ──────────────────────────────────────────────────────────────────

def get_icc_rankings(category="batsmen", format_type="test", is_women=False):
    """category: batsmen | bowlers | allrounders | teams"""
    params = {"formatType": format_type, "isWomen": "1" if is_women else "0"}
    return _get(f"stats/v1/rankings/{category}", params)


# ── Series ────────────────────────────────────────────────────────────────────

def get_series_list(year=None):
    endpoint = "series/v1/international"
    return _get(endpoint)


def get_series_matches(series_id):
    return _get(f"series/v1/{series_id}")
