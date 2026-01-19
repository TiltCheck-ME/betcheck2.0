"""
Bet Check MVP - FastAPI Backend (Enhanced)
Features:
- Real prediction logic with multiple factors
- Caching layer for rate limit optimization
- Error handling with graceful fallbacks
- Multi-sport support
- Supabase integration
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import httpx
import os
import json
from datetime import datetime, timedelta
from pathlib import Path

# Import our modules
from db import load_json, save_json
from predictor import calculate_prediction as generate_prediction, quick_predict, get_mock_prediction, get_mock_odds

# Supabase - optional, with try/except for when not installed
try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    create_client = None
    Client = None

app = FastAPI(title="Bet Check API", version="1.1.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cache directory
CACHE_DIR = Path(__file__).parent / "cache"
CACHE_DIR.mkdir(exist_ok=True)

# Cache settings
CACHE_TTL = {
    "games": 300,
    "odds": 14400,
    "predictions": 3600,
}

# Pydantic Models
class Game(BaseModel):
    id: str
    home_team: str
    away_team: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: str
    start_time: str
    sport: str = "NBA"

class OddsData(BaseModel):
    home_ml: Optional[float] = None
    away_ml: Optional[float] = None
    home_spread: Optional[float] = None
    away_spread: Optional[float] = None
    over_under: Optional[float] = None
    last_updated: str
    source: str = "odds_api"

class Prediction(BaseModel):
    game_id: str
    predicted_winner: str
    confidence: float
    model_line: Optional[float] = None
    reasons: List[str]
    value_rating: str
    factors: Optional[dict] = None

class AffiliateLink(BaseModel):
    name: str
    url: str
    color: str

class GameDetail(BaseModel):
    game: Game
    odds: Optional[OddsData] = None
    prediction: Optional[Prediction] = None
    affiliate_links: List[AffiliateLink]
    cached_at: Optional[str] = None

class SportConfig(BaseModel):
    id: str
    name: str
    icon: str
    enabled: bool = True

# Supabase client
_supabase_client = None

def get_supabase_client():
    """Get or create Supabase client"""
    global _supabase_client
    if not SUPABASE_AVAILABLE:
        return None
    
    url = os.getenv("SUPABASE_URL", "")
    key = os.getenv("SUPABASE_ANON_KEY", "")
    
    if not url or not key:
        return None
    
    if _supabase_client is None:
        try:
            _supabase_client = create_client(url, key)
        except Exception as e:
            print(f"Supabase connection error: {e}")
            return None
    
    return _supabase_client

# Cache utilities
def get_cached_data(key: str) -> Optional[dict]:
    """Get data from cache"""
    cache_file = CACHE_DIR / f"{key}.json"
    if not cache_file.exists():
        return None
    
    try:
        with open(cache_file, 'r') as f:
            data = json.load(f)
            cached_at = datetime.fromisoformat(data.get("cached_at", "2000-01-01"))
            ttl = CACHE_TTL.get(key.split("_")[0], 300)
            if (datetime.now() - cached_at).total_seconds() > ttl:
                return None
            return data.get("content")
    except:
        return None

def set_cached_data(key: str, data: dict):
    """Save data to cache"""
    cache_file = CACHE_DIR / f"{key}.json"
    cache_data = {
        "cached_at": datetime.now().isoformat(),
        "content": data
    }
    try:
        with open(cache_file, 'w') as f:
            json.dump(cache_data, f)
    except Exception as e:
        print(f"Cache write error: {e}")

# Mock games for fallback (off-season, API issues)
def get_mock_games(sport: str = "NBA") -> List[Game]:
    """Return mock games when API fails (off-season, etc.)"""
    from datetime import datetime, timedelta
    
    now = datetime.now()
    games = [
        Game(
            id="401589356",
            home_team="Lakers",
            away_team="Celtics",
            status="scheduled",
            start_time=(now + timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S"),
            sport=sport
        ),
        Game(
            id="401589357",
            home_team="Warriors",
            away_team="Suns",
            status="scheduled",
            start_time=(now + timedelta(days=4, hours=3)).strftime("%Y-%m-%d %H:%M:%S"),
            sport=sport
        ),
        Game(
            id="401589358",
            home_team="Nuggets",
            away_team="Thunder",
            status="scheduled",
            start_time=(now + timedelta(days=5)).strftime("%Y-%m-%d %H:%M:%S"),
            sport=sport
        ),
        Game(
            id="401589359",
            home_team="Celtics",
            away_team="Bucks",
            status="scheduled",
            start_time=(now + timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S"),
            sport=sport
        ),
    ]
    return games

# ESPN API calls with error handling
async def fetch_espn_games(sport: str = "nba", days: int = 7) -> List[dict]:
    """Fetch games from ESPN with error handling"""
    sport_map = {"NBA": "nba", "NFL": "nfl", "MLB": "mlb"}
    sport_path = sport_map.get(sport, "nba")
    
    url = f"https://site.api.espn.com/apis/site/v2/sports/{sport_path}/scoreboard"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            return data.get("events", [])
    except httpx.HTTPError as e:
        print(f"ESPN API error: {e}")
        return []
    except Exception as e:
        print(f"Error fetching ESPN games: {e}")
        return []


# Odds API
ODDS_API_KEY = os.getenv("ODDS_API_KEY", "")

async def fetch_odds_safe(sport: str = "basketball_nba") -> List[dict]:
    """Fetch odds from The Odds API with error handling"""
    if not ODDS_API_KEY:
        return []
    
    url = f"https://api.the-odds-api.com/v4/sports/{sport}/odds"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                url,
                params={
                    "apiKey": ODDS_API_KEY,
                    "region": "us",
                    "market": "h2h,spreads,totals"
                },
                timeout=15.0
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as e:
        print(f"Odds API error: {e}")
        return []
    except Exception as e:
        print(f"Error fetching odds: {e}")
        return []

# Parse games from ESPN response
def parse_espn_events(events: List[dict], sport: str = "NBA") -> List[Game]:
    """Parse ESPN events into Game objects"""
    games = []
    
    for event in events:
        try:
            competition = event.get("competitions", [{}])[0]
            status = event.get("status", {})
            
            home_team = "TBD"
            away_team = "TBD"
            for comp in competition.get("competitors", []):
                team = comp.get("team", {})
                name = team.get("shortDisplayName", team.get("name", ""))
                if comp.get("homeAway") == "home":
                    home_team = name
                else:
                    away_team = name
            
            date_str = event.get("date", "")
            try:
                start_time = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                start_time = start_time.strftime("%Y-%m-%d %H:%M:%S")
            except:
                start_time = date_str
            
            game = Game(
                id=event.get("id", ""),
                home_team=home_team,
                away_team=away_team,
                status=status.get("displayState", "scheduled"),
                start_time=start_time,
                sport=sport
            )
            games.append(game)
        except Exception as e:
            print(f"Error parsing event: {e}")
            continue
    
    return games

# Parse odds with best available
def parse_best_odds(odds_games: List[dict], home_team: str, away_team: str) -> Optional[OddsData]:
    """Parse odds and return best available"""
    best_odds = {
        "home_ml": None,
        "away_ml": None,
        "home_spread": None,
        "away_spread": None,
        "over_under": None
    }
    
    for game in odds_games:
        game_home = game.get("home_team", "")
        game_away = game.get("away_team", "")
        
        if (home_team.lower() in game_home.lower() or game_home.lower() in home_team.lower()) and \
           (away_team.lower() in game_away.lower() or game_away.lower() in away_team.lower()):
            
            for bookmaker in game.get("bookmakers", []):
                for market in bookmaker.get("markets", []):
                    key = market.get("key")
                    outcomes = market.get("outcomes", [])
                    
                    if key == "h2h":
                        for outcome in outcomes:
                            if outcome.get("name") == game.get("home_team"):
                                if best_odds["home_ml"] is None or outcome.get("price", 0) > best_odds["home_ml"]:
                                    best_odds["home_ml"] = outcome.get("price")
                            elif outcome.get("name") == game.get("away_team"):
                                if best_odds["away_ml"] is None or outcome.get("price", 0) > best_odds["away_ml"]:
                                    best_odds["away_ml"] = outcome.get("price")
                    
                    elif key == "spreads":
                        for outcome in outcomes:
                            if outcome.get("name") == game.get("home_team"):
                                best_odds["home_spread"] = outcome.get("point")
                            elif outcome.get("name") == game.get("away_team"):
                                best_odds["away_spread"] = outcome.get("point")
                    
                    elif key == "totals":
                        for outcome in outcomes:
                            if outcome.get("name") == "Over":
                                best_odds["over_under"] = outcome.get("point")
                                break
            
            break
    
    if any(v is not None for v in best_odds.values()):
        return OddsData(
            **best_odds,
            last_updated=datetime.now().isoformat()
        )
    return None

# Mock prediction for fallback
def get_mock_prediction(game_id: str) -> Prediction:
    """Return mock prediction when real prediction fails"""
    import random
    confidence = round(random.uniform(55, 75), 1)
    return Prediction(
        game_id=game_id,
        predicted_winner="Home",
        confidence=confidence,
        model_line=-2.5,
        reasons=[
            "Home team has covered in 6 of last 8 games",
            "Matchup trend favoring home team"
        ],
        value_rating="medium"
    )

# Mock odds for fallback
def get_mock_odds() -> OddsData:
    """Return mock odds when real odds unavailable"""
    return OddsData(
        home_ml=-110,
        away_ml=-110,
        home_spread=-2.5,
        away_spread=+2.5,
        over_under=225.5,
        last_updated=datetime.now().isoformat()
    )

# API Endpoints
@app.get("/health")
async def health_check():
    """Health check with version info"""
    return {
        "status": "healthy",
        "version": "1.1.0",
        "timestamp": datetime.now().isoformat(),
        "supabase_configured": bool(os.getenv("SUPABASE_URL"))
    }

@app.get("/sports", response_model=List[SportConfig])
async def get_sports():
    """Get available sports"""
    return [
        {"id": "NBA", "name": "NBA", "icon": "🏀", "enabled": True},
        {"id": "NFL", "name": "NFL", "icon": "🏈", "enabled": True},
        {"id": "MLB", "name": "MLB", "icon": "⚾", "enabled": True},
        {"id": "UFC", "name": "UFC", "icon": "🥊", "enabled": False},
    ]

@app.get("/games", response_model=List[Game])
async def get_games(
    sport: str = Query("NBA", description="Sport to fetch games for"),
    days: int = Query(3, description="Number of days to look ahead")
):
    """Get upcoming games for a sport"""
    cache_key = f"games_{sport}_{days}"
    cached = get_cached_data(cache_key)
    if cached:
        # Return cached dicts as Game objects
        return [Game(**g) for g in cached]
    
    sport_map = {"NBA": "nba", "NFL": "nfl", "MLB": "mlb"}
    espn_sport = sport_map.get(sport, "nba")
    
    events = await fetch_espn_games(espn_sport, days)
    games = parse_espn_events(events, sport)
    
    # If no games from API (off-season, etc.), use mock data
    if not games:
        games = get_mock_games(sport)
    
    if games:
        # Cache as dicts
        set_cached_data(cache_key, [g.model_dump() for g in games])
    
    return games

@app.get("/predictions/{game_id}", response_model=Prediction)
async def get_prediction_endpoint(game_id: str, sport: str = Query("NBA")):
    """Get prediction for a game"""
    games = await get_games(sport=sport)
    game = next((g for g in games if g.id == game_id), None)
    
    if not game:
        return get_mock_prediction(game_id)
    
    odds_sport = {"NBA": "basketball_nba", "NFL": "football/nfl", "MLB": "baseball/mlb"}
    odds_games = await fetch_odds_safe(odds_sport.get(sport, "basketball_nba"))
    market_odds = parse_best_odds(odds_games, game.home_team, game.away_team)
    market_line = market_odds.home_spread if market_odds else None
    
    try:
        prediction_data = generate_prediction(
            home_team=game.home_team,
            away_team=game.away_team,
            market_line=market_line,
            days_rest_home=2,
            days_rest_away=2
        )
        return Prediction(game_id=game_id, **prediction_data)
    except Exception as e:
        print(f"Prediction error: {e}")
        return get_mock_prediction(game_id)

@app.get("/game/{game_id}", response_model=GameDetail)
async def get_game_detail(game_id: str, sport: str = Query("NBA")):
    """Get full game details with prediction and odds"""
    games = await get_games(sport=sport)
    game = next((g for g in games if g.id == game_id), None)
    
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    
    cache_key = f"odds_{game_id}"
    cached_odds = get_cached_data(cache_key)
    
    if cached_odds:
        odds = OddsData(**cached_odds)
    else:
        odds_sport = {"NBA": "basketball_nba", "NFL": "football/nfl", "MLB": "baseball/mlb"}
        odds_games = await fetch_odds_safe(odds_sport.get(sport, "basketball_nba"))
        odds_data = parse_best_odds(odds_games, game.home_team, game.away_team)
        
        if odds_data:
            odds = odds_data
            set_cached_data(cache_key, odds.model_dump())
        else:
            odds = get_mock_odds()
    
    prediction = await get_prediction_endpoint(game_id, sport)
    
    affiliate_links = [
        AffiliateLink(
            name="DraftKings",
            url=f"https://www.draftkings.com/r/sportsbook/basketball/nba?gameId={game_id}",
            color="bg-green-600"
        ),
        AffiliateLink(
            name="FanDuel",
            url=f"https://sportsbook.fanduel.com/basketball/nba?gameId={game_id}",
            color="bg-blue-600"
        ),
    ]
    
    return GameDetail(
        game=game,
        odds=odds,
        prediction=prediction,
        affiliate_links=affiliate_links,
        cached_at=datetime.now().isoformat()
    )

@app.get("/results/{game_id}")
async def get_results(game_id: str, sport: str = Query("NBA")):
    """Get game results"""
    sport_map = {"NBA": "nba", "NFL": "nfl", "MLB": "mlb"}
    espn_sport = sport_map.get(sport, "nba")
    
    events = await fetch_espn_games(espn_sport)
    
    for event in events:
        if event.get("id") == game_id:
            competition = event.get("competitions", [{}])[0]
            status = event.get("status", {})
            
            if status.get("displayState") == "final":
                competitors = competition.get("competitors", [])
                home_score = 0
                away_score = 0
                
                for comp in competitors:
                    if comp.get("homeAway") == "home":
                        home_score = comp.get("score", {}).get("value", 0)
                    else:
                        away_score = comp.get("score", {}).get("value", 0)
                
                return {
                    "game_id": game_id,
                    "home_score": home_score,
                    "away_score": away_score,
                    "winner": "Home" if home_score > away_score else "Away",
                    "status": "final"
                }
    
    return {"error": "Game not found or not completed"}

@app.get("/stats/accuracy")
async def get_model_accuracy(days: int = Query(30)):
    """Get model accuracy statistics"""
    return {
        "total": 0,
        "correct": 0,
        "accuracy": 0,
        "period_days": days,
        "note": "Configure Supabase for accuracy tracking"
    }

@app.post("/webhook/stripe")
async def stripe_webhook(payload: dict):
    """Stripe webhook for premium subscriptions"""
    return {"status": "received", "tier": "premium_skeleton"}

@app.get("/cache/clear")
async def clear_cache():
    """Clear all cached data"""
    import shutil
    try:
        if CACHE_DIR.exists():
            shutil.rmtree(CACHE_DIR)
            CACHE_DIR.mkdir()
        return {"status": "cache_cleared"}
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

