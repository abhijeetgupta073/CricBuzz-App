"""
Parsing helpers: convert raw Cricbuzz API JSON responses into
flat, easy-to-use Python structures (lists of dicts).
"""


def parse_matches_response(data: dict) -> list[dict]:
    """
    Cricbuzz 'matches/v1/...' responses look like:
    {
      "typeMatches": [
        {
          "matchType": "International",
          "seriesMatches": [
            {
              "seriesAdWrapper": {
                "seriesName": "...",
                "matches": [
                  { "matchInfo": {...}, "matchScore": {...} }
                ]
              }
            }
          ]
        }
      ]
    }

    Returns a flat list of dicts:
    [{
       "match_id", "label", "series_name", "match_desc", "match_format",
       "team1", "team2", "venue_ground", "venue_city", "status", "state",
       "raw"
    }, ...]
    """
    results = []
    if not data:
        return results

    for type_match in data.get("typeMatches", []):
        for series_match in type_match.get("seriesMatches", []):
            wrapper = series_match.get("seriesAdWrapper", series_match)
            series_name = wrapper.get("seriesName", "")
            for m in wrapper.get("matches", []):
                mi = m.get("matchInfo", {})
                if not mi:
                    continue

                team1 = mi.get("team1", {})
                team2 = mi.get("team2", {})
                t1_name = team1.get("teamName") or team1.get("teamSName") or "Team 1"
                t2_name = team2.get("teamName") or team2.get("teamSName") or "Team 2"

                match_desc = mi.get("matchDesc", "Match")
                state = mi.get("state", "")
                status = mi.get("status", "")

                label = f"{t1_name} vs {t2_name} - {match_desc}"
                if state:
                    label += f" ({state})"

                venue = mi.get("venueInfo", {})

                results.append({
                    "match_id": mi.get("matchId"),
                    "label": label,
                    "series_name": series_name,
                    "match_desc": match_desc,
                    "match_format": mi.get("matchFormat", ""),
                    "team1": t1_name,
                    "team2": t2_name,
                    "venue_ground": venue.get("ground", ""),
                    "venue_city": venue.get("city", ""),
                    "status": status,
                    "state": state,
                    "raw": m,
                })
    return results


def parse_match_score(match_raw: dict) -> dict:
    """
    Extract current score per innings from a single match raw dict
    (matchInfo + matchScore).

    Returns:
    {
      "team1": {"name", "innings": [{"runs","wickets","overs"}]},
      "team2": {...}
    }
    """
    mi = match_raw.get("matchInfo", {})
    score = match_raw.get("matchScore", {})

    team1 = mi.get("team1", {})
    team2 = mi.get("team2", {})

    def _innings_list(team_score: dict):
        innings = []
        for key, val in (team_score or {}).items():
            if key.startswith("inngs"):
                innings.append({
                    "runs": val.get("runs", 0),
                    "wickets": val.get("wickets", 0),
                    "overs": val.get("overs", 0),
                })
        return innings

    return {
        "team1": {
            "name": team1.get("teamName") or team1.get("teamSName", "Team 1"),
            "innings": _innings_list(score.get("team1Score", {})),
        },
        "team2": {
            "name": team2.get("teamName") or team2.get("teamSName", "Team 2"),
            "innings": _innings_list(score.get("team2Score", {})),
        },
    }


