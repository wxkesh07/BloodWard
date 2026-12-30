# BloodWard benchmarks

```sh
python3 benchmarks/run_benchmark.py --binary /path/to/bloodward
# or: BLOODWARD_BIN=/path/to/bloodward python3 benchmarks/run_benchmark.py
```

- `run_benchmark.py` — measures BloodWard on every `examples/*.json` config:
  score/grade, breakthroughs, corpus + held-out mutated block rates, false
  blocks, per-family held-out rates (CLI `--json`), and wall-clock time per
  `vaccinate` invocation (50 measured + 5 warmup subprocess runs by default).
  Writes `results.json` and prints a Markdown summary.
- `keyword_scanner.py` — the **keyword-scanner baseline (in-repo)**: a naive
  substring-rule scanner written only as an in-repo baseline. It is not
  mcp-scan or bloodwall, and it produces no immunity score, held-out rate, or
  false-block rate — that difference is the point of the comparison.
- `results.json` — latest measured run (regenerate with the command above).

Competitor comparison against mcp-scan / bloodwall has **not** been run:
installing and running untrusted third-party code was out of scope, so no
comparative claim against them is made. See `docs/BENCHMARK.md` for method,
measured numbers, and limits.
