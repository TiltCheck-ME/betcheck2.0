# Bet Check MVP - Implementation Plan

## Missing Areas & Implementation Plan

### 1. Real Prediction Logic
- Basic factors: home/away, recent form, back-to-back, injuries
- Simple scoring model that can be improved over time

### 2. Supabase Integration
- Replace JSON file storage with Supabase
- Tables: games, predictions, results, prediction_history

### 3. ID Mapping (ESPN ↔ Odds API)
- Map ESPN game IDs to Odds API IDs
- Fallback logic when IDs don't match

### 4. Result Logging & Model Learning
- Log prediction outcomes
- Track accuracy over time
- Simple ML feedback loop

### 5. Error Handling
- Graceful fallbacks when APIs fail
- Stale data display with timestamps

### 6. Multi-Sport Support
- NBA, NFL, UFC, MLB toggle
- Sport-specific prediction logic

### 7. Rate Limit Awareness
- Cache odds data (4+ hour expiry)
- Track API usage
- Free tier optimization

---

## Implementation Files

### Backend Updates
- [ ] `backend/supabase.py` - Supabase client & schema
- [ ] `backend/predictor.py` - Real prediction logic
- [ ] `backend/models.py` - Pydantic models with ID mapping
- [ ] `main.py` - Integrate new features

### Frontend Updates
- [ ] `components/SportSelector.tsx` - Multi-sport toggle
- [ ] `components/ErrorBoundary.tsx` - Error handling
- [ ] `pages/index.tsx` - Add sport filter
- [ ] `pages/game/[gameId].tsx` - Add result tracking

### Scripts
- [ ] `scripts/id_mapper.py` - ESPN ↔ Odds API ID mapping
- [ ] `scripts/result_tracker.py` - Log outcomes

---

## Supabase Schema

```sql
-- Games table (from ESPN)
CREATE TABLE games (
    id TEXT PRIMARY KEY,
    sport TEXT NOT NULL,
    home_team TEXT NOT NULL,
    away_team TEXT NOT NULL,
    start_time TIMESTAMPTZ NOT NULL,
    status TEXT,
    espn_id TEXT,
    odds_api_id TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Predictions table
CREATE TABLE predictions (
    id SERIAL PRIMARY KEY,
    game_id TEXT REFERENCES games(id),
    predicted_winner TEXT NOT NULL,
    confidence DECIMAL NOT NULL,
    model_line DECIMAL,
    reasons TEXT[],
    value_rating TEXT,
    actual_winner TEXT,
    result_correct BOOLEAN,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Prediction history for ML
CREATE TABLE prediction_history (
    id SERIAL PRIMARY KEY,
    game_id TEXT REFERENCES games(id),
    features JSONB,
    prediction JSONB,
    outcome JSONB,
    model_version TEXT
);
```

---

## Priority: MVP v1.1

1. ✅ Supabase client setup
2. ✅ Basic prediction logic (5-6 factors)
3. ✅ Multi-sport selector
4. ✅ Error handling
5. ✅ Caching layer

Not in MVP:
- ML loop (v2.0)
- Advanced model (v2.0)

