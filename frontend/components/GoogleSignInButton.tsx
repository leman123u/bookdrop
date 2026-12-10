'use client'

import type { useFirebaseSignIn } from '@/hooks/useAuth'
import { getFirebaseAuth } from '@/lib/firebase'
import { Button } from '@/components/ui/button'

interface GoogleSignInButtonProps {
  signIn: ReturnType<typeof useFirebaseSignIn>
  /** Disable while another sign-in (the form) is in flight. */
  disabled?: boolean
}

export function GoogleSignInButton({ signIn, disabled = false }: GoogleSignInButtonProps) {
  if (!getFirebaseAuth()) return null

  return (
    <div className="mb-4 flex flex-col gap-3">
      <Button
        type="button"
        variant="outline"
        className="w-full"
        disabled={disabled || signIn.isPending}
        onClick={() => signIn.mutate()}
      >
        {signIn.isPending ? 'Signing in…' : 'Continue with Google'}
      </Button>

      {signIn.isError && (
        <p role="alert" className="text-sm text-destructive">
          {signIn.error.message}
        </p>
      )}

      <div className="flex items-center gap-3 text-xs text-muted-foreground" aria-hidden="true">
        <span className="h-px flex-1 bg-border" />
        <span>or</span>
        <span className="h-px flex-1 bg-border" />
      </div>
    </div>
  )
}
