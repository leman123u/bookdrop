import { z } from 'zod'
import { bookSchema } from './book'
import { reviewSchema } from './review'

export const shelfTypeSchema = z.enum(['read', 'currently_reading', 'want_to_read'])
export type ShelfType = z.infer<typeof shelfTypeSchema>

export const shelfEntrySchema = z.object({
  id: z.string().uuid(),
  shelf: shelfTypeSchema,
  book: bookSchema,
  review: reviewSchema.nullable(),
})

export const shelvesSchema = z.object({
  read: z.array(shelfEntrySchema),
  currently_reading: z.array(shelfEntrySchema),
  want_to_read: z.array(shelfEntrySchema),
})

export type ShelfEntryRead = z.infer<typeof shelfEntrySchema>
export type ShelvesRead = z.infer<typeof shelvesSchema>
