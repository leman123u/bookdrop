'use client'

import { useState, useRef, useCallback } from 'react'
import { PlusIcon, SearchIcon } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { useBookSearch } from '@/hooks/useBooks'
import { useAddToShelf, useShelves } from '@/hooks/useShelf'
import type { BookRead } from '@/lib/schemas/book'
import type { ShelfType } from '@/lib/schemas/shelf'

const SHELF_OPTIONS: { value: ShelfType; label: string }[] = [
  { value: 'want_to_read', label: 'Want to Read' },
  { value: 'currently_reading', label: 'Currently Reading' },
  { value: 'read', label: 'Read' },
]

export function BookSearch() {
  const [open, setOpen] = useState(false)
  const [query, setQuery] = useState('')
  const [debouncedQuery, setDebouncedQuery] = useState('')
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  const { data: books, isLoading: searching } = useBookSearch(debouncedQuery)
  const { data: shelves } = useShelves()
  const addToShelf = useAddToShelf()

  const handleQueryChange = useCallback((value: string) => {
    setQuery(value)
    if (timerRef.current) clearTimeout(timerRef.current)
    timerRef.current = setTimeout(() => setDebouncedQuery(value), 400)
  }, [])

  const shelvedIds = new Set<string>()
  if (shelves) {
    for (const entries of Object.values(shelves)) {
      for (const e of entries) shelvedIds.add(e.book.id)
    }
  }

  const handleAdd = (book: BookRead, shelf: ShelfType) => {
    addToShelf.mutate({ book_id: book.id, shelf })
  }

  const handleOpenChange = (next: boolean) => {
    setOpen(next)
    if (!next) {
      setQuery('')
      setDebouncedQuery('')
    }
  }

  return (
    <>
      <Button onClick={() => setOpen(true)}>
        <PlusIcon />
        Add books
      </Button>

      <Dialog open={open} onOpenChange={handleOpenChange}>
        <DialogContent className="sm:max-w-md">
          <DialogHeader>
            <DialogTitle>Search for a book</DialogTitle>
          </DialogHeader>

          <div className="relative">
            <SearchIcon className="pointer-events-none absolute left-2.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Title, author, or keyword…"
              value={query}
              onChange={(e) => handleQueryChange(e.target.value)}
              className="pl-8"
              autoFocus
            />
          </div>

          <div className="flex max-h-80 flex-col gap-2 overflow-y-auto">
            {searching && debouncedQuery && (
              <p className="py-6 text-center text-sm text-muted-foreground">
                Searching…
              </p>
            )}
            {!searching && books?.length === 0 && debouncedQuery && (
              <p className="py-6 text-center text-sm text-muted-foreground">
                No results for &ldquo;{debouncedQuery}&rdquo;
              </p>
            )}
            {!debouncedQuery && (
              <p className="py-6 text-center text-sm text-muted-foreground">
                Type at least 2 characters to search
              </p>
            )}
            {books?.map((book) => {
              const shelved = shelvedIds.has(book.id)
              return (
                <div
                  key={book.id}
                  className="flex flex-col gap-2 rounded-lg border border-border p-3"
                >
                  <div className="min-w-0">
                    <p className="truncate font-heading text-sm font-medium">
                      {book.title}
                    </p>
                    <p className="truncate text-xs text-muted-foreground">
                      {book.author}
                      {book.published_year ? ` · ${book.published_year}` : ''}
                    </p>
                  </div>
                  {shelved ? (
                    <p className="text-xs italic text-muted-foreground">
                      Already on your shelf
                    </p>
                  ) : (
                    <div className="flex flex-wrap gap-1.5">
                      {SHELF_OPTIONS.map(({ value, label }) => (
                        <Button
                          key={value}
                          size="xs"
                          variant="outline"
                          disabled={addToShelf.isPending}
                          onClick={() => handleAdd(book, value)}
                        >
                          + {label}
                        </Button>
                      ))}
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </DialogContent>
      </Dialog>
    </>
  )
}
