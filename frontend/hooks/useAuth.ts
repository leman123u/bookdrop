'use client'

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useRouter } from 'next/navigation'
import { FirebaseError } from 'firebase/app'
import { GoogleAuthProvider, signInWithPopup, signOut } from 'firebase/auth'
import { api } from '@/lib/api'
import { getFirebaseAuth } from '@/lib/firebase'
import { setToken, clearToken } from '@/lib/token'
import { firebaseSignInSchema } from '@/lib/schemas/auth'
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

const POPUP_DISMISSED_CODES = [
  'auth/popup-closed-by-user',
  'auth/cancelled-popup-request',
]

export function useFirebaseSignIn() {
  const queryClient = useQueryClient()
  const router = useRouter()

  return useMutation({
    // Resolves to null when the user closes the popup: not an error.
    mutationFn: async (): Promise<Token | null> => {
      const auth = getFirebaseAuth()
      if (!auth) throw new Error('Google sign-in is not available.')

      try {
        const credential = await signInWithPopup(auth, new GoogleAuthProvider())
        const idToken = await credential.user.getIdToken()
        const body = firebaseSignInSchema.parse({ id_token: idToken })
        return await api.post<Token>('/api/v1/auth/firebase', body)
      } catch (err) {
        if (err instanceof FirebaseError && POPUP_DISMISSED_CODES.includes(err.code)) {
          return null
        }
        throw err
      } finally {
        // The Bookdrop JWT is the only session; do not keep the Firebase one.
        await signOut(auth).catch(() => undefined)
      }
    },
    onSuccess: (data) => {
      if (!data) return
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
