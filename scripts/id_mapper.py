"""
ID Mapper - Maps ESPN game IDs to The Odds API IDs
Handles the mismatch between different API providers
"""
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import httpx

# ESPN scoreboard API
ESPN_NBA_SCOREBOARD = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"

# Known team name mappings
TEAM_NAME_MAP = {
    # Full names to abbreviations
    "Atlanta Hawks": "ATL",
    "Boston Celtics": "BOS",
    "Brooklyn Nets": "BKN",
    "Charlotte Hornets": "CHA",
    "Chicago Bulls": "CHI",
    "Cleveland Cavaliers": "CLE",
    "Dallas Mavericks": "DAL",
    "Denver Nuggets": "DEN",
    "Detroit Pistons": "DET",
    "Golden State Warriors": "GSW",
    "Houston Rockets": "HOU",
    "Indiana Pacers": "IND",
    "LA Clippers": "LAC",
    "Los Angeles Clippers": "LAC",
    "LA Lakers": "LAL",
    "Los Angeles Lakers": "LAL",
    "Memphis Grizzlies": "MEM",
    "Miami Heat": "MIA",
    "Milwaukee Bucks": "MIL",
    "Minnesota Timberwolves": "MIN",
    "New Orleans Pelicans": "NOP",
    "New York Knicks": "NYK",
    "Oklahoma City Thunder": "OKC",
    "Orlando Magic": "ORL",
    "Philadelphia 76ers": "PHI",
    "Phoenix Suns": "PHX",
    "Portland Trail Blazers": "POR",
    "Sacramento Kings": "SAC",
    "San Antonio Spurs": "SAS",
    "Toronto Raptors": "TOR",
    "Utah Jazz": "UTA",
    "Washington Wizards": "WAS",
    # Short names
    "Hawks": "ATL",
    "Celtics": "BOS",
    "Nets": "BKN",
    "Hornets": "CHA",
    "Bulls": "CHI",
    "Cavaliers": "CLE",
    "Mavericks": "DAL",
    "Nuggets": "DEN",
    "Pistons": "DET",
    "Warriors": "GSW",
    "Rockets": "HOU",
    "Pacers": "IND",
    "Clippers": "LAC",
    "Lakers": "LAL",
    "Grizzlies": "MEM",
    "Heat": "MIA",
    "Bucks": "MIL",
    "Timberwolves": "MIN",
    "Pelicans": "NOP",
    "Knicks": "NYK",
    "Thunder": "OKC",
    "Magic": "ORL",
    "76ers": "PHI",
    "Suns": "PHX",
    "Trail Blazers": "POR",
    "Kings": "SAC",
    "Spurs": "SAS",
    "Raptors": "TOR",
    "Jazz": "UTA",
    "Wizards": "WAS",
}


