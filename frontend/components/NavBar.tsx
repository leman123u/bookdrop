'use client'

import Link from 'next/link'
import { useCurrentUser, useLogout } from '@/hooks/useAuth'
import { Button } from '@/components/ui/button'

export function NavBar() {
  const { data: user, isLoading } = useCurrentUser()
  const logout = useLogout()

  return (
    <header className="border-b border-border bg-card">
      <nav className="mx-auto flex h-14 max-w-5xl items-center justify-between px-4">
        <Link
          href="/"
          className="font-heading text-xl font-bold text-primary hover:opacity-80 transition-opacity"
        >
          Bookdrop
        </Link>

        <div className="flex items-center gap-3">
          {isLoading ? null : user ? (
            <>
              <Link
                href="/shelves"
                className="text-sm text-muted-foreground hover:text-foreground transition-colors"
              >
                My Shelves
              </Link>
              <Link
                href="/discover"
                className="text-sm text-muted-foreground hover:text-foreground transition-colors"
              >
                Discover
              </Link>
              <span className="text-sm text-muted-foreground hidden sm:inline">
                {user.display_name}
              </span>
              <Button variant="outline" size="sm" onClick={logout}>
                Sign out
              </Button>
            </>
          ) : (
            <>
              <Link href="/login">
                <Button variant="ghost" size="sm">
                  Sign in
                </Button>
              </Link>
              <Link href="/register">
                <Button size="sm">Sign up</Button>
              </Link>
            </>
          )}
        </div>
      </nav>
    </header>
  )
}
