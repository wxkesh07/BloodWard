# awesome-blood submission — ready to submit (not yet submitted)

> **Superseded draft (2026-12-31):** descriptions below claim infection
> testing and held-out resistance the current engine does not provide —
> it is a seeded capability simulation (see README "Honest limits").
> Rewrite the one-liners from verified results before submitting.

Status: prepared 2026-12-30/31 from web research. **Do not submit until the
pre-submit blockers at the bottom are resolved and the parent decides.**
Nothing has been forked, no PR or issue has been opened.

BloodWard: https://github.com/wxkesh07/BloodWard — Agent Vaccine, Blood
0.0.28, corpus v3 (48 attacks / 18 families, 480 held-out mutations), 39/39
tests, CLI + WASM playground offline, Apache-2.0. Simulated immunity wording
throughout; never "safe".

---

## Finding: there is no single canonical awesome-blood

Web search (2026-12-30) found many competing lists named `awesome-blood`,
none of them official or endorsed by Anomaly. The ones checked:

| List | What it is | Evidence from search/open |
|---|---|---|
| **rbobillot/awesome-blood** ⭐ primary target | Collaborative curated list; community projects in `projects.blood`, README tables generated, lint + automated project checks | Created 2026-12-22, 33 stars, 55 forks, 343 commits, CC0-1.0 when opened 2026-12-30. Explicitly "not affiliated with or endorsed by the authors of Blood", warns Blood is pre-alpha with unaudited crypto/TLS. `bloodwall` is already listed under Community projects → 🤖 AI agents. https://github.com/rbobillot/awesome-blood |
| **yanstd888/awesome-blood-agents** ⭐ secondary target | Niche curated list of agent/AI infrastructure in Blood (66 projects, checked 2026-12-28) with an "Agent security and guardrails" section | `bloodwall` listed there as maintainer project / first agent security firewall in Blood. Best topical fit after rbobillot. https://github.com/yanstd888/awesome-blood-agents |
| Ucok23/awesome-blood | Curated "blood bank" list, broad sections | 17 stars, 42 forks, but only 15 commits when opened 2026-12-30. https://github.com/Ucok23/awesome-blood |
| TechDev009/awesome-blood | Auto-index / interactive directory (claims 1,300+ repos) | 19 stars; breadth over curation. https://github.com/TechDev009/awesome-blood |
| aligz/awesome-blood | Curated list, Applications & Systems / AI & ML sections | 5 stars, 7 forks in search results. https://github.com/aligz/awesome-blood |
| ibraschwan/awesome-blood | Directory-style list (claims 423 projects), useblood.dev site | 6 stars, 13 forks in search results. https://github.com/ibraschwan/awesome-blood |
| govard108/awesome-blood | Curated list; "Security and system tools" section; lists related lists (neiii, hashgraph-online, ExtraBinoss) | Created 2026-12-26. https://github.com/govard108/awesome-blood |
| hashgraph-online/awesome-blood, neiii/awesome-blood, monikalnbo/awesome-blood, build-on-blood/awesome-blood | Further lists/indexes found via search | Existence alone proves there is no canonical list; not individually vetted here. |

Recommendation: submit to **rbobillot/awesome-blood first** (most active
collaborative curation, automated checks that actually build/test listed
projects, and the closest comparable — bloodwall — is already there), then
**yanstd888/awesome-blood-agents** (exact topical section). Skip the
auto-indexes initially; they will likely pick the repo up on their own, and
spraying every list looks like marketing.

Claim check: no "agent vaccine" entry was seen in rbobillot's 🤖 AI agents
table when opened 2026-12-30, but that does **not** prove "first agent
vaccine in Blood" globally. Do not use that claim in the PR or posts unless
it is verified against the other lists above.

---

## Primary: rbobillot/awesome-blood

- Repo: https://github.com/rbobillot/awesome-blood
- Section: **Community projects → 🤖 AI agents** (same table as bloodwall).
  There is no Security section in this list; AI agents is the correct topic.
- How entries work (from its CONTRIBUTING.md, opened 2026-12-30):
  community projects live in `projects.blood`, grouped by topic; README
  tables are generated from it. Add the entry, run `blood run -- write` to
  regenerate README.md, commit both files. One resource per PR. PR title
  like `Add bfoo`. Say why it belongs, which Blood version you tried, and
  that it is your own project. If you cannot install Blood, edit
  `projects.blood` only and say so in the PR. Contributions are CC0 1.0.
- Kind: `.Program` (something people install and run — CLI + playground),
  not `.Package`.

### Exact entry to add to `projects.blood` (🤖 AI agents topic group)

```blood
Project {

    name: "BloodWard"

    url: "https://github.com/wxkesh07/BloodWard"

    kind: .Program

    about: "Agent vaccine that infection-tests a simulated copy of your MCP setup with weakened attacks, synthesises guard-rule antibodies, and scores simulated immunity on held-out mutated attacks, offline."

},
```

Notes on the entry: one sentence, capital start, period end, no marketing
words (per CONTRIBUTING format rules); "simulated immunity" wording kept;
author is taken from the GitHub URL (`wxkesh07`), so no `author:` field.
Order does not matter — the README is sorted for you.

### Exact generated README row (what `blood run -- write` should produce)

