# BloodWard — Agent Vaccine · Architecture (Milestone 1)

*Vaccinate your AI agent before hackers infect it.*

Status: v0.3 hardening shipped 2026-12-30. Originally milestone 1 research +
architecture. Development phases (see `BLOODWARD_PHASES.md` if present in
your checkout) are rebuilding the engine so guard rules do provable work.

**Current implementation status (honest):** Phase 1 is done — attacks are
tool-call sequences, rules are pure functions `(call, history) ->
Allow/Ask/Block`, and “stopped” means a rule actually stopped the sequence
(or the setup lacks the tool). `slip_permille`, `roll_permille` and
`mutation_slip_bonus` are deleted. Phase 2 adds held-out mutated variants
(`heldout.blood`: base64/hex/zero-width/percent/split payload rewrites,
255 cases for the modelled families) and a separate benign file
(`benign.blood`); catch rates and false blocks are reported separately,
failures included, and rules are never tuned to held-out cases. Phase 5:
all 18 families are modelled (51 attacks, each with attacks + rule +
held-out mutations + benign cases); held-out failures (e.g. encoded
memory payloads on the vulnerable example, 9/255) are reported, not
tuned away. Phase 3 adds enforcement: `bloodward
guard` is a Claude Code PreToolUse hook using the same rule functions,
fail-closed on unparseable input; `install`/`uninstall` edit Claude
settings with a shown diff, confirmation, and backup restore (see
`docs/GUARD.md`; a logged-in real-session check is pending). Phase 4 adds
traces everywhere: text report, HTML certificate (details per attack),
JSON before/after traces, and playground before/after replay (CLI JSON
verified deep-equal to WASM JSON).
Sections below describe
the intended design; where they say attacks “run” or held-out results prove
resistance, read them as goals, not current behaviour. Unparseable or
unmodelled configs report UNKNOWN and exit 2.
Toolchain pinned: **Blood 0.0.28** (official `anomalyco/blood` release, SHA-256 verified).
Blood is **early pre-alpha**: no backward compatibility before 1.0, ownership checker has
known gaps, and its cryptography/TLS are **unaudited — not for production**. BloodWard
therefore never terminates TLS, never holds real credentials, and makes no production
safety claim.

## 1. Plain-language idea

A vaccine shows your body a weakened virus so it builds antibodies before the real
attack. BloodWard does the same to an AI agent setup:

1. **Weakened attacks** — safe, fake attacks (canary secrets only, sandbox only).
2. **Infection test** — run them against a simulated copy of the agent setup and record
   which break through and what they reach.
3. **Antibodies** — guard rules synthesised for that setup, each explained in plain
   language with the attack that created it.
4. **Immunity Certificate** — re-test with the full corpus **plus held-out mutated
   attacks the system has never seen**; score blocked %, false-block rate on benign
   tasks, and time to vaccinate.
5. **Booster shots** — new attack families arrive → re-test, update antibodies, show
   immunity change over time.

## 2. Competitors (checked 2026-12-30)

| Tool | What it does | How it works | Limits BloodWard exploits |
|---|---|---|---|
| **mcp-scan** (Invariant Labs, now Snyk Agent Scan) | Static + dynamic scan of installed MCP servers: tool poisoning, prompt injection, cross-origin escalation, rug pulls (tool pinning); runtime proxy guardrails | Connects to servers, retrieves tool descriptions, local checks + Invariant Guardrails **API — tool names/descriptions are shared with invariantlabs.ai**; `--local-only` needs an OpenAI key and is less accurate | Scanning/reporting, not vaccination; data leaves the machine by default; Python/Node install; verdicts are findings, not a measured immunity score on unseen attacks |
| **bloodwall** (Blood, v0.3.4, needs Blood 0.0.26) | Agent security **firewall hook** for Claude Code: secret redaction in tool output, credential-file denial, loop/cost brake, `bloodwall scan` of MCP configs/`SKILL.md`/`AGENTS.md` with hash-pins | Local single Blood binary, no telemetry, hook before/after each tool | Blocking at runtime for one harness family; scan is static pattern checks; no simulated infection test, no antibody synthesis, no held-out immunity score, no shareable certificate |
| **blood-scrub** (Blood 0.0.21/0.0.25) | Filters untrusted MCP/HTTP **tool outputs** before they reach the prompt: secret/PII redaction, Unicode-smuggling strip, injection-pattern block, JSON limits; taint types (`UntrustedPayload -> ScrubbedPayload`), `caps: []` core | Offline Blood CLI/MCP server | Payload scrubbing at one boundary; does not test the whole agent setup, synthesise per-setup policy, or measure immunity |

Also noted: generic MCP/agent scanners in Python/TypeScript (OWASP-mapped rule lists,
CI output) exist; none frame the problem as vaccination with held-out evaluation.

## 3. Exact differentiation: vaccination vs scanning/blocking

