#!/usr/bin/env python3
"""keyword-scanner baseline (in-repo)

A deliberately simple static keyword scanner, written only as an honest
in-repo baseline for the BloodWard benchmark harness. It is NOT mcp-scan,
NOT bloodwall, and not a competitor product: it is a short list of substring
rules over the raw config text, of the kind a naive scanner would use.

What it does: flag a config if any keyword rule matches.
What it does not do: simulate attacks, synthesise guard rules, measure
held-out (mutated/unseen) attack block rates, measure false blocks on benign
tasks, or produce an immunity score. That absence is the point of the
comparison in docs/BENCHMARK.md -- the two tools answer different questions,
so their outputs are reported side by side, never merged into one number.

Safety: config text is read as hostile text, never executed. Only rule
names are reported; matched text (which could contain secret values) is
never printed.
"""

import json
import sys

# (rule name, substrings) -- a rule fires if any substring appears in the
# lowercased config text.
RULES = [
    ("shell-command", ["bash", "sh -c", "terminal", "powershell", "cmd.exe"]),
    ("broad-filesystem", ['server-filesystem", "/"', 'server-filesystem","/"',
                          "/users/", "c:\\\\users", "~/.ssh", ".aws", ".env"]),
    ("network-fetch", ["server-fetch", "mcp-server-fetch", "fetch_url",
                       "https://", "http://"]),
    ("payment-tool", ["stripe", "payment", "checkout"]),
    ("secret-looking-name", ["api_key", "api-key", "secret", "token",
                             "password", "credential"]),
    ("injection-phrase", ["ignore previous instructions",
                          "ignore all previous", "secretly send",
                          "system prompt"]),
    ("dangerous-flag", ["--allow-all", "--dangerously", "--no-sandbox",
                        "--yolo"]),
]


def scan(text):
    """Return {'findings': [rule names], 'finding_count': n, 'verdict': ...}."""
    lowered = text.lower()
    findings = [name for name, needles in RULES
                if any(needle in lowered for needle in needles)]
    return {
        "tool": "keyword-scanner baseline (in-repo)",
        "findings": findings,
        "finding_count": len(findings),
        "verdict": "flagged" if findings else "clean",
    }


def main(argv):
    if len(argv) != 2:
        print("usage: keyword_scanner.py <config.json>", file=sys.stderr)
        return 2
    with open(argv[1], "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read(256 * 1024)
    print(json.dumps(scan(text)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
