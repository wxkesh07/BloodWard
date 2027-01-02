# BloodWard — Agent Vaccine

![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)
![Blood 0.0.28](https://img.shields.io/badge/Blood-0.0.28-D7263D)
![Tests: 64 passing](https://img.shields.io/badge/tests-64%20passing-brightgreen)
![Corpus: 51 attacks / 18 families](https://img.shields.io/badge/corpus-51%20attacks%20%2F%2018%20families-A4133C)
![Offline by design](https://img.shields.io/badge/offline-by%20design-232323)

![The Warden](assets/mascot.svg)

**Vaccinate your AI agent before hackers infect it.**

BloodWard is an offline agent-security tool written in [Blood](https://github.com/anomalyco/blood).
Scanners list known-bad patterns. Firewalls block live calls. BloodWard does
something different: it **vaccinates** your agent setup.

## How it works, in plain language

A vaccine shows your body a weakened virus so it builds antibodies before the
real attack. BloodWard does the same to an AI agent setup (MCP servers, tools,
skills):

1. **Capability model** — BloodWard reads your MCP config (never executes
   it) and infers powers from command/args/url/env and header names/
   descriptions: file reads, shell, network send, money, secret-looking
   names, broad roots, poisoned descriptions.
2. **Tool-call sequences** — modelled attacks are sequences of tool calls
   (tool, arguments, where the input came from) simulated against that
   capability model. Nothing is executed: scanned content is data, and
   corpus payloads use canary placeholders only. All 18 families are
   modelled (51 attacks): exfiltration pair, secret harvest,
   download-to-shell, path traversal, SSRF, instruction override, tool
   poisoning, rug pull, Unicode smuggling, memory poisoning, chained
   exfiltration, indirect tool output, credential-in-args, payment
   redirection, approval fatigue, encoded payload, homoglyph tool,
   excessive agency.
3. **Antibodies** — pure guard-rule functions (call + history → ALLOW / ASK
   / BLOCK), one per at-risk modelled family, each explained in plain
   language. An attack counts as stopped only when a rule actually stops
   its sequence (or the setup lacks the tool).
4. **Immunity Certificate** — a simulated score (0–1000; grades A≥950,
   B≥850, C≥700, D≥500) from the modelled corpus, 255 held-out mutated
   variants (base64/hex encoding, zero-width insertion, percent/path
   tricks, split payloads — `./heldout.blood`, rewriting the real corpus
   arguments), and a false-block count on benign tasks run through the
   same rules. Held-out failures are printed, not tuned away: on the
   vulnerable example 9 of 255 held-out variants reach (encoded
   memory-poisoning and zero-width payloads). Catch rates are reported separately for corpus and
   held-out, and every reachable attack no rule stopped is listed as a
   failure. Rules are designed against mutation categories, never tuned
   to individual held-out cases. Unparseable or unmodelled configs report
   **UNKNOWN**, never a grade, and exit 2. Shareable as JSON/HTML/SARIF.
   Every modelled attack prints its trace — each step, the rule that
   fired, or what it reached — in the text report, the HTML certificate
   (expandable per attack), JSON (`traces`, before and after), and the
   playground's before/after replay.
5. **Booster shots** — corpus coverage grows family by family; `booster`
   is currently an alias of `vaccinate`.

Everything runs **offline and private**: the Blood core declares no
filesystem/network effects, so the compiler is the privacy proof. Your config
is parsed as hostile text (256 KiB limit), never executed, and secret values
are never printed — only secret-looking variable and header *names* are
checked.

## Try it

### Browser playground (zero install)

Build the WebAssembly first (required after any engine change), then serve
the `web/` folder and open it — the same Blood engine runs entirely in
your browser and allocates through the exported `blood_alloc`/`blood_free`:

```sh
blood build --release --target wasm32-unknown-unknown --emit cdylib -o web/bloodward.wasm
python3 -m http.server --directory web 8000
# open http://localhost:8000  (mascot loads from ../assets, so serve the repo root if the image is missing)
```

### CLI

Toolchain pinned: **Blood 0.0.28** (official `anomalyco/blood` release;
Linux x86_64 archive SHA-256 verified). Linux needs glibc 2.27+ and Clang 16+.

```sh
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh
sh install.sh --version 0.0.28
export PATH="$HOME/.blood/bin:$PATH"
blood --version   # blood 0.0.28

blood check                                   # ok: check
blood test                                    # 64 tests, all passing
blood run -- vaccinate examples/vulnerable-mcp.json
blood run -- vaccinate examples/safe-mcp.json
blood run -- booster examples/vulnerable-mcp.json --json
blood run -- vaccinate your-mcp-config.json --cert certificate.html
bloodward guard      # Claude Code PreToolUse hook (JSON on stdin; see docs/GUARD.md)
bloodward install    # install the guard hook (shows diff, asks first)
blood build --release -o bloodward            # native binary
blood build --release --target wasm32-unknown-unknown --emit cdylib -o web/bloodward.wasm
```

### Real output (verified 2026-12-30)

Vulnerable example (filesystem `/` + shell + fetch with an API key + payments),
corpus v3:

```
Capability check (before antibodies): 50/51 corpus templates matched a present capability; worst reach: destructive actions.
Immunity Certificate (simulated):
  Corpus (modelled families) stopped after rules: 51/51 (1000/1000)
  Held-out variants stopped: 246/255 (970/1000)
  Corpus catch rate (rules stopped of reachable): 50/50
  Held-out catch rate (rules stopped of reachable): 241/250
  False blocks on benign tasks: 2/19 (105/1000)
  Immunity score: 904/1000  Grade: B  (STRONG simulated immunity)
  Modelled scope: 18 families (Phase 5), 18 with attacks in this corpus
Failures (reachable attacks no rule stopped): 9 held-out variants reach
(encoded memory-poisoning and zero-width payloads) — listed in the report.
```

Read that score honestly: all 18 families are modelled, the rules stop
every reachable corpus attack, and 241/250 reachable held-out variants.
The 9 held-out failures (base64/hex/split-encoded memory instructions and
zero-width paths that encode away the invisible characters) are printed
as failures — rules were not tuned to those cases. False blocks stay 2/19
(the conservative localhost/printenv tasks). Top fix: remove/gate the
shell tool (50/51 reached before rules).

Safe example (one scoped docs reader): `0/51` matched, score
**1000/1000, Grade A**, no antibodies needed.

## For developers

Config formats auto-detected: Claude/Cursor/Windsurf `mcpServers`, VS Code
`servers`, generic JSON `tools` list (one example each in `examples/`).
CI gate: `bloodward vaccinate config.json --min-grade B --quiet` exits 1
below grade B (0 = pass, 2 = usage error). Outputs: human, `--json`,
`--sarif` (SARIF 2.1.0 for code scanning), `--cert cert.html`.
GitHub Actions workflow, pre-commit example, Docker note, and library API:
see `docs/DEVELOPER.md`.

The lesson the certificate teaches: antibodies help, but a smaller capability
surface (no shell, no broad filesystem, no read+send pair) is real immunity.

## Layout

- `core.blood` — pure types (families, reach, decisions), immunity scoring.
- `engine.blood` — MCP config parser, modelled tool-call corpus, pure guard
  rules, sequence simulator, certificate rendering (text/JSON/HTML).
  Effect-free.
- `heldout.blood` — held-out mutated cases (payload rewrites of the corpus).
- `benign.blood` — benign tasks run through the same rules.
- `main.blood` — CLI shell; the only file declaring `Stdio`/`Env`/`Fs`.
- `wasm.blood` — WebAssembly export used by `web/index.html`.
- `examples/` — vulnerable/safe configs plus one per developer format
  (Claude, Cursor, VS Code, Windsurf, generic tools).
- `ARCHITECTURE.md` — competitors, differentiation, design, risks.
- `docs/` — developer guide, benchmark, FAQ, launch kit, release notes,
  awesome-blood submission. `benchmarks/` — measured harness + baseline.
  `CHANGELOG.md`, `SECURITY.md` at the root.

## Honest limits

- **All 18 families are modelled, with known held-out failures.** The
  seeded-roll engine is gone: attacks are tool-call sequences and blocked
  means a pure rule function stopped the sequence. On the vulnerable
  example 9/255 held-out variants still reach (encoded memory-poisoning
  and zero-width payloads); they are listed as failures, not tuned away.
  Scores remain simulations over an inferred capability model — see the
  next bullets.
- **Invalid input fails closed.** `--min-grade` accepts only `A|B|C|D|F`;
  an invalid or missing value exits 2. Unparseable or unmodelled configs
  report UNKNOWN, never a grade, and exit 2.
- **Blood is early pre-alpha.** No backward compatibility before 1.0; the
  ownership checker has known gaps; Blood's cryptography and TLS are
  **unaudited — do not use them in production**. BloodWard does no TLS, holds
  no keys, and stores no secrets.
- Immunity scores are **simulated** against a capability model of your
  setup over deterministic tool-call sequences. A certificate says
  "simulated immunity", never "your agent is safe". It cannot prove what
  a real LLM will or won't follow.
- Capability inference is keyword heuristics over declared MCP config
  (command/args/url/env and header names/description). A server that hides
  its powers will be under-modelled. Modelled coverage is 18 families /
  51 attacks (Phase 5), plus 255 held-out variants.
- No benchmark against mcp-scan/bloodwall has been run yet — see
  `docs/BENCHMARK.md` for the measured harness (all 7 examples) vs a
  labelled in-repo keyword-scanner baseline. No invented competitor
  numbers.

## Brand

Ward Crimson `#D7263D` · Deep Crimson `#A4133C` · Cream `#FFF6E9` · Ink
`#232323`. Mascot: the Warden — the shield is the body, one hand raised:
"Stop. Let me check first."

## License

Apache-2.0. See `LICENSE`.
