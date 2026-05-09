import { z } from 'zod'

export const recommendationItemSchema = z.object({
  id: z.string().uuid(),
  book_id: z.string().uuid().nullable(),
  title: z.string(),
  author: z.string(),
  explanation: z.string(),
  confidence: z.enum(['high', 'medium', 'low']),
  rank: z.number(),
})

export const recommendationSessionSchema = z.object({
  id: z.string().uuid(),
  mood_prompt: z.string().nullable(),
  created_at: z.string(),
  expires_at: z.string(),
  items: z.array(recommendationItemSchema),
})

export type RecommendationItem = z.infer<typeof recommendationItemSchema>
export type RecommendationSession = z.infer<typeof recommendationSessionSchema>
