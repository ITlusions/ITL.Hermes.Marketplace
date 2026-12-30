#!/usr/bin/env python3
"""Run the same checks as the ITlusions Helm CI pipeline, then the chart's own examples.

Checks, in order:
  1. CI parity (matches _managed-helm-pipeline.yml and _managed-helm-security.yml):
       helm lint --strict <chart>                     (no -f, no --set)
       helm template ci-test <chart>                  (no -f, no --set)
     Also runs both for every ci/*.yaml profile, with -f.
  2. Each examples/*.yaml: helm lint and helm template with -f.
  3. Optional: --expect-kind and --forbid checks on every render.

Usage:
  python verify_chart.py <chart_dir> [--namespace NS] [--release NAME]
                         [--expect-kind KIND ...] [--forbid TEXT ...]
                         [--skip-ci-parity]

Needs `helm` on PATH. Exits 0 only when every check passes.
Set HELM_REPOSITORY_CONFIG / HELM_REPOSITORY_CACHE beforehand if the default
repo config breaks `helm dependency update` (see SKILL.md Pitfalls).
"""
import argparse
import glob
import os
import subprocess
import sys


def helm(args, cwd):
    p = subprocess.run(["helm", *args], cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def report(ok, label, fails, detail=""):
    print("PASS" if ok else "FAIL", label)
    if not ok:
        fails.append(f"{label}: {detail[-400:]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("chart")
    ap.add_argument("--namespace", default="default")
    ap.add_argument("--release", default="verify")
    ap.add_argument("--expect-kind", action="append", default=[],
                    help="kind that must appear in every render")
    ap.add_argument("--forbid", action="append", default=[],
                    help="text that must not appear in any render")
    ap.add_argument("--skip-ci-parity", action="store_true",
                    help="skip the bare CI-style checks (not recommended)")
    a = ap.parse_args()

    chart = os.path.abspath(a.chart)
    fails = []
    renders = []  # (label, output) for kind/forbid checks

    if not a.skip_ci_parity:
        # Bare checks, exactly as CI runs them.
        rc, out = helm(["lint", "--strict", "."], chart)
        report(rc == 0, "CI parity: helm lint --strict (no values)", fails, out)

        rc, out = helm(["template", "ci-test", "."], chart)
        report(rc == 0, "CI parity: helm template (no values)", fails, out)
        if rc == 0:
            renders.append(("bare values.yaml", out))

        # Named profiles in ci/ (the pipeline runs these only if the caller lists them).
        for prof in sorted(glob.glob(os.path.join(chart, "ci", "*.yaml"))):
            rel = os.path.relpath(prof, chart)
            rc, out = helm(["lint", "--strict", ".", "-f", rel], chart)
            report(rc == 0, f"CI profile lint --strict {rel}", fails, out)
            rc, out = helm(["template", "ci-test", ".", "-f", rel], chart)
            report(rc == 0, f"CI profile render {rel}", fails, out)
            if rc == 0:
                renders.append((rel, out))

    # The chart's own examples.
    examples = sorted(glob.glob(os.path.join(chart, "examples", "*.yaml")))
    if not examples:
        fails.append("no examples/*.yaml found")
        print("FAIL no examples/*.yaml found under", chart)
    for ex in examples:
        rel = os.path.relpath(ex, chart)
        rc, out = helm(["lint", ".", "-f", rel], chart)
        report(rc == 0, f"lint {rel}", fails, out)
        if rc:
            continue
        rc, out = helm(["template", a.release, ".", "-n", a.namespace, "-f", rel], chart)
        report(rc == 0, f"render {rel}", fails, out)
        if rc == 0:
            renders.append((rel, out))

    # Kind and forbidden-text checks on every successful render.
    for label, out in renders:
        for kind in a.expect_kind:
            hit = f"kind: {kind}" in out
            report(hit, f"  {label} contains kind {kind}", fails, f"missing kind {kind}")
        for text in a.forbid:
            hit = text in out
            report(not hit, f"  {label} does not contain {text!r}", fails, f"forbidden text {text!r} rendered")

    if fails:
        print(f"\n{len(fails)} FAILED:")
        for f in fails:
            print(" -", f)
        return 1
    print("\nALL PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
