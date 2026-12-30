# BloodWard for developers

Verified locally 2026-12-30 with Blood 0.0.28 unless marked otherwise.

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
bloodward vaccinate <config> [--json] [--sarif] [--cert cert.html] [--min-grade B] [--quiet]
bloodward booster <config> [same flags]   # v3 corpus + v1 comparison line
bloodward demo
bloodward --help | --version
```

Exit codes: `0` ok / min grade met · `1` below `--min-grade` (CI gate) ·
`2` usage error or oversized config. Verified: vulnerable example with
`--min-grade B` exits 1; safe example exits 0.

## CI (GitHub Actions)

`.github/workflows/bloodward.yml` installs pinned Blood 0.0.28, runs
check/test/lint, vaccinates examples, uploads JSON + SARIF artifacts.
**Honest status: authored but not yet run on GitHub** — first push tests it.
For code scanning, upload `bloodward.sarif` with
`github/codeql-action/upload-sarif` in your own workflow (SARIF 2.1.0 output
is verified locally as valid JSON with finding + weak-family results).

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

No published image. Local build only (documented, not verified as an image):

```dockerfile
FROM debian:bookworm-slim
# install Blood 0.0.28 + clang, copy this repo, then:
# CMD ["blood", "run", "--", "vaccinate", "/config/mcp.json", "--min-grade", "B"]
```

## Library / embedding

`core.blood` + `engine.blood` are effect-free (no Fs/Net/Clock/Env):
`parse_config(text) -> Setup`, `vaccinate_setup(setup, 3) -> Vaccination`,
`report_text/report_json/report_sarif/certificate_html(setup, v) -> str`.
Only `main.blood` declares effects. The WASM export
(`bloodward_vaccinate`, `bloodward_version`) is the same engine for browsers.

## Outputs

Human report (weakest families, ranked top fixes, per-family held-out
rates), JSON certificate, HTML certificate card, SARIF 2.1.0.
All say "simulated immunity" — never proof a real agent is safe.
