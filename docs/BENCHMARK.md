# Benchmark note (honest status)

No head-to-head benchmark against mcp-scan or bloodwall has been run yet, so
no comparative numbers are claimed anywhere in this repo.

Measured for BloodWard itself on 2026-12-30 (Blood 0.0.28, Linux x86_64):

- `blood check`: ok. `blood test`: 19/19 passing.
- Native release binary: 328,328 bytes; `vaccinate` on the vulnerable
  example completes in ~1 ms.
- WebAssembly engine: 155,512 bytes; verified in Node, output identical to
  the CLI booster result for the same config (680/1000, Grade C).
- Example scores: vulnerable config 759/1000 (B) on corpus v1, 680/1000 (C)
  on corpus v2; safe config 1000/1000 (A).

Planned comparison (same corpus, same configs, published method): detection
coverage and false positives vs mcp-scan and bloodwall, plus what they do not
measure — held-out mutated-attack immunity and false-block rate. Until that
runs, treat any "better than" claim as unproven.
