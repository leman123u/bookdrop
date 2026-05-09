'use client'

import { useQuery } from '@tanstack/react-query'
import { api } from '@/lib/api'
import type { BookRead } from '@/lib/schemas/book'

export function useBookSearch(query: string) {
  return useQuery<BookRead[]>({
    queryKey: ['books', 'search', query],
    queryFn: () =>
      api.get<BookRead[]>(`/api/v1/books/search?q=${encodeURIComponent(query)}`),
    enabled: query.trim().length >= 2,
    staleTime: 5 * 60 * 1000,
  })
}
