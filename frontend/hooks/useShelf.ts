'use client'

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { api, ApiError } from '@/lib/api'
import type { ShelvesRead, ShelfEntryRead, ShelfType } from '@/lib/schemas/shelf'

export function useShelves() {
  return useQuery<ShelvesRead>({
    queryKey: ['shelves'],
    queryFn: () => api.get<ShelvesRead>('/api/v1/shelves/me'),
    staleTime: 30 * 1000,
  })
}

export function useAddToShelf() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: { book_id: string; shelf: ShelfType }) =>
      api.post<ShelfEntryRead>('/api/v1/shelves', data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['shelves'] })
      toast.success('Added to shelf')
    },
    onError: (err: ApiError) => toast.error(err.message),
  })
}

export function useMoveShelf() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, shelf }: { id: string; shelf: ShelfType }) =>
      api.patch<ShelfEntryRead>(`/api/v1/shelves/${id}`, { shelf }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['shelves'] })
      toast.success('Moved to shelf')
    },
    onError: (err: ApiError) => toast.error(err.message),
  })
}

export function useRemoveFromShelf() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => api.delete(`/api/v1/shelves/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['shelves'] })
      toast.success('Removed from shelf')
    },
    onError: (err: ApiError) => toast.error(err.message),
  })
}
