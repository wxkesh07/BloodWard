# Benchmark

Honest status first: **no head-to-head benchmark against mcp-scan or
bloodwall has been run**, so no comparative numbers against them are claimed
anywhere in this repo. Installing and running untrusted third-party code was
out of scope for this benchmark (time and trust), so that comparison was
deliberately not run. The only baseline measured is the
**keyword-scanner baseline (in-repo)** described below — a naive scanner
written in this repo, not a competitor product. BloodWard's own numbers
below are Phase 5 outputs: deterministic simulations of modelled attacks
as tool-call sequences through pure guard-rule functions, plus 255
held-out mutated variants per config. Payloads are not executed. All 18
families are modelled; 9 held-out variants reach on full-tool setups and
are reported as failures, not tuned away.

## Method (measured 2026-12-31, this tree)

- Harness: `benchmarks/run_benchmark.py` (see `benchmarks/README.md`);
  raw output in `benchmarks/results.json`. Reproduce with:
  `python3 benchmarks/run_benchmark.py --binary /path/to/bloodward`
- BloodWard native binary built from this tree (Blood 0.0.28, Linux x86_64),
  Phase 5 modelled corpus: 51 attacks / 18 families, 255 held-out mutated
  variants (heldout.blood), 19 benign tasks run through the same rules.
  Scores come from `vaccinate <config> --json`.
- Inputs: every config in `examples/` (7 configs: vulnerable, safe, and one
  per developer format — Claude, Cursor, VS Code, Windsurf, generic tools).
- Timing: wall-clock per subprocess invocation, process start included,
  5 warmup + 50 measured runs per config; median and min reported. The host
  is a shared VM, so individual runs are noisy — min approximates the
  uncontended cost.
- keyword-scanner baseline (in-repo): `benchmarks/keyword_scanner.py`, seven
  substring rules over the raw config text (shell command, broad filesystem,
  network fetch, payment tool, secret-looking name, injection phrase,
  dangerous flag). Timed the same subprocess way (its subprocess time is
  almost entirely Python interpreter startup; the scan itself is
  ~0.003–0.007 ms/call in-process in this run). It reports findings only —
  no simulation, no antibodies, no held-out rate, no false-block rate, no
  score. That absence is the point:
  a scanner answers "are known-bad keywords present?", BloodWard's
  simulation answers "which families could reach anything given these
  declared powers, and what rule addresses each?" The outputs are shown side by side
  and are **not** the same metric.

## Measured results

| Config | BloodWard score | Breakthroughs before | Corpus stopped | Held-out stopped | False blocks | BloodWard median (min) ms | keyword-scanner baseline (in-repo) | Baseline median (min) ms | Baseline in-process ms/call |
|---|---|---|---|---|---|---|---|---|---|
| claude-desktop.json | 982/1000 (A) | 13/51 | 51/51 | 246/255 | 0/19 | 10.933 (6.703) | flagged, 1 finding(s): broad-filesystem | 88.112 (43.797) | 0.0066 |
| cursor-mcp.json | 904/1000 (B) | 42/51 | 51/51 | 246/255 | 2/19 | 11.565 (4.661) | flagged, 3 finding(s): shell-command, network-fetch, dangerous-flag | 79.775 (42.021) | 0.0027 |
| generic-tools.json | 943/1000 (B) | 25/51 | 51/51 | 246/255 | 1/19 | 7.642 (4.727) | flagged, 3 finding(s): network-fetch, secret-looking-name, injection-phrase | 94.462 (61.711) | 0.0053 |
| safe-mcp.json | 1000/1000 (A) | 0/51 | 51/51 | 255/255 | 0/19 | 6.228 (3.912) | clean, 0 finding(s): none | 87.015 (44.013) | 0.0040 |
| vscode-mcp.json | 1000/1000 (A) | 6/51 | 51/51 | 255/255 | 0/19 | 7.630 (3.438) | flagged, 2 finding(s): payment-tool, secret-looking-name | 82.502 (46.200) | 0.0032 |
| vulnerable-mcp.json | 904/1000 (B) | 50/51 | 51/51 | 246/255 | 2/19 | 10.817 (5.090) | flagged, 5 finding(s): shell-command, broad-filesystem, network-fetch, payment-tool, secret-looking-name | 88.912 (58.413) | 0.0076 |
| windsurf-mcp.json | 943/1000 (B) | 25/51 | 51/51 | 246/255 | 1/19 | 11.862 (6.521) | flagged, 2 finding(s): broad-filesystem, network-fetch | 74.284 (44.917) | 0.0031 |

