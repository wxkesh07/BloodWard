# Contributing to BloodWard

Thanks for helping vaccinate agents.

## Ground rules

- **Offline/private by design.** No network calls, no telemetry, no uploading
  configs. The core (`core.blood`, `engine.blood`) stays effect-free; only
  `main.blood` declares `Stdio`/`Env`/`Fs`.
- **Canary secrets only.** Never commit real keys, tokens, or configs.
  Scanned content is hostile text: parse it, never execute it, never print
  secret values.
- **Honest claims.** Certificates say "simulated immunity", never "safe".
  Never fabricate compile/test/benchmark results; paste real output.
- **Plain language.** Every antibody and finding must be explainable to a
  non-expert in one sentence.

## Workflow

Toolchain is pinned to Blood 0.0.28 (see README). Before sending a change:

```sh
blood check
blood test
blood lint
blood run -- vaccinate examples/vulnerable-mcp.json
blood run -- vaccinate examples/safe-mcp.json
```

New attack families need: corpus entries with inert payloads + canaries,
a held-out mutation story (slip rate), benign tasks that must not false-block,
and tests. Corpus changes bump the corpus version; scores must stay
reproducible from the recorded seeds.

## License

Contributions are under Apache-2.0 (see `LICENSE`).
