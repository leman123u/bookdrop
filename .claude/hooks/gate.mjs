// Stop hook: Claude may not finish a turn while changed code fails the checks.
// Runs only when code changed since the last passing run, so it stays quiet
// on turns that just answer a question.
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { connect } from 'node:net'
import { join } from 'node:path'
import {
  BACKEND, FRONTEND, GATE_CACHE, ROOT, block, changedFiles, fingerprint,
  isBackendCode, isFrontendCode, pythonExe, readInput, run,
} from './lib.mjs'

const TEST_DB_PORT = 5433
const TEST_DB_URL = 'postgresql+psycopg_async://bookdrop:bookdrop@localhost:5433/bookdrop_test'

const input = readInput()
// Already blocked once this turn: let Claude stop so it can report, never loop.
if (input.stop_hook_active) process.exit(0)

const files = changedFiles()
const frontendChanged = files.some(isFrontendCode)
const backendChanged = files.some(isBackendCode)
if (!frontendChanged && !backendChanged) process.exit(0)

const print = fingerprint()
if (existsSync(GATE_CACHE) && readFileSync(GATE_CACHE, 'utf8').trim() === print) process.exit(0)

const portOpen = (port) =>
  new Promise((done) => {
    const s = connect({ port, host: '127.0.0.1' })
    const finish = (v) => { s.destroy(); done(v) }
    s.setTimeout(800, () => finish(false))
    s.once('connect', () => finish(true))
    s.once('error', () => finish(false))
  })

const failures = []
const notes = []

if (frontendChanged) {
  const tsc = join(FRONTEND, 'node_modules', 'typescript', 'bin', 'tsc')
  const eslint = join(FRONTEND, 'node_modules', 'eslint', 'bin', 'eslint.js')
  if (existsSync(tsc)) {
    const r = run(process.execPath, [tsc, '--noEmit'], FRONTEND)
    if (!r.ok) failures.push(`TypeScript:\n${r.out.slice(-3000)}`)
  } else notes.push('frontend/node_modules missing: type-check skipped (run npm install)')
  if (existsSync(eslint)) {
    const r = run(process.execPath, [eslint, '.'], FRONTEND)
    if (!r.ok) failures.push(`ESLint:\n${r.out.slice(-3000)}`)
  } else notes.push('ESLint is not installed in frontend/node_modules: lint skipped')
}

if (backendChanged) {
  const py = pythonExe()
  const changedPy = files.filter(isBackendCode).map((f) => join(ROOT, f)).filter(existsSync)
  if (!py) {
    notes.push('backend/.venv not found: backend checks skipped (create it and install requirements-dev.txt)')
  } else if (changedPy.length) {
    const r = run(py, ['-m', 'py_compile', ...changedPy], BACKEND)
    if (!r.ok && !r.missing) failures.push(`Python syntax:\n${r.out.slice(-3000)}`)
  }
  if (!py) {
    // already noted above
  } else if (await portOpen(TEST_DB_PORT)) {
    const r = run(py, ['-m', 'pytest', 'tests/', '-q', '-x'], BACKEND, { DATABASE_URL: TEST_DB_URL })
    if (!r.ok) failures.push(`pytest:\n${r.out.slice(-4000)}`)
  } else {
    notes.push(`backend tests NOT run: test database is not up on port ${TEST_DB_PORT} (start it with: docker compose up -d)`)
  }
}

if (failures.length) {
  block(
    `Quality gate failed. Fix these, or tell the user plainly which ones remain and why:\n\n${failures.join('\n\n')}` +
      (notes.length ? `\n\nNotes:\n- ${notes.join('\n- ')}` : ''),
  )
}

// Only remember a pass when every check actually ran.
if (!notes.length) writeFileSync(GATE_CACHE, print)
else process.stderr.write(`Gate passed with gaps:\n- ${notes.join('\n- ')}\n`)
