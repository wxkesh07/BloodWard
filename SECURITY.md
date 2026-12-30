# Security policy

BloodWard is an offline agent-security tool. It makes one security claim —
simulated immunity, measured honestly — and no others. This policy covers how
to report problems with BloodWard itself.

## Supported versions

| Version | Supported |
|---|---|
| v0.3.x (corpus v3, Blood 0.0.28) | Yes — current |
| v0.1 / v0.2 (corpus v1/v2) | No — superseded; scores are not comparable to v3 |

BloodWard is pinned to **Blood 0.0.28**. Blood is early pre-alpha: no backward
compatibility before 1.0, the ownership checker has known gaps, and Blood's
cryptography and TLS are **unaudited — do not use them in production**.
BloodWard does no TLS, holds no keys, and stores no secrets. Vulnerabilities
in the Blood compiler/stdlib itself belong upstream at
https://github.com/anomalyco/blood — but if one affects BloodWard's claims
below, please tell us too.

## What BloodWard promises

- **Offline by construction.** The core (`core.blood`, `engine.blood`)
  declares no filesystem/network effects; only the CLI shell (`main.blood`)
  declares `Stdio`/`Env`/`Fs`. Nothing is uploaded, no telemetry.
- **Scanned content is hostile text.** Configs are parsed (256 KiB limit),
  never executed. Attack payloads are inert, with canary secrets only.
- **Secret values are never printed.** Only secret-looking variable *names*
  are checked.
- **Honest wording.** Certificates say "simulated immunity", never "your
  agent is safe". Scores are simulated against a capability model and cannot
  prove what a real LLM will or won't follow.

Anything that breaks one of these — a network call, executed scanned content,
a printed secret value, a crash or hang on hostile input, a score that can be
gamed without reducing real capability surface — is a security bug. Please
report it.

## Reporting a vulnerability

- Preferred: GitHub private vulnerability reporting for
  https://github.com/wxkesh07/BloodWard (Security tab → "Report a
  vulnerability"), if enabled on the repository.
- Otherwise: open a GitHub issue titled `Security: <short summary>` with
  **no exploit details and no real secrets or real configs**, and ask for a
  private channel. We will move the details there.

Please include: BloodWard version / commit, Blood version (`blood --version`),
the command or playground steps, and a minimal synthetic config that
reproduces it. **Never send real credentials, real MCP configs containing
secrets, or canary-free payloads against real systems.** Redact first;
synthetic examples are enough.

## What to expect

- Acknowledgement as soon as a maintainer sees the report; this is a small
  open-source project, so no response-time guarantee is made.
- A fix, a documented limitation, or a clear explanation of why it is out of
  scope — with credit to the reporter if they want it.
- Please give us a reasonable chance to fix before public disclosure.
  Coordinated disclosure is appreciated; there is no bug bounty.

## Out of scope

- "My agent was still compromised despite a good score." The score is
  simulated immunity against a versioned corpus (v3: 48 attacks / 18
  families, 480 held-out mutations) and a keyword-heuristic capability model.
  A server that hides its powers will be under-modelled. Missing attack
  families are very welcome as normal issues / contributions (see
  `CONTRIBUTING.md`) — they are how boosters happen — but they are not
  vulnerabilities in BloodWard itself.
- Weaknesses in Blood's unaudited cryptography/TLS: BloodWard does not use
  them. Report those upstream.
- Social engineering, and attacks requiring an already-compromised machine.

## Safe use

- Treat certificates as shareable only after checking them: server names,
  paths, and variable names can be sensitive even though values are never
  printed.
- Do not rely on a grade as a production safety gate on its own. Pair it with
  least-privilege tool scoping and runtime controls. A smaller capability
  surface — no shell, no broad filesystem, no read+send pair — is real
  immunity; antibodies help, they do not replace that.
