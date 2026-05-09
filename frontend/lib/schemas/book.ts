import { z } from 'zod'

export const bookSchema = z.object({
  id: z.string().uuid(),
  open_library_id: z.string(),
  title: z.string(),
  author: z.string(),
  cover_url: z.string().nullable(),
  description: z.string().nullable(),
  published_year: z.number().nullable(),
  page_count: z.number().nullable(),
  genres: z.array(z.string()).nullable(),
})

export type BookRead = z.infer<typeof bookSchema>