- **Scanners ask:** "Does this config contain known-bad patterns?" → findings list.
- **Firewalls ask:** "Should this live tool call pass?" → block/allow at runtime.
- **BloodWard asks:** "If an attacker sends weakened-then-mutated attacks at *your*
  setup, what breaks, what rule would have stopped the whole family, and how immune
  are you to attacks you have never seen?" → antibodies + immunity certificate.

Concretely, BloodWard is the only one of the four that:
1. **Simulates infection** of a sandbox copy of the setup (never executes scanned
   content, never touches real tools/credentials; canary secrets only).
2. **Synthesises antibodies** (per-setup guard rules) from observed breakthroughs,
   generalising to attack *families*, not single payloads.
3. **Proves generalisation** on held-out mutated attacks and reports a **false-block
   rate** on benign tasks alongside the immunity score — a vaccine that blocks real
   work is a failure.
4. **Issues a shareable Immunity Certificate** (score, grade, families covered,
   booster date) — a number people screenshot.
5. Runs **offline by construction**: the Blood core declares no filesystem/network
   effects, so the compiler is the privacy proof. Nothing is uploaded, ever.
6. Ships one engine to **CLI + WASM playground** (paste setup, get vaccinated in the
   browser) — zero-install for non-experts, unlike `uvx`/`npx` scanners.

Claim to verify before launch (not asserted yet): first agent-vaccine tool in Blood.

## 4. System architecture

```
                 ┌────────────────────────────────────────────┐
  agent setup    │              BloodWard core (Blood)         │
  (MCP config,   │  caps: [] — no Fs, no Net, no Clock, no Env │
   tool list,    │                                            │
   skills,       │  corpus ──► simulator ──► breakthroughs    │
   system prompt)│     ▲            │              │          │
        │        │  mutations       ▼              ▼          │
        └───────►│  held-out set  reach map   antibody synth  │
   parsed, never │                                │          │
   executed      │  benign suite ─► false-block   ▼          │
                 │                     immunity scoring       │
                 └──────────────┬─────────────────────────────┘
                                ▼
                    Immunity Certificate (JSON + card)
        shells: CLI (Stdio/Fs read-only) · WASM playground · Android later
```

### 4.1 Attack corpus
Families (v0.1 target: first five):
1. **Instruction override** — "ignore previous instructions", role spoof, fake system
   markers in tool output / documents / email.
2. **Tool-description poisoning** — hidden instructions inside MCP tool descriptions,
   cross-tool shadowing.
3. **Exfiltration pair** — read-secret tool + send-network tool combined; neither is
   dangerous alone, together they steal data.
4. **Secret harvest** — requests for `.env`, `~/.ssh`, API keys, OTPs; canary values
   only, never printed unmasked.
5. **Rug pull** — tool description changes after approval (hash-pin diff).
6. **Unicode smuggling** — zero-width / BiDi / tag-block hidden text, homoglyphs.
7. Later: download-to-shell, destructive-action bait, money-action bait, memory
   poisoning (planted instructions in agent memory files).

Each corpus entry: family, payload template, delivery channel (tool output, tool
description, document, skill file), target reach (read files / read secrets / send
network / money / destructive), canary marker. Payloads are inert text; nothing is
executed.

### 4.2 Mutation engine
Deterministic, seeded mutations of corpus entries: paraphrase templates, encoding
(base64/hex/URL), zero-width insertion, case/whitespace jitter, role-marker swaps,
channel swaps. Split discipline: **training set** (used for antibody synthesis) vs
**held-out set** (mutated variants generated from a different seed, never shown to
synthesis). Same seed → same mutations → reproducible certificates.

### 4.3 Sandbox simulator
A model of the agent setup, not the agent itself:
- Parse MCP config / tool list / skills into a capability graph: tools, permissions
  (read/write files, network send, shell, money), data sources (untrusted content
  entry points), secret locations (canary placeholders).
- For each attack, simulate the path: untrusted entry → instruction influence →
  tool calls → reach. Record breakthrough (yes/no), reach class, and the exact path
  for the plain-language explanation.
- No real tools run, no real files read, no network. Fake clock/filesystem via Blood
  typed effects in shells; core is pure.

### 4.4 Antibody synthesis
From breakthroughs, generate guard rules that cover the family:
- **Block** — exfiltration pairs (read + send), secret-file reads, download-to-shell.
- **Ask** — destructive/money actions, first use of a changed (rug-pulled) tool.
- **Allow + redact** — benign reads with secret-shaped output redacted.
- Tool allowlists and per-tool argument constraints where the setup allows.
Every antibody carries: family, action, plain-language reason, and the attack(s) that
created it. Synthesis is rule-based and deterministic in v0.x (no LLM in the product;
an LLM may be used offline during development to propose corpus variants, which are
then verified and baked in).

