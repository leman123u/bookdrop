// PreToolUse (Bash|PowerShell): guards on git commands that Claude runs.
//  1. Never force-push.
//  2. Never stage or commit secrets.
//  3. Code commits need a supervisor approval for exactly the current code changes.
// These apply to Claude's commands only, not to what you type in your own terminal.
import { existsSync, readFileSync } from 'node:fs'
import {
  REVIEW_PASS, block, changedFiles, fingerprint, isCode, isSecretPath, readInput, stagedFiles,
} from './lib.mjs'

const command = readInput().tool_input?.command ?? ''
if (!/\bgit\b/.test(command)) process.exit(0)

// Look at each command in a chain on its own, so text inside another command's
// arguments (a grep pattern, a PR body) is not mistaken for a git command.
const GIT = /^\s*git(?:\.exe)?((?:\s+-[cC]\s+\S+|\s+--?[\w-]+(?:=\S+)?)*)\s+([a-z][\w-]*)(.*)$/s
const segments = command
  .split(/&&|\|\||[;&|\n]/)
  .map((s) => s.match(GIT))
  .filter(Boolean)
  .map((m) => ({ sub: m[2], rest: m[3] ?? '' }))

const args = (rest) => rest.split(/\s+/).filter(Boolean).map((a) => a.replace(/^["']|["']$/g, ''))
const has = (sub) => segments.filter((s) => s.sub === sub)

for (const { rest } of has('push')) {
  const forced = args(rest).some(
    (a) => a === '--force' || /^-[a-zA-Z]*f[a-zA-Z]*$/.test(a) || /^\+\S/.test(a),
  )
  if (forced) {
    block('Force-push is blocked in this project. Ask the user to run it themselves if it is really needed.')
  }
}

for (const { rest } of has('add')) {
  const secret = args(rest).filter((a) => !a.startsWith('-') && isSecretPath(a))
  if (secret.length) block(`That command stages a secrets file (${secret.join(', ')}). Remove it from the git add.`)
}

const commits = has('commit')
if (commits.length) {
  const staged = stagedFiles()
  const changed = changedFiles()
  const addsFirst = has('add').length > 0
  const commitArgs = commits.flatMap((c) => args(c.rest))
  const all = commitArgs.some((a) => a === '--all' || /^-[a-zA-Z]*a[a-zA-Z]*$/.test(a))

  // Secrets: anything staged, plus anything this same command could stage.
  const atRisk = addsFirst || all ? [...staged, ...changed] : staged
  const leaked = [...new Set(atRisk.filter(isSecretPath))]
  if (leaked.length) {
    block(
      `Refusing to commit: secrets file in reach of this commit: ${leaked.join(', ')}.\n` +
        'Add it to .gitignore (and unstage it with: git restore --staged <file>) before committing.',
    )
  }

  // Which files will this commit contain?
  const named = commitArgs.map((a) => a.replace(/\\/g, '/')).filter(isCode)
  const inCommit = addsFirst || all ? [...staged, ...changed] : [...staged, ...named]
  if (inCommit.some(isCode)) {
    const approved = existsSync(REVIEW_PASS) ? readFileSync(REVIEW_PASS, 'utf8').trim() : ''
    if (approved !== fingerprint()) {
      block(
        'Code commit blocked: no supervisor approval for the current code changes.\n' +
          'Run the ship-check skill (checks, then security-reviewer, then supervisor). ' +
          'After the supervisor returns APPROVED, run: node .claude/hooks/review-pass.mjs\n' +
          'Any code change after approval needs a new review. Docs and config commits are not affected.',
      )
    }
  }
}
