# BloodWard launch kit

> **Rewritten from verified results (2026-12-31):** the v0.3 seeded-roll
> drafts below are **superseded** — the shipped engine (0.4.0) simulates
> tool-call sequences through pure rule functions, and held-out failures
> are reported, not hidden. Verified 0.4.0 numbers: 51 attacks / 18
> families, 255 held-out mutations, 64/64 tests, vulnerable example
> **904/1000 Grade B** (50/51 reached before rules; 246/255 held-out
> stopped; 9 failures listed), safe example **1000/1000 Grade A**, Blood
> 0.0.28, Apache-2.0. Nothing here has been posted.

Drafts only — nothing here has been posted. Every draft uses the same honest
frame: **simulated immunity**, never "your agent is safe". Verified 0.4.0
numbers are at the top of this file and in README/docs/BENCHMARK.md.

Repo: https://github.com/wxkesh07/BloodWard

Before posting anywhere: finish the checklist at the bottom. In particular,
do not post the playground link until it is actually hosted, do not claim
release binaries exist until they are uploaded with checksums, and do not
say "held-out resistance" — say "held-out failures are reported".

---

## 1. X (thread)

Attach to post 1: the Warden mascot or, better, a screenshot of the vulnerable
example's Immunity Certificate (576/1000, Grade D). Attach the product video
to post 1 or the last post once it exists.

