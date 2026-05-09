'use client'

import { useState } from 'react'
import Image from 'next/image'
import { BookOpenIcon, Trash2Icon } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Textarea } from '@/components/ui/textarea'
import { StarRating } from '@/components/StarRating'
import { useMoveShelf, useRemoveFromShelf } from '@/hooks/useShelf'
import { useCreateReview, useUpdateReview } from '@/hooks/useReview'
import type { ShelfEntryRead, ShelfType } from '@/lib/schemas/shelf'

const SHELF_LABELS: Record<ShelfType, string> = {
  read: 'Read',
  currently_reading: 'Reading',
  want_to_read: 'Want to Read',
}

const OTHER_SHELVES: Record<ShelfType, ShelfType[]> = {
  read: ['currently_reading', 'want_to_read'],
  currently_reading: ['read', 'want_to_read'],
  want_to_read: ['currently_reading', 'read'],
}

export function BookCard({ entry }: { entry: ShelfEntryRead }) {
  const { book, review, shelf } = entry
  const moveShelf = useMoveShelf()
  const removeFromShelf = useRemoveFromShelf()
  const createReview = useCreateReview()
  const updateReview = useUpdateReview()

  const [showNote, setShowNote] = useState(false)
  const [noteText, setNoteText] = useState(review?.text ?? '')

  const handleRating = (rating: number) => {
    if (!review) {
      createReview.mutate({ book_id: book.id, rating })
    } else {
      updateReview.mutate({ id: review.id, rating })
    }
  }

  const handleSaveNote = () => {
    if (!review) return
    updateReview.mutate({ id: review.id, text: noteText }, {
      onSuccess: () => setShowNote(false),
    })
  }

  return (
    <Card>
      <CardContent className="flex gap-3 p-3">
        {/* Cover */}
        <div className="shrink-0">
          {book.cover_url ? (
            <Image
              src={book.cover_url}
              alt={`Cover of ${book.title}`}
              width={48}
              height={64}
              className="h-16 w-12 rounded object-cover"
            />
          ) : (
            <div className="flex h-16 w-12 items-center justify-center rounded bg-muted">
              <BookOpenIcon className="size-5 text-muted-foreground" />
            </div>
          )}
        </div>

        {/* Info + actions */}
        <div className="flex min-w-0 flex-1 flex-col gap-1.5">
          <div className="min-w-0">
            <p className="truncate font-heading text-sm font-medium leading-snug">
              {book.title}
            </p>
            <p className="truncate text-xs text-muted-foreground">{book.author}</p>
          </div>

          {/* Rating row (read shelf only) */}
          {shelf === 'read' && (
            <div className="flex items-center gap-2">
              <StarRating
                value={review?.rating ?? null}
                onChange={handleRating}
                size="sm"
              />
              {review && !showNote && (
                <button
                  type="button"
                  className="text-xs text-primary hover:underline"
                  onClick={() => {
                    setNoteText(review.text ?? '')
                    setShowNote(true)
                  }}
                >
                  {review.text ? 'Edit note' : 'Add note'}
                </button>
              )}
            </div>
          )}

          {/* Inline note editor */}
          {showNote && (
            <div className="flex flex-col gap-1.5">
              <Textarea
                value={noteText}
                onChange={(e) => setNoteText(e.target.value)}
                placeholder="Your thoughts… (max 500 characters)"
                className="min-h-[56px] resize-none text-xs"
                maxLength={500}
              />
              <div className="flex gap-1">
                <Button
                  size="xs"
                  onClick={handleSaveNote}
                  disabled={updateReview.isPending}
                >
                  Save
                </Button>
                <Button
                  size="xs"
                  variant="ghost"
                  onClick={() => setShowNote(false)}
                >
                  Cancel
                </Button>
              </div>
            </div>
          )}

          {/* Shelf action row */}
          <div className="mt-auto flex flex-wrap gap-1 pt-0.5">
            {OTHER_SHELVES[shelf].map((target) => (
              <Button
                key={target}
                size="xs"
                variant="outline"
                disabled={moveShelf.isPending}
                onClick={() => moveShelf.mutate({ id: entry.id, shelf: target })}
              >
                {SHELF_LABELS[target]}
              </Button>
            ))}
            <Button
              size="xs"
              variant="destructive"
              disabled={removeFromShelf.isPending}
              onClick={() => removeFromShelf.mutate(entry.id)}
              aria-label="Remove from shelf"
            >
              <Trash2Icon />
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
