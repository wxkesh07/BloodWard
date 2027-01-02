# BloodWard v0.4.0 — release notes (prepared locally, publish pending)

Provable guard-rule engine: attacks are tool-call sequences, rules are
pure functions, blocked means a rule stopped the sequence. Scores are
**not comparable** with 0.3.0 (seeded slip-rate rolls).

## Verified numbers (2026-12-31, Blood 0.0.28)

- `blood check` ok · `blood test` **64/64 passing** · `blood lint` 0 findings
- Vulnerable example: **904/1000 Grade B** — 50/51 corpus reached before
  rules; corpus stopped 51/51; held-out stopped 246/255 (9 failures listed:
  encoded memory-poisoning + zero-width variants); false blocks 2/19.
- Safe example: **1000/1000 Grade A** (0/51 reached).
- WASM verified in Node: 100 consecutive runs stable, CLI JSON deep-equal
  to WASM JSON (including traces).

## Artifacts (built and verified locally in `dist/`)

| File | Bytes | SHA-256 |
|---|---|---|
| `bloodward-0.4.0-linux-x86_64` | 584,800 | `692bbb0bf7a82c6aa7191fae2419659bf0442e0446e217fa04e8b9af1cdebc22` |
| `bloodward-0.4.0.wasm` | 312,787 | `8be2ef9b5a7a53bca28faae417afaf5157dc46cb818311a1b396ab8ddf4dc10e` |
| Docker image `bloodward:0.4.0` | — | built from `Dockerfile` (debian:trixie-slim, Clang 19) |

Checksums are also in `dist/SHA256SUMS` as produced by `sha256sum`.

**Not built here (blocked, with evidence):**
- Windows x64: `blood build --target x86_64-pc-windows-msvc` fails at link
  (`kernel32.lib` / `synchronization.lib` / `bcrypt.lib` not found) — needs
  Windows SDK + MSVC libraries (or a Windows CI runner).
- macOS arm64: `blood build --target aarch64-apple-darwin` fails at link
  (host `ld.bfd` has no Mach-O emulation) — needs macOS SDK / CI runner.
- GitHub Release + CI run: pending push with credentials. The workflow
  (`.github/workflows/bloodward.yml`) now includes the corrected CI gate,
  a guard smoke test, and SARIF generation/upload on push.

## Install

Linux x86_64:

```sh
curl -fsSLO https://github.com/wxkesh07/BloodWard/releases/download/v0.4.0/bloodward-0.4.0-linux-x86_64
chmod +x bloodward-0.4.0-linux-x86_64
./bloodward-0.4.0-linux-x86_64 vaccinate examples/vulnerable-mcp.json --quiet
```

Docker (from a checkout):

```sh
docker build -t bloodward:0.4.0 .
docker run --rm -v "$PWD/examples:/examples:ro" bloodward:0.4.0 vaccinate /examples/safe-mcp.json --quiet
```

Playground (from a checkout, after building the WASM as in README):

```sh
blood build --release --target wasm32-unknown-unknown --emit cdylib -o web/bloodward.wasm
python3 -m http.server --directory web 8000
```

Guard hook: `bloodward install` (see `docs/GUARD.md`).

## Known limits

- Scores are simulations over an inferred capability model (keyword
  heuristics). Held-out failures exist and are listed per certificate.
- Live guard is stateless (single-call history rules cannot fire across
  calls) and matcher-scoped. Real Claude Code session verification is
  pending a logged-in CLI (protocol-level tests pass; see GUARD.md).
- Blood is pre-alpha; crypto/TLS unaudited. BloodWard does no TLS and
  holds no secrets.