class IDMapper:
    """Maps ESPN game IDs to Odds API IDs"""
    
    def __init__(self, odds_api_key: str = ""):
        self.odds_api_key = odds_api_key
        self._cache: Dict[str, Dict] = {}
        self._cacheExpiry = 3600  # 1 hour
    
    def _normalize_team_name(self, team_name: str) -> str:
        """Normalize team name to abbreviation"""
        return TEAM_NAME_MAP.get(team_name, team_name)
    
    def _parse_espn_date(self, date_str: str) -> datetime:
        """Parse ESPN date format"""
        try:
            return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        except:
            return datetime.now()
    
    async def fetch_odds_games(self, sport: str = "basketball_nba") -> List[Dict]:
        """Fetch current games from Odds API"""
        if not self.odds_api_key:
            return []
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"https://api.the-odds-api.com/v4/sports/{sport}/odds",
                    params={
                        "apiKey": self.odds_api_key,
                        "region": "us",
                        "market": "h2h"
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                print(f"Error fetching odds games: {e}")
                return []
    
    async def fetch_espn_games(self) -> List[Dict]:
        """Fetch current games from ESPN"""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(ESPN_NBA_SCOREBOARD, timeout=10.0)
                response.raise_for_status()
                data = response.json()
                return data.get("events", [])
            except Exception as e:
                print(f"Error fetching ESPN games: {e}")
                return []
    
    async def build_id_mapping(self, sport: str = "basketball_nba") -> Dict[str, str]:
        """
        Build mapping between ESPN IDs and Odds API IDs
        
        Strategy:
        1. Match by teams + game date
        2. Match by approximate start time
        """
        mapping = {}
        
        # Fetch from both APIs
        odds_games = await self.fetch_odds_games(sport)
        espn_games = await self.fetch_espn_games()
        
        if not odds_games or not espn_games:
            return mapping
        
        # Build lookup from odds games
        odds_lookup: Dict[Tuple[str, str, str], str] = {}  # (home, away, date) -> id
        for game in odds_games:
            home = self._normalize_team_name(game.get("home_team", ""))
            away = self._normalize_team_name(game.get("away_team", ""))
            date = game.get("commence_time", "")[:10]  # YYYY-MM-DD
            odds_lookup[(home, away, date)] = game.get("id")
            # Also check reverse (home/away can be swapped)
            odds_lookup[(away, home, date)] = game.get("id")
        
        # Match ESPN games to odds games
        for event in espn_games:
            espn_id = event.get("id", "")
            competition = event.get("competitions", [{}])[0]
            
            # Get teams
            home_team = ""
            away_team = ""
            for comp in competition.get("competitors", []):
                team = comp.get("team", {})
                name = team.get("shortDisplayName", team.get("name", ""))
                if comp.get("homeAway") == "home":
                    home_team = self._normalize_team_name(name)
                else:
                    away_team = self._normalize_team_name(name)
            
            # Get date
            date_str = event.get("date", "")[:10]
            
            # Try to find match
            lookup_key = (home_team, away_team, date_str)
            odds_id = odds_lookup.get(lookup_key)
            
            if odds_id:
                mapping[espn_id] = odds_id
            else:
                # Try fuzzy matching by teams only (ignore date)
                for key, oid in odds_lookup.items():
                    if key[0] == home_team and key[1] == away_team:
                        mapping[espn_id] = oid
                        break
        
        self._cache = {
            "mapping": mapping,
            "timestamp": datetime.now().timestamp()
        }
        
        return mapping
    
    def get_odds_id(self, espn_id: str) -> Optional[str]:
        """Get Odds API ID for an ESPN ID"""
        if not self._cache:
            return None
        
        mapping = self._cache.get("mapping", {})
        return mapping.get(espn_id)
    
    def is_cache_valid(self) -> bool:
        """Check if cache is still valid"""
        if not self._cache:
            return False
        timestamp = self._cache.get("timestamp", 0)
        return (datetime.now().timestamp() - timestamp) < self._cacheExpiry


# Simple team matcher for fallback
def match_team_to_odds_api(team_name: str, odds_teams: List[str]) -> Optional[str]:
    """
    Try to match a team name to Odds API format
    
    Args:
        team_name: Team name from ESPN
        odds_teams: Available team names from Odds API
    
    Returns:
        Matched team name or None
    """
    # Direct match
    for od_team in odds_teams:
        if team_name.lower() in od_team.lower() or od_team.lower() in team_name.lower():
            return od_team
    
    # Try abbreviation
    abbrev = TEAM_NAME_MAP.get(team_name, "")
    if abbrev:
        for od_team in odds_teams:
            if abbrev.lower() in od_team.lower():
                return od_team
    
    # Try partial match
    for od_team in odds_teams:
        # Check if first 3-4 chars match
        if team_name[:3].lower() == od_team[:3].lower():
            return od_team
    
    return None


# Fallback odds fetcher with ID matching
async def fetch_odds_with_fallback(espn_game_id: str, home_team: str, away_team: str,
                                     odds_api_key: str = "") -> Optional[Dict]:
    """
    Fetch odds with fallback when IDs don't match
    
    Returns odds data or None if unavailable
    """
    if not odds_api_key:
        return None
    
    mapper = IDMapper(odds_api_key)
    
    # Try to get mapped ID
    odds_id = mapper.get_odds_id(espn_game_id)
    
    if not odds_id:
        # Build mapping on the fly
        await mapper.build_id_mapping()
        odds_id = mapper.get_odds_id(espn_game_id)
    
    if odds_id:
        # Fetch specific game odds
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"https://api.the-odds-api.com/v4/sports/basketball_nba/odds",
                    params={
                        "apiKey": odds_api_key,
                        "region": "us",
                        "gameIds": odds_id
                    },
                    timeout=10.0
                )
                if response.status_code == 200:
                    data = response.json()
                    if data:
                        return parse_odds_response(data[0])
            except Exception as e:
                print(f"Error fetching odds: {e}")
    
    # Final fallback: fetch all and filter
    return await fetch_odds_by_teams(home_team, away_team, odds_api_key)


async def fetch_odds_by_teams(home_team: str, away_team: str, 
                               odds_api_key: str) -> Optional[Dict]:
    """Fetch odds by matching teams"""
    if not odds_api_key:
        return None
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"https://api.the-odds-api.com/v4/sports/basketball_nba/odds",
                params={
                    "apiKey": odds_api_key,
                    "region": "us"
                },
                timeout=10.0
            )
            response.raise_for_status()
            games = response.json()
            
            # Find matching game
            for game in games:
                game_home = game.get("home_team", "")
                game_away = game.get("away_team", "")
                
                # Try to match
                if ((home_team.lower() in game_home.lower() or game_home.lower() in home_team.lower()) and
                    (away_team.lower() in game_away.lower() or game_away.lower() in away_team.lower())):
                    return parse_odds_response(game)
            
            return None
        except Exception as e:
            print(f"Error fetching odds by teams: {e}")
            return None


def parse_odds_response(game_odds: Dict) -> Dict:
    """Parse odds API response into usable format"""
    best_odds = {"home_ml": None, "away_ml": None, "home_spread": None, "away_spread": None, "over_under": None}
    
    for bookmaker in game_odds.get("bookmakers", []):
        for market in bookmaker.get("markets", []):
            if market.get("key") == "h2h":
                for outcome in market.get("outcomes", []):
                    if outcome.get("name") == game_odds.get("home_team"):
                        best_odds["home_ml"] = outcome.get("price")
                    elif outcome.get("name") == game_odds.get("away_team"):
                        best_odds["away_ml"] = outcome.get("price")
            elif market.get("key") == "spreads":
                for outcome in market.get("outcomes", []):
                    if outcome.get("name") == game_odds.get("home_team"):
                        best_odds["home_spread"] = outcome.get("point")
                    elif outcome.get("name") == game_odds.get("away_team"):
                        best_odds["away_spread"] = outcome.get("point")
            elif market.get("key") == "totals":
                for outcome in market.get("outcomes", []):
                    if outcome.get("name") == "Over":
                        best_odds["over_under"] = outcome.get("point")
                        break
    
    return best_odds


if __name__ == "__main__":
    import asyncio
    
    mapper = IDMapper()
    
    print("Building ID mapping...")
    mapping = asyncio.run(mapper.build_id_mapping())
    
    print(f"\nMapped {len(mapping)} games:")
    for espn_id, odds_id in list(mapping.items())[:5]:
        print(f"  ESPN {espn_id} -> Odds API {odds_id}")

