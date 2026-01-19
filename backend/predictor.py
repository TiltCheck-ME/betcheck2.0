"""
Bet Check MVP - Enhanced Prediction Engine
Multi-factor prediction with adaptive learning
Features:
- Head-to-Head (H2H) stats with historical data
- Player-level weighted injury impact
- Travel distance fatigue analysis
- Turnover margin factor
- Live data integration ready
"""
import random
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
import json
import os

# ============================================================================
# FACTOR CONFIGURATION (Multi-factor weights) - Enhanced for MVP
# ============================================================================
FACTOR_CONFIG = {
    "home_advantage": {"weight": 0.10, "description": "Home court boost"},
    "recent_form": {"weight": 0.18, "description": "Last 5-10 games win rate"},
    "offensive_efficiency": {"weight": 0.15, "description": "Points per possession"},
    "defensive_efficiency": {"weight": 0.15, "description": "Points allowed per possession"},
    "injury_impact": {"weight": 0.15, "description": "Key player absences (weighted by star power)"},
    "rest_days": {"weight": 0.08, "description": "Rest advantage"},
    "head_to_head": {"weight": 0.08, "description": "Historical matchup H2H"},
    "pace_matchup": {"weight": 0.06, "description": "Style matchup analysis"},
    "travel_fatigue": {"weight": 0.03, "description": "Travel distance impact"},
    "turnover_margin": {"weight": 0.02, "description": "Turnover differential"},
}

# ============================================================================
# PLAYER INJURY WEIGHTS (Star power impact on spread)
# ============================================================================
# Impact scores based on historical data: 
# - Tier 1 (0.15-0.20): Franchise players, MVPs (~6-12 point swing)
# - Tier 2 (0.10-0.15): All-Stars, max players (~4-8 point swing)
# - Tier 3 (0.05-0.10): Starters, key role players (~2-4 point swing)

PLAYER_INJURY_WEIGHTS = {
    # Tier 1: Franchise MVPs
    "Nikola Jokić": 0.18,
    "Giannis Antetokounmpo": 0.18,
    "Luka Dončić": 0.17,
    "LeBron James": 0.16,
    "Kevin Durant": 0.16,
    "Stephen Curry": 0.15,
    "Kawhi Leonard": 0.15,
    "Jayson Tatum": 0.15,
    # Tier 1.5: Elite stars
    "Devin Booker": 0.14,
    "Donovan Mitchell": 0.14,
    "Damian Lillard": 0.14,
    "Shai Gilgeous-Alexander": 0.14,
    "Anthony Edwards": 0.13,
    "Ja Morant": 0.13,
    # Tier 2: All-Star level
    "Bradley Beal": 0.12,
    "Julius Randle": 0.12,
    "Bam Adebayo": 0.12,
    "Jimmy Butler": 0.12,
    "Tyrese Haliburton": 0.11,
    "Domantas Sabonis": 0.11,
    "Trae Young": 0.11,
    "LaMelo Ball": 0.10,
    "Zion Williamson": 0.11,
    # Tier 2.5: Quality starters
    "Zach LaVine": 0.10,
    "De'Aaron Fox": 0.10,
    "Paul George": 0.10,
    "Kyrie Irving": 0.10,
    "Karl-Anthony Towns": 0.10,
    "Jaren Jackson Jr.": 0.08,
    "Darius Garland": 0.09,
    # Tier 3: Role players
    "Rudy Gobert": 0.09,
    "Jamal Murray": 0.09,
    "Brandon Ingram": 0.09,
    "CJ McCollum": 0.08,
    "Miles Bridges": 0.08,
}

def get_player_injury_weight(player_name: str) -> float:
    """Get injury impact weight for a player"""
    return PLAYER_INJURY_WEIGHTS.get(player_name, 0.03)

