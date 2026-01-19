/**
 * Sport Selector Component
 * Toggle between NBA, NFL, UFC, MLB
 */
import { useState } from 'react'
import Link from 'next/link'

interface SportSelectorProps {
  currentSport?: string
}

const SPORTS = [
  { id: 'NBA', name: 'NBA', icon: '🏀', color: 'neon-orange' },
  { id: 'NFL', name: 'NFL', icon: '🏈', color: 'neon-yellow' },
  { id: 'UFC', name: 'UFC', icon: '🥊', color: 'neon-red' },
  { id: 'MLB', name: 'MLB', icon: '⚾', color: 'neon-blue' },
]

export default function SportSelector({ currentSport = 'NBA' }: SportSelectorProps) {
  return (
    <div className="flex items-center space-x-2 mb-6">
      <span className="text-gray-400 text-sm mr-2">Sport:</span>
      
      {SPORTS.map((sport) => (
        <Link
          key={sport.id}
          href={`/?sport=${sport.id}`}
          className={`px-4 py-2 rounded-lg font-medium transition-all ${
            currentSport === sport.id
              ? 'bg-neon-green text-black'
              : 'bg-dark-card text-gray-300 hover:text-white hover:bg-dark-border'
          }`}
        >
          <span className="mr-1">{sport.icon}</span>
          {sport.name}
        </Link>
      ))}
    </div>
  )
}

