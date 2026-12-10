import { getApp, getApps, initializeApp } from 'firebase/app'
import { getAuth, type Auth } from 'firebase/auth'

// Firebase web config is public by design. It comes from NEXT_PUBLIC_* env vars.
// Next.js inlines these only when written out in full, so do not read them dynamically.
function readConfig() {
  const apiKey = process.env.NEXT_PUBLIC_FIREBASE_API_KEY
  const authDomain = process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN
  const projectId = process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID
  const appId = process.env.NEXT_PUBLIC_FIREBASE_APP_ID

  if (!apiKey || !authDomain || !projectId || !appId) return null
  return { apiKey, authDomain, projectId, appId }
}

/** Returns the Firebase Auth client, or null when Firebase is not configured. */
export function getFirebaseAuth(): Auth | null {
  const config = readConfig()
  if (!config) return null
  const app = getApps().length > 0 ? getApp() : initializeApp(config)
  return getAuth(app)
}
