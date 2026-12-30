This is a Blood package (`package.blood` + `.blood` files), pinned to Blood 0.0.28.
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check`, `blood test`, and `blood lint` after edits.

BloodWard rules: core stays pure and effect-free (no Fs/Net/Clock/Env in core.blood);
only the CLI shell declares effects. Offline/private by design, canary secrets only,
never execute scanned content, never print unmasked secrets. Blood is pre-alpha and
its crypto/TLS are unaudited — never claim production safety. Never fabricate
compile/test/benchmark results.
