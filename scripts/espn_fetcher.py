"""
ESPN NBA Games Fetcher Script
Fetches upcoming NBA games from ESPN public API
"""
import httpx
from datetime import datetime
from typing import List, Dict, Optional

# ESPN API endpoints
ESPN_NBA_SCOREBOARD = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
ESPN_NBA_TEAMS = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams"


def fetch_nba_games(days: int = 7) -> List[Dict]:
    """
    Fetch upcoming NBA games from ESPN scoreboard
    
    Args:
        days: Number of days to look ahead
    
    Returns:
        List of game dictionaries
    """
    with httpx.Client() as client:
        try:
            response = client.get(ESPN_NBA_SCOREBOARD)
            response.raise_for_status()
            data = response.json()
            
            games = []
            events = data.get("events", [])
            
            for event in events:
                competition = event.get("competitions", [{}])[0]
                status = event.get("status", {})
                
                # Parse teams
                competitors = competition.get("competitors", [])
                home_team = None
                away_team = None
                home_logo = None
                away_logo = None
                
                for comp in competitors:
                    team = comp.get("team", {})
                    if comp.get("homeAway") == "home":
                        home_team = team.get("shortDisplayName", "Home")
                        home_logo = team.get("logo", "")
                    else:
                        away_team = team.get("shortDisplayName", "Away")
                        away_logo = team.get("logo", "")
                
                # Parse date
                date_str = event.get("date", "")
                try:
                    game_date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    # Only include games within our window
                    days_ahead = (game_date - datetime.now()).days
                    if days_ahead < 0:
                        continue
                    formatted_date = game_date.strftime("%Y-%m-%d %H:%M:%S")
                except:
                    formatted_date = date_str
                
                # Status
                game_status = status.get("displayState", "scheduled")
                
                game_data = {
                    "id": event.get("id", ""),
                    "home_team": home_team or "TBD",
                    "away_team": away_team or "TBD",
                    "home_logo": home_logo,
                    "away_logo": away_logo,
                    "status": game_status,
                    "start_time": formatted_date,
                    "venue": competition.get("venue", {}).get("fullName", ""),
                    "league": "NBA"
                }
                games.append(game_data)
            
            return games
            
        except httpx.HTTPError as e:
            print(f"HTTP Error fetching NBA games: {e}")
            return []
        except Exception as e:
            print(f"Error fetching NBA games: {e}")
            return []


def fetch_team_info(team_id: str) -> Optional[Dict]:
    """
    Fetch information about a specific NBA team
    
    Args:
        team_id: ESPN team ID
    
    Returns:
        Team information dictionary
    """
    with httpx.Client() as client:
        try:
            response = client.get(f"{ESPN_NBA_TEAMS}/{team_id}")
            response.raise_for_status()
            data = response.json()
            
            team = data.get("team", {})
            return {
                "id": team.get("id"),
                "name": team.get("name"),
                "short_name": team.get("shortDisplayName"),
                "logo": team.get("logo"),
                "abbreviation": team.get("abbreviation"),
                "location": team.get("location"),
                "color": team.get("color"),
                "record": team.get("record", {}).get("summary", "")
            }
        except Exception as e:
            print(f"Error fetching team {team_id}: {e}")
            return None


def get_team_records() -> Dict[str, str]:
    """
    Get current team records for all NBA teams
    
    Returns:
        Dictionary mapping team short names to records
    """
    records = {}
    with httpx.Client() as client:
        try:
            response = client.get(ESPN_NBA_TEAMS)
            response.raise_for_status()
            data = response.json()
            
            for team in data.get("sports", [{}]).get("leagues", [{}]).get("teams", []):
                team_info = team.get("team", {})
                short_name = team_info.get("shortDisplayName")
                record = team_info.get("record", {}).get("summary", "")
                if short_name:
                    records[short_name] = record
            
            return records
        except Exception as e:
            print(f"Error fetching team records: {e}")
            return {}


if __name__ == "__main__":
    # Test the fetcher
    print("Fetching upcoming NBA games...")
    games = fetch_nba_games()
    
    for game in games:
        print(f"\n{game['away_team']} @ {game['home_team']}")
        print(f"  Time: {game['start_time']}")
        print(f"  Status: {game['status']}")
        print(f"  Venue: {game['venue']}")
    
    print(f"\nTotal games fetched: {len(games)}")

