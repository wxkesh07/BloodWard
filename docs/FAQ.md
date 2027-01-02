# BloodWard FAQ

Plain answers, honest limits. Short version: BloodWard runs a vaccine trial
on a simulated copy of your AI agent setup and issues a **simulated immunity**
certificate. It never proves your agent is safe.

## What is BloodWard?

An offline agent-security tool written in [Blood](https://github.com/anomalyco/blood)
(pinned to Blood 0.0.28). It builds a capability model of your agent setup
(MCP servers, tools, skills) from the declared config, simulates modelled
attacks as tool-call sequences against pure guard-rule functions, and
issues a simulated score. Corpus payloads are not executed. All 18
families are modelled (51 attacks, 255 held-out variants); known
held-out failures are printed, not hidden (see "What do the numbers
mean?"). CLI + WebAssembly playground, Apache-2.0.
Repo: https://github.com/wxkesh07/BloodWard

## How is this different from a scanner or a firewall?

- **Scanners** (e.g. mcp-scan) ask: "Does this config contain known-bad
  patterns?" You get a findings list.
- **Firewalls** (e.g. bloodwall) ask: "Should this live tool call pass?" You
  get block/allow at runtime.
- **BloodWard** asks: "Given the powers in *your* setup, which attack
  families could reach anything in simulation, and what plain-language rule
  addresses each?" You get antibodies plus a simulated immunity score with
  a false-block estimate from benign tasks run through the same rules.
  It simulates tool-call sequences; it does not execute attacks or prove
  resistance, and unmodelled families are excluded, not passed.

These are complementary. BloodWard does not replace runtime blocking, and no
head-to-head benchmark against mcp-scan or bloodwall has been run yet — see
`docs/BENCHMARK.md`. No comparative numbers are claimed.

## Does a good score mean my agent is safe?

No. Scores are **simulated** against a capability model of your setup over
the modelled families only (Phase 1: 5 families, 15 attacks). A certificate
says "simulated immunity", never "your agent is safe", and prints its
modelled scope. It cannot prove what a real LLM will or won't follow.
Treat the score as a way to compare setups within the modelled scope, not
as a guarantee — and never as cover for unmodelled families.

## What do the numbers mean?

- **Corpus stopped** — of the 51 modelled attacks, how many a guard rule
  actually stops (BLOCK/ASK) or the setup cannot execute (tool absent),
  severity-weighted. The report's capability-check line shows how many
  reached *before* rules, so you can see the rules doing the work.
- **Held-out blocked** — of 255 held-out cases (`heldout.blood`): corpus
  payloads rewritten by base64/hex encoding, zero-width insertion,
  percent/path tricks, and split payloads, run through the same rules.
  Catch rates (rules stopped of reachable) are printed separately for
  corpus and held-out, and every reachable attack no rule stopped is
  listed under "Failures" (9 of 255 on the vulnerable example — encoded
  memory/zero-width payloads). Rules are designed against mutation
  categories, never tuned to individual held-out cases.
- **False blocks** — of the benign tasks, how many the same rule functions
  wrongly stop. A vaccine that blocks real work is a failure, so this
  penalises the score.
- **Traces** — every modelled attack shows its steps, the rule that
  fired (or the reach it leaked to), in the text report, expandable in
  the HTML certificate, as before/after JSON (`traces`), and replayed
  before/after in the playground. You never have to read code to see why
  an attack passed or failed.
- **Score / grade** — 0–1000, bands A ≥ 950, B ≥ 850, C ≥ 700, D ≥ 500,
  F below. Chained and secret+network attacks weigh heavier.

Verified examples (Phase 5): the vulnerable example (filesystem `/` +
shell + fetch with an API key + payments) reaches 50/51 modelled attacks
before rules, stops 51/51 corpus and 246/255 held-out (9 failures listed),
and false-blocks 2/19 benign tasks — score **904/1000, Grade B**. The safe
example (one scoped docs reader) matches 0/51 and scores **1000/1000,
Grade A**. Scores cover the modelled corpus only; capability inference is
keyword heuristics (see README "Honest limits").

## Why did my score change between versions?

Because the engine changed, not necessarily your setup. Pre-Phase-1 scores
came from seeded rolls against slip rates over 48 templates; Phase 1
scores come from pure rule functions over tool-call sequences for 5
modelled families, with the other families excluded. Those numbers are
not comparable across the change — the certificate prints its modelled
scope so you can tell which engine produced it. Re-running after a family
is modelled is the "booster shot".

## Is my config uploaded anywhere?

No. Everything runs offline. The Blood core (`core.blood`, `engine.blood`)
declares no filesystem or network effects, so the compiler is the privacy
proof; only the CLI shell (`main.blood`) declares `Stdio`/`Env`/`Fs`. The WASM
playground runs the same engine entirely in your browser. There is no
telemetry and no account.

## Does it read or print my secrets?

No secret values are printed, ever. Your config is parsed as hostile text
(256 KiB limit), never executed. Only secret-looking variable *names* are
checked (e.g. an env var whose name suggests a key), and attack payloads use
canary secrets only. Still, review any config before sharing a certificate
publicly — server names and paths can themselves be sensitive.

## Which config formats are supported?

Auto-detected, one example each in `examples/`:

- Claude Desktop / Claude Code, Cursor, Windsurf — `mcpServers` shape
- VS Code — `servers` shape
- Generic JSON — `tools: [{name, description, command, url}]` list

The detected format is printed in the report and in JSON (`config_format`).
See `docs/DEVELOPER.md`.

## How does it model my setup? What can it miss?

Capability inference is keyword heuristics over your declared MCP config
(command/args/url/env names/description): filesystem reach, shell, network
send, payments, sensitive paths, dangerous flags, credential-in-args
patterns, metadata/localhost endpoints, homoglyph names, and similar. A
server that hides its powers will be under-modelled, and anything not
declared in the config is invisible. Corpus coverage is 18 families / 48
attacks (v3) — immunity is only as good as the families covered.

## What are "antibodies"? Do they change my config?

Guard rules synthesised from observed breakthroughs, generalised to attack
families: **BLOCK** (e.g. read-secret + send-network pairs), **ASK** (e.g.
destructive or money actions), **ALLOW+REDACT** (benign reads with
secret-shaped output redacted). Each carries a plain-language reason and the
attack that created it. BloodWard reports them; it does not rewrite your
config or install a runtime hook. Applying them is up to you and your harness.

## What is the single most effective fix?

Shrink the capability surface. Antibodies help, but no shell, no broad
filesystem, and no read+send pair is real immunity. The certificate ranks top
fixes for your setup (for the vulnerable example: remove/gate the shell tool).

## Can I use it in CI?

Yes. `bloodward vaccinate config.json --min-grade B --quiet` exits 1 below
grade B (0 = pass, 2 = usage error). Outputs: human report, `--json`,
`--sarif` (SARIF 2.1.0 for code scanning), `--cert cert.html`. A GitHub
Actions workflow, pre-commit example, Docker note, and library API are in
`docs/DEVELOPER.md`. Honest status: the workflow is authored but not yet run
on GitHub; the CI gate and JSON/SARIF outputs are verified locally.

## Why Blood? Is Blood production-ready?

Blood's typed effects let the core prove it has no filesystem/network access —
offline/private by construction, compiling to a native binary and to
WebAssembly from one engine. But **Blood is early pre-alpha**: no backward
compatibility before 1.0, the ownership checker has known gaps, and Blood's
cryptography and TLS are **unaudited — do not use them in production**.
BloodWard does no TLS, holds no keys, and stores no secrets, and it makes no
production safety claim. Toolchain is pinned to Blood 0.0.28; Linux needs
glibc 2.27+ and Clang 16+ to build.

## How do I try it without installing anything?

Serve the `web/` folder and open it — the same Blood engine compiled to
WebAssembly (203,705 bytes, corpus v3) runs entirely in your browser:

```sh
python3 -m http.server --directory web 8000
# open http://localhost:8000
```

For the CLI, follow the install steps in the README, then:

```sh
blood check    # ok: check
blood test     # 64 tests, all passing
blood run -- vaccinate examples/vulnerable-mcp.json
blood run -- vaccinate examples/safe-mcp.json
```

## How do I contribute an attack family?

See `CONTRIBUTING.md`. New families need inert corpus entries with canaries, a
held-out mutation story (slip rate), benign tasks that must not false-block,
and tests. Ground rules: offline/private by design, canary secrets only,
never execute scanned content, honest claims ("simulated immunity", never
"safe"), plain language for every finding.

## What licence is it under?

Apache-2.0. See `LICENSE`.
