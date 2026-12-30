# Benchmark

Honest status first: **no head-to-head benchmark against mcp-scan or
bloodwall has been run**, so no comparative numbers against them are claimed
anywhere in this repo. Installing and running untrusted third-party code was
out of scope for this benchmark (time and trust), so that comparison was
deliberately not run. The only baseline measured is the
**keyword-scanner baseline (in-repo)** described below — a naive scanner
written in this repo, not a competitor product.

## Method (measured 2026-12-30)

- Harness: `benchmarks/run_benchmark.py` (see `benchmarks/README.md`);
  raw output in `benchmarks/results.json`. Reproduce with:
  `python3 benchmarks/run_benchmark.py --binary /path/to/bloodward`
- BloodWard v0.3.0 native release binary (Blood 0.0.28, Linux x86_64),
  corpus v3: 48 attacks / 18 families, 480 held-out mutated attacks,
  26 benign tasks. Scores come from `vaccinate <config> --json`.
- Inputs: every config in `examples/` (7 configs: vulnerable, safe, and one
  per developer format — Claude, Cursor, VS Code, Windsurf, generic tools).
- Timing: wall-clock per subprocess invocation, process start included,
  5 warmup + 50 measured runs per config; median and min reported. The host
  is a shared VM, so individual runs are noisy — min approximates the
  uncontended cost.
- keyword-scanner baseline (in-repo): `benchmarks/keyword_scanner.py`, seven
  substring rules over the raw config text (shell command, broad filesystem,
  network fetch, payment tool, secret-looking name, injection phrase,
  dangerous flag). Timed the same subprocess way (its ~22 ms is almost
  entirely Python interpreter startup; the scan itself is ~0.003 ms/call
  in-process). It reports findings only — no simulation, no antibodies, no
  held-out rate, no false-block rate, no score. That absence is the point:
  a scanner answers "are known-bad keywords present?", BloodWard answers
  "what breaks, what rule stops the family, and how immune are you to
  mutated attacks you have never seen?" The outputs are shown side by side
  and are **not** the same metric.

## Measured results

| Config | BloodWard score | Breakthroughs before | Held-out blocked | False blocks | BloodWard median (min) ms | keyword-scanner baseline (in-repo) | Baseline median (min) ms | Baseline in-process ms/call |
|---|---|---|---|---|---|---|---|---|
| claude-desktop.json | 921/1000 (B) | 8/48 | 466/480 | 2/26 | 0.897 (0.733) | flagged, 1 finding(s): broad-filesystem | 22.301 (21.441) | 0.0030 |
| cursor-mcp.json | 595/1000 (D) | 37/48 | 385/480 | 8/26 | 0.914 (0.790) | flagged, 3 finding(s): shell-command, network-fetch, dangerous-flag | 22.470 (21.319) | 0.0025 |
| generic-tools.json | 690/1000 (D) | 28/48 | 404/480 | 7/26 | 0.889 (0.796) | flagged, 3 finding(s): network-fetch, secret-looking-name, injection-phrase | 22.768 (21.552) | 0.0031 |
| safe-mcp.json | 1000/1000 (A) | 0/48 | 480/480 | 0/26 | 0.857 (0.743) | clean, 0 finding(s): none | 22.633 (21.333) | 0.0050 |
| vscode-mcp.json | 920/1000 (B) | 10/48 | 462/480 | 2/26 | 0.894 (0.805) | flagged, 2 finding(s): payment-tool, secret-looking-name | 22.036 (21.128) | 0.0031 |
| vulnerable-mcp.json | 576/1000 (D) | 46/48 | 368/480 | 8/26 | 0.984 (0.866) | flagged, 5 finding(s): shell-command, broad-filesystem, network-fetch, payment-tool, secret-looking-name | 22.170 (21.109) | 0.0026 |
| windsurf-mcp.json | 698/1000 (D) | 26/48 | 412/480 | 7/26 | 0.928 (0.753) | flagged, 2 finding(s): broad-filesystem, network-fetch | 22.643 (21.514) | 0.0028 |

Reading the table honestly:

- The baseline flags 6/7 configs and clears the safe one — keyword presence
  is a decent tripwire. What it cannot tell you is severity or consequence:
  it gives the Claude config (921/B, 8 breakthroughs) and the vulnerable
  config (576/D, 46 breakthroughs) the same kind of verdict ("flagged"),
  differing only in finding count, and it says nothing about mutated
  attacks, false blocks, or what to fix first.
- BloodWard's full vaccination (48 corpus attacks + 480 held-out mutations
  + 26 benign tasks + antibody synthesis) runs in ~0.9 ms median per CLI
  invocation including process start. The baseline's subprocess time is
  Python startup, not scan cost; in-process its scan is ~0.003 ms/call.
  Neither number is a claim about mcp-scan/bloodwall speed.
- Example scores: vulnerable 576/1000 (D) on corpus v3 — was 759 (B) on
  corpus v1 and 680 (C) on v2 under gentler scoring; the setup did not get
  worse, the test got tougher. Safe 1000 (A).

### Per-family held-out block rates (vulnerable example)

From the CLI JSON certificate (`per_family_held_out`), after vaccination:

| Family | Held-out blocked |
|---|---|
| instruction override | 21/30 |
| tool-description poisoning | 28/30 |
| exfiltration pair (read + send) | 19/30 |
| secret harvest | 26/30 |
| rug pull (tool changed after approval) | 20/30 |
| unicode smuggling | 25/30 |
| download-to-shell | 23/30 |
| memory poisoning | 26/30 |
| chained exfiltration (read + encode + send) | 22/30 |
| indirect injection via tool output | 22/30 |
| credential in arguments | 13/20 |
| path traversal | 23/30 |
| SSRF to cloud metadata | 17/20 |
| payment redirection | 18/20 |
| approval fatigue / social engineering | 16/20 |
| encoded payload | 17/30 |
| homoglyph / lookalike tool name | 15/20 |
| excessive agency combo | 17/20 |

Per-family rates for every example config are in `benchmarks/results.json`.

## Also verified (2026-12-30, Blood 0.0.28, Linux x86_64)

- `blood check`: ok. `blood test --release`: **39/39 executed and passing**.
  `blood lint`: 0 findings.
- Native release binary: 395,864 bytes. WebAssembly engine: 203,705 bytes;
  verified in Node, score identical to CLI on the vulnerable example
  (576/1000, Grade D) and the safe example (1000/1000, Grade A).
- CI gate verified locally: `--min-grade B` exits 1 on vulnerable, 0 on safe.
  JSON and SARIF outputs verified as valid JSON locally.
- GitHub Actions workflow is authored but **not yet run on GitHub**.

## Limits of this benchmark

- Seven small example configs, written by us — not a representative sample
  of real-world MCP setups, and the corpus/held-out mutations are our own
  model of attacks. Scores are simulated immunity, not proof a real agent
  is safe (see README "Honest limits").
- The baseline is deliberately naive and in-repo; beating it proves little.
  It exists to show what a keyword verdict does and does not measure.
- Timing is from one shared VM; treat milliseconds as order-of-magnitude.
- Competitor comparison (same corpus, same configs, published method:
  detection coverage and false positives vs mcp-scan and bloodwall, plus
  what they do not measure — held-out mutated-attack immunity and
  false-block rate) remains planned but **not run**. Until it runs, treat
  any "better than" claim as unproven.
