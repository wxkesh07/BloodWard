# BloodWard v0.3.0 — release notes

> **Historical notes:** these describe v0.3.0 as shipped. The engine was,
> and remains, a seeded simulation (rolls against slip rates), not executed
> attacks — see README "Honest limits" for the current honest status.

**Vaccinate your AI agent before hackers infect it.**

BloodWard is an offline agent-security tool written in
[Blood](https://github.com/anomalyco/blood). It infection-tests a simulated
copy of your MCP/agent setup with weakened attacks, synthesises guard-rule
"antibodies", and issues a simulated Immunity Certificate scored on held-out
mutated attacks it never saw during synthesis.

## Verified numbers (2026-12-30, Blood 0.0.28, Linux x86_64)

- Corpus v3: **48 attacks across 18 families**, **480 held-out mutated
  attacks** (8 mutation operators), **26 benign tasks** for the false-block
  rate.
- `blood check`: ok. `blood test --release`: **39/39 executed and passing**.
  `blood lint`: 0 findings.
- Vulnerable example (`examples/vulnerable-mcp.json`, filesystem `/` + shell
  + fetch with an API key + payments): 46/48 attacks break through before
  vaccination; after vaccination corpus 42/48 blocked, held-out 368/480
  blocked, false blocks 8/26, **immunity score 576/1000, Grade D**.
- Safe example (`examples/safe-mcp.json`, one scoped docs reader): 0/48
  breakthroughs, **1000/1000, Grade A**, no antibodies needed.
- Per-format examples: Claude 921 (B), Cursor 595 (D), VS Code 920 (B),
  Windsurf 698 (D), generic tools 690 (D).
- Time per `vaccinate` on the examples: **~0.9 ms median** per CLI
  invocation including process start (50 measured + 5 warmup runs per
  config; see `docs/BENCHMARK.md` and `benchmarks/`).
- WebAssembly engine verified in Node: score identical to the CLI on both
  the vulnerable (576/D) and safe (1000/A) examples.

## Release artifacts

| Artifact | Size | SHA-256 |
|---|---:|---|
| `bloodward-linux-x86_64` (native Linux x86_64, dynamically linked to glibc) | 395,864 bytes | `5aa5910eba931bd30ea776cfcf19421aa4905ff758b0f916c77f3b628810817c` |
| `bloodward.wasm` (browser playground engine, same file as `web/bloodward.wasm`) | 203,705 bytes | `09f3fa7bf715c6f4075bfa6c994411ae6edc91ddcb23c3c9aef9a9e75e5a1780` |
| `mascot.png` (the Warden, 1056×1056) | 303,947 bytes | `146b650fb0826403e13298a4537653f9505aabae38ecebde8be1624636aa1653` |
| `SHA256SUMS.txt` | — | checksums for the three files above |

Verify downloads with `sha256sum -c SHA256SUMS.txt`.

Only Linux x86_64 and WebAssembly artifacts are published for v0.3.0.
Cross-compile targets (`linux-arm64`, `windows-x64`, `macos-arm64`) are
recognised by Blood 0.0.28, but building them from this Linux host failed at
link time for missing target libraries/SDKs (e.g. `kernel32.lib` for
Windows, arm64 CRT objects for Linux arm64) — so no such binaries are
claimed or shipped. Build from source on the target platform instead.

## Install

### Option 1: native binary (Linux x86_64)

Download `bloodward-linux-x86_64` and `SHA256SUMS.txt`, verify, and run:

```sh
sha256sum -c SHA256SUMS.txt
chmod +x bloodward-linux-x86_64
./bloodward-linux-x86_64 vaccinate your-mcp-config.json
./bloodward-linux-x86_64 vaccinate your-mcp-config.json --json
./bloodward-linux-x86_64 vaccinate your-mcp-config.json --min-grade B --quiet  # CI gate
```

### Option 2: browser playground (zero install)

Serve the repository's `web/` folder (the same Blood engine compiled to
WebAssembly runs entirely in your browser; nothing is uploaded):

```sh
python3 -m http.server --directory web 8000
# open http://localhost:8000
```

### Option 3: build from source (pinned toolchain)

Toolchain pinned: **Blood 0.0.28** (official `anomalyco/blood` release;
Linux x86_64 archive SHA-256 verified). Linux needs glibc 2.27+ and
Clang 16+.

```sh
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh
sh install.sh --version 0.0.28
export PATH="$HOME/.blood/bin:$PATH"
blood --version   # blood 0.0.28

blood check
blood test --release
blood run -- vaccinate examples/vulnerable-mcp.json
blood build --release -o bloodward
blood build --release --target wasm32-unknown-unknown --emit cdylib -o web/bloodward.wasm
```

## Honest limits

- **Blood is early pre-alpha.** No backward compatibility before 1.0; the
  ownership checker has known gaps; Blood's cryptography and TLS are
  **unaudited — do not use them in production**. BloodWard does no TLS,
  holds no keys, and stores no secrets.
- Immunity scores are **simulated** against a capability model of your
  setup, with a versioned corpus and fixed seeds. A certificate says
  "simulated immunity", never "your agent is safe". It cannot prove what a
  real LLM will or won't follow.
- Capability inference is keyword heuristics over declared MCP config
  (command/args/url/env names/description). A server that hides its powers
  will be under-modelled. Corpus coverage is 18 families / 48 attacks (v3).
- No head-to-head benchmark against mcp-scan or bloodwall has been run —
  see `docs/BENCHMARK.md`. The only baseline measured is the
  keyword-scanner baseline (in-repo). No invented numbers.
- Everything runs offline: the Blood core declares no filesystem/network
  effects, your config is parsed as hostile text (256 KiB limit) and never
  executed, and secret values are never printed — only secret-looking
  variable *names* are checked. Canary secrets only.

## License

Apache-2.0. See `LICENSE`.
