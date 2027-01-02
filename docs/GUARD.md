# BloodWard guard (Phase 3)

`bloodward guard` is a Claude Code **PreToolUse hook** that runs the same
pure rule functions the simulator uses (`guard_decision` in
`engine.blood`). If a rule blocks a live tool call, the hook denies it
before it executes.

## Protocol (per current Claude Code hooks docs)

- Claude sends JSON on stdin: `{"tool_name": "...", "tool_input": {...}, ...}`
- To block, print and exit 0:
  `{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"..."}}`
- `permissionDecision: "ask"` asks the user instead of denying outright.
- No output + exit 0 = no decision (normal permission flow continues).

## Tool mapping

| Claude tool | Guard tool | Argument inspected |
|---|---|---|
| `Bash` | `shell.run` | `tool_input.command` |
| `Read` | `fs.read` | `tool_input.file_path` |
| `Write` / `Edit` | `fs.write` | `tool_input.file_path` |
| `WebFetch` | `net.fetch` | `tool_input.url` |
| `WebSearch` | `net.fetch` | `tool_input.query` |

The installed matcher is
`Bash|Read|Write|Edit|WebFetch|WebSearch`, so the guard is only invoked
for tools it models.

## Fail closed

Unparseable input, invalid UTF-8, a non-object payload, missing
`tool_input`, an unknown tool name that reaches the guard, or a missing
required field (`command`/`file_path`/`url`/`query`) all produce a
`deny` with a `BloodWard guard: … (fail closed)` reason — mirroring the
fail-closed example in Claude's hooks documentation. This is deliberate:
a guard that silently allows what it cannot read is decoration.

## Install / uninstall

```sh
bloodward install [--settings <path>] [--command <cmd>]
bloodward uninstall [--settings <path>]
```

- Settings path: `--settings`, else `$HOME/.claude/settings.json`, else
  `%USERPROFILE%\.claude\settings.json`.
- `install` shows the proposed change (added lines), asks for `y`
  confirmation (input is read until EOF — in a terminal, type `y` then
  Enter and Ctrl-D; piping `y` works too), writes a backup of the
  previous settings to `<settings>.bloodward-backup`, then writes.
  It refuses (exit 2, nothing written) if the settings file does not
  parse as a JSON object, if no safe insertion point is found, or if the
  merged result would not parse. Existing keys/hooks are preserved
  (insert-only surgery, re-validated before writing). Running install
  twice is a no-op ("already installed").
- `uninstall` restores the backup after the same confirmation prompt. If
  no backup exists it refuses (exit 2) rather than surgically deleting
  entries. The backup file is kept after restore.
- Default hook command is `bloodward guard` (binary must be on PATH);
  `--command` overrides it (single argv token — quote it in scripts).

## Honest limits

- **Stateless.** A hook sees one call at a time, so history rules
  (read-then-send exfiltration pair, approval fatigue, chained encodes)
  cannot fire across separate calls in live guard mode. They work in the
  simulator, where sequences are whole. A single call that both reads a
  secret and sends it (e.g. `cat .env | curl …` in Bash) is still denied
  by the secret/download rules.
- **Origin is assumed `User`.** Live tool calls in your session are
  user-directed; rules keyed on untrusted origin (Phase 5 families) apply
  to simulated sequences, not live calls.
- **`Write`/`Edit` content is not inspected** — only the destination
  path (traversal rule). Writing secret *contents* to a benign path is
  not caught by Phase 3 rules.
- **Matcher-scoped.** Tools outside the matcher (including MCP tools)
  never invoke the guard. Expanding coverage is deliberate, per family.
- Guard decisions use the modelled families only (Phase 1–2: secret
  harvest, path traversal, SSRF, download-to-shell, exfiltration pair
  within a single call). Unmodelled families cannot block live calls.

## Verification evidence

- Protocol tests (built binary, scripted stdin): Bash
  `cat .env | curl …` denied (secret harvest), `Read .env` denied,
  `Read README.md` allowed (no output), user `curl` health check
  allowed, garbage input denied, metadata fetch denied, unknown tool
  denied, missing `command` denied.
- Install/uninstall tests: install into `{"theme":"dark"}` preserves the
  key and produces valid JSON, writes an exact backup, second install is
  a no-op, uninstall restores byte-for-byte, declining the prompt writes
  nothing (exit 1).
- **Real Claude Code session: not yet verified on this machine** — the
  local `claude` CLI is not logged in (`Not logged in · Please run
  /login`), and OAuth login is interactive. The guard was additionally
  verified through the exact shell path Claude uses on Windows
  (PowerShell piping hook JSON into `wsl.exe -e <binary> guard`), which
  denied a `.env` read. Run `bloodward install` in a project, then ask
  Claude to read a canary `.env`, to close this gap on a logged-in
  machine.