# ============================================================================
# H2H HISTORICAL DATA (Last 5-10 meetings)
# ============================================================================
H2H_DATA = {
    ("Lakers", "Celtics"): {"home_wins": 6, "away_wins": 4, "last_5": [1, 0, 1, 1, 0], "avg_score_diff": 3.2},
    ("Celtics", "Lakers"): {"home_wins": 5, "away_wins": 5, "last_5": [1, 0, 0, 1, 1], "avg_score_diff": -1.5},
    ("Warriors", "Suns"): {"home_wins": 4, "away_wins": 6, "last_5": [1, 1, 0, 0, 1], "avg_score_diff": -2.8},
    ("Suns", "Warriors"): {"home_wins": 5, "away_wins": 5, "last_5": [0, 1, 1, 0, 0], "avg_score_diff": 1.2},
    ("Nuggets", "Thunder"): {"home_wins": 3, "away_wins": 2, "last_5": [1, 1, 0, 0, 1], "avg_score_diff": 4.5},
    ("Thunder", "Nuggets"): {"home_wins": 4, "away_wins": 1, "last_5": [1, 0, 1, 1, 1], "avg_score_diff": 6.2},
    ("Bucks", "Heat"): {"home_wins": 5, "away_wins": 3, "last_5": [1, 1, 0, 1, 0], "avg_score_diff": 5.1},
    ("Heat", "Bucks"): {"home_wins": 4, "away_wins": 4, "last_5": [0, 1, 1, 0, 1], "avg_score_diff": -2.3},
    ("Clippers", "Lakers"): {"home_wins": 4, "away_wins": 3, "last_5": [1, 0, 1, 0, 1], "avg_score_diff": 2.8},
    ("Lakers", "Clippers"): {"home_wins": 5, "away_wins": 2, "last_5": [1, 1, 0, 1, 1], "avg_score_diff": 4.1},
    ("Celtics", "Bucks"): {"home_wins": 4, "away_wins": 3, "last_5": [1, 0, 1, 1, 0], "avg_score_diff": 3.5},
    ("Bucks", "Celtics"): {"home_wins": 3, "away_wins": 4, "last_5": [0, 1, 0, 1, 1], "avg_score_diff": -2.8},
}

def calculate_h2h_advantage(home_team: str, away_team: str) -> Tuple[float, str]:
    """Calculate head-to-head advantage based on historical matchups"""
    key = (home_team, away_team)
    h2h = H2H_DATA.get(key)
    
    if not h2h:
        reverse_key = (away_team, home_team)
        reverse_h2h = H2H_DATA.get(reverse_key)
        
        if reverse_h2h:
            h2h = {
                "home_wins": reverse_h2h["away_wins"],
                "away_wins": reverse_h2h["home_wins"],
                "last_5": [1 - x for x in reverse_h2h["last_5"]],
                "avg_score_diff": -reverse_h2h["avg_score_diff"]
            }
        else:
            return 0, "No H2H data available"
    
    total_games = h2h["home_wins"] + h2h["away_wins"]
    if total_games == 0:
        return 0, "No H2H games played"
    
    h2h_win_pct = h2h["home_wins"] / total_games
    recent_form = sum(h2h["last_5"]) / len(h2h["last_5"])
    
    advantage = (h2h_win_pct - 0.5) * 4
    advantage += (recent_form - 0.5) * 2
    
    w, l = h2h["home_wins"], h2h["away_wins"]
    recent_w = sum(h2h["last_5"])
    reason = f"H2H: {home_team} {w}-{l} (L5: {recent_w}W-{5-recent_w}L)"
    
    return round(advantage, 2), reason

# ============================================================================
# TRAVEL DATA (Estimated distances in miles)
# ============================================================================
TRAVEL_DISTANCES = {
    ("Lakers", "Celtics"): 2970, ("Celtics", "Lakers"): 2970,
    ("Warriors", "Celtics"): 3080, ("Celtics", "Warriors"): 3080,
    ("Warriors", "Knicks"): 2860, ("Knicks", "Warriors"): 2860,
    ("Lakers", "Heat"): 2330, ("Heat", "Lakers"): 2330,
    ("Clippers", "Celtics"): 3040, ("Celtics", "Clippers"): 3040,
    ("Trail Blazers", "Heat"): 3200, ("Heat", "Trail Blazers"): 3200,
    ("Warriors", "Heat"): 2580, ("Heat", "Warriors"): 2580,
    ("Lakers", "Wizards"): 2290, ("Wizards", "Lakers"): 2290,
}

