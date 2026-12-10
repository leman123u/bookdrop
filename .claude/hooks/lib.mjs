// Shared helpers for the Bookdrop hooks. No dependencies beyond Node.
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { existsSync, readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..')
export const FRONTEND = join(ROOT, 'frontend')
export const BACKEND = join(ROOT, 'backend')
export const GATE_CACHE = join(ROOT, '.claude', '.gate-cache')
export const REVIEW_PASS = join(ROOT, '.claude', '.review-pass')

/** Files that hold secrets. Tested against a lower-cased, forward-slash path. */
export function isSecretPath(p) {
  const f = p.replace(/\\/g, '/').toLowerCase()
  if (/\.example$/.test(f)) return false
  return (
    /(^|\/)\.env(\.[^/]*)?$/.test(f) ||
    /firebase-admin[^/]*\.json$/.test(f) ||
    /service-?account[^/]*\.json$/.test(f) ||
    /\.pem$/.test(f)
  )
}

/** Read the hook's JSON input from stdin. Returns {} if there is none. */
export function readInput() {
  try {
    return JSON.parse(readFileSync(0, 'utf8') || '{}')
  } catch {
    return {}
  }
}

/** Run a program without a shell, so paths with spaces are safe. */
export function run(cmd, args, cwd = ROOT, env = {}) {
  const r = spawnSync(cmd, args, {
    cwd,
    encoding: 'utf8',
    env: { ...process.env, ...env },
    maxBuffer: 16 * 1024 * 1024,
  })
  const stdout = r.stdout ?? ''
  return {
    ok: r.status === 0,
    stdout,
    out: `${stdout}${r.stderr ?? ''}`.trim(),
    missing: Boolean(r.error),
  }
}

/** Git's stdout only. Warnings on stderr (such as CRLF notices) are ignored. */
export function git(args) {
  return run('git', ['-c', 'core.quotepath=off', ...args]).stdout.trim()
}

const lines = (s) => s.split(/\r?\n/).filter(Boolean)

/** Repo-relative paths (forward slashes) that differ from HEAD, tracked or not. */
export function changedFiles() {
  const tracked = lines(git(['diff', '--name-only', 'HEAD']))
  const untracked = lines(git(['ls-files', '--others', '--exclude-standard']))
  return [...new Set([...tracked, ...untracked])].sort()
}

export const stagedFiles = () => lines(git(['diff', '--cached', '--name-only']))

export const isFrontendCode = (f) => /^frontend\/.+\.(ts|tsx|js|jsx|mjs|css)$/i.test(f)
export const isBackendCode = (f) => /^backend\/.+\.py$/i.test(f)
export const isCode = (f) => isFrontendCode(f) || isBackendCode(f)

/**
 * One hash for the uncommitted code state. Built from each changed code file's
 * path and content, so staging a file (git add) does not change it, and
 * editing docs or config does not void a code review.
 */
export function fingerprint() {
  const h = createHash('sha256')
  for (const f of changedFiles().filter(isCode)) {
    const p = join(ROOT, f)
    h.update(`\0${f}\0`)
    h.update(existsSync(p) ? readFileSync(p) : 'deleted')
  }
  return h.digest('hex')
}

/** The project's virtualenv Python, or null when there is none. */
export function pythonExe() {
  for (const p of [join(BACKEND, '.venv', 'Scripts', 'python.exe'), join(BACKEND, '.venv', 'bin', 'python')]) {
    if (existsSync(p)) return p
  }
  return null
}

/** Print a message for Claude and block the action (exit code 2). */
export function block(message) {
  process.stderr.write(`${message}\n`)
  process.exit(2)
}
