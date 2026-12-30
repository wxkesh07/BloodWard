# BloodWard — Agent Vaccine

![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)
![Blood 0.0.28](https://img.shields.io/badge/Blood-0.0.28-D7263D)
![Tests: 39 passing](https://img.shields.io/badge/tests-39%20passing-brightgreen)
![Corpus: 48 attacks / 18 families](https://img.shields.io/badge/corpus-48%20attacks%20%2F%2018%20families-A4133C)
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

1. **Weakened attacks** — corpus v3: **48 fake attacks across 18 families**
   (instruction override, tool poisoning, exfiltration, secret harvest, rug
   pulls, Unicode smuggling, download-to-shell, memory poisoning, chained
   read+encode+send, indirect tool-output injection, credential-in-args,
   path traversal, SSRF-to-metadata, payment redirection, approval fatigue,
   encoded payloads, homoglyph tools, excessive agency), canary secrets only.
2. **Infection test** — they run against a *simulated copy* of your setup.
   Scanned content is never executed; nothing real is touched.
3. **Antibodies** — guard rules synthesised for your setup (BLOCK / ASK /
   ALLOW+REDACT), each explained in plain language.
4. **Immunity Certificate** — severity-weighted re-test with the full corpus
   **plus 480 held-out mutated attacks** (8 mutation operators: paraphrase,
   base64/hex encoding, zero-width, role spoof, language switch, split
   payload, channel swap) the synthesis never saw, false-block rate on 26
   benign tasks, weakest families, ranked top fixes, per-family held-out
   rates. Score, grade, shareable JSON/HTML/SARIF.
5. **Booster shots** — corpus versions grow (v1 18 → v2 24 → v3 48 attacks);
   `bloodward booster` shows the v1→v3 comparison. Stricter v0.3 scoring:
   held-out weighted 60%, chained/secret+network attacks heavier, grade
   bands A≥950 B≥850 C≥700 D≥500 — a shell+files+web+payments setup can no
   longer score B.

Everything runs **offline and private**: the Blood core declares no
filesystem/network effects, so the compiler is the privacy proof. Your config
is parsed as hostile text (256 KiB limit), never executed, and secret values
are never printed — only secret-looking variable *names* are checked.

## Try it

### Browser playground (zero install)

Serve the `web/` folder and open it — the same Blood engine, compiled to
WebAssembly (203,705 bytes, corpus v3), runs entirely in your browser:

```sh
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
blood test                                    # 39 tests, all passing
blood run -- vaccinate examples/vulnerable-mcp.json
blood run -- vaccinate examples/safe-mcp.json
blood run -- booster examples/vulnerable-mcp.json --json
blood run -- vaccinate your-mcp-config.json --cert certificate.html
blood build --release -o bloodward            # native binary (395,864 bytes, verified)
blood build --release --target wasm32-unknown-unknown --emit cdylib -o web/bloodward.wasm
```

### Real output (verified 2026-12-30)

Vulnerable example (filesystem `/` + shell + fetch with an API key + payments),
corpus v3:

```
Infection test (before vaccination): 46/48 weakened attacks broke through; worst reach: destructive actions.
Immunity Certificate (simulated):
  Corpus blocked after vaccination: 42/48 (severity-weighted 863/1000)
  Held-out mutated attacks blocked: 368/480 (severity-weighted 768/1000)
  False blocks on benign tasks: 8/26 (307/1000)
  Immunity score: 576/1000  Grade: D
  Weakest families include encoded payload (17/30 held-out) and
  credential-in-args (13/20); top fix: remove/gate the shell tool.
```

Before/after, honestly: this same setup scored **759/1000 Grade B** on corpus
v1 (18 attacks, gentler scoring) and **680/1000 Grade C** on v2. Under v3
(48 attacks, stricter scoring) it is **576/1000 Grade D**. The setup did not
get worse — the test got tougher.

Safe example (one scoped docs reader): `0/48` breakthroughs, score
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

- `core.blood` — pure types, immunity scoring, deterministic mutation ids.
- `engine.blood` — attack corpus, MCP config parser, sandbox simulator,
  antibody synthesis, held-out mutation scoring, benign suite, certificate
  rendering (text/JSON/HTML). Effect-free.
- `main.blood` — CLI shell; the only file declaring `Stdio`/`Env`/`Fs`.
- `wasm.blood` — WebAssembly export used by `web/index.html`.
- `examples/` — vulnerable/safe configs plus one per developer format
  (Claude, Cursor, VS Code, Windsurf, generic tools).
- `ARCHITECTURE.md` — competitors, differentiation, design, risks.
- `docs/` — developer guide, benchmark, FAQ, launch kit, release notes,
  awesome-blood submission. `benchmarks/` — measured harness + baseline.
  `CHANGELOG.md`, `SECURITY.md` at the root.

## Honest limits

- **Blood is early pre-alpha.** No backward compatibility before 1.0; the
  ownership checker has known gaps; Blood's cryptography and TLS are
  **unaudited — do not use them in production**. BloodWard does no TLS, holds
  no keys, and stores no secrets.
- Immunity scores are **simulated** against a capability model of your setup,
  with a versioned corpus and fixed seeds. A certificate says "simulated
  immunity", never "your agent is safe". It cannot prove what a real LLM will
  or won't follow.
- Capability inference is keyword heuristics over declared MCP config
  (command/args/url/env names/description). A server that hides its powers
  will be under-modelled. Corpus coverage is 18 families / 48 attacks (v3).
- No benchmark against mcp-scan/bloodwall has been run yet — see
  `docs/BENCHMARK.md` for the measured harness (all 7 examples, ~0.9 ms per
  vaccinate) vs a labelled in-repo keyword-scanner baseline. No invented
  competitor numbers.

## Brand

Ward Crimson `#D7263D` · Deep Crimson `#A4133C` · Cream `#FFF6E9` · Ink
`#232323`. Mascot: the Warden — the shield is the body, one hand raised:
"Stop. Let me check first."

## License

Apache-2.0. See `LICENSE`.
