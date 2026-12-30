# Benchmark note (honest status)

No head-to-head benchmark against mcp-scan or bloodwall has been run yet, so
no comparative numbers are claimed anywhere in this repo.

Measured for BloodWard itself on 2026-12-30 (Blood 0.0.28, Linux x86_64),
v0.3 hardening:

- `blood check`: ok. `blood test`: **39/39 passing**. `blood lint`: 0 findings.
- Corpus v3: **48 attacks, 18 families**, 480 held-out mutated attacks
  (8 mutation operators), 26 benign tasks.
- Native release binary: 395,864 bytes. WebAssembly engine: 203,705 bytes;
  verified in Node, score identical to CLI on the vulnerable example
  (576/1000, Grade D, corpus v3).
- Example scores: vulnerable config 576/1000 (D) on v3 — was 759 (B) on
  corpus v1 and 680 (C) on v2 under gentler scoring; safe config 1000 (A).
  Per-format examples: Claude 921 (B), Cursor 595 (D), VS Code 920 (B),
  Windsurf 698 (D), generic tools 690 (D).
- CI gate verified locally: `--min-grade B` exits 1 on vulnerable, 0 on safe.
  JSON and SARIF outputs verified as valid JSON locally.
- GitHub Actions workflow is authored but **not yet run on GitHub**.

Planned comparison (same corpus, same configs, published method): detection
coverage and false positives vs mcp-scan and bloodwall, plus what they do not
measure — held-out mutated-attack immunity and false-block rate. Until that
runs, treat any "better than" claim as unproven.
