/**
 * Game Card Component
 * Displays a single NBA game in the games list
 */
import Link from 'next/link'
import { format } from 'date-fns'

interface GameCardProps {
  game: {
    id: string
    home_team: string
    away_team: string
    start_time: string
    status: string
  }
}

export default function GameCard({ game }: GameCardProps) {
  const formatTime = (timeStr: string) => {
    try {
      const date = new Date(timeStr)
      return format(date, 'EEE, MMM d · h:mm a')
    } catch {
      return timeStr
    }
  }

  return (
    <Link href={`/game/${game.id}`}>
      <div className="card cursor-pointer group">
        <div className="flex items-center justify-between">
          {/* Away Team */}
          <div className="flex-1 text-center">
            <div className="text-lg font-semibold text-white group-hover:text-neon-blue transition-colors">
              {game.away_team}
            </div>
            <div className="text-sm text-gray-500">AWAY</div>
          </div>

          {/* VS / Time */}
          <div className="mx-6 text-center">
            <div className="text-xs text-gray-500 uppercase tracking-wide mb-1">
              {game.status === 'final' ? 'FINAL' : 'VS'}
            </div>
            {game.status !== 'final' && (
              <div className="text-sm text-neon-green font-medium">
                {formatTime(game.start_time)}
              </div>
            )}
          </div>

          {/* Home Team */}
          <div className="flex-1 text-center">
            <div className="text-lg font-semibold text-white group-hover:text-neon-green transition-colors">
              {game.home_team}
            </div>
            <div className="text-sm text-gray-500">HOME</div>
          </div>
        </div>

        {/* View Analysis CTA */}
        <div className="mt-4 pt-4 border-t border-dark-border flex items-center justify-center">
          <span className="text-sm text-neon-purple font-medium group-hover:underline">
            View Analysis →
          </span>
        </div>
      </div>
    </Link>
  )
}

