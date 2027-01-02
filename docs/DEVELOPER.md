# BloodWard for developers

Verified locally 2026-12-31 with Blood 0.0.28 unless marked otherwise.

## Config formats (auto-detected, examples/ has one each)

| Tool | File | Shape | Example |
|---|---|---|---|
| Claude Desktop / Claude Code | `claude_desktop_config.json`, `.mcp.json` | `mcpServers` | `examples/claude-desktop.json` |
| Cursor | `.cursor/mcp.json` | `mcpServers` | `examples/cursor-mcp.json` |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` | `mcpServers` (+ `url` servers) | `examples/windsurf-mcp.json` |
| VS Code | `.vscode/mcp.json` | `servers` | `examples/vscode-mcp.json` |
| Generic | any JSON tool list | `tools: [{name, description, command, url}]` | `examples/generic-tools.json` |

The detected format is printed in the report and in JSON (`config_format`).

## CLI

```sh
bloodward vaccinate <config> [--json] [--sarif] [--cert cert.html] [--min-grade A|B|C|D|F] [--quiet]
bloodward booster <config> [same flags]   # alias of vaccinate in 0.4.0
bloodward guard          # Claude Code PreToolUse hook (JSON on stdin) — see docs/GUARD.md
bloodward install [--settings <path>] [--command <cmd>]   # shows diff, asks, backs up
bloodward uninstall [--settings <path>]                    # restores BloodWard backup
bloodward demo
bloodward --help | --version
```

Exit codes: `0` ok / min grade met · `1` below `--min-grade` (CI gate) ·
`2` usage error, oversized config, or unparseable/unmodelled config.
Verified: vulnerable example with `--min-grade B` exits 0 (904/B);
`--min-grade A` exits 1; invalid `--min-grade` exits 2; unparseable config
reports UNKNOWN and exits 2; safe example exits 0.

## CI (GitHub Actions)

`.github/workflows/bloodward.yml` installs pinned Blood 0.0.28, runs
check/test/lint, vaccinates examples, runs a guard smoke test, generates
JSON/SARIF certificates, uploads artifacts, and uploads SARIF to code
scanning on push (`security-events: write`). **Honest status: authored but
not yet run on GitHub** — first push tests it. SARIF 2.1.0 output is
verified locally as valid JSON with finding + weak-family results.

## Pre-commit

```yaml
# .pre-commit-config.yaml (local hook example; not a published hook repo)
repos:
  - repo: local
    hooks:
      - id: bloodward
        name: BloodWard immunity gate
        entry: blood run -- vaccinate .mcp.json --min-grade B --quiet
        language: system
        pass_filenames: false
```

## Docker

No published image. A local build is verified (Blood 0.0.28, Debian
trixie-slim with Clang 19 — bookworm ships Clang 14, which Blood rejects):

```sh
docker build -t bloodward:0.4.0 .
docker run --rm -v "$PWD/examples:/examples:ro" bloodward:0.4.0 vaccinate /examples/safe-mcp.json --quiet
# -> BloodWard 1000/1000 Grade A (simulated immunity, corpus v4) PASS
```

## Library / embedding

`core.blood` + `engine.blood` + `heldout.blood` + `benign.blood` are
effect-free (no Fs/Net/Clock/Env): `parse_config(text) -> Setup`,
`vaccinate_setup(setup, 4) -> Vaccination`,
`report_text/report_json/report_sarif/certificate_html(setup, v) -> str`,
`guard_decision(tool, args) -> (Decision, rule family)`.
Only `main.blood` declares effects. The WASM export
(`bloodward_vaccinate`, `bloodward_version`) is the same engine for browsers.

## Outputs

Human report (per-attack traces with the rule that fired, weakest
families, ranked top fixes, failures list), JSON certificate (traces,
catch rates, failures), HTML certificate card (expandable traces),
SARIF 2.1.0.
All say "simulated immunity" — never proof a real agent is safe.
