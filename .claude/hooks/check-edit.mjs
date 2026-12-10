// PostToolUse (Edit|Write): fast check of the one file that just changed.
// Lint errors go back to Claude straight away instead of piling up.
import { existsSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'
import { BACKEND, FRONTEND, ROOT, block, isBackendCode, pythonExe, readInput, run } from './lib.mjs'

const target = readInput().tool_input?.file_path
if (!target || !existsSync(resolve(target))) process.exit(0)

const abs = resolve(target)
const rel = relative(ROOT, abs).replace(/\\/g, '/')

if (/^frontend\/.+\.(ts|tsx|js|jsx|mjs)$/i.test(rel) && !rel.includes('node_modules/')) {
  const eslint = join(FRONTEND, 'node_modules', 'eslint', 'bin', 'eslint.js')
  if (!existsSync(eslint)) process.exit(0)
  const r = run(process.execPath, [eslint, '--no-warn-ignored', abs], FRONTEND)
  if (!r.ok && !r.missing) block(`ESLint failed for ${rel}. Fix these before continuing:\n${r.out}`)
}

if (isBackendCode(rel)) {
  const py = pythonExe()
  if (!py) process.exit(0)
  const r = run(py, ['-m', 'py_compile', abs], BACKEND)
  if (!r.ok && !r.missing) block(`Python syntax error in ${rel}:\n${r.out}`)
}
