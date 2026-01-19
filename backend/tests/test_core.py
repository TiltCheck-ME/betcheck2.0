"""
Pytest tests for Bet Check MVP Backend
Tests mock data helpers and basic API structure
"""
import pytest
from fastapi.testclient import TestClient
from main import app, get_mock_games, get_mock_prediction, get_mock_odds

client = TestClient(app)


class TestHealthEndpoint:
    """Tests for /health endpoint"""
    
    def test_health_returns_ok(self):
        """Health endpoint should return 200"""
        response = client.get("/health")
        assert response.status_code == 200
    
    def test_health_response_format(self):
        """Health response should have status and timestamp"""
        response = client.get("/health")
        data = response.json()
        
        assert "status" in data
        assert "timestamp" in data
        assert data["status"] == "healthy"


class TestMockDataHelpers:
    """Tests for mock data helper functions"""
    
    def test_get_mock_games_returns_list(self):
        """get_mock_games should return a list"""
        games = get_mock_games()
        assert isinstance(games, list)
        assert len(games) > 0
    
    def test_get_mock_games_have_pydantic_fields(self):
        """Each mock game should have Pydantic model fields"""
        games = get_mock_games()
        
        if len(games) > 0:
            game = games[0]
            # Check that it's a Game model with expected attributes
            assert hasattr(game, 'id')
            assert hasattr(game, 'home_team')
            assert hasattr(game, 'away_team')
            assert hasattr(game, 'status')
            assert hasattr(game, 'start_time')
            assert hasattr(game, 'sport')
    
    def test_get_mock_games_have_values(self):
        """Each mock game should have non-empty values"""
        games = get_mock_games()
        
        if len(games) > 0:
            game = games[0]
            assert game.id != ""
            assert game.home_team != ""
            assert game.away_team != ""
    
    def test_get_mock_prediction_returns_pydantic(self):
        """get_mock_prediction should return a Pydantic model"""
        pred = get_mock_prediction("test123")
        
        assert hasattr(pred, 'game_id')
        assert pred.game_id == "test123"
        assert hasattr(pred, 'predicted_winner')
        assert hasattr(pred, 'confidence')
        assert hasattr(pred, 'reasons')
        assert hasattr(pred, 'value_rating')
    
    def test_get_mock_prediction_confidence_range(self):
        """get_mock_prediction confidence should be between 0-100"""
        pred = get_mock_prediction("test123")
        
        confidence = pred.confidence
        assert 0 <= confidence <= 100
    
    def test_get_mock_prediction_has_reasons(self):
        """get_mock_prediction should have reasons list"""
        pred = get_mock_prediction("test123")
        
        reasons = pred.reasons
        assert isinstance(reasons, list)
        assert len(reasons) > 0
        assert all(isinstance(r, str) for r in reasons)
    
    def test_get_mock_prediction_value_rating_valid(self):
        """get_mock_prediction value_rating should be valid"""
        pred = get_mock_prediction("test123")
        
        value_rating = pred.value_rating
        assert value_rating in ["high", "medium", "low"]
    
    def test_get_mock_odds_returns_pydantic(self):
        """get_mock_odds should return a Pydantic model"""
        odds = get_mock_odds()
        
        assert hasattr(odds, 'home_ml')
        assert hasattr(odds, 'away_ml')
        assert hasattr(odds, 'home_spread')
        assert hasattr(odds, 'over_under')
        assert hasattr(odds, 'last_updated')
    
    def test_get_mock_odds_have_values(self):
        """get_mock_odds should have numeric values"""
        odds = get_mock_odds()
        
        assert odds.home_ml is not None
        assert odds.away_ml is not None
        assert odds.home_spread is not None
        assert odds.over_under is not None


class TestGameDetailEndpoint:
    """Tests for /game/{game_id} endpoint with mock data"""
    
    def test_game_detail_returns_all_sections(self):
        """Game detail should return game, odds, prediction, affiliate_links"""
        response = client.get("/game/401589356?sport=NBA")
        assert response.status_code == 200
        
        data = response.json()
        
        assert "game" in data
        assert "odds" in data
        assert "prediction" in data
        assert "affiliate_links" in data
    
    def test_game_detail_game_structure(self):
        """Game section should have game structure"""
        response = client.get("/game/401589356?sport=NBA")
        data = response.json()
        
        game = data.get("game", {})
        assert "id" in game
        assert "home_team" in game
        assert "away_team" in game
    
    def test_game_detail_affiliate_links_structure(self):
        """Affiliate links should be a list with required fields"""
        response = client.get("/game/401589356?sport=NBA")
        data = response.json()
        
        affiliate_links = data.get("affiliate_links", [])
        assert isinstance(affiliate_links, list)
        assert len(affiliate_links) > 0
        
        # Check first link has required fields
        link = affiliate_links[0]
        assert "name" in link
        assert "url" in link
        assert "color" in link
        assert link["url"].startswith("https://")


class TestSportsEndpoint:
    """Tests for /sports endpoint"""
    
    def test_sports_returns_list(self):
        """Sports endpoint should return a list"""
        response = client.get("/sports")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
    
    def test_sports_includes_nba(self):
        """Sports should include NBA"""
        response = client.get("/sports")
        data = response.json()
        
        sport_ids = [s.get("id") for s in data]
        assert "NBA" in sport_ids


class TestResultsEndpoint:
    """Tests for /results/{game_id} endpoint"""
    
    def test_results_endpoint_exists(self):
        """Results endpoint should exist and return structure"""
        response = client.get("/results/test123?sport=NBA")
        # Should return either data or error
        assert response.status_code in [200, 404]
    
    def test_results_structure_on_error(self):
        """Error response should have error field"""
        response = client.get("/results/test123?sport=NBA")
        
        if response.status_code == 404:
            data = response.json()
            assert "error" in data


# Fixtures
@pytest.fixture
def sample_game_id():
    """Sample game ID for tests"""
    return "401589356"


@pytest.fixture
def sample_prediction_response():
    """Sample prediction response structure"""
    return {
        "game_id": "401589356",
        "predicted_winner": "Home",
        "confidence": 65.5,
        "model_line": -3.5,
        "reasons": [
            "Home team has covered in 6 of last 8 games",
            "Away team back-to-back (travel fatigue)"
        ],
        "value_rating": "medium"
    }

