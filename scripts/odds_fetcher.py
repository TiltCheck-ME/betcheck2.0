"""
Odds Fetcher Script
Fetches NBA odds from The Odds API (free tier)
"""
import httpx
import os
from datetime import datetime
from typing import Dict, List, Optional

# The Odds API (requires API key in .env)
ODDS_API_BASE = "https://api.the-odds-api.com/v4"

# API key from environment
ODDS_API_KEY = os.getenv("ODDS_API_KEY", "")


def fetch_nba_odds(sport: str = "basketball_nba") -> List[Dict]:
    """
    Fetch current NBA odds from The Odds API
    
    Args:
        sport: Sport identifier (default: basketball_nba)
    
    Returns:
        List of odds dictionaries for each game
    """
    if not ODDS_API_KEY:
        print("Warning: ODDS_API_KEY not set. Using mock odds data.")
        return []
    
    endpoint = f"{ODDS_API_BASE}/odds"
    params = {
        "apiKey": ODDS_API_KEY,
        "sport": sport,
        "region": "us",
        "market": "h2h,spreads,totals"
    }
    
    with httpx.Client() as client:
        try:
            response = client.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            print(f"HTTP Error fetching odds: {e}")
            return []
        except Exception as e:
            print(f"Error fetching odds: {e}")
            return []


def parse_odds_data(odds_response: List[Dict]) -> Dict[str, Dict]:
    """
    Parse odds API response into usable format
    
    Args:
        odds_response: Raw response from The Odds API
    
    Returns:
        Dictionary mapping game_id to parsed odds
    """
    parsed_odds = {}
    
    for game_odds in odds_response:
        game_id = game_odds.get("id")
        if not game_id:
            continue
        
        # Get the best odds across bookmakers
        bookmakers = game_odds.get("bookmakers", [])
        if not bookmakers:
            continue
        
        # Parse markets
        h2h_odds = {"home": None, "away": None}
        spreads = {"home": None, "away": None}
        totals = None
        
        for bookmaker in bookmakers:
            markets = bookmaker.get("markets", [])
            
            for market in markets:
                outcomes = market.get("outcomes", [])
                
                if market.get("key") == "h2h":
                    for outcome in outcomes:
                        if outcome.get("name") == game_odds.get("home_team"):
                            h2h_odds["home"] = outcome.get("price")
                        elif outcome.get("name") == game_odds.get("away_team"):
                            h2h_odds["away"] = outcome.get("price")
                
                elif market.get("key") == "spreads":
                    for outcome in outcomes:
                        if outcome.get("name") == game_odds.get("home_team"):
                            spreads["home"] = {
                                "point": outcome.get("point"),
                                "price": outcome.get("price")
                            }
                        elif outcome.get("name") == game_odds.get("away_team"):
                            spreads["away"] = {
                                "point": outcome.get("point"),
                                "price": outcome.get("price")
                            }
                
                elif market.get("key") == "totals":
                    for outcome in outcomes:
                        if outcome.get("name") == "Over":
                            totals = {
                                "line": outcome.get("point"),
                                "price": outcome.get("price")
                            }
                            break
        
        parsed_odds[game_id] = {
            "home_ml": h2h_odds["home"],
            "away_ml": h2h_odds["away"],
            "home_spread": spreads["home"],
            "away_spread": spreads["away"],
            "over_under": totals,
            "last_updated": datetime.now().isoformat(),
            "bookmakers": len(bookmakers)
        }
    
    return parsed_odds


def get_best_odds(odds_data: Dict, bet_type: str = "h2h") -> Dict:
    """
    Get the best odds for a specific bet type
    
    Args:
        odds_data: Parsed odds dictionary
        bet_type: Type of bet (h2h, spread, totals)
    
    Returns:
        Best odds available
    """
    best = {}
    
    if bet_type == "h2h":
        if odds_data.get("home_ml"):
            best["home"] = odds_data["home_ml"]
        if odds_data.get("away_ml"):
            best["away"] = odds_data["away_ml"]
    
    elif bet_type == "spread":
        if odds_data.get("home_spread"):
            best["home"] = odds_data["home_spread"]
        if odds_data.get("away_spread"):
            best["away"] = odds_data["away_spread"]
    
    elif bet_type == "totals":
        if odds_data.get("over_under"):
            best["over_under"] = odds_data["over_under"]
    
    return best


def generate_affiliate_link(game_id: str, bookmaker: str = "draftkings") -> str:
    """
    Generate affiliate link for a bookmaker
    
    Args:
        game_id: ESPN game ID
        bookmaker: Bookmaker name
    
    Returns:
        Affiliate link URL
    """
    affiliate_links = {
        "draftkings": f"https://sportsbook.draftkings.com/leagues/basketball/nba?externalRegParam={game_id}",
        "fanduel": f"https://sportsbook.fanduel.com/basketball/nba?affiliateId={game_id}",
        "betmgm": f"https://sportsbook.betmgm.com/en/sports/basketball/nba?affiliateId={game_id}",
        "caesars": f"https://sportsbook.caesars.com/nba/basketball?affiliateId={game_id}"
    }
    
    return affiliate_links.get(bookmaker, affiliate_links["draftkings"])


# Mock data for development/MVP
def get_mock_odds() -> Dict:
    """Return mock odds for MVP development"""
    return {
        "home_ml": -110,
        "away_ml": -110,
        "home_spread": -2.5,
        "away_spread": +2.5,
        "over_under": 225.5,
        "last_updated": datetime.now().isoformat()
    }


if __name__ == "__main__":
    # Test the fetcher
    print("Fetching NBA odds...")
    
    # Check for API key
    if not ODDS_API_KEY:
        print("Using mock odds (set ODDS_API_KEY for real data)")
        print("\nMock odds:")
        mock = get_mock_odds()
        for key, value in mock.items():
            print(f"  {key}: {value}")
    else:
        odds = fetch_nba_odds()
        print(f"Fetched odds for {len(odds)} games")
        
        for game_odds in odds[:3]:
            print(f"\nGame: {game_odds.get('home_team')} vs {game_odds.get('away_team')}")
            print(f"  Bookmakers: {len(game_odds.get('bookmakers', []))}")

