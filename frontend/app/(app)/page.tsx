import Link from 'next/link'
import { Button } from '@/components/ui/button'

export default function HomePage() {
  return (
    <div className="flex flex-1 flex-col items-center justify-center px-4 py-24 text-center">
      <h1 className="font-heading text-5xl font-bold leading-tight text-foreground">
        Discover your next
        <br />
        great read
      </h1>
      <p className="mt-5 max-w-md text-lg text-muted-foreground">
        Build your reading shelf, rate the books you&apos;ve loved, and get
        personalized recommendations powered by Claude AI.
      </p>
      <div className="mt-8 flex flex-wrap justify-center gap-3">
        <Link href="/register">
          <Button size="lg">Get started free</Button>
        </Link>
        <Link href="/login">
          <Button variant="outline" size="lg">
            Sign in
          </Button>
        </Link>
      </div>
    </div>
  )
}
