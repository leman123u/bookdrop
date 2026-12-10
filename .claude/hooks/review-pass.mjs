// Records that the supervisor approved exactly the current uncommitted changes.
// Run this ONLY after the supervisor agent returns "VERDICT: APPROVED".
// The approval is tied to a hash of the changes, so editing anything afterwards voids it.
import { writeFileSync } from 'node:fs'
import { REVIEW_PASS, fingerprint } from './lib.mjs'

const print = fingerprint()
writeFileSync(REVIEW_PASS, print)
console.log(`Supervisor approval recorded for change set ${print.slice(0, 12)}.`)
