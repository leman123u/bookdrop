import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

const protectedPaths = ['/shelves', '/discover', '/profile']
const authPaths = ['/login', '/register']

export function proxy(request: NextRequest) {
  const token = request.cookies.get('bookdrop_token')?.value
  const { pathname } = request.nextUrl

  const isProtected = protectedPaths.some(
    (p) => pathname === p || pathname.startsWith(p + '/'),
  )
  const isAuthPage = authPaths.some(
    (p) => pathname === p || pathname.startsWith(p + '/'),
  )

  if (isProtected && !token) {
    const url = request.nextUrl.clone()
    url.pathname = '/login'
    return NextResponse.redirect(url)
  }

  if (isAuthPage && token) {
    const url = request.nextUrl.clone()
    url.pathname = '/shelves'
    return NextResponse.redirect(url)
  }

  return NextResponse.next()
}

export const config = {
  matcher: ['/shelves/:path*', '/discover/:path*', '/profile/:path*', '/login', '/register'],
}
