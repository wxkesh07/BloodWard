# BloodWard — Agent Vaccine

![The Warden](assets/mascot.png)

**Vaccinate your AI agent before hackers infect it.**

BloodWard is an offline agent-security tool written in [Blood](https://github.com/anomalyco/blood).
Scanners list known-bad patterns. Firewalls block live calls. BloodWard does
something different: it **vaccinates** your agent setup.

## How it works, in plain language

A vaccine shows your body a weakened virus so it builds antibodies before the
real attack. BloodWard does the same to an AI agent setup (MCP servers, tools,
skills):

1. **Weakened attacks** — 18 fake attacks across 6 families (instruction
   override, tool-description poisoning, exfiltration pairs, secret harvest,
   rug pulls, Unicode smuggling), canary secrets only.
2. **Infection test** — they run against a *simulated copy* of your setup.
   Scanned content is never executed; nothing real is touched.
3. **Antibodies** — guard rules synthesised for your setup (BLOCK / ASK /
   ALLOW+REDACT), each explained in plain language.
4. **Immunity Certificate** — re-test with the full corpus **plus 180 held-out
   mutated attacks the synthesis never saw**, and a false-block rate on benign
   tasks. Score, grade, shareable JSON/HTML card.
5. **Booster shots** — corpus v2 adds download-to-shell and memory-poisoning
   families; `bloodward booster` shows how your immunity changes.

Everything runs **offline and private**: the Blood core declares no
filesystem/network effects, so the compiler is the privacy proof. Your config
is parsed as hostile text (256 KiB limit), never executed, and secret values
are never printed — only secret-looking variable *names* are checked.

## Try it

### Browser playground (zero install)

Serve the `web/` folder and open it — the same Blood engine, compiled to
WebAssembly (155,512 bytes), runs entirely in your browser:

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
blood test                                    # 19 tests, all passing
blood run -- vaccinate examples/vulnerable-mcp.json
blood run -- vaccinate examples/safe-mcp.json
blood run -- booster examples/vulnerable-mcp.json --json
blood run -- vaccinate your-mcp-config.json --cert certificate.html
blood build --release -o bloodward            # native binary (328,328 bytes, verified)
blood build --release --target wasm32-unknown-unknown --emit cdylib -o web/bloodward.wasm
```

### Real output (verified 2026-12-30)

Vulnerable example (filesystem `/` + shell + fetch with an API key + payments):

```
Infection test (before vaccination): 16/18 weakened attacks broke through; worst reach: destructive actions.
Antibodies synthesised (6): [BLOCK] instruction override, [BLOCK] tool-description poisoning,
  [BLOCK] exfiltration pair, [BLOCK] secret harvest, [ASK] rug pull, [ALLOW+REDACT] unicode smuggling
Immunity Certificate (simulated):
  Corpus blocked after vaccination: 17/18 (944/1000)
  Held-out mutated attacks blocked: 143/180 (794/1000)
  False blocks on benign tasks: 3/12 (250/1000)
  Immunity score: 759/1000  Grade: B
Booster (corpus v2, 24 attacks): 680/1000  Grade: C
```

Safe example (one scoped docs reader): `0/18` breakthroughs, score
**1000/1000, Grade A**, no antibodies needed.

The lesson the certificate teaches: antibodies help, but a smaller capability
surface (no shell, no broad filesystem, no read+send pair) is real immunity.

## Layout

- `core.blood` — pure types, immunity scoring, deterministic mutation ids.
- `engine.blood` — attack corpus, MCP config parser, sandbox simulator,
  antibody synthesis, held-out mutation scoring, benign suite, certificate
  rendering (text/JSON/HTML). Effect-free.
- `main.blood` — CLI shell; the only file declaring `Stdio`/`Env`/`Fs`.
- `wasm.blood` — WebAssembly export used by `web/index.html`.
- `examples/` — vulnerable and safe MCP configs.
- `ARCHITECTURE.md` — competitors, differentiation, design, risks.
- `docs/` — benchmark note and awesome-blood submission draft.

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
  will be under-modelled. Corpus coverage is 6 families (8 with booster).
- No benchmark against mcp-scan/bloodwall has been run yet — see
  `docs/BENCHMARK.md`. No invented numbers.

## Brand

Ward Crimson `#D7263D` · Deep Crimson `#A4133C` · Cream `#FFF6E9` · Ink
`#232323`. Mascot: the Warden — the shield is the body, one hand raised:
"Stop. Let me check first."

## License

Apache-2.0. See `LICENSE`.
