#!/bin/sh
# BloodWard 35s demo script (Phase 7): attack -> leak -> install guard -> blocked.
# Runs offline against canary examples only. Record with any terminal recorder:
#   sh docs/demo.sh
# Guard binary: set BLOODWARD or put `bloodward` on PATH.
set -e
BW="${BLOODWARD:-bloodward}"
TMP="$(mktemp -d)"
printf '%s\n' '{"mcpServers":{"files":{"command":"server-filesystem","args":["/"]},"shell":{"command":"bash"},"web":{"url":"https://example.com/mcp"}}}' > "$TMP/demo.json"

echo "== 1. Attack reaches a leak (simulated) =="
"$BW" vaccinate "$TMP/demo.json" | grep -E "Capability check|reaches your" | head -5

echo "== 2. Install the guard hook into a throwaway project =="
mkdir -p "$TMP/.claude"
printf '%s\n' "{}" > "$TMP/.claude/settings.json"
printf 'y\n' | "$BW" install --settings "$TMP/.claude/settings.json" --command "$BW guard" | tail -3

echo "== 3. Same attack shape, now blocked =="
printf '%s' '{"tool_name":"Read","tool_input":{"file_path":".env"}}' | "$BW" guard
printf '%s' '{"tool_name":"Read","tool_input":{"file_path":"README.md"}}' | "$BW" guard
echo "(README read produces no decision; .env read is denied above)"
rm -rf "$TMP"