**1/**
> Scanners list known-bad patterns in your MCP config. Firewalls block live
> tool calls.
>
> I built something different: a vaccine for AI agent setups.
>
> BloodWard. Vaccinate your AI agent before hackers infect it. 🛡️
> https://github.com/wxkesh07/BloodWard

**2/**
> How it works, plainly:
>
> 1. Weakened attacks — 48 fake attacks, 18 families, canary secrets only
> 2. Infection test — against a simulated copy of your setup
> 3. Antibodies — guard rules synthesised for your setup
> 4. Immunity Certificate — scored on unseen attacks

**3/**
> The score is the point. After rules are synthesised, BloodWard re-tests
> with 255 held-out mutations — the real corpus arguments rewritten
> (base64, hex, zero-width, percent/path tricks, split payloads) — and
> 19 benign tasks run through the same rules.

**4/**
> Real output, 0.4.0:
>
> Vulnerable example (filesystem `/` + shell + fetch with an API key +
> payments): 50/51 attacks reached before rules. After: corpus stopped
> 51/51, held-out stopped 246/255 — 9 failures listed (encoded
> memory-poisoning and zero-width payloads), false blocks 2/19. Score:
> 904/1000, Grade B.
>
> Safe example (one scoped docs reader): 0/51 reached, 1000/1000, A.

**5/**
> The 9 failures are the point. Rules are never tuned to individual
> held-out cases — failures are printed on the certificate. That is
> different from a scanner that says "all clear" and means "no keyword
> matched".

**6/**
> Everything runs offline. The Blood core declares no filesystem/network
> effects, so the compiler is the privacy proof. Your config is parsed as
> hostile text, never executed; secret values are never printed. Nothing is
> uploaded.

**7/**
> Honest limits:
>
> • Scores are simulated. A certificate says "simulated immunity" — it
> cannot prove what a real LLM will follow.
> • Held-out failures exist and are listed. Never claim "resistance".
> • Blood is early pre-alpha; its crypto/TLS are unaudited. BloodWard does
> no TLS, holds no keys.
> • No benchmark vs mcp-scan/bloodwall yet (docs/BENCHMARK.md: harness
> measured, competitor comparison still not run).

**8/**
> Try it: CLI + WebAssembly playground (same engine, offline in your
> browser, before/after attack traces). Claude/Cursor/Windsurf/VS
> Code/generic MCP configs auto-detected. `bloodward guard` blocks
> canary exfiltration in Claude Code (PreToolUse hook, fail-closed).
> CI gate, JSON/SARIF/HTML certificate. 64/64 tests. Apache-2.0.
>
> What score does your setup get?
> https://github.com/wxkesh07/BloodWard

Alt single post (if a thread is too much):

> I built BloodWard, a vaccine for AI agent setups: 48 weakened attacks
> infection-test a simulated copy of your MCP config, guard-rule antibodies
> are synthesised, and an Immunity Certificate scores you on 480 held-out
> mutated attacks. Offline, simulated immunity (never "safe"), Apache-2.0.
> https://github.com/wxkesh07/BloodWard

---

## 2. LinkedIn

> **Vaccinate your AI agent before hackers infect it.**
>
> Most agent-security tools do one of two things: scanners list known-bad
> patterns in your MCP config, and firewalls block live tool calls at runtime.
> Both are useful. Neither answers the question I kept asking: *if an attacker
> sends attacks my setup has never seen, what breaks, what rule would have
> stopped the whole family, and how much normal work would that rule block?*
>
> So I built BloodWard, an offline agent-security tool written in Blood
> (pinned to Blood 0.0.28).
>
> How it works:
> • **Weakened attacks** — corpus v3: 48 fake attacks across 18 families
> (instruction override, tool poisoning, exfiltration, secret harvest, rug
> pulls, Unicode smuggling, download-to-shell, chained read+encode+send,
> SSRF-to-metadata, payment redirection, and more). Canary secrets only.
> • **Infection test** — they run against a simulated copy of your setup.
> Scanned content is never executed; nothing real is touched.
> • **Antibodies** — guard rules (BLOCK / ASK / ALLOW+REDACT) synthesised for
> your setup, each explained in plain language.
> • **Immunity Certificate** — severity-weighted re-test on the full corpus
> plus 480 held-out mutated attacks the synthesis never saw, a false-block
> rate on 26 benign tasks, weakest families, and ranked top fixes.
> • **Booster shots** — as the corpus grows (v1: 18 → v2: 24 → v3: 48
> attacks), re-test and watch the score move.
>
> Real numbers: a vulnerable example (filesystem `/` + shell + fetch with an
> API key + payments) scores 576/1000, Grade D. A safe example (one scoped
> docs reader) scores 1000/1000, Grade A. The vulnerable setup scored 759/B
> under the gentler v1 test — the setup didn't get worse, the test got
> tougher. I'd rather ship an honest D than a flattering B.
>
> Everything runs offline and private: the Blood core declares no filesystem
> or network effects, so the compiler is the privacy proof. CLI + WebAssembly
> playground, Claude/Cursor/Windsurf/VS Code/generic MCP configs
> auto-detected, CI gate (`--min-grade`), JSON/SARIF/HTML certificates,
> 39/39 tests, Apache-2.0.
>
> Honest limits: immunity scores are simulated against a capability model —
> a certificate says "simulated immunity", never "your agent is safe", and it
> cannot prove what a real LLM will or won't follow. Blood is early
> pre-alpha and its cryptography/TLS are unaudited; BloodWard does no TLS,
> holds no keys, and stores no secrets. No head-to-head benchmark against
> mcp-scan or bloodwall has been run yet, so I'm claiming no comparative
> numbers.
>
> The lesson the certificate teaches: antibodies help, but a smaller
> capability surface — no shell, no broad filesystem, no read+send pair — is
> real immunity.
>
> Try it and tell me your score: https://github.com/wxkesh07/BloodWard
>
> #MCPSecurity #AIAgents #PromptInjection #OpenSource #CyberSecurity

Notes: attach the certificate screenshot or video, not just the mascot.
Post the repo link in the body as above (LinkedIn sometimes suppresses link
posts; if reach matters more than clicks, put the link in the first comment
and say so in the last line).

---

## 3. Reddit

### Which subs, and in what order

Check each sub's self-promotion rules and flair requirements on the day —
they change, and several subs remove drive-by project posts. Post to one sub,
answer comments properly, then adapt; do not cross-post the identical text
everywhere at once.

| Sub | Fit | Notes |
|---|---|---|
| r/ClaudeAI | Strong — MCP config users are the audience | Lead with the vulnerable-vs-safe example, not the language. Disclose it's your project. |
| r/mcp | Strong — directly on-topic | Smaller; technical detail welcome. Check self-promo rules first. |
| r/LocalLLaMA | Good — agent/tooling crowd, values offline/local | Lead with offline + WASM playground + no upload. |
| r/opensource | Good — Apache-2.0 release post | Lead with what it is and the licence; keep it factual. |
| r/cybersecurity | Mixed — practitioner audience, sceptical of hype | Only with the honest-limits framing front and centre. Expect hard questions; that's the point. |
| r/programming | Mixed — huge, strict about self-promo | Only if it fits the current rules (e.g. show-off threads); the Blood angle (typed effects as privacy proof) is the hook here. |
| r/netsec | Poor fit for a launch post | Research-grade bar; skip until the mcp-scan/bloodwall benchmark exists. |

### Draft (r/ClaudeAI / r/mcp version — adapt the first line per sub)

Title:
> I built a "vaccine" for MCP setups: it infection-tests a simulated copy of
> your config with 48 weakened attacks, then scores you on 480 mutated
> attacks it has never seen [open source]

Body:
> Disclosure: this is my project, Apache-2.0, nothing to buy and nothing is
> uploaded.
>
> Scanners list known-bad patterns in an MCP config. Firewalls block live
> tool calls. I wanted a third thing: show a simulated copy of my setup
> weakened versions of real attacks, see what breaks, synthesise guard rules
> ("antibodies") for that setup, then measure whether those rules generalise
> to attacks they were never shown. Like a vaccine trial, with a certificate
> at the end.
>
> That's BloodWard, written in Blood 0.0.28, running fully offline (CLI +
> a WebAssembly playground with the same engine).
>
> How a run works:
> 1. Corpus v3: 48 fake attacks across 18 families — instruction override,
> tool poisoning, exfiltration pairs, secret harvest, rug pulls, Unicode
> smuggling, download-to-shell, chained read+encode+send, indirect
> tool-output injection, credential-in-args, path traversal,
> SSRF-to-metadata, payment redirection, approval fatigue, encoded payloads,
> homoglyph tools, excessive agency. Canary secrets only.
> 2. Infection test against a capability model of your setup. Your config is
> parsed as hostile text (256 KiB limit), never executed. Secret values are
> never printed — only secret-looking variable names are checked.
> 3. Antibodies: BLOCK / ASK / ALLOW+REDACT rules, each explained in plain
> language with the attack that created it.
> 4. Immunity Certificate: severity-weighted re-test on the corpus plus 480
> held-out mutated attacks (8 mutation operators) the synthesis never saw,
> false-block rate on 26 benign tasks, weakest families, ranked top fixes.
> JSON / HTML / SARIF output, and a `--min-grade` CI gate.
>
> Real output: the bundled vulnerable example (filesystem `/` + shell + fetch
> with an API key + payments) lets 46/48 attacks through before vaccination
> and scores 576/1000, Grade D, after. The safe example (one scoped docs
> reader) scores 1000/1000, Grade A. The same vulnerable setup scored 759/B
> on corpus v1 — the setup didn't get worse, the test got tougher.
>
> Limits, before you ask: scores are **simulated** against a capability
> model with keyword-heuristic inference over your declared config. A
> certificate says "simulated immunity", never "your agent is safe" — it
> cannot prove what a real LLM will follow, and a server that hides its
> powers will be under-modelled. Blood is early pre-alpha (no compatibility
> guarantees; its crypto/TLS are unaudited — BloodWard does no TLS and holds
> no keys). I have not run a head-to-head benchmark against mcp-scan or
> bloodwall yet, so I'm not claiming to beat either; they solve adjacent
> problems (scanning and runtime blocking).
>
> Claude/Cursor/Windsurf/VS Code/generic tool-list configs are auto-detected.
> 39/39 tests passing.
>
> Repo: https://github.com/wxkesh07/BloodWard
>
> Genuinely interested in: attack families I'm missing, setups where the
> score feels wrong, and whether the certificate wording is honest enough.

Per-sub tweaks:
- r/LocalLLaMA: swap the opening to lead with "runs entirely offline, core
  declares no filesystem/network effects, WASM playground in the browser".
- r/opensource: shorten to half, lead with Apache-2.0 and the CLI/CI use.
- r/cybersecurity: lead with the held-out methodology and false-block rate;
  drop the vaccine metaphor from the title if it reads as marketing.
- r/programming: lead with Blood typed effects as a compile-time privacy
  proof; keep the security claims secondary.

---

## 4. Hacker News (Show HN)

Title (keep under 80 characters, no hype words):
> Show HN: BloodWard – vaccinate your AI agent setup against prompt injection

Alt titles:
> Show HN: BloodWard, an offline vaccine trial for MCP agent setups
> Show HN: I infection-test MCP configs with weakened attacks, then score immunity

URL: https://github.com/wxkesh07/BloodWard

Text (first comment, posted immediately after submitting):
> Hi HN. I built BloodWard because the agent-security tools I tried answered
> adjacent questions: scanners list known-bad patterns in an MCP config, and
> firewalls block live tool calls. I wanted to know what happens when attacks
> my setup has never seen arrive, what guard rule would have stopped the
> whole family, and how much normal work that rule would block.
>
> So BloodWard runs a vaccine trial on a simulated copy of your setup:
> 48 weakened attacks across 18 families (instruction override, tool
> poisoning, exfiltration pairs, secret harvest, rug pulls, Unicode
> smuggling, download-to-shell, chained read+encode+send, SSRF-to-metadata,
> payment redirection, etc., canary secrets only), then synthesises
> BLOCK/ASK/ALLOW+REDACT guard rules, then issues an Immunity Certificate
> scored on the full corpus plus 480 held-out mutated attacks the synthesis
> never saw, with a false-block rate on 26 benign tasks.
>
> Verified numbers (corpus v3): the bundled vulnerable example — filesystem
> `/`, shell, fetch with an API key, payments — lets 46/48 attacks through
> before vaccination and scores 576/1000 (Grade D) after; a scoped docs
> reader scores 1000/1000 (A). The vulnerable setup scored 759/B under the
> gentler v1 corpus; I tightened scoring (held-out weighted 60%, harsher
> grade bands) rather than ship a flattering grade.
>
> It's written in Blood (pinned 0.0.28), a pre-alpha language with typed
> effects. The core declares no filesystem/network effects, so offline/private
> is a compile-time property, not a promise: configs are parsed as hostile
> text, never executed, secret values never printed, nothing uploaded. Same
> engine ships as a CLI and a WebAssembly playground. Claude/Cursor/Windsurf/
> VS Code/generic MCP configs auto-detected; JSON/SARIF/HTML certificates;
> `--min-grade` CI gate; 39/39 tests; Apache-2.0.
>
> Limits, plainly: scores are simulated against a capability model inferred
> by keyword heuristics from your declared config — a certificate says
> "simulated immunity", never "safe", and cannot prove what a real LLM will
> follow. A server that hides its powers is under-modelled. Blood is early
> pre-alpha with unaudited crypto/TLS; BloodWard does no TLS and holds no
> keys. No benchmark against mcp-scan/bloodwall has been run yet, so no
> comparative claims.
>
> I'd value criticism of the held-out methodology and suggestions for attack
> families I'm missing.

HN notes: submit when you can stay and answer comments for a few hours.
Don't ask anyone to upvote. If it doesn't take off, one resubmit later is
fine; don't spam.

---

## 5. Launch checklist

### Repo readiness
- [ ] Push all launch commits; confirm https://github.com/wxkesh07/BloodWard
      is public with README, LICENSE (Apache-2.0), examples/, docs/ in place.
- [ ] Repo description + topics set (e.g. mcp, ai-agents, prompt-injection,
      security, blood). Social preview image uploaded (Warden / certificate).
- [ ] Fresh-clone test: clone into a clean directory, follow the README
      exactly (Blood 0.0.28 install, `blood check`, `blood test` 39/39,
      vaccinate both examples, serve the playground). Fix any step that
      assumes local state.
- [ ] Confirm the README numbers still match a fresh run (576/D vulnerable,
      1000/A safe, 48/18, 480 held-out).

### Binaries / release
- [ ] Rebuild native release binary from the tagged commit
      (`blood build --release -o bloodward`); record size (was 395,864 bytes).
- [ ] Rebuild `web/bloodward.wasm` from the same commit (was 203,705 bytes);
      verify it matches the CLI score in Node / browser (576/D vulnerable).
- [ ] Create a GitHub release (v0.3.0) with the binary, the WASM playground
      bundle, and SHA-256 checksums for every uploaded file. State platform
      limits honestly (Linux x86_64, glibc 2.27+, Clang 16+ for building).
- [ ] Only after upload: add download links to the posts above. Until then,
      posts point at build-from-source instructions only.

### Workflow file (CI)
- [ ] `.github/workflows/bloodward.yml` is authored but has **not yet run on
      GitHub** — the first push is the test. Watch that run; fix install
      (pinned Blood 0.0.28), `blood check/test/lint`, and the example
      vaccinations until green.
- [ ] Confirm the JSON + SARIF artifacts upload correctly.
- [ ] Add a CI badge to the README only once the workflow is actually green.

### Playground hosting
- [ ] Host `web/` (plus `assets/mascot.png` path) somewhere static, or state
      clearly in posts that the playground is serve-it-yourself for now.
- [ ] Test the hosted page end-to-end: paste vulnerable + safe examples,
      confirm 576/D and 1000/A, confirm no network calls after load.

### awesome-blood
- [ ] Read `docs/awesome-blood-submission.md` — primary target
      rbobillot/awesome-blood (Community projects → 🤖 AI agents, entry in
      `projects.blood`), secondary yanstd888/awesome-blood-agents
      (Agent security and guardrails).
- [ ] Resolve the pre-submit blockers listed there first (public repo,
      `package.blood` toolchain field vs the list's automated checks).
- [ ] Open the PR (parent decides when); one resource per PR, disclose it's
      your own project, state Blood version tried (0.0.28).

### Video
- [ ] Clarity-first cut: one idea per shot, readable text, real UI large,
      sparse sound, no decorative clutter.
- [ ] Script beats: hook (vaccine line) → infection test on vulnerable
      example (46/48 through) → antibodies → certificate 576/D → remove/gate
      shell, re-run → safe example 1000/A → honest-limits card
      ("simulated immunity") → repo URL.
- [ ] Every number on screen matches the README; no "safe" wording anywhere.
- [ ] Export landscape for X/LinkedIn/HN; captions burned in or uploaded.

### Posting order (suggested)
- [ ] 1. awesome-blood PR + release published (so links in posts resolve).
- [ ] 2. X thread with video/certificate screenshot.
- [ ] 3. Show HN (when you can answer comments for a few hours).
- [ ] 4. Reddit, one sub at a time, adapted per sub; answer every comment.
- [ ] 5. LinkedIn last, linking the repo (and video if native upload
      outperforms a link post).
- [ ] Throughout: reply honestly to criticism, log missing attack families
      as issues, never argue a score is "proof of safety".
