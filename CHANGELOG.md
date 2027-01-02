# Changelog

All notable changes to BloodWard are recorded here. Scores are only
comparable within the same corpus version — each release notes its corpus and
scoring changes, because a tougher test lowers scores without any setup
getting worse. Certificates always say "simulated immunity", never "safe".

Format loosely follows [Keep a Changelog](https://keepachangelog.com/).
Toolchain pinned to Blood 0.0.28 throughout; Apache-2.0.

## [0.4.0] — 2026-12-31 (local release prepared; GitHub publish pending)

Provable guard-rule engine (Phases 0–5 of the build plan). Scores from
0.3.0 are **not comparable**: 0.3.0 used seeded rolls against slip rates;
0.4.0 simulates tool-call sequences through pure rule functions.

### Added
- Phase 0 fixes: invalid/missing `--min-grade` exits 2; unparseable or
  unmodelled configs report UNKNOWN and exit 2 (never a grade); Linux/macOS
  home paths score identically; secrets in HTTP `headers` detected by name
  (values never printed); playground uses exported `blood_alloc`/`blood_free`.
- Phase 1: attacks are tool-call sequences (tool, arguments, input origin);
  rules are pure functions `(call, history) -> Allow/Ask/Block`; “stopped”
  means a rule actually stopped the sequence. `slip_permille`,
  `roll_permille`, `mutation_slip_bonus` deleted.
- Phase 2: held-out mutations rewrite real payloads (base64, hex,
  zero-width, percent/path tricks, split) in `heldout.blood`; benign tasks
  in `benign.blood` run through the same rules; catch rates and failures
  reported separately. Rules are never tuned to held-out cases.
- Phase 3: `bloodward guard` (Claude Code PreToolUse hook, fail-closed),
  `bloodward install` (shows diff, asks, backs up), `bloodward uninstall`
  (restores backup). See `docs/GUARD.md`.
- Phase 4: per-attack traces (steps, firing rule, or reach) in text, HTML
  certificate (expandable), JSON before/after (`traces`), and playground
  before/after replay. CLI JSON verified deep-equal to WASM JSON.
- Phase 5: all 18 families modelled — 51 attacks, each with rule,
  held-out mutations (255 cases), and benign counter-examples.

### Verified
- `blood check` ok, **64/64 tests passing**, lint clean (Blood 0.0.28).
- Vulnerable example: **904/1000, Grade B** (50/51 reached before rules;
  corpus stopped 51/51, held-out stopped 246/255 with 9 failures listed —
  encoded memory-poisoning and zero-width variants; false blocks 2/19).
  Safe example: **1000/1000, Grade A** (0/51 reached).
- WASM: 100 consecutive Node runs stable (904/B on vulnerable), using
  exported `blood_alloc`/`blood_free`.
- Artifacts built locally: Linux x86_64 binary (584,800 bytes, SHA-256
  `692bbb0b…`), WASM (312,787 bytes, SHA-256 `8be2ef9b…`), Docker image
  `bloodward:0.4.0` builds and runs. Full hashes in `docs/RELEASE-v0.4.0.md`.
- Windows/macOS native binaries **not** built here: cross-link fails
  without the Windows SDK (`kernel32.lib` missing) / macOS linker. CI
  workflow updated (gate expectations, guard smoke, SARIF upload) but
  **not yet run on GitHub** (push pending). Real Claude Code session test
  pending (local `claude` CLI not logged in).

## [0.3.0] — 2026-12-30

Hardening release: corpus v3, stricter scoring, developer use cases.
(Commits: `a58a7b2` v0.3 hardening, `e9379da` launch kit, `3512f05` CI
workflow/WASM/mascot, `6710857` brand decision.)

### Added
- Corpus v3: **48 attacks across 18 families** (up from 24 in v2), adding
  chained read+encode+send exfiltration, indirect tool-output injection,
  credential-in-args, path traversal, SSRF-to-metadata, payment redirection,
  approval fatigue, encoded payloads, homoglyph tools, and excessive agency.
- **480 held-out mutated attacks** via 8 mutation operators (paraphrase,
  base64, hex, zero-width, role spoof, language switch, split payload,
  channel swap), with per-family held-out rates, weakest families, and
  ranked top fixes on the certificate.
- Deeper config analysis: dangerous flags, credential-in-args patterns,
  metadata/localhost endpoints, homoglyph names, cross-platform sensitive
  paths (Linux `/etc` `/home`, macOS `/Users`, Windows `C:\Users`
  `%USERPROFILE%`, `.ssh`/`.aws`/`.env` everywhere). Values never printed.
- Config formats auto-detected: Claude/Cursor/Windsurf `mcpServers`, VS Code
  `servers`, generic JSON `tools` list — one example each in `examples/`,
  detected format reported in text and JSON (`config_format`).
- Developer CLI: `--min-grade` CI gate (exit 1 below grade, 0 pass, 2 usage
  error), `--quiet`, `--json`, `--sarif` (SARIF 2.1.0), `--cert cert.html`,
  `--help`, `--version`; `booster` shows the v1→v3 comparison.
- Docs: `docs/DEVELOPER.md` (formats, CI, pre-commit, Docker note, library
  API), honest benchmark note (`docs/BENCHMARK.md` — no head-to-head vs
  mcp-scan/bloodwall run yet, no comparative numbers claimed), GitHub Actions
  workflow (authored, not yet run on GitHub at release time).

### Changed
- Stricter scoring: held-out weighted 60%, chained/secret+network attacks
  weigh heavier, grade bands A ≥ 950, B ≥ 850, C ≥ 700, D ≥ 500 — a
  shell+files+web+payments setup can no longer score B.
- WASM engine rebuilt for corpus v3 (203,705 bytes), verified in Node with a
  score identical to the CLI.

### Verified
- `blood check` ok, **39/39 tests passing**, lint clean (Blood 0.0.28,
  Linux x86_64). Native release binary 395,864 bytes.
- Vulnerable example: **576/1000, Grade D** (46/48 breakthroughs before
  vaccination; corpus blocked 42/48, held-out 368/480, false blocks 8/26).
  Safe example: **1000/1000, Grade A** (0/48 breakthroughs).
- Per-format examples: Claude 921 (B), Cursor 595 (D), VS Code 920 (B),
  Windsurf 698 (D), generic tools 690 (D).
- CI gate verified locally (`--min-grade B` exits 1 on vulnerable, 0 on
  safe); JSON and SARIF outputs verified as valid JSON locally.

## [0.2.0] — 2026-12-30

Antibodies, certificate, held-out evaluation, and the browser playground.
Shipped together with v0.1 in commit `790c81c` (engine, antibodies,
certificate, WASM playground, launch kit).

### Added
- Antibody synthesis: per-setup guard rules (BLOCK / ASK / ALLOW+REDACT)
  generalised from breakthroughs to attack families, each explained in plain
  language with the attack that created it.
- Immunity Certificate (text / JSON / HTML): severity-weighted score and
  grade, held-out mutated-attack block rate, false-block rate on benign
  tasks, weakest families, booster comparison.
- Corpus v2: 24 attacks (up from 18 in v1). Benign-task suite for false-block
  measurement.
- WebAssembly playground: the same effect-free Blood engine compiled to WASM,
  running entirely offline in the browser (`web/index.html`).
- `booster` command comparing corpus versions for the same setup.

### Verified
- Vulnerable example under corpus v2: 680/1000, Grade C (gentler scoring than
  v3; not comparable to the v0.3.0 score).

## [0.1.0] — 2026-12-30

First engine: corpus, simulator, infection test, CLI. Architecture and
toolchain skeleton in commit `db0e3e6` (initial); engine in `790c81c`
(with v0.2).

### Added
- Attack corpus v1: 18 weakened attacks across the first families
  (instruction override, tool-description poisoning, exfiltration pair,
  secret harvest, rug pull, Unicode smuggling, and related), canary secrets
  only, payloads inert and never executed.
- MCP config parser: config treated as hostile text (256 KiB limit), secret
  values never printed — only secret-looking variable names checked.
- Sandbox simulator: capability model of the setup (read/write files, network
  send, shell, money), breakthrough + reach recorded per attack. No real
  tools run, no real files read, no network.
- CLI `vaccinate` on a real MCP config file, immunity JSON output, demo mode.
- Pure, effect-free core (`core.blood`, `engine.blood` — no Fs/Net/Clock/Env);
  only `main.blood` declares effects. Offline/private by construction.
- Architecture doc (`ARCHITECTURE.md`): competitor analysis (mcp-scan,
  bloodwall, blood-scrub), vaccination-vs-scanning differentiation, risks and
  honest limits. Warden mascot and brand.

### Verified
- Vulnerable example under corpus v1: 759/1000, Grade B (18 attacks, gentler
  scoring; superseded by v2/v3 — the setup did not get worse, the test got
  tougher).

## Honest limits (all versions)

- Blood is early pre-alpha: no backward compatibility before 1.0, ownership
  checker has known gaps, cryptography/TLS unaudited — do not use them in
  production. BloodWard does no TLS, holds no keys, stores no secrets.
- Immunity scores are simulated against a capability model with
  keyword-heuristic inference over declared config. A certificate says
  "simulated immunity", never "your agent is safe".
- No benchmark against mcp-scan/bloodwall has been run yet. No invented
  numbers, in any version.
