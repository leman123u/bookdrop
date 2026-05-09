'use client'

import { useState } from 'react'
import { SparklesIcon } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { useActiveSession, useGenerateRecommendations } from '@/hooks/useRecommendations'
import { useAddToShelf, useShelves } from '@/hooks/useShelf'
import type { RecommendationItem } from '@/lib/schemas/recommendation'

const CONFIDENCE_VARIANT: Record<string, 'default' | 'secondary' | 'outline'> = {
  high: 'default',
  medium: 'secondary',
  low: 'outline',
}

export default function DiscoverPage() {
  const [moodInput, setMoodInput] = useState('')
  const { data: activeSession, isLoading: loadingSession } = useActiveSession()
  const generate = useGenerateRecommendations()
  const addToShelf = useAddToShelf()
  const { data: shelves } = useShelves()

  const shelvedIds = new Set<string>()
  if (shelves) {
    for (const entries of Object.values(shelves)) {
      for (const e of entries) shelvedIds.add(e.book.id)
    }
  }

  const handleGenerate = () => {
    generate.mutate({ mood_prompt: moodInput.trim() || undefined })
  }

  const session = generate.data ?? activeSession

  return (
    <div className="mx-auto max-w-2xl px-4 py-10">
      <div className="mb-8 text-center">
        <h1 className="font-heading text-3xl font-bold">Discover</h1>
        <p className="mt-2 text-sm text-muted-foreground">
          Claude reads your shelf and finds books you&apos;ll love.
        </p>
      </div>

      <div className="mb-6 flex flex-col gap-3">
        <Textarea
          placeholder="Anything on your mind? (optional) — e.g. dark and twisty, or cozy historical fiction"
          value={moodInput}
          onChange={(e) => setMoodInput(e.target.value)}
          className="resize-none"
          rows={3}
          maxLength={300}
        />
        <Button
          onClick={handleGenerate}
          disabled={generate.isPending}
          className="self-end gap-2"
        >
          <SparklesIcon className="size-4" />
          {generate.isPending ? 'Claude is thinking…' : 'Get recommendations'}
        </Button>
      </div>

      {generate.error && (
        <p className="mb-4 rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3 text-sm text-destructive">
          {generate.error.message}
        </p>
      )}

      {generate.isPending && (
        <div className="flex flex-col gap-3">
          {Array.from({ length: 5 }).map((_, i) => (
            <Skeleton key={i} className="h-28 w-full rounded-xl" />
          ))}
        </div>
      )}

      {!generate.isPending && loadingSession && (
        <div className="flex flex-col gap-3">
          {Array.from({ length: 3 }).map((_, i) => (
            <Skeleton key={i} className="h-28 w-full rounded-xl" />
          ))}
        </div>
      )}

      {!generate.isPending && !loadingSession && session && session.items.length > 0 && (
        <div className="flex flex-col gap-3">
          {session.items.map((item) => (
            <RecCard
              key={item.id}
              item={item}
              shelvedIds={shelvedIds}
              onAdd={(bookId) => addToShelf.mutate({ book_id: bookId, shelf: 'want_to_read' })}
              addPending={addToShelf.isPending}
            />
          ))}
        </div>
      )}

      {!generate.isPending && !loadingSession && !session && (
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <SparklesIcon className="mb-3 size-8 text-muted-foreground" />
          <p className="text-muted-foreground">
            Rate at least 3 books on your Read shelf, then hit &ldquo;Get recommendations&rdquo;.
          </p>
        </div>
      )}
    </div>
  )
}

function RecCard({
  item,
  shelvedIds,
  onAdd,
  addPending,
}: {
  item: RecommendationItem
  shelvedIds: Set<string>
  onAdd: (bookId: string) => void
  addPending: boolean
}) {
  const alreadyShelved = item.book_id ? shelvedIds.has(item.book_id) : false

  return (
    <Card>
      <CardContent className="flex flex-col gap-2 p-4">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <p className="font-heading font-semibold leading-snug">{item.title}</p>
            <p className="text-sm text-muted-foreground">{item.author}</p>
          </div>
          <Badge variant={CONFIDENCE_VARIANT[item.confidence] ?? 'outline'} className="shrink-0">
            {item.confidence}
          </Badge>
        </div>
        <p className="text-sm text-muted-foreground">{item.explanation}</p>
        {item.book_id && (
          alreadyShelved ? (
            <p className="text-xs italic text-muted-foreground">Already on your shelf</p>
          ) : (
            <Button
              size="sm"
              variant="outline"
              className="self-start"
              disabled={addPending}
              onClick={() => onAdd(item.book_id!)}
            >
              + Want to Read
            </Button>
          )
        )}
      </CardContent>
    </Card>
  )
}
