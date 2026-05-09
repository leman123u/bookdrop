'use client'

import { Tabs, TabsList, TabsTrigger, TabsContent } from '@/components/ui/tabs'
import { Skeleton } from '@/components/ui/skeleton'
import { BookCard } from '@/components/BookCard'
import { BookSearch } from '@/components/BookSearch'
import { useCurrentUser } from '@/hooks/useAuth'
import { useShelves } from '@/hooks/useShelf'
import type { ShelfType } from '@/lib/schemas/shelf'

const TABS: { value: ShelfType; label: string }[] = [
  { value: 'want_to_read', label: 'Want to Read' },
  { value: 'currently_reading', label: 'Currently Reading' },
  { value: 'read', label: 'Read' },
]

export default function ShelvesPage() {
  const { data: user } = useCurrentUser()
  const { data: shelves, isLoading, isError } = useShelves()

  return (
    <div className="mx-auto max-w-5xl px-4 py-8">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="font-heading text-3xl font-bold">
          {user?.display_name ? `${user.display_name}'s Shelves` : 'My Shelves'}
        </h1>
        <BookSearch />
      </div>

      {isError && (
        <p className="mb-4 text-sm text-destructive">
          Could not load shelves. Make sure the backend is running.
        </p>
      )}

      <Tabs defaultValue="want_to_read">
        <TabsList>
          {TABS.map(({ value, label }) => (
            <TabsTrigger key={value} value={value}>
              {label}
              {shelves && (
                <span className="ml-1.5 tabular-nums text-muted-foreground">
                  ({shelves[value].length})
                </span>
              )}
            </TabsTrigger>
          ))}
        </TabsList>

        {TABS.map(({ value }) => (
          <TabsContent key={value} value={value} className="mt-4">
            {isLoading ? (
              <div className="flex flex-col gap-3">
                {Array.from({ length: 4 }).map((_, i) => (
                  <Skeleton key={i} className="h-24 w-full rounded-xl" />
                ))}
              </div>
            ) : shelves?.[value].length === 0 ? (
              <div className="flex flex-col items-center justify-center py-20 text-center">
                <p className="text-muted-foreground">No books here yet.</p>
                <p className="mt-1 text-sm text-muted-foreground">
                  Use &ldquo;Add books&rdquo; to search and add one.
                </p>
              </div>
            ) : (
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {shelves?.[value].map((entry) => (
                  <BookCard key={entry.id} entry={entry} />
                ))}
              </div>
            )}
          </TabsContent>
        ))}
      </Tabs>
    </div>
  )
}
