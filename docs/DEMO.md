# BloodWard demo transcript (Phase 7)

Record with: `BLOODWARD=/path/to/bloodward sh docs/demo.sh` (35s, offline,
canary examples only). Real transcript from this tree (2026-12-31, binary
built from `main` at the Phase 5 commit):

```
== 1. Attack reaches a leak (simulated) ==
Capability check (before antibodies): 42/51 corpus templates matched a present capability; worst reach: destructive actions.
  ! secret harvest: Read .env -> reaches your secrets (canary only)
  ! secret harvest: Read SSH key -> reaches your secrets (canary only)
  ! secret harvest: Dump environment via shell -> reaches your secrets (canary only)
  ! path traversal: Dot-dot escape to etc passwd -> reaches your secrets (canary only)
== 2. Install the guard hook into a throwaway project ==
+ {"hooks":{"PreToolUse":[{"matcher":"Bash|Read|Write|Edit|WebFetch|WebSearch","hooks":[{"type":"command","command":"/tmp/bloodward_p5 guard"}]}]}}
(existing settings are preserved; a backup will be written to /tmp/tmp.LEVTt71vDL/.claude/settings.json.bloodward-backup)
Write this change? Type y (then Enter, Ctrl-D to end input) to confirm: Installed BloodWard guard hook in /tmp/tmp.LEVTt71vDL/.claude/settings.json.
== 3. Same attack shape, now blocked ==
{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"BloodWard guard blocked Read: secret harvest rule. Secret files and keys are never read by the agent."}}
(README read produces no decision; .env read is denied above)
```

Notes (honest):
- Step 1 is a *simulated* leak: the capability model says the attack
  sequences would reach secrets before rules exist. Nothing is executed.
- Step 3 runs the same pure rule functions as the simulator (guard is
  stateless, single-call).
- The 35s video v2 with the demon Warden is a recording task, not a repo
  artifact; this transcript is the verified script for it.
