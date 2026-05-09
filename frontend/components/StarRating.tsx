'use client'

import { useState } from 'react'
import { StarIcon } from 'lucide-react'
import { cn } from '@/lib/utils'

interface StarRatingProps {
  value: number | null
  onChange?: (rating: number) => void
  size?: 'sm' | 'md'
}

export function StarRating({ value, onChange, size = 'md' }: StarRatingProps) {
  const [hover, setHover] = useState<number | null>(null)
  const display = hover ?? value

  return (
    <div className="flex gap-0.5">
      {[1, 2, 3, 4, 5].map((star) => (
        <button
          key={star}
          type="button"
          onClick={() => onChange?.(star)}
          onMouseEnter={() => onChange && setHover(star)}
          onMouseLeave={() => onChange && setHover(null)}
          disabled={!onChange}
          className={cn(
            'transition-colors',
            onChange ? 'cursor-pointer' : 'cursor-default pointer-events-none',
          )}
          aria-label={`Rate ${star} star${star > 1 ? 's' : ''}`}
        >
          <StarIcon
            className={cn(
              size === 'sm' ? 'size-4' : 'size-5',
              display !== null && display >= star
                ? 'fill-accent text-accent'
                : 'fill-none text-muted-foreground',
            )}
          />
        </button>
      ))}
    </div>
  )
}
