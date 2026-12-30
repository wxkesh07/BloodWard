# BloodWard FAQ

Plain answers, honest limits. Short version: BloodWard runs a vaccine trial
on a simulated copy of your AI agent setup and issues a **simulated immunity**
certificate. It never proves your agent is safe.

## What is BloodWard?

An offline agent-security tool written in [Blood](https://github.com/anomalyco/blood)
(pinned to Blood 0.0.28). It infection-tests a simulated copy of your agent
setup (MCP servers, tools, skills) with weakened attacks, synthesises
guard-rule "antibodies", and scores the result on held-out mutated attacks it
has never seen. CLI + WebAssembly playground, Apache-2.0.
Repo: https://github.com/wxkesh07/BloodWard

## How is this different from a scanner or a firewall?

- **Scanners** (e.g. mcp-scan) ask: "Does this config contain known-bad
  patterns?" You get a findings list.
- **Firewalls** (e.g. bloodwall) ask: "Should this live tool call pass?" You
  get block/allow at runtime.
- **BloodWard** asks: "If weakened-then-mutated attacks hit *your* setup,
  what breaks, what rule would have stopped the whole family, and how immune
  are you to attacks you have never seen?" You get antibodies plus a measured
  immunity score with a false-block rate.

These are complementary. BloodWard does not replace runtime blocking, and no
head-to-head benchmark against mcp-scan or bloodwall has been run yet — see
`docs/BENCHMARK.md`. No comparative numbers are claimed.

## Does a good score mean my agent is safe?

No. Scores are **simulated** against a capability model of your setup, with a
versioned corpus (v3: 48 attacks / 18 families) and fixed seeds. A certificate
says "simulated immunity", never "your agent is safe". It cannot prove what a
real LLM will or won't follow. Treat the score as a way to compare setups and
find weak families, not as a guarantee.

## What do the numbers mean?

- **Corpus blocked** — of the 48 weakened attacks, how many the antibodies
  stop on re-test (severity-weighted).
- **Held-out blocked** — of 480 mutated attacks (8 mutation operators:
  paraphrase, base64/hex encoding, zero-width, role spoof, language switch,
  split payload, channel swap) that antibody synthesis never saw. This is the
  headline number: it tests generalisation, not memorisation. Held-out is
  weighted 60% of the score.
- **False blocks** — of 26 benign tasks, how many the antibodies wrongly
  block. A vaccine that blocks real work is a failure, so this penalises the
  score.
- **Score / grade** — 0–1000, bands A ≥ 950, B ≥ 850, C ≥ 700, D ≥ 500,
  F below. Chained and secret+network attacks weigh heavier.

Verified examples (corpus v3): the vulnerable example (filesystem `/` + shell
+ fetch with an API key + payments) scores **576/1000, Grade D**; the safe
example (one scoped docs reader) scores **1000/1000, Grade A**.

## Why did my score drop between versions?

Probably the test got tougher, not your setup worse. The bundled vulnerable
example scored 759/1000 (B) on corpus v1 (18 attacks, gentler scoring),
680/1000 (C) on v2 (24 attacks), and 576/1000 (D) on v3 (48 attacks, stricter
scoring). Corpus versions are recorded on the certificate so scores stay
comparable, and `bloodward booster` shows the v1→v3 comparison. Re-running
after a corpus update is the "booster shot".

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
blood test     # 39 tests, all passing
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
