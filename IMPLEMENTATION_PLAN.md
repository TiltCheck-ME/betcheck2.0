# Bet Check MVP - Implementation Plan

## Status: Verifying Missing Features

### ✅ ALREADY IMPLEMENTED
1. Home Advantage - Real calculation from team records
2. Recent Form - Last 5 games win rate
3. Offensive/Defensive Efficiency - Real net rating
4. Rest Days - Basic day count comparison
5. Pace Matchup - Pace difference calculation
6. Adaptive Learning - Weight adjustment system
7. Multi-factor scoring model

### ❌ MISSING or PLACEHOLDER (To Implement)

#### PRIORITY 1: High-Impact Accuracy Features
1. **Head-to-Head (H2H) Stats**
   - Current: Returns `0, "Limited H2H data available"`
   - Need: Real historical matchup data (last 5-10 games)
   - Impact: ~3-5% accuracy boost

2. **Player-Level Injury Impact with Weights**
   - Current: Returns `0, "No key injuries reported"` (MVP placeholder)
   - Need: Rotowire API + player star weights (Giannis/Jokić Luka = ~0.12 swing)
   - Impact: ~6-12% accuracy boost (highest single factor)

3. **Travel Distance Impact**
   - Current: NOT implemented
   - Need: Cross-country flight fatigue, time zone changes
   - Impact: ~3-5% edge for back-to-back travel

#### PRIORITY 2: Additional Edges
4. **Turnover Margin**
   - Current: NOT implemented
   - Need: Team TO margin stats (positive = +70% win rate)
   - Impact: ~5-8% accuracy boost

5. **Weighted Defensive Efficiency**
   - Current: Basic defensive rating
   - Need: Opponent-adjusted defensive metrics

#### PRIORITY 3: Business Value Features
6. **Live/In-Game Predictions**
   - Current: Pre-game only
   - Need: Polling mechanism, momentum shifts, live odds
   - Impact: 2-5× affiliate conversion during games

7. **Real-Time Data Integration**
   - Current: Static TEAM_DATA dictionary
   - Need: Live ESPN stats fetch for current form

---

## Implementation Tasks

### Phase 1: H2H + Injuries (MVP Win)
- [ ] Add `h2h_data` dictionary with historical results
- [ ] Implement `calculate_h2h_advantage()` function
- [ ] Add Rotowire injury API fetcher
- [ ] Implement `calculate_weighted_injury_impact()` with player tiers
- [ ] Update `FACTOR_CONFIG` with new weights

### Phase 2: Travel + Turnover (Additional Edges)
- [ ] Add travel distance calculation
- [ ] Implement `calculate_travel_fatigue()` function
- [ ] Add turnover margin to TEAM_DATA
- [ ] Implement `calculate_turnover_factor()`

### Phase 3: Live Updates (Business Value)
- [ ] Add live odds polling mechanism
- [ ] Implement `get_live_prediction()` function
- [ ] Add momentum/mid-game adjustment logic
- [ ] Update main.py with live endpoints

### Phase 4: Real-Time Data (Accuracy)
- [ ] Add ESPN stats fetcher for live form
- [ ] Implement `update_team_data_from_espn()`
- [ ] Add cache invalidation on game day

---

## API Endpoints to Add
1. `GET /injuries` - Fetch current injury report
2. `GET /h2h/{home}/{away}` - Get head-to-head history
3. `GET /predictions/live/{game_id}` - Live prediction updates
4. `POST /predictions/log-result` - Log outcome for ML

---

## Success Metrics
- Model accuracy: Target 58-62% (from baseline 52-55%)
- User trust: "Smart" prediction reasons visible
- Affiliate CTR: Increase from baseline
- Live engagement: Session time increase during games

