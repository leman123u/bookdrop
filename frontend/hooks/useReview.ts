'use client'

import { useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { api, ApiError } from '@/lib/api'
import type { ReviewRead } from '@/lib/schemas/review'

export function useCreateReview() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: { book_id: string; rating: number; text?: string }) =>
      api.post<ReviewRead>('/api/v1/reviews', data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['shelves'] })
      toast.success('Rating saved')
    },
    onError: (err: ApiError) => toast.error(err.message),
  })
}

export function useUpdateReview() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, ...data }: { id: string; rating?: number; text?: string }) =>
      api.patch<ReviewRead>(`/api/v1/reviews/${id}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['shelves'] }),
    onError: (err: ApiError) => toast.error(err.message),
  })
}

export function useDeleteReview() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => api.delete(`/api/v1/reviews/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['shelves'] }),
    onError: (err: ApiError) => toast.error(err.message),
  })
}
