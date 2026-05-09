import { z } from 'zod'

export const reviewSchema = z.object({
  id: z.string().uuid(),
  rating: z.number().int().min(1).max(5),
  text: z.string().nullable(),
})

export type ReviewRead = z.infer<typeof reviewSchema>
