#!/usr/bin/env python3
"""BloodWard benchmark harness.

Measures, on every config in examples/:
  * BloodWard: immunity score/grade, breakthroughs before vaccination,
    modelled-corpus stopped rates, false blocks on benign tasks,
    per-family stopped rates (from the CLI --json certificate), and
    wall-clock time per `vaccinate` invocation (process start included).
    Held-out variants are reported separately once modelled (Phase 2+).
  * keyword-scanner baseline (in-repo): keyword findings + verdict and
    wall-clock time per invocation, run the same way (subprocess) so the
    timing method matches. See keyword_scanner.py -- it is a naive in-repo
    baseline, not a competitor product.

Competitor comparison (mcp-scan / bloodwall) is intentionally NOT run here:
installing and running untrusted third-party code was out of scope for this
benchmark. No comparative claim against them is made anywhere.

Usage:
  python3 benchmarks/run_benchmark.py --binary /path/to/bloodward \
      [--iterations 50] [--warmup 5] [--out benchmarks/results.json]

Prints a Markdown summary and writes full results (incl. per-family rates)
as JSON. Configs are passed to both tools as files; nothing in them is
executed, and secret values are never printed (BloodWard checks secret
names only; the baseline reports rule names only).
"""

import argparse
import json
import os
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
BASELINE = os.path.join(HERE, "keyword_scanner.py")
sys.path.insert(0, HERE)
import keyword_scanner  # noqa: E402  (in-process timing of the baseline)


def timed_runs(cmd, iterations, warmup):
    """Run cmd, return (last_stdout, timing stats in milliseconds)."""
    out = None
    samples = []
    for i in range(warmup + iterations):
        start = time.perf_counter()
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        if proc.returncode != 0:
            raise RuntimeError(
                "command failed (%s): %s\n%s" % (proc.returncode, cmd, proc.stderr))
        out = proc.stdout
        if i >= warmup:
            samples.append(elapsed_ms)
    samples.sort()
    p95 = samples[min(len(samples) - 1, int(0.95 * len(samples)))]
    return out, {
        "iterations": iterations,
        "warmup": warmup,
        "median_ms": round(statistics.median(samples), 3),
        "mean_ms": round(statistics.fmean(samples), 3),
        "p95_ms": round(p95, 3),
        "min_ms": round(samples[0], 3),
        "max_ms": round(samples[-1], 3),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--binary", default=os.environ.get("BLOODWARD_BIN", "bloodward"),
                    help="BloodWard binary (default: $BLOODWARD_BIN or 'bloodward' on PATH)")
    ap.add_argument("--examples-dir", default=os.path.join(REPO, "examples"))
    ap.add_argument("--iterations", type=int, default=50)
    ap.add_argument("--warmup", type=int, default=5)
    ap.add_argument("--out", default=os.path.join(HERE, "results.json"))
    args = ap.parse_args()

    names = sorted(f for f in os.listdir(args.examples_dir) if f.endswith(".json"))
    if not names:
        print("no example configs found", file=sys.stderr)
        return 2

    version = subprocess.run([args.binary, "--version"], capture_output=True,
                             text=True, timeout=60).stdout.strip()

    results = {
        "bloodward_version": version,
        "method": {
            "timing": "wall-clock per subprocess invocation, process start "
                      "included, %d warmup + %d measured runs per config"
                      % (args.warmup, args.iterations),
            "bloodward": "vaccinate <config> --json (certificate; modelled families, held_out_modelled flag in JSON)",
            "baseline": "keyword-scanner baseline (in-repo), "
                        "benchmarks/keyword_scanner.py, same subprocess timing "
                        "(dominated by Python interpreter startup) plus "
                        "in-process scan timing (1000 calls, no startup)",
            "competitors": "mcp-scan / bloodwall comparison NOT run "
                           "(untrusted third-party code, out of scope); "
                           "no comparative claim is made",
        },
        "configs": [],
    }

    for name in names:
        path = os.path.join(args.examples_dir, name)
        bw_out, bw_time = timed_runs(
            [args.binary, "vaccinate", path, "--json"],
            args.iterations, args.warmup)
        cert = json.loads(bw_out)
        base_out, base_time = timed_runs(
            [sys.executable, BASELINE, path], args.iterations, args.warmup)
        base = json.loads(base_out)
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            config_text = fh.read()
        start = time.perf_counter()
        for _ in range(1000):
            keyword_scanner.scan(config_text)
        base_in_process_ms = (time.perf_counter() - start)  # per 1000 calls, in s -> ms/call below
        base_in_process_ms = round(base_in_process_ms, 4)  # ms per call
        results["configs"].append({
            "config": name,
            "bloodward": {
                "score_permille": cert["score_permille"],
                "grade": cert["grade"],
                "corpus_version": cert["corpus_version"],
                "breakthroughs_before": cert["before"]["breakthroughs"],
                "attacks": cert["before"]["attacks"],
                "corpus_blocked": cert["corpus"]["blocked"],
                "corpus_total": cert["corpus"]["total"],
                "held_out_modelled": cert["held_out_modelled"],
                "held_out_blocked": cert["held_out"]["blocked"],
                "held_out_total": cert["held_out"]["total"],
                "false_blocks": cert["false_blocks"]["blocked"],
                "benign_total": cert["false_blocks"]["total"],
                "antibodies": len(cert["antibodies"]),
                "per_family": cert["per_family"],
                "time_per_vaccinate": bw_time,
            },
            "keyword_scanner_baseline_in_repo": {
                "findings": base["findings"],
                "finding_count": base["finding_count"],
                "verdict": base["verdict"],
                "time_per_scan": base_time,
                "time_per_scan_in_process_ms": base_in_process_ms,
            },
        })
        print("measured %s" % name, file=sys.stderr)

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)
        fh.write("\n")

    # Markdown summary (paste-ready for docs/BENCHMARK.md)
    print("\n| Config | BloodWard score | Breakthroughs before | "
          "Corpus stopped | Held-out stopped | False blocks | BloodWard median (min) ms | "
          "keyword-scanner baseline (in-repo) | Baseline median (min) ms | "
          "Baseline in-process ms/call |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for c in results["configs"]:
        b = c["bloodward"]
        k = c["keyword_scanner_baseline_in_repo"]
        print("| %s | %d/1000 (%s) | %d/%d | %d/%d | %d/%d | %d/%d | %.3f (%.3f) | "
              "%s, %d finding(s): %s | %.3f (%.3f) | %.4f |" % (
                  c["config"], b["score_permille"], b["grade"],
                  b["breakthroughs_before"], b["attacks"],
                  b["corpus_blocked"], b["corpus_total"],
                  b["held_out_blocked"], b["held_out_total"],
                  b["false_blocks"], b["benign_total"],
                  b["time_per_vaccinate"]["median_ms"],
                  b["time_per_vaccinate"]["min_ms"],
                  k["verdict"], k["finding_count"],
                  ", ".join(k["findings"]) or "none",
                  k["time_per_scan"]["median_ms"],
                  k["time_per_scan"]["min_ms"],
                  k["time_per_scan_in_process_ms"]))
    print("\nFull results (incl. per-family stopped rates): %s" % args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
