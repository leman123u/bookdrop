import { z } from 'zod'
import { userSchema } from './user'

export const loginSchema = z.object({
  email: z.string().email('Enter a valid email'),
  password: z.string().min(1, 'Password is required'),
})

export const registerSchema = z.object({
  email: z.string().email('Enter a valid email'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
  display_name: z.string().min(1, 'Display name is required'),
})

export const firebaseSignInSchema = z.object({
  id_token: z.string().min(1).max(4096),
})

export const tokenSchema = z.object({
  access_token: z.string(),
  token_type: z.string(),
  user: userSchema,
})

export type LoginInput = z.infer<typeof loginSchema>
export type RegisterInput = z.infer<typeof registerSchema>
export type FirebaseSignInInput = z.infer<typeof firebaseSignInSchema>
export type Token = z.infer<typeof tokenSchema>