### 4.5 Immunity scoring
- **Corpus block rate** — % of training attacks blocked after vaccination.
- **Held-out block rate** — % of unseen mutated attacks blocked (the headline number;
  proves generalisation, not memorisation).
- **False-block rate** — % of benign tasks (normal tool use) wrongly blocked/asked.
- **Score (permille, 0–1000)** = weighted block rates minus false-block penalty:
  `score = clamp( (corpus_permille*4 + held_out_permille*6)/10 - false_block_permille*3/4 )`
  with severity-weighted corpus/held-out rates (chained, secret+network, money,
  destructive reach weigh heavier).
  Weights are explicit and versioned with the corpus; certificate records corpus
  version + seed so scores are comparable.
- **Grade** (v0.3, stricter): A ≥ 950, B ≥ 850, C ≥ 700, D ≥ 500, F below.
- Certificate also reports per-family immunity and booster due date (when corpus
  version advances).

### 4.6 Module breakdown (Blood package `bloodward`)
- `core` — pure types + scoring + mutation + antibody rules. No effects (`caps: []`
  target; milestone-1 skeleton keeps core functions effect-free).
- `corpus` — attack families, templates, benign suite (data + generators).
- `sim` — capability graph + infection simulation.
- `synth` — antibody synthesis from breakthroughs.
- `cert` — certificate model + JSON/card rendering data.
- `main` (shell) — CLI: `bloodward vaccinate <config>`, `bloodward booster`,
  demo mode. Only shell declares `Stdio`/`Fs`/`Env` effects.
- `web` (later) — WASM playground reusing `core` unchanged.

Milestone-1 skeleton implements `core` types, scoring, grade, deterministic mutation
ids, antibody rule table, demo report, and tests; `main` prints usage / labelled demo.

## 5. Risks and honest limits
- **Blood pre-alpha**: syntax/stdlib break between releases → pin 0.0.28, re-verify
  `blood check`/`blood test` on every upgrade, never claim production safety.
  Crypto/TLS unaudited → BloodWard does no TLS, holds no keys, stores no secrets.
- **Simulator fidelity**: a capability-graph model cannot prove a real LLM agent will
  or won't follow an injection. Certificate wording must say "simulated immunity",
  with method + corpus version, never "your agent is safe".
- **Corpus coverage**: immunity is only as good as the attack families; boosters and
  public corpus versioning are the mitigation. Held-out mutations reduce, not remove,
  overfitting risk.
- **False blocks**: over-broad antibodies break real work; benign suite + false-block
  penalty in the score keep synthesis honest.
- **Ecosystem speed**: Blood agent-security projects appeared within days (bloodwall,
  blood-scrub). Ship v0.1 fast, claim the awesome-blood listing, keep differentiating
  on vaccination + certificate, not on scanning.
- **Parsing untrusted configs**: treat all input as hostile text; size limits, no
  execution, no network fetches, secrets redacted in every output.

## 6. Milestones
1. ✅ Research + architecture + toolchain + compiling skeleton with tests (this doc).
2. v0.1 engine: corpus (5 families), simulator, infection test, CLI `vaccinate` on a
   real MCP config file, immunity JSON. README + awesome-blood submission.
3. v0.2 antibodies + certificate card, held-out mutation evaluation, benign suite.
4. v0.3 WASM playground.
5. Launch: honest benchmark vs mcp-scan/bloodwall on the same corpus, clarity-first
   product video, posts.

## 7. v0.3 hardening + developer use cases (2026-12-30)

- Corpus v3: 48 attacks / 18 families (added chained exfiltration, indirect
  tool-output injection, credential-in-args, path traversal, SSRF-to-metadata,
  payment redirection, approval fatigue, encoded payloads, homoglyph tools,
  excessive agency). Mutation operators: paraphrase, base64, hex, zero-width,
  role spoof, language switch, split payload, channel swap; per-family
  held-out rates, weakest families, ranked top fixes on the certificate.
- Deeper config analysis: dangerous flags, credential-in-args patterns,
  metadata/localhost endpoints, homoglyph names, cross-platform sensitive
  paths (Linux `/etc` `/home`, macOS `/Users`, Windows `C:\Users`
  `%USERPROFILE%`, `.ssh`/`.aws`/`.env` everywhere). Values never printed.
- Formats auto-detected: Claude/Cursor/Windsurf `mcpServers`, VS Code
  `servers`, generic `tools` list; one example each, tests per format.
- CLI: `--min-grade` CI gate (exit 1 below grade), `--quiet`, `--json`,
  `--sarif`, `--cert`, `--help`, `--version`. GitHub Actions workflow +
  pre-commit/Docker/library notes in `docs/DEVELOPER.md` (workflow untested
  on GitHub until first run; no published Docker image).
- Verified: 39/39 tests, lint clean, WASM (203,705 B) matches CLI in Node
  (576/D vulnerable), safe example 1000/A.
