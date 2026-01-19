/**
 * Game Detail Page - Prediction + Odds + Affiliate CTA
 */
import { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import Head from 'next/head'
import Link from 'next/link'
import Header from '../../components/Header'
import ConfidenceMeter from '../../components/ConfidenceMeter'

interface AffiliateLink {
  name: string
  url: string
  color: string
}

interface GameDetail {
  game: {
    id: string
    home_team: string
    away_team: string
    start_time: string
    status: string
  }
  odds: {
    home_ml: number
    away_ml: number
    home_spread: number
    away_spread: number
    over_under: number
    last_updated: string
  }
  prediction: {
    predicted_winner: string
    confidence: number
    model_line: number
    reasons: string[]
    value_rating: string
  }
  affiliate_links: AffiliateLink[]
}

export default function GameDetailPage() {
  const router = useRouter()
  const { gameId } = router.query
  
  const [data, setData] = useState<GameDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!gameId) return

    const fetchGameDetail = async () => {
      try {
        const response = await fetch(`/api/game/${gameId}`)
        if (!response.ok) {
          throw new Error('Failed to fetch game details')
        }
        const result = await response.json()
        setData(result)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error')
      } finally {
        setLoading(false)
      }
    }

    fetchGameDetail()
  }, [gameId])

  const formatTime = (timeStr: string) => {
    try {
      const date = new Date(timeStr)
      return date.toLocaleDateString('en-US', {
        weekday: 'long',
        month: 'short',
        day: 'numeric',
        hour: 'numeric',
        minute: '2-digit'
      })
    } catch {
      return timeStr
    }
  }

  const getMoneylineOdds = (odds: number) => {
    if (odds > 0) return `+${odds}`
    return `${odds}`
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-dark-bg flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-neon-green"></div>
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="min-h-screen bg-dark-bg">
        <Header />
        <div className="max-w-4xl mx-auto px-4 py-8">
          <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-6 text-center">
            <p className="text-red-400">Error: {error || 'Game not found'}</p>
            <Link href="/" className="mt-4 inline-block text-neon-green hover:underline">
              ← Back to Games
            </Link>
          </div>
        </div>
      </div>
    )
  }

  const { game, odds, prediction, affiliate_link } = data

  return (
    <>
      <Head>
        <title>{game.away_team} @ {game.home_team} | Bet Check</title>
      </Head>

      <div className="min-h-screen bg-dark-bg">
        <Header />

        <main className="max-w-4xl mx-auto px-4 py-8">
          {/* Back Link */}
          <Link href="/" className="inline-flex items-center text-gray-400 hover:text-neon-green mb-6 transition-colors">
            ← Back to Games
          </Link>

          {/* Game Header */}
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-white mb-2">
              <span className="text-neon-blue">{game.away_team}</span>
              <span className="text-gray-500 mx-3">@</span>
              <span className="text-neon-green">{game.home_team}</span>
            </h1>
            <p className="text-gray-400">{formatTime(game.start_time)}</p>
          </div>

          <div className="grid lg:grid-cols-2 gap-6">
            {/* Prediction Card */}
            <div className="card">
              <h2 className="text-lg font-semibold text-white mb-4 flex items-center">
                <span className="w-2 h-2 bg-neon-green rounded-full mr-2"></span>
                Model Prediction
              </h2>

              {prediction && (
                <>
                  {/* Predicted Winner */}
                  <div className="mb-6">
                    <div className="text-sm text-gray-400 mb-1">Predicted Winner</div>
                    <div className={`text-2xl font-bold ${
                      prediction.predicted_winner === 'Home' ? 'text-neon-green' : 'text-neon-blue'
                    }`}>
                      {prediction.predicted_winner === 'Home' ? game.home_team : game.away_team}
                    </div>
                  </div>

                  {/* Confidence Meter */}
                  <div className="mb-6">
                    <ConfidenceMeter confidence={prediction.confidence} size="lg" />
                  </div>

                  {/* Model Line */}
                  <div className="mb-6 p-4 bg-dark-bg rounded-lg">
                    <div className="text-sm text-gray-400 mb-1">Model Line</div>
                    <div className="text-xl font-semibold text-white">
                      {prediction.model_line > 0 ? '+' : ''}{prediction.model_line}
                    </div>
                  </div>

                  {/* Reasons */}
                  <div className="mb-4">
                    <div className="text-sm text-gray-400 mb-2">Key Factors</div>
                    <ul className="space-y-2">
                      {prediction.reasons.map((reason, idx) => (
                        <li key={idx} className="flex items-start text-sm text-gray-300">
                          <span className="text-neon-purple mr-2">•</span>
                          {reason}
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* Value Rating */}
                  <div className="flex items-center justify-between p-4 bg-dark-bg rounded-lg">
                    <span className="text-sm text-gray-400">Value Rating</span>
                    <span className={`font-bold capitalize ${
                      prediction.value_rating === 'high' ? 'text-neon-green' :
                      prediction.value_rating === 'medium' ? 'text-neon-yellow' :
                      'text-neon-pink'
                    }`}>
                      {prediction.value_rating}
                    </span>
                  </div>
                </>
              )}
            </div>

            {/* Odds Card */}
            <div className="card">
              <h2 className="text-lg font-semibold text-white mb-4 flex items-center">
                <span className="w-2 h-2 bg-neon-yellow rounded-full mr-2"></span>
                Current Odds
              </h2>

              {odds && (
                <>
                  {/* Moneyline */}
                  <div className="mb-6">
                    <div className="text-sm text-gray-400 mb-2">Moneyline</div>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="text-center p-3 bg-dark-bg rounded-lg">
                        <div className="text-xs text-gray-500 mb-1">{game.away_team}</div>
                        <div className="text-xl font-bold text-neon-blue">
                          {getMoneylineOdds(odds.away_ml)}
                        </div>
                      </div>
                      <div className="text-center p-3 bg-dark-bg rounded-lg">
                        <div className="text-xs text-gray-500 mb-1">{game.home_team}</div>
                        <div className="text-xl font-bold text-neon-green">
                          {getMoneylineOdds(odds.home_ml)}
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Spread */}
                  <div className="mb-6">
                    <div className="text-sm text-gray-400 mb-2">Spread</div>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="text-center p-3 bg-dark-bg rounded-lg">
                        <div className="text-xs text-gray-500 mb-1">{game.away_team}</div>
                        <div className="text-lg font-semibold text-white">
                          {odds.away_spread > 0 ? '+' : ''}{odds.away_spread}
                        </div>
                      </div>
                      <div className="text-center p-3 bg-dark-bg rounded-lg">
                        <div className="text-xs text-gray-500 mb-1">{game.home_team}</div>
                        <div className="text-lg font-semibold text-white">
                          {odds.home_spread > 0 ? '+' : ''}{odds.home_spread}
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Total */}
                  <div className="mb-6 p-4 bg-dark-bg rounded-lg">
                    <div className="text-sm text-gray-400 mb-1">Total Points</div>
                    <div className="text-2xl font-bold text-neon-yellow">
                      O/U {odds.over_under}
                    </div>
                  </div>

                  {/* Last Updated */}
                  <div className="text-xs text-gray-500 text-center">
                    Odds updated {new Date(odds.last_updated).toLocaleTimeString()}
                  </div>
                </>
              )}
            </div>
          </div>

          {/* Affiliate CTAs - Multiple Sportsbooks */}
          <div className="mt-8 space-y-4">
            <h3 className="text-lg font-semibold text-white text-center mb-4">
              Place Your Bet
            </h3>
            
            {/* Dynamic affiliate links from API */}
            {data.affiliate_links?.map((link, index) => (
              <a
                key={index}
                href={link.url}
                target="_blank"
                rel="noopener noreferrer"
                className={`block w-full ${link.color} hover:opacity-90 text-white font-semibold py-4 px-6 rounded-lg transition-all text-center`}
              >
                {link.name}
              </a>
            ))}
            
            <p className="text-center text-xs text-gray-500 mt-3">
              Affiliate links · 18+ · Bet responsibly
            </p>
          </div>

          {/* Footer */}
          <div className="mt-12 text-center text-sm text-gray-500">
            <p>Predictions are for informational purposes only</p>
            <p className="mt-1">Not financial advice · Always bet within your means</p>
          </div>
        </main>
      </div>
    </>
  )
}

