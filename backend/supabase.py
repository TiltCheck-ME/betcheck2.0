"""
Supabase Client for Bet Check MVP
Handles database operations for games, predictions, and result tracking
"""
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from supabase import create_client, Client
from pydantic import BaseModel

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY", "")

# Initialize client
_supabase_client: Optional[Client] = None

def get_client() -> Optional[Client]:
    """Get or create Supabase client"""
    global _supabase_client
    if not SUPABASE_URL or not SUPABASE_KEY:
        print("Warning: Supabase credentials not configured")
        return None
    
    if _supabase_client is None:
        try:
            _supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
        except Exception as e:
            print(f"Error creating Supabase client: {e}")
            return None
    
    return _supabase_client


# Pydantic Models for Database
class GameRecord(BaseModel):
    id: str
    sport: str = "NBA"
    home_team: str
    away_team: str
    start_time: datetime
    status: str = "scheduled"
    espn_id: Optional[str] = None
    odds_api_id: Optional[str] = None
    created_at: Optional[datetime] = None

class PredictionRecord(BaseModel):
    id: Optional[int] = None
    game_id: str
    predicted_winner: str
    confidence: float
    model_line: Optional[float] = None
    reasons: List[str]
    value_rating: str
    actual_winner: Optional[str] = None
    result_correct: Optional[bool] = None
    created_at: Optional[datetime] = None

class PredictionHistoryRecord(BaseModel):
    id: Optional[int] = None
    game_id: str
    features: Dict
    prediction: Dict
    outcome: Optional[Dict] = None
    model_version: str = "v1.0"
    created_at: Optional[datetime] = None


# Game Operations
async def upsert_game(game: GameRecord) -> bool:
    """Insert or update a game record"""
    client = get_client()
    if not client:
        return False
    
    try:
        data = game.model_dump()
        data['start_time'] = game.start_time.isoformat()
        if game.created_at:
            data['created_at'] = game.created_at.isoformat()
        
        result = client.table("games").upsert(data).execute()
        return len(result.data) > 0
    except Exception as e:
        print(f"Error upserting game: {e}")
        return False

async def get_game(game_id: str) -> Optional[Dict]:
    """Get a game by ID"""
    client = get_client()
    if not client:
        return None
    
    try:
        result = client.table("games").select("*").eq("id", game_id).execute()
        if result.data:
            return result.data[0]
        return None
    except Exception as e:
        print(f"Error getting game: {e}")
        return None

async def get_upcoming_games(sport: str = "NBA", limit: int = 20) -> List[Dict]:
    """Get upcoming games for a sport"""
    client = get_client()
    if not client:
        return []
    
    try:
        result = client.table("games").select("*").eq("sport", sport).gte(
            "start_time", datetime.now().isoformat()
        ).order("start_time").limit(limit).execute()
        return result.data or []
    except Exception as e:
        print(f"Error getting games: {e}")
        return []

async def update_odds_mapping(game_id: str, odds_api_id: str) -> bool:
    """Update game with Odds API ID"""
    client = get_client()
    if not client:
        return False
    
    try:
        client.table("games").update({"odds_api_id": odds_api_id}).eq(
            "id", game_id
        ).execute()
        return True
    except Exception as e:
        print(f"Error updating odds mapping: {e}")
        return False


# Prediction Operations
async def save_prediction(prediction: PredictionRecord) -> Optional[int]:
    """Save a prediction and return the ID"""
    client = get_client()
    if not client:
        return None
    
    try:
        data = prediction.model_dump()
        data['start_time'] = datetime.now().isoformat()
        if prediction.created_at:
            data['created_at'] = prediction.created_at.isoformat()
        
        result = client.table("predictions").insert(data).execute()
        if result.data:
            return result.data[0].get('id')
        return None
    except Exception as e:
        print(f"Error saving prediction: {e}")
        return None

async def get_prediction(game_id: str) -> Optional[Dict]:
    """Get the latest prediction for a game"""
    client = get_client()
    if not client:
        return None
    
    try:
        result = client.table("predictions").select("*").eq(
            "game_id", game_id
        ).order("created_at", desc=True).limit(1).execute()
        if result.data:
            return result.data[0]
        return None
    except Exception as e:
        print(f"Error getting prediction: {e}")
        return None

async def update_prediction_result(game_id: str, actual_winner: str, correct: bool) -> bool:
    """Update prediction with actual result"""
    client = get_client()
    if not client:
        return False
    
    try:
        client.table("predictions").update({
            "actual_winner": actual_winner,
            "result_correct": correct
        }).eq("game_id", game_id).execute()
        return True
    except Exception as e:
        print(f"Error updating prediction result: {e}")
        return False


# Prediction History (for ML)
async def save_prediction_history(record: PredictionHistoryRecord) -> bool:
    """Save prediction features for model learning"""
    client = get_client()
    if not client:
        return False
    
    try:
        data = record.model_dump()
        if record.created_at:
            data['created_at'] = record.created_at.isoformat()
        
        client.table("prediction_history").insert(data).execute()
        return True
    except Exception as e:
        print(f"Error saving prediction history: {e}")
        return False

async def get_prediction_accuracy(days: int = 30) -> Dict:
    """Get prediction accuracy over time period"""
    client = get_client()
    if not client:
        return {"total": 0, "correct": 0, "accuracy": 0}
    
    try:
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        result = client.table("predictions").select(
            "result_correct"
        ).gte("created_at", cutoff).not_is_("result_correct", "null").execute()
        
        predictions = result.data or []
        total = len(predictions)
        correct = sum(1 for p in predictions if p.get("result_correct"))
        
        return {
            "total": total,
            "correct": correct,
            "accuracy": round(correct / total * 100, 1) if total > 0 else 0
        }
    except Exception as e:
        print(f"Error getting accuracy: {e}")
        return {"total": 0, "correct": 0, "accuracy": 0}


# Utility Functions
async def log_prediction_outcome(game_id: str, prediction_id: int, features: Dict, 
                                  prediction: Dict, outcome: Dict) -> bool:
    """Log complete prediction outcome for ML"""
    record = PredictionHistoryRecord(
        game_id=game_id,
        features=features,
        prediction=prediction,
        outcome=outcome,
        model_version="v1.0"
    )
    return await save_prediction_history(record)


if __name__ == "__main__":
    # Test Supabase connection
    client = get_client()
    if client:
        print("✓ Supabase client initialized")
        print(f"  URL: {SUPABASE_URL[:50]}...")
    else:
        print("⚠ Supabase not configured (missing env vars)")
        print("  Required: SUPABASE_URL, SUPABASE_ANON_KEY")

