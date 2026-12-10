// PreToolUse (Edit|Write): refuse edits to secrets and to generated or historical files.
import { existsSync } from 'node:fs'
import { relative, resolve } from 'node:path'
import { ROOT, block, isSecretPath, readInput } from './lib.mjs'

const raw = readInput().tool_input?.file_path
if (!raw) process.exit(0)

// Windows treats "name ", "name." and "name::$DATA" as the same file as "name".
const target = String(raw).replace(/::\$data$/i, '').replace(/[ .]+$/, '')
const abs = resolve(target)
const rel = relative(ROOT, abs).replace(/\\/g, '/').toLowerCase()

if (isSecretPath(rel)) {
  block(`Blocked edit to ${rel}: this file holds secrets. Ask the user to edit it themselves.`)
}
// Not anchored to the repo root, so an alternate spelling of the path (such as a
// Windows short name) is still caught.
if (/(^|\/)frontend\/components\/ui\//.test(rel)) {
  block(`Blocked edit to ${rel}: shadcn primitives are generated. Customise through globals.css or wrap the component.`)
}
if (/(^|\/)backend\/alembic\/versions\/[^/]+\.py$/.test(rel) && existsSync(abs)) {
  block(`Blocked edit to ${rel}: existing migrations are history. Create a new one with \`alembic revision --autogenerate\`.`)
}
