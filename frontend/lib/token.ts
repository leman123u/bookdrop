const KEY = 'bookdrop_token'
const COOKIE = 'bookdrop_token'
const MAX_AGE = 60 * 60 * 24 * 7 // 7 days

export function getToken(): string | null {
  if (typeof window === 'undefined') return null
  return localStorage.getItem(KEY)
}

export function setToken(token: string): void {
  localStorage.setItem(KEY, token)
  const secure = typeof window !== 'undefined' && window.location.protocol === 'https:' ? '; Secure' : ''
  document.cookie = `${COOKIE}=${encodeURIComponent(token)}; path=/; max-age=${MAX_AGE}; SameSite=Lax${secure}`
}

export function clearToken(): void {
  localStorage.removeItem(KEY)
  document.cookie = `${COOKIE}=; path=/; max-age=0`
}
