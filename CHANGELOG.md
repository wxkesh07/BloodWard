# Changelog

All notable changes to BloodWard are recorded here. Scores are only
comparable within the same corpus version — each release notes its corpus and
scoring changes, because a tougher test lowers scores without any setup
getting worse. Certificates always say "simulated immunity", never "safe".

Format loosely follows [Keep a Changelog](https://keepachangelog.com/).
Toolchain pinned to Blood 0.0.28 throughout; Apache-2.0.

## [0.3.0] — 2026-12-30

Hardening release: corpus v3, stricter scoring, developer use cases.
(Commits: `faae79d`, `bf7bc72`, `9d1187b`.)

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
Shipped together with v0.1 in commit `93095e6`; WASM playground in `1be7cf8`;
launch kit (README, Apache-2.0 licence, contributing guide, benchmark note)
in `43f9e05`.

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
toolchain skeleton in commit `d3498ce`; engine in `93095e6` (with v0.2).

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