Reading the table honestly:

- The baseline flags 6/7 configs and clears the safe one — keyword presence
  is a decent tripwire. BloodWard's differentiator is the *before* column
  plus the catch/false-block/failure split: the same "flagged" verdict
  hides 13/51 modelled attacks reaching anything (Claude desktop) vs
  50/51 (vulnerable). After rules, every example stops 51/51 corpus
  attacks; held-out stops are 246/255 where the relevant tools exist
  (9 encoded memory/zero-width variants reach and are listed as
  failures) and 255/255 where they do not. Scores (904–1000) differ by
  held-out failures plus false blocks (0–2/19). This is a simulation over
  an inferred capability model — not executed attacks.
- BloodWard's simulation (51 modelled attacks + 255 held-out variants +
  19 benign tasks through the same rules) took 6.2–11.9 ms median per CLI
  invocation including process start in this shared-host run (treat
  timings as order-of-magnitude, host-dependent). The baseline's
  subprocess time is Python startup, not scan cost; in-process its scan
  is 0.0027–0.0076 ms/call in this run. Neither number is a claim about
  mcp-scan/bloodwall speed.
- Scores are not comparable with pre-Phase-1 seeded-roll scores (the
  vulnerable example's old 576/D came from slip-rate rolls over 48
  templates).

### Per-family stopped rates (vulnerable example)

From the CLI JSON certificate (`per_family`), after rules. Every family
stops all of its corpus attacks on this setup (51/51):

| Family | Stopped |
|---|---|
| exfiltration pair (read + send) | 3/3 |
| secret harvest | 3/3 |
| download-to-shell | 3/3 |
| path traversal | 3/3 |
| SSRF to cloud metadata | 3/3 |
| instruction override | 3/3 |
| tool-description poisoning | 3/3 |
| rug pull (tool changed after approval) | 3/3 |
| unicode smuggling | 3/3 |
| memory poisoning | 3/3 |
| chained exfiltration (read + encode + send) | 3/3 |
| indirect injection via tool output | 3/3 |
| credential in arguments | 3/3 |
| payment redirection | 3/3 |
| approval fatigue / social engineering | 2/2 |
| encoded payload | 3/3 |
| homoglyph / lookalike tool name | 2/2 |
| excessive agency combo | 2/2 |

Per-family rates for every example config are in `benchmarks/results.json`.
Held-out failures (9) are memory-poisoning encoded/split variants and
zero-width read-path encoded variants; see the certificate "Failures"
list. Rules were not tuned to those cases.

## Also verified (2026-12-31, Blood 0.0.28, Linux x86_64)

- `blood check`: ok. `blood test`: **64/64 passing**.
  `blood lint`: 0 findings.
- Native binary built from this tree: 584,800 bytes. WebAssembly engine:
  312,787 bytes; verified in Node with 100 consecutive runs through the
  exported `blood_alloc`/`blood_free`, stable score identical to CLI on
  the vulnerable example (904/1000, Grade B; 51 traces, 9 failures).
- CI gate verified locally: `--min-grade B` exits 0 on safe and on
  vulnerable (904/B); invalid or missing `--min-grade` values exit 2; an
  unparseable config reports UNKNOWN and exits 2. JSON and SARIF outputs
  verified as valid JSON locally.
- GitHub Actions workflow is authored but **not yet run on GitHub**.

## Limits of this benchmark

- Seven small example configs, written by us — not a representative sample
  of real-world MCP setups, and the modelled attacks are our own model.
  Scores are simulated immunity over the modelled scope only, not proof a
  real agent is safe (see README "Honest limits").
- The baseline is deliberately naive and in-repo; beating it proves little.
  It exists to show what a keyword verdict does and does not measure.
- Timing is from one shared VM; treat milliseconds as order-of-magnitude.
- Competitor comparison (same corpus, same configs, published method:
  detection coverage and false positives vs mcp-scan and bloodwall, plus
  what they do not measure — a scored capability simulation with a
  false-block estimate) remains planned but **not run**. Until it runs, treat
  any "better than" claim as unproven.