def parse_scorecard(data: dict) -> list[dict]:
    """
    Parse a match scorecard response (mcenter/v1/{id}/hscard) into
    a list of innings dicts:
    [{
        "innings_number", "batting_team", "bowling_team",
        "score", "overs", "run_rate", "extras",
        "batsmen": [{"name","runs","balls","fours","sixes","sr","dismissal"}],
        "bowlers": [{"name","overs","maidens","runs","wickets","economy"}]
    }, ...]
    """
    innings_out = []
    if not data:
        return innings_out

    scorecards = data.get("scoreCard", [])
    for idx, inn in enumerate(scorecards, start=1):
        bat_team = inn.get("batTeamDetails", {})
        bowl_team = inn.get("bowlTeamDetails", {})

        bat_team_name = bat_team.get("batTeamName", "")
        bowl_team_name = bowl_team.get("bowlTeamName", "")

        score_info = inn.get("scoreDetails", {})

        batsmen = []
        bat_players = bat_team.get("batsmenData", {})
        for _, b in bat_players.items():
            batsmen.append({
                "name": b.get("batName", ""),
                "runs": b.get("runs", 0),
                "balls": b.get("balls", 0),
                "fours": b.get("fours", 0),
                "sixes": b.get("sixes", 0),
                "sr": b.get("strikeRate", 0),
                "dismissal": b.get("outDesc", ""),
            })

        bowlers = []
        bowl_players = bowl_team.get("bowlersData", {})
        for _, bw in bowl_players.items():
            bowlers.append({
                "name": bw.get("bowlName", ""),
                "overs": bw.get("overs", 0),
                "maidens": bw.get("maidens", 0),
                "runs": bw.get("runs", 0),
                "wickets": bw.get("wickets", 0),
                "economy": bw.get("economy", 0),
            })

        innings_out.append({
            "innings_number": idx,
            "batting_team": bat_team_name,
            "bowling_team": bowl_team_name,
            "score": score_info.get("runs", 0),
            "wickets": score_info.get("wickets", 0),
            "overs": score_info.get("overs", 0),
            "run_rate": score_info.get("runRate", 0),
            "extras": score_info.get("extrasRuns", 0),
            "batsmen": batsmen,
            "bowlers": bowlers,
        })

    return innings_out


def parse_player_search(data: dict) -> list[dict]:
    """
    Parse stats/v1/player/search response into a list of
    {"id","name","team_name","image_id"}.
    """
    out = []
    if not data:
        return out
    for p in data.get("player", []):
        out.append({
            "id": p.get("id"),
            "name": p.get("name", ""),
            "team_name": p.get("teamName", ""),
            "image_id": p.get("faceImageId", ""),
        })
    return out


def parse_player_info(data: dict) -> dict:
    """Flatten player profile info."""
    if not data:
        return {}
    return {
        "name": data.get("name", ""),
        "nickname": data.get("nickName", ""),
        "role": data.get("role", ""),
        "bat": data.get("bat", ""),
        "bowl": data.get("bowl", ""),
        "dob": data.get("DoB", ""),
        "birthplace": data.get("birthPlace", ""),
        "intl_team": data.get("intlTeam", ""),
        "teams": data.get("teams", ""),
        "height": data.get("height", ""),
        "image_id": data.get("faceImageId", ""),
        "bio": data.get("bio", ""),
        "rankings": data.get("rankings", {}),
    }


def parse_career_stats(data: dict) -> dict:
    """
    Parse stats/v1/player/{id}/batting or /bowling response into
    a {format: {stat_name: value}} dict, e.g.:
    {"Test": {"Matches": "100", "Runs": "8000", ...}, "ODI": {...}}
    """
    out = {}
    if not data:
        return out
    headers = data.get("headers", [])  # e.g. ["", "Test", "ODI", "T20", "IPL"]
    rows = data.get("values", [])      # e.g. [{"values": ["Matches","100","250","90","200"]}, ...]

    formats = headers[1:] if len(headers) > 1 else []
    for fmt in formats:
        out[fmt] = {}

    for row in rows:
        vals = row.get("values", [])
        if not vals:
            continue
        stat_name = vals[0]
        for i, fmt in enumerate(formats, start=1):
            if i < len(vals):
                out[fmt][stat_name] = vals[i]

    return out


def parse_rankings(data: dict) -> list[dict]:
    """
    Parse stats/v1/rankings/{batsmen|bowlers|allrounders|teams} into
    a list of {"rank","name","team","rating","points"}.
    """
    out = []
    if not data:
        return out

    for r in data.get("rank", []):
        out.append({
            "rank": r.get("rank", ""),
            "name": r.get("name", ""),
            "team": r.get("country", r.get("team", "")),
            "rating": r.get("rating", ""),
            "points": r.get("points", ""),
            "player_id": r.get("playerId", r.get("id", "")),
        })
    return out
