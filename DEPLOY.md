# Bet Check MVP - Deployment Guide

## Architecture
- **Frontend**: Vercel (Next.js) - https://vercel.com
- **Backend**: Render.com (FastAPI) - https://render.com
- **Database**: PostgreSQL on Render (optional for MVP)
- **Data APIs**: ESPN (games), The Odds API (odds)

---

## Step 1: Push to GitHub

```bash
# Initialize git if not already done
git init
git add .
git commit -m "Bet Check MVP - Initial commit"

# Create GitHub repo and push
gh repo create betcheck --public --source=. --push
# Or use: https://github.com/new
```

**GitHub Repo URL**: `https://github.com/YOUR_USERNAME/betcheck`

---

## Step 2: Deploy Backend to Render

### Option A: Blueprint Deploy (Recommended)
1. Go to https://dashboard.render.com/blueprints
2. Click "New Blueprint Instance"
3. Connect your GitHub repo
4. Render auto-detects `render.yaml`
5. Add environment variables:
   - `ODDS_API_KEY` - Get from https://the-odds-api.com
   - `SUPABASE_URL` - Get from Supabase dashboard
   - `SUPABASE_ANON_KEY` - Get from Supabase dashboard
6. Click "Apply"

### Option B: Manual Deploy
1. Go to https://dashboard.render.com/new/web
2. Connect GitHub repo
3. Configure:
   - **Name**: `betcheck-backend`
   - **Branch**: main
   - **Root Directory**: backend
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables
5. Create service

### Backend URL
After deploy: `https://betcheck-backend.onrender.com`

Test: `curl https://betcheck-backend.onrender.com/health`

---

## Step 3: Deploy Frontend to Vercel

### Deploy
1. Go to https://vercel.com/new
2. Import your GitHub repo `betcheck`
3. Configure:
   - **Root Directory**: `frontend`
   - **Framework Preset**: Next.js
4. Add environment variables:
   ```
   NEXT_PUBLIC_API_URL=https://betcheck-backend.onrender.com
   NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
   NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
   ```
5. Click Deploy

### Frontend URL
After deploy: `https://betcheck.vercel.app` (or custom domain)

---

## Step 4: Verify End-to-End

### Test Backend API
```bash
curl https://betcheck-backend.onrender.com/health
curl https://betcheck-backend.onrender.com/games?sport=NBA
curl https://betcheck-backend.onrender.com/predictions/401589356
```

### Test Frontend
1. Visit: `https://your-vercel-domain.vercel.app`
2. Should see NBA games list
3. Click a game → should see prediction + odds
4. Click "Bet Now" CTA → should go to DraftKings

### Expected Flow
```
User visits frontend
  ↓
Frontend calls NEXT_PUBLIC_API_URL/games
  ↓
Render backend fetches from ESPN + Odds API
  ↓
Frontend displays:
  - Game list with times
  - Prediction with confidence meter
  - Bookmaker odds side-by-side
  - "Best line → Bet Now" affiliate CTA
  ↓
User clicks CTA → redirected to sportsbook
  ↓
Affiliate tracking works (pass game_id in URL)
```

---

## Environment Variables Reference

### Backend (.env for local)
```bash
ODDS_API_KEY=your_odds_api_key
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_key
```

### Frontend (.env.local for local dev)
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_anon_key
```

### Vercel (Production)
```bash
NEXT_PUBLIC_API_URL=https://betcheck-backend.onrender.com
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_anon_key
```

---

## Supabase Setup (Optional for MVP)

1. Create project: https://supabase.com
2. Go to Settings → API
3. Copy URL and anon key
4. Add to Render/Vercel env vars

For MVP, local JSON files are used - Supabase is optional.

---

## Troubleshooting

### Frontend shows "Loading..." forever
- Check browser console for API errors
- Verify NEXT_PUBLIC_API_URL is set correctly
- Test backend directly: `curl https://your-backend.render.com/health`

### CORS errors
- Backend CORS is configured for all origins
- If issues, check Render backend logs

### No games showing
- NBA off-season → mock data should show
- Check ESPN API status
- Verify ODDS_API_KEY if using real odds

### Affiliate links not tracking
- Links include game_id for tracking
- Check sportsbook for proper referral attribution

---

## Cost (MVP)
- **Render**: Free tier sufficient for MVP
- **Vercel**: Free tier sufficient for MVP
- **The Odds API**: Free tier (1000 requests/month)
- **Supabase**: Free tier (optional)
- **Total**: $0/month for MVP

---

## Scaling (Post-MVP)
- Add Redis cache for rate limiting
- Upgrade to paid tiers as traffic grows
- Add Stripe for premium subscriptions
- Expand to other sports (NFL, NBA, etc.)

