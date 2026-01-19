/**
 * Games List Page - Upcoming Games with Sport Selection
 */
import { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import Head from 'next/head'
import Header from '../components/Header'
import Card from '../components/Card'
import SportSelector from '../components/SportSelector'

interface Game {
  id: string
  home_team: string
  away_team: string
  start_time: string
  status: string
  sport?: string
}

interface Sport {
  id: string
  name: string
  icon: string
  enabled: boolean
}

const SPORTS: Sport[] = [
  { id: 'NBA', name: 'NBA', icon: '🏀', enabled: true },
  { id: 'NFL', name: 'NFL', icon: '🏈', enabled: true },
  { id: 'MLB', name: 'MLB', icon: '⚾', enabled: true },
  { id: 'UFC', name: 'UFC', icon: '🥊', enabled: false },
]

export default function HomePage() {
  const router = useRouter()
  const sportParam = router.query.sport as string || 'NBA'
  
  const [games, setGames] = useState<Game[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [modelAccuracy, setModelAccuracy] = useState<number | null>(null)

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true)
      setError(null)
      
      try {
        // Fetch games
        const gamesRes = await fetch(`/api/games?sport=${sportParam}`)
        if (!gamesRes.ok) {
          throw new Error('Failed to fetch games')
        }
        const gamesData = await gamesRes.json()
        setGames(gamesData)
        
        // Fetch model accuracy
        try {
          const statsRes = await fetch('/api/stats/accuracy')
          if (statsRes.ok) {
            const stats = await statsRes.json()
            setModelAccuracy(stats.accuracy)
          }
        } catch {
          // Stats fetch failed, that's okay
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error')
      } finally {
        setLoading(false)
      }
    }

    if (sportParam) {
      fetchData()
    }
  }, [sportParam])

  const currentSport = SPORTS.find(s => s.id === sportParam) || SPORTS[0]

  return (
    <>
      <Head>
        <title>Bet Check - {sportParam} Predictions</title>
        <meta name="description" content={`AI-powered ${sportParam} betting analysis`} />
      </Head>

      <div className="min-h-screen bg-dark-bg">
        <Header />

        <main className="max-w-4xl mx-auto px-4 py-8">
          {/* Hero Section */}
          <div className="text-center mb-10">
            <h1 className="text-4xl font-bold text-white mb-3">
              {currentSport.icon} {sportParam} <span className="text-neon-green">Predictions</span>
            </h1>
            <p className="text-gray-400 max-w-2xl mx-auto">
              AI-powered analysis comparing our model predictions against bookmaker odds to find betting value.
            </p>
            
            {/* Model accuracy display */}
            {modelAccuracy !== null && (
              <div className="mt-4 inline-flex items-center px-4 py-2 bg-dark-card rounded-lg">
                <span className="text-gray-400 mr-2">Model Accuracy:</span>
                <span className={`font-bold ${
                  modelAccuracy >= 55 ? 'text-neon-green' : 
                  modelAccuracy >= 50 ? 'text-neon-yellow' : 'text-neon-pink'
                }`}>
                  {modelAccuracy}%
                </span>
                <span className="text-xs text-gray-500 ml-2">(last 30 days)</span>
              </div>
            )}
          </div>

          {/* Sport Selector */}
          <SportSelector currentSport={sportParam} />

          {/* Loading State */}
          {loading && (
            <div className="flex justify-center items-center py-20">
              <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-neon-green"></div>
              <span className="ml-4 text-gray-400">Loading {sportParam} games...</span>
            </div>
          )}

          {/* Error State */}
          {error && (
            <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-6 text-center">
              <p className="text-red-400">Error: {error}</p>
              <div className="mt-4 flex justify-center gap-4">
                <button 
                  onClick={() => window.location.reload()}
                  className="px-4 py-2 bg-neon-green text-black rounded-lg font-medium"
                >
                  Retry
                </button>
              </div>
              <p className="text-gray-400 text-sm mt-2">
                Make sure the backend is running on port 8000
              </p>
            </div>
          )}

          {/* Games List */}
          {!loading && !error && (
            <>
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-semibold text-white">
                  Upcoming {sportParam} Games
                  <span className="ml-2 text-sm text-gray-500 font-normal">
                    ({games.length} games)
                  </span>
                </h2>
              </div>

              <div className="grid gap-4">
                {games.map((game) => (
                  <Card key={game.id} game={{...game, sport: sportParam}} />
                ))}
              </div>

              {games.length === 0 && (
                <div className="text-center py-12">
                  <div className="text-6xl mb-4">📅</div>
                  <p className="text-gray-400 text-lg">No upcoming {sportParam} games found</p>
                  <p className="text-gray-500 text-sm mt-2">Check back later for new matchups</p>
                </div>
              )}
            </>
          )}

          {/* Footer */}
          <div className="mt-12 text-center text-sm text-gray-500">
            <p>Data provided by ESPN and The Odds API</p>
            <p className="mt-1">18+ • Bet responsibly</p>
          </div>
        </main>
      </div>
    </>
  )
}

