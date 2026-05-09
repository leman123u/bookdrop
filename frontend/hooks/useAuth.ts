'use client'

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useRouter } from 'next/navigation'
import { api } from '@/lib/api'
import { setToken, clearToken } from '@/lib/token'
import type { LoginInput, RegisterInput, Token } from '@/lib/schemas/auth'
import type { User } from '@/lib/schemas/user'

export function useCurrentUser() {
  return useQuery<User>({
    queryKey: ['me'],
    queryFn: () => api.get<User>('/api/v1/auth/me'),
    retry: false,
    staleTime: 5 * 60 * 1000,
  })
}

export function useLogin() {
  const queryClient = useQueryClient()
  const router = useRouter()

  return useMutation({
    mutationFn: (data: LoginInput) =>
      api.post<Token>('/api/v1/auth/login', data),
    onSuccess: (data) => {
      setToken(data.access_token)
      queryClient.setQueryData<User>(['me'], data.user)
      router.push('/shelves')
    },
  })
}

export function useRegister() {
  const queryClient = useQueryClient()
  const router = useRouter()

  return useMutation({
    mutationFn: async (data: RegisterInput) => {
      await api.post<User>('/api/v1/auth/register', data)
      return api.post<Token>('/api/v1/auth/login', {
        email: data.email,
        password: data.password,
      })
    },
    onSuccess: (data) => {
      setToken(data.access_token)
      queryClient.setQueryData<User>(['me'], data.user)
      router.push('/shelves')
    },
  })
}

export function useLogout() {
  const queryClient = useQueryClient()
  const router = useRouter()

  return () => {
    clearToken()
    queryClient.clear()
    router.push('/login')
  }
}
