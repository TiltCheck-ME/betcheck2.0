/**
 * Confidence Meter Component
 * Visual display of prediction confidence level
 */
interface ConfidenceMeterProps {
  confidence: number
  size?: 'sm' | 'md' | 'lg'
}

export default function ConfidenceMeter({ confidence, size = 'md' }: ConfidenceMeterProps) {
  // Determine confidence category
  const getCategory = (conf: number) => {
    if (conf >= 70) return 'high'
    if (conf >= 55) return 'medium'
    return 'low'
  }

  const category = getCategory(confidence)

  // Size classes
  const sizeClasses = {
    sm: 'h-1',
    md: 'h-2',
    lg: 'h-3'
  }

  // Width percentage
  const widthPercent = Math.min(Math.max(confidence, 0), 100)

  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-1">
        <span className="text-sm text-gray-400">Confidence</span>
        <span className={`text-sm font-bold ${
          category === 'high' ? 'text-neon-green' :
          category === 'medium' ? 'text-neon-yellow' :
          'text-neon-pink'
        }`}>
          {confidence.toFixed(1)}%
        </span>
      </div>
      
      {/* Meter bar */}
      <div className={`w-full bg-dark-border rounded-full overflow-hidden ${sizeClasses[size]}`}>
        <div 
          className={`h-full confidence-${category} transition-all duration-500 ease-out`}
          style={{ width: `${widthPercent}%` }}
        />
      </div>

      {/* Label */}
      <div className="mt-1 text-xs text-gray-500 capitalize">
        {category} confidence pick
      </div>
    </div>
  )
}