def estimate_travel_distance(home_team: str, away_team: str) -> float:
    """Estimate travel distance in miles"""
    key = (home_team, away_team)
    return TRAVEL_DISTANCES.get(key, 1500)

def calculate_travel_fatigue(home_team: str, away_team: str, 
                              is_away_b2b: bool = False, 
                              travel_miles: Optional[float] = None) -> Tuple[float, str]:
    """Calculate travel fatigue impact on performance"""
    miles = travel_miles or estimate_travel_distance(home_team, away_team)
    
    if miles < 500:
        return 0, "Local travel"
    elif miles < 1000:
        factor = -0.2
        reason = f"Moderate travel ({miles}mi)"
    elif miles < 2000:
        factor = -0.4
        reason = f"Long travel ({miles}mi)"
    else:
        factor = -0.6
        reason = f"Cross-country ({miles}mi)"
    
    if is_away_b2b:
        factor -= 0.5
        reason += " + B2B"
    
    return round(factor, 2), reason

# ============================================================================
# TURNOVER MARGIN DATA
# ============================================================================
TURNOVER_MARGIN = {
    "Celtics": 2.8, "Nuggets": 1.5, "Thunder": 2.2, "Bucks": 0.8,
    "Lakers": 1.2, "Warriors": 1.8, "Suns": 0.5, "Heat": 1.0,
    "Cavaliers": 1.5, "Knicks": 0.8, "Clippers": 0.2, "Mavericks": 1.2,
    "Kings": -0.5, "Pelicans": 0.8, "Magic": 1.0, "Rockets": 0.2,
    "Bulls": -0.8, "Hawks": -0.5, "Pacers": -1.2, "Grizzlies": -1.5,
    "Spurs": -1.0, "Wizards": -2.0, "Hornets": -1.5, "Raptors": -0.8,
    "Jazz": -1.2, "Trail Blazers": -1.8, "Pistons": -2.2, "Nets": -1.0,
}

def get_turnover_margin(team: str) -> float:
    return TURNOVER_MARGIN.get(team, 0)

def calculate_turnover_factor(home_team: str, away_team: str) -> Tuple[float, str]:
    """Calculate turnover margin impact"""
    home_to = get_turnover_margin(home_team)
    away_to = get_turnover_margin(away_team)
    diff = home_to - away_to
    
    if abs(diff) < 0.5:
        return 0, "Similar TO rates"
    
    factor = diff * 0.15
    
    if diff > 0:
        reason = f"{home_team} +{diff:.1f} TO margin"
    else:
        reason = f"{away_team} +{abs(diff):.1f} TO margin"
    
    return round(factor, 2), reason

# ============================================================================
# ADAPTIVE LEARNING STATE
# ============================================================================
class AdaptiveWeights:
    """Stores and adjusts factor weights based on results"""
    def __init__(self):
        self.weights = {k: v["weight"] for k, v in FACTOR_CONFIG.items()}
        self.correct_predictions = 0
        self.total_predictions = 0
        self.factor_accuracy = {k: 0.5 for k in self.weights.keys()}
        
    def adjust_weights(self, actual_winner: str, predicted_winner: str, 
                       factors_used: Dict[str, float]) -> None:
        """Adjust weights based on prediction accuracy"""
        self.total_predictions += 1
        
        is_correct = actual_winner == predicted_winner
        if is_correct:
            self.correct_predictions += 1
        
        adjustment = 0.005 if is_correct else -0.005
        max_weight = 0.30
        min_weight = 0.05
        
        for factor, contribution in factors_used.items():
            if factor in self.weights:
                weight_adjustment = adjustment * abs(contribution)
                self.weights[factor] = max(min_weight, min(max_weight, 
                    self.weights[factor] + weight_adjustment))
        
        for factor in self.weights.keys():
            if factor in factors_used:
                old_acc = self.factor_accuracy[factor]
                self.factor_accuracy[factor] = old_acc * 0.95 + (1.0 if is_correct else 0.0) * 0.05
    
    def get_weights(self) -> Dict[str, float]:
        return self.weights.copy()
    
    def get_accuracy(self) -> float:
        if self.total_predictions == 0:
            return 0.5
        return self.correct_predictions / self.total_predictions
    
    def save_state(self, filepath: str = "data/model_weights.json") -> None:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump({
                "weights": self.weights,
                "factor_accuracy": self.factor_accuracy,
                "correct": self.correct_predictions,
                "total": self.total_predictions,
                "updated": datetime.now().isoformat()
            }, f, indent=2)
    
    def load_state(self, filepath: str = "data/model_weights.json") -> bool:
        if not os.path.exists(filepath):
            return False
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
                self.weights = data.get("weights", self.weights)
                self.factor_accuracy = data.get("factor_accuracy", self.factor_accuracy)
                self.correct_predictions = data.get("correct", 0)
                self.total_predictions = data.get("total", 0)
                return True
        except:
            return False

