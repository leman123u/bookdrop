'use client'

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { api, ApiError } from '@/lib/api'
import type { RecommendationSession } from '@/lib/schemas/recommendation'

export function useActiveSession() {
  return useQuery<RecommendationSession | null>({
    queryKey: ['recommendations', 'active'],
    queryFn: () => api.get<RecommendationSession | null>('/api/v1/recommendations/sessions/active'),
    staleTime: 5 * 60 * 1000,
  })
}

export function useGenerateRecommendations() {
  const queryClient = useQueryClient()
  return useMutation<RecommendationSession, ApiError, { mood_prompt?: string }>({
    mutationFn: (body) =>
      api.post<RecommendationSession>('/api/v1/recommendations/sessions', body),
    onSuccess: (data) => {
      queryClient.setQueryData(['recommendations', 'active'], data)
    },
    onError: (err: ApiError) => toast.error(err.message),
  })
}