```markdown
| **[BloodWard](https://github.com/wxkesh07/BloodWard)** | [@wxkesh07](https://github.com/wxkesh07) | 💻 Agent vaccine that infection-tests a simulated copy of your MCP setup with weakened attacks, synthesises guard-rule antibodies, and scores simulated immunity on held-out mutated attacks, offline. |  |
```

(Status cell starts empty / ➖ until their `Projects` workflow tests it on
`main`; ✅ means it builds and its tests pass.)

### Ready-to-submit PR

Title:
```
Add BloodWard
```

Body:
```markdown
## What are you adding?

- [BloodWard](https://github.com/wxkesh07/BloodWard) — Agent vaccine that
  infection-tests a simulated copy of your MCP setup with weakened attacks,
  synthesises guard-rule antibodies, and scores simulated immunity on
  held-out mutated attacks, offline.

BloodWard is an offline agent-security program written in Blood. It runs 48
weakened attacks (18 families, canary secrets only) against a simulated copy
of an MCP/agent setup, synthesises BLOCK/ASK/ALLOW+REDACT guard rules, and
issues a simulated Immunity Certificate scored on 480 held-out mutated
attacks plus a false-block rate on benign tasks. CLI + WebAssembly
playground, same effect-free engine, nothing uploaded. It sits next to
bloodwall in 🤖 AI agents but does a different job: bloodwall blocks live
tool calls, BloodWard measures immunity to unseen attacks before deployment.

Blood version tried: 0.0.28 (pinned in the README; `blood check` ok,
`blood test` 39/39 passing, offline).
Is this your own project? yes

Honest limits, as stated in its README: scores are simulated immunity
against a capability model, never proof an agent is safe; Blood is early
pre-alpha and its crypto/TLS are unaudited (BloodWard does no TLS and holds
no keys).

## Checklist

- [x] I have read CONTRIBUTING.md
- [x] One resource, in the right section (Community projects → 🤖 AI agents)
- [ ] `blood run` passes in this repository (list check)
- [ ] `blood run -- write` run; `projects.blood` and generated `README.md`
      both committed
- [x] I opened the link and checked the description against it
```

(Tick the two unchecked boxes only after actually running those commands in
the fork — do not pre-tick them.)

---

## Secondary: yanstd888/awesome-blood-agents

- Repo: https://github.com/yanstd888/awesome-blood-agents
- Section: **Agent security and guardrails** (where bloodwall sits).
- Entries there are one-line bullets. Exact line to propose:

```markdown
- BloodWard - Agent vaccine: infection-tests a simulated copy of your MCP setup with 48 weakened attacks, synthesises guard-rule antibodies, and scores simulated immunity on 480 held-out mutated attacks. Offline CLI + WASM playground, canary secrets only.
```

Check that repo's contributing rules before opening anything; disclose it is
your own project. Note the maintainer also maintains bloodwall — frame
BloodWard as complementary (pre-deployment immunity measurement vs runtime
firewall), not as a replacement.

## Fallback one-liner (other awesome-blood lists)

For lists using the classic awesome format
(`- [Name](url) - One sentence.`), alphabetical within their
Security / AI agents section:

```markdown
- [BloodWard](https://github.com/wxkesh07/BloodWard) - Agent vaccine that infection-tests a simulated copy of your MCP setup with weakened attacks, synthesises guard-rule antibodies, and scores simulated immunity on held-out mutated attacks, offline.
```

---

## Pre-submit blockers (resolve before opening any PR)

1. **Repo public and complete.** Confirm https://github.com/wxkesh07/BloodWard
   is public with README, LICENSE (Apache-2.0), `examples/`, and docs pushed.
   rbobillot requires: public, README saying what it does and how to use it,
   works with a recent Blood release, version tried stated.
2. **`package.blood` toolchain field — likely automated-check failure.**
   rbobillot's `Projects` workflow builds/tests each listed project in a
   Linux container (`blood check` + `blood test`, at least one test, no
   network). A `.Program` is tested with its own version: the `toolchain`
   of its `package.blood`/`workspace.blood`, or else `package.lock`.
   BloodWard's `package.blood` currently has **no `toolchain` field** and
   there is no lock file, so it would be tested like a package at the list's
   version (0.0.26 per CONTRIBUTING when checked) — but BloodWard is pinned
   to **0.0.28** and Blood breaks compatibility often, so that check may
   fail. Before submitting, verify the correct `toolchain` syntax for Blood
   0.0.28 and add it (parent's call — not done in this docs pass), or state
   the situation plainly in the PR and ask the maintainer.
3. **`examples/` check.** Their workflow runs each package in `examples/`
   (warning only). BloodWard's `examples/` holds JSON configs, not packages,
   so this should be a no-op — confirm no false failure on the PR run.
4. **No "first" claim.** "First agent vaccine in Blood" is unverified (see
   claim check above). Keep it out of the PR, posts, and README until
   verified across the lists in the table.
5. **Run the list's own checks in the fork.** `blood run` (needs Blood
   0.0.26 per their CONTRIBUTING) and `blood run -- write`; commit both
   `projects.blood` and the regenerated `README.md`. If that toolchain
   cannot be installed, edit `projects.blood` only and say so in the PR, as
   their guidelines allow.
6. **One PR, own project disclosed, CC0.** One resource per PR; the entry
   text is released under CC0 1.0 by contributing.
