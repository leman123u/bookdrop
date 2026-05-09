import Link from 'next/link'

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-background px-4 py-12">
      <div className="mb-8 text-center">
        <Link href="/" className="font-heading text-3xl font-bold text-primary hover:opacity-80 transition-opacity">
          Bookdrop
        </Link>
        <p className="mt-1 text-sm text-muted-foreground">Your AI reading companion</p>
      </div>
      {children}
    </div>
  )
}
