"""
Database utilities for Bet Check MVP
Uses simple JSON file storage for MVP (expand to PostgreSQL later)
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

# Data directory
DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# File paths
GAMES_FILE = DATA_DIR / "games.json"
ODDS_FILE = DATA_DIR / "odds.json"
PREDICTIONS_FILE = DATA_DIR / "predictions.json"


def load_json(file_path: Path) -> dict:
    """Load JSON data from file"""
    if not file_path.exists():
        return {}
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return {}


def save_json(file_path: Path, data: dict) -> bool:
    """Save data to JSON file"""
    try:
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        return True
    except Exception as e:
        print(f"Error saving {file_path}: {e}")
        return False


# Game operations
def save_games(games: List[Dict]) -> bool:
    """Save games list to file"""
    data = {
        "last_updated": datetime.now().isoformat(),
        "games": games
    }
    return save_json(GAMES_FILE, data)


def get_cached_games() -> List[Dict]:
    """Get cached games from file"""
    data = load_json(GAMES_FILE)
    return data.get("games", [])


# Odds operations
def save_odds(odds_data: Dict) -> bool:
    """Save odds data to file"""
    data = {
        "last_updated": datetime.now().isoformat(),
        "odds": odds_data
    }
    return save_json(ODDS_FILE, data)


def get_cached_odds(game_id: str) -> Optional[Dict]:
    """Get cached odds for a specific game"""
    data = load_json(ODDS_FILE)
    return data.get("odds", {}).get(game_id)


# Prediction operations
def save_prediction(game_id: str, prediction: Dict) -> bool:
    """Save prediction for a game"""
    data = load_json(PREDICTIONS_FILE)
    if "predictions" not in data:
        data["predictions"] = {}
    
    data["predictions"][game_id] = {
        **prediction,
        "saved_at": datetime.now().isoformat()
    }
    
    return save_json(PREDICTIONS_FILE, data)


def get_prediction(game_id: str) -> Optional[Dict]:
    """Get cached prediction for a game"""
    data = load_json(PREDICTIONS_FILE)
    return data.get("predictions", {}).get(game_id)


# Cleanup utilities
def clear_cache() -> bool:
    """Clear all cached data"""
    success = True
    for file_path in [GAMES_FILE, ODDS_FILE, PREDICTIONS_FILE]:
        if file_path.exists():
            try:
                os.remove(file_path)
            except Exception as e:
                print(f"Error removing {file_path}: {e}")
                success = False
    return success


def get_cache_info() -> Dict:
    """Get information about cached data"""
    info = {
        "games": {
            "file": str(GAMES_FILE),
            "exists": GAMES_FILE.exists()
        },
        "odds": {
            "file": str(ODDS_FILE),
            "exists": ODDS_FILE.exists()
        },
        "predictions": {
            "file": str(PREDICTIONS_FILE),
            "exists": PREDICTIONS_FILE.exists()
        }
    }
    
    # Check last updated times
    for key in info:
        file_path = Path(info[key]["file"])
        if file_path.exists():
            timestamp = datetime.fromtimestamp(file_path.stat().st_mtime)
            info[key]["last_updated"] = timestamp.isoformat()
    
    return info


if __name__ == "__main__":
    # Test database utilities
    print("Bet Check MVP - Database Test")
    print("=" * 40)
    
    # Test save/load
    test_games = [
        {"id": "test1", "home_team": "Lakers", "away_team": "Celtics"}
    ]
    
    if save_games(test_games):
        print("✓ Games saved successfully")
        
        loaded = get_cached_games()
        print(f"✓ Games loaded: {len(loaded)}")
    
    # Get cache info
    info = get_cache_info()
    print("\nCache Info:")
    for key, value in info.items():
        print(f"  {key}: {value.get('exists', False)}")