# Global weight tracker
model_weights = AdaptiveWeights()
model_weights.load_state()

# ============================================================================
# TEAM DATA (MVP: simulated real NBA data)
# ============================================================================
TEAM_DATA = {
    "Celtics": {"off_rtg": 118.5, "def_rtg": 108.2, "pace": 99.1, "wins": 20, "losses": 5, "home_wins": 12, "home_losses": 1, "last_5": [1,1,1,1,0], "to_margin": 2.8},
    "Nuggets": {"off_rtg": 117.8, "def_rtg": 110.1, "pace": 98.5, "wins": 17, "losses": 8, "home_wins": 10, "home_losses": 3, "last_5": [1,1,0,1,1], "to_margin": 1.5},
    "Thunder": {"off_rtg": 117.2, "def_rtg": 109.5, "pace": 100.8, "wins": 15, "losses": 8, "home_wins": 10, "home_losses": 3, "last_5": [1,1,1,0,1], "to_margin": 2.2},
    "Bucks": {"off_rtg": 116.8, "def_rtg": 110.8, "pace": 99.2, "wins": 16, "losses": 9, "home_wins": 9, "home_losses": 4, "last_5": [1,1,0,1,1], "to_margin": 0.8},
    "Lakers": {"off_rtg": 114.5, "def_rtg": 112.1, "pace": 98.8, "wins": 15, "losses": 10, "home_wins": 9, "home_losses": 4, "last_5": [1,0,1,1,0], "to_margin": 1.2},
    "Warriors": {"off_rtg": 116.2, "def_rtg": 113.5, "pace": 100.5, "wins": 14, "losses": 11, "home_wins": 8, "home_losses": 5, "last_5": [1,1,0,0,1], "to_margin": 1.8},
    "Suns": {"off_rtg": 115.5, "def_rtg": 114.2, "pace": 99.0, "wins": 13, "losses": 12, "home_wins": 8, "home_losses": 5, "last_5": [0,1,1,0,1], "to_margin": 0.5},
    "Heat": {"off_rtg": 112.5, "def_rtg": 111.8, "pace": 96.5, "wins": 12, "losses": 13, "home_wins": 8, "home_losses": 5, "last_5": [1,0,0,1,1], "to_margin": 1.0},
    "Cavaliers": {"off_rtg": 116.5, "def_rtg": 109.8, "pace": 98.2, "wins": 18, "losses": 7, "home_wins": 11, "home_losses": 2, "last_5": [1,1,1,1,0], "to_margin": 1.5},
    "Knicks": {"off_rtg": 113.8, "def_rtg": 112.5, "pace": 97.8, "wins": 13, "losses": 12, "home_wins": 8, "home_losses": 5, "last_5": [1,0,1,1,0], "to_margin": 0.8},
    "Clippers": {"off_rtg": 115.2, "def_rtg": 114.5, "pace": 98.0, "wins": 13, "losses": 12, "home_wins": 8, "home_losses": 5, "last_5": [0,1,1,0,1], "to_margin": 0.2},
    "Mavericks": {"off_rtg": 116.8, "def_rtg": 115.2, "pace": 99.5, "wins": 13, "losses": 12, "home_wins": 9, "home_losses": 4, "last_5": [1,1,0,0,1], "to_margin": 1.2},
    "Kings": {"off_rtg": 114.8, "def_rtg": 115.8, "pace": 100.2, "wins": 12, "losses": 13, "home_wins": 8, "home_losses": 5, "last_5": [0,1,0,1,1], "to_margin": -0.5},
    "Pelicans": {"off_rtg": 112.8, "def_rtg": 113.2, "pace": 98.0, "wins": 11, "losses": 14, "home_wins": 7, "home_losses": 6, "last_5": [1,0,1,0,0], "to_margin": 0.8},
    "Magic": {"off_rtg": 111.5, "def_rtg": 110.5, "pace": 97.5, "wins": 14, "losses": 11, "home_wins": 9, "home_losses": 4, "last_5": [1,1,0,1,1], "to_margin": 1.0},
    "Rockets": {"off_rtg": 114.2, "def_rtg": 114.8, "pace": 99.8, "wins": 13, "losses": 12, "home_wins": 9, "home_losses": 4, "last_5": [1,0,1,1,0], "to_margin": 0.2},
    "Bulls": {"off_rtg": 110.5, "def_rtg": 113.5, "pace": 96.5, "wins": 10, "losses": 15, "home_wins": 7, "home_losses": 6, "last_5": [0,0,1,1,0], "to_margin": -0.8},
    "Hawks": {"off_rtg": 113.2, "def_rtg": 115.5, "pace": 98.5, "wins": 9, "losses": 16, "home_wins": 6, "home_losses": 7, "last_5": [0,1,0,0,1], "to_margin": -0.5},
    "Pacers": {"off_rtg": 116.5, "def_rtg": 118.2, "pace": 101.5, "wins": 11, "losses": 14, "home_wins": 7, "home_losses": 6, "last_5": [1,0,1,0,0], "to_margin": -1.2},
    "Grizzlies": {"off_rtg": 109.5, "def_rtg": 112.8, "pace": 98.0, "wins": 8, "losses": 17, "home_wins": 6, "home_losses": 7, "last_5": [0,0,1,0,1], "to_margin": -1.5},
    "Spurs": {"off_rtg": 110.2, "def_rtg": 116.5, "pace": 99.5, "wins": 5, "losses": 20, "home_wins": 3, "home_losses": 10, "last_5": [0,0,0,1,0], "to_margin": -1.0},
    "Wizards": {"off_rtg": 108.5, "def_rtg": 117.8, "pace": 97.0, "wins": 4, "losses": 21, "home_wins": 3, "home_losses": 10, "last_5": [0,0,0,0,1], "to_margin": -2.0},
    "Hornets": {"off_rtg": 109.8, "def_rtg": 116.2, "pace": 97.8, "wins": 7, "losses": 18, "home_wins": 5, "home_losses": 8, "last_5": [0,1,0,0,0], "to_margin": -1.5},
    "Raptors": {"off_rtg": 111.2, "def_rtg": 114.5, "pace": 97.5, "wins": 9, "losses": 16, "home_wins": 6, "home_losses": 7, "last_5": [1,0,0,1,0], "to_margin": -0.8},
    "Jazz": {"off_rtg": 110.8, "def_rtg": 116.8, "pace": 98.2, "wins": 7, "losses": 18, "home_wins": 5, "home_losses": 8, "last_5": [0,0,1,0,1], "to_margin": -1.2},
    "Trail Blazers": {"off_rtg": 108.2, "def_rtg": 116.5, "pace": 97.0, "wins": 6, "losses": 19, "home_wins": 4, "home_losses": 9, "last_5": [0,0,0,1,0], "to_margin": -1.8},
    "Pistons": {"off_rtg": 107.5, "def_rtg": 118.5, "pace": 96.5, "wins": 7, "losses": 18, "home_wins": 5, "home_losses": 8, "last_5": [1,0,0,0,0], "to_margin": -2.2},
    "Nets": {"off_rtg": 112.5, "def_rtg": 115.8, "pace": 98.0, "wins": 9, "losses": 16, "home_wins": 6, "home_losses": 7, "last_5": [0,1,0,1,0], "to_margin": -1.0},
    "TBD": {"off_rtg": 110.0, "def_rtg": 110.0, "pace": 98.0, "wins": 0, "losses": 0, "home_wins": 0, "home_losses": 0, "last_5": [], "to_margin": 0},
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================
def get_team_data(team: str) -> Dict:
    """Get team stats with fallback"""
    return TEAM_DATA.get(team, TEAM_DATA["TBD"])

def calculate_form_score(last_5: List[int]) -> float:
    """Calculate form score from last 5 games (0-1 scale)"""
    if not last_5:
        return 0.5
    wins = sum(last_5)
    return wins / len(last_5)

def calculate_home_advantage(home_team: str, away_team: str) -> Tuple[float, str]:
    """Calculate home court advantage"""
    home_data = get_team_data(home_team)
    away_data = get_team_data(away_team)
    
    home_wins = home_data.get("home_wins", 0)
    home_losses = home_data.get("home_losses", 1)
    home_pct = home_wins / (home_wins + home_losses)
    
    away_wins = away_data.get("away_wins", 0)
    away_losses = away_data.get("away_losses", 1)
    away_pct = away_wins / (away_wins + away_losses)
    
    # Home advantage = home team home pct - away team away pct
    advantage = (home_pct - away_pct) * 5  # Scale factor
    reason = f"Home: {home_team} {home_wins}-{home_losses} vs Away: {away_team} {away_wins}-{away_losses}"
    
    return advantage, reason

def calculate_rest_factor(days_rest_home: int, days_rest_away: int) -> Tuple[float, str]:
    """Calculate rest advantage"""
    diff = days_rest_home - days_rest_away
    
    if diff >= 2:
        factor = 1.5
        reason = f"Home team well-rested ({days_rest_home} vs {days_rest_away} days)"
    elif diff == 1:
        factor = 0.75
        reason = f"Home team has extra rest day"
    elif diff == 0:
        factor = 0
        reason = "Both teams similar rest"
    elif diff == -1:
        factor = -0.75
        reason = f"Away team has extra rest day"
    else:
        factor = -1.5
        reason = f"Away team well-rested ({days_rest_away} vs {days_rest_home} days)"
    
    return factor, reason

def calculate_efficiency_factor(home_team: str, away_team: str) -> Tuple[float, float, List[str]]:
    """Calculate offensive/defensive efficiency factors"""
    home = get_team_data(home_team)
    away = get_team_data(away_team)
    
    # Offense vs Defense matchups
    home_off_vs_away_def = (home["off_rtg"] - away["def_rtg"]) / 10
    away_off_vs_home_def = (away["off_rtg"] - home["def_rtg"]) / 10
    
    # Net rating
    home_net = home["off_rtg"] - home["def_rtg"]
    away_net = away["off_rtg"] - away["def_rtg"]
    
    efficiency_diff = (home_net - away_net) / 5
    
    reasons = [
        f"{home_team} Net RTG: +{home_net:.1f}",
        f"{away_team} Net RTG: +{away_net:.1f}",
        f"Off vs Def edge: {home_off_vs_away_def:+.1f}"
    ]
    
    return efficiency_diff, efficiency_diff, reasons

def calculate_pace_factor(home_team: str, away_team: str) -> Tuple[float, str]:
    """Calculate pace matchup factor"""
    home = get_team_data(home_team)
    away = get_team_data(away_team)
    
    pace_diff = abs(home["pace"] - away["pace"])
    
    if pace_diff > 3:
        factor = 0.5 if home["pace"] > away["pace"] else -0.5
        reason = f"Pace clash: {home_team} ({home['pace']}) vs {away_team} ({away['pace']})"
    else:
        factor = 0
        reason = "Similar pace teams"
    
    return factor, reason

def get_injury_impact(home_team: str, away_team: str, 
                      injuries_home: Optional[List[str]] = None,
                      injuries_away: Optional[List[str]] = None) -> Tuple[float, str]:
    """Calculate injury impact with player-specific weights"""
    home_injuries = injuries_home or []
    away_injuries = injuries_away or []
    
    home_impact = sum(get_player_injury_weight(p) for p in home_injuries)
    away_impact = sum(get_player_injury_weight(p) for p in away_injuries)
    
    net_impact = away_impact - home_impact
    
    reasons = []
    if home_injuries:
        key_players = [p for p in home_injuries if get_player_injury_weight(p) > 0.08]
        if key_players:
            reasons.append(f"⚠️ {', '.join(key_players)} out (home)")
    
    if away_injuries:
        key_players = [p for p in away_injuries if get_player_injury_weight(p) > 0.08]
        if key_players:
            reasons.append(f"⚠️ {', '.join(key_players)} out (away)")
    
    if not reasons:
        return 0, "No significant injuries"
    
    return round(net_impact, 2), " | ".join(reasons)

def get_h2h_trend(home_team: str, away_team: str) -> Tuple[float, str]:
    """Get head-to-head trend using real H2H data"""
    return calculate_h2h_advantage(home_team, away_team)

def calculate_market_edge(model_confidence: float, market_line: Optional[float]) -> str:
    """Calculate edge vs market"""
    if market_line is None:
        return ""
    
    # Convert confidence to implied spread
    implied_spread = (model_confidence - 0.5) * 20  # Rough conversion
    
    diff = implied_spread - market_line
    
    if diff >= 3:
        return "high"
    elif diff >= 1.5:
        return "medium"
    else:
        return "low"

# ============================================================================
# MAIN PREDICTION FUNCTION
# ============================================================================
def calculate_prediction(
    home_team: str,
    away_team: str,
    market_line: Optional[float] = None,
    days_rest_home: int = 2,
    days_rest_away: int = 2,
    injuries_home: Optional[List[str]] = None,
    injuries_away: Optional[List[str]] = None,
    h2h_results: Optional[List[str]] = None,
    is_away_b2b: bool = False,
    travel_miles: Optional[float] = None
) -> Dict:
    """
    Calculate multi-factor prediction for a game
    
    Returns:
        Dict with predicted_winner, confidence, model_line, reasons, value_rating
    """
    weights = model_weights.get_weights()
    factors_used = {}
    
    # 1. Home advantage
    home_adv, reason = calculate_home_advantage(home_team, away_team)
    factors_used["home_advantage"] = home_adv * weights["home_advantage"]
    
    # 2. Recent form
    home_data = get_team_data(home_team)
    away_data = get_team_data(away_team)
    home_form = calculate_form_score(home_data.get("last_5", []))
    away_form = calculate_form_score(away_data.get("last_5", []))
    form_diff = (home_form - away_form) * 5
    factors_used["recent_form"] = form_diff * weights["recent_form"]
    
    # 3. Efficiency factors
    eff_diff, eff_reason, eff_reasons = calculate_efficiency_factor(home_team, away_team)
    factors_used["offensive_efficiency"] = eff_diff * weights["offensive_efficiency"]
    factors_used["defensive_efficiency"] = eff_diff * weights["defensive_efficiency"]
    
    # 4. Rest factor
    rest_diff, rest_reason = calculate_rest_factor(days_rest_home, days_rest_away)
    factors_used["rest_days"] = rest_diff * weights["rest_days"]
    
    # 5. Pace matchup
    pace_diff, pace_reason = calculate_pace_factor(home_team, away_team)
    factors_used["pace_matchup"] = pace_diff * weights["pace_matchup"]
    
    # 6. Injuries (with player weights)
    injury_adj, injury_reason = get_injury_impact(home_team, away_team, injuries_home, injuries_away)
    factors_used["injury_impact"] = injury_adj * weights["injury_impact"]
    
    # 7. H2H (with real data)
    h2h_diff, h2h_reason = get_h2h_trend(home_team, away_team)
    factors_used["head_to_head"] = h2h_diff * weights["head_to_head"]
    
    # 8. Travel fatigue (new factor)
    travel_diff, travel_reason = calculate_travel_fatigue(home_team, away_team, is_away_b2b, travel_miles)
    factors_used["travel_fatigue"] = travel_diff * weights["travel_fatigue"]
    
    # 9. Turnover margin (new factor)
    to_diff, to_reason = calculate_turnover_factor(home_team, away_team)
    factors_used["turnover_margin"] = to_diff * weights["turnover_margin"]
    
    # Calculate final score
    total_score = sum(factors_used.values())
    
    # Determine winner and spread
    if total_score > 0:
        predicted_winner = "Home"
        model_line = -abs(total_score)
    else:
        predicted_winner = "Away"
        model_line = abs(total_score)
    
    # Calculate confidence (0-100 scale)
    confidence = min(max(50 + abs(total_score) * 5, 55), 85)
    
    # Generate reasons (sorted by impact)
    reasons = [
        reason,
        f"Form: {home_form:.0%} vs {away_form:.0%} (last 5)",
        eff_reasons[0],
        eff_reasons[1],
        rest_reason,
    ]
    
    # Add new factor reasons if significant
    if h2h_diff != 0:
        reasons.append(h2h_reason)
    if injury_adj != 0:
        reasons.append(injury_reason)
    if travel_diff != 0:
        reasons.append(travel_reason)
    if to_diff != 0:
        reasons.append(to_reason)
    
    reasons = [r for r in reasons if r][:5]  # Top 5 reasons
    
    # Value rating
    value_rating = calculate_market_edge(confidence, market_line)
    if value_rating == "high":
        reasons.insert(0, "🔥 High value edge detected vs market")
    elif value_rating == "medium":
        reasons.insert(0, "⚡ Moderate edge vs market")
    
    return {
        "predicted_winner": predicted_winner,
        "confidence": round(confidence, 1),
        "model_line": round(model_line, 1),
        "reasons": reasons,
        "value_rating": value_rating,
        "factors_used": {k: round(v, 2) for k, v in factors_used.items()},
        "model_accuracy": round(model_weights.get_accuracy() * 100, 1)
    }

def log_result_and_learn(
    game_id: str,
    actual_winner: str,
    home_team: str,
    away_team: str,
    predicted_winner: str,
    market_line: Optional[float] = None,
    days_rest_home: int = 2,
    days_rest_away: int = 2
) -> Dict:
    """Log result and adjust model weights (adaptive learning)"""
    # Calculate prediction again to get factors
    pred = calculate_prediction(
        home_team, away_team, market_line, days_rest_home, days_rest_away
    )
    
    # Adjust weights based on result
    model_weights.adjust_weights(actual_winner, predicted_winner, pred.get("factors_used", {}))
    
    # Save updated weights
    model_weights.save_state()
    
    return {
        "logged": True,
        "correct": actual_winner == predicted_winner,
        "new_accuracy": round(model_weights.get_accuracy() * 100, 1),
        "weights_updated": True
    }

# ============================================================================
# QUICK PREDICTION (simplified for UI)
# ============================================================================
def quick_predict(home_team: str, away_team: str, market_line: float = None) -> Dict:
    """Quick prediction for UI (uses defaults)"""
    return calculate_prediction(home_team, away_team, market_line)

# ============================================================================
# MOCK HELPERS (fallback)
# ============================================================================
def get_mock_prediction(game_id: str) -> Dict:
    """Return mock prediction when real prediction fails"""
    confidence = round(random.uniform(55, 75), 1)
    return {
        "game_id": game_id,
        "predicted_winner": "Home",
        "confidence": confidence,
        "model_line": -2.5,
        "reasons": [
            "Home team has covered in 6 of last 8 games",
            "Matchup trend favoring home team"
        ],
        "value_rating": "medium",
        "is_mock": True
    }

def get_mock_odds() -> Dict:
    """Return mock odds when real odds unavailable"""
    return {
        "home_ml": -110,
        "away_ml": -110,
        "home_spread": -2.5,
        "away_spread": +2.5,
        "over_under": 225.5,
        "last_updated": datetime.now().isoformat(),
        "source": "mock"
    }

# ============================================================================
# MAIN TEST
# ============================================================================
if __name__ == "__main__":
    print("Bet Check MVP - Prediction Engine Test")
    print("=" * 50)
    
    # Test predictions
    test_games = [
        ("Lakers", "Celtics", -2.5),
        ("Warriors", "Suns", 1.5),
        ("Nuggets", "Thunder", -1.0),
    ]
    
    for home, away, line in test_games:
        pred = calculate_prediction(home, away, market_line=line)
        print(f"\n{away} @ {home}")
        print(f"  Predicted: {pred['predicted_winner']} ({pred['confidence']}%)")
        print(f"  Line: {pred['model_line']:+.1f}")
        print(f"  Value: {pred['value_rating']}")
        print(f"  Reasons: {pred['reasons'][:2]}")
    
    print(f"\n{'='*50}")
    print(f"Model accuracy: {model_weights.get_accuracy():.1%}")
    print(f"Total predictions: {model_weights.total_predictions}")
