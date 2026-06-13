#!/usr/bin/env python3
"""Spec Quality Index (SQI) — deterministic scorer + input helpers.

Implements the algorithm in docs/kpi/spec-quality-index.md §5. The math is
fragile and must not be done by hand; classification of divergences is the
judgment step done by the grader BEFORE calling this script.

Subcommands:
  score <divergences.json>   Compute I, F, SQI, grade; emit the §10 JSON.
  count-reqs <specs-dir>     Count `### Requirement:` headers across specs/**.md.
  scan-journal <journal>     Surface Implementability signals (S5/S7 candidates)
                             from an OpenSpec journal.jsonl for classification.

Run with no arguments for this usage.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VERSION = "0.1.0"

# §5 constants (tunable; see methodology §8).
WEIGHTS = {"S0": 0, "S1": 0.5, "S2": 0.5, "S3": 1, "S4": 2, "S5": 3, "S6": 6, "S7": 10}
DEFAULT_K = 4          # penalty-density at which a sub-index floors to 0
DEFAULT_BLEND = 0.5    # weight of Implementability vs Fidelity in SQI

IMPL_CLASSES = {"S5", "S6", "S7"}        # cost-to-build signals
FID_CLASSES = {"S1", "S2", "S3", "S4"}   # spec-matches-reality signals


def _grade(sqi: int) -> str:
    if sqi >= 90:
        return "A"
    if sqi >= 80:
        return "B"
    if sqi >= 70:
        return "C"
    if sqi >= 60:
        return "D"
    return "F"


def _penalty(divergences, classes) -> float:
    return sum(WEIGHTS[d["class"]] for d in divergences if d["class"] in classes)


def _score(penalty: float, k: float, requirements: int) -> float:
    budget = k * requirements
    if budget <= 0:
        return 0.0
    return 100.0 * (1.0 - min(1.0, penalty / budget))


def cmd_score(args) -> int:
    spec = json.loads(Path(args.input).read_text(encoding="utf-8"))

    requirements = int(spec["requirements"])
    divergences = spec.get("divergences", [])
    k = float(spec.get("k", args.k))
    blend = float(spec.get("blend", args.blend))

    bad = [d for d in divergences if d.get("class") not in WEIGHTS]
    if bad:
        sys.stderr.write(f"error: unknown divergence class in: {bad}\n")
        return 2
    if requirements <= 0:
        sys.stderr.write("error: requirements must be > 0\n")
        return 2

    pen_impl = _penalty(divergences, IMPL_CLASSES)
    pen_fid = _penalty(divergences, FID_CLASSES)

    run_log_present = bool(spec.get("run_log_present", True))
    if run_log_present:
        i_score = round(_score(pen_impl, k, requirements))
        sqi = round(blend * i_score + (1 - blend) * round(_score(pen_fid, k, requirements)))
        confidence = spec.get("confidence", "full")
    else:
        # §9 Partial: Implementability unobserved → report Fidelity-only.
        i_score = None
        sqi = round(_score(pen_fid, k, requirements))
        confidence = "partial"

    f_score = round(_score(pen_fid, k, requirements))

    if run_log_present:
        grade = _grade(sqi)
    else:
        # §9 Partial: Implementability is unobserved, so a partial run CANNOT lose
        # S5/S6/S7 (rework/escalation/blocker) points — the failure class SQI most
        # wants to penalize. A letter would overstate fitness, so it is withheld.
        # SQI is reported as a Fidelity-only number; `confidence: partial` says so.
        grade = None

    scores = {
        "I": i_score if run_log_present else "unobserved",
        "F": f_score,
        "SQI": sqi,
        "grade": grade,
    }
    if not run_log_present:
        scores["grade_basis"] = "fidelity-only (partial; no run log — letter withheld)"

    out = {
        "change": spec.get("change"),
        "graded_at": spec.get("graded_at"),
        "requirements": requirements,
        "divergences": divergences,
        "penalty": {"implementability": pen_impl, "fidelity": pen_fid},
        "scores": scores,
        "confidence": confidence,
        "writeback_recommendations": spec.get("writeback_recommendations", []),
    }
    json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


def cmd_count_reqs(args) -> int:
    root = Path(args.specs_dir)
    if not root.exists():
        sys.stderr.write(f"error: not found: {root}\n")
        return 2
    pat = re.compile(r"^###\s+Requirement:", re.MULTILINE)
    total = 0
    per_file = {}
    for md in sorted(root.rglob("*.md")):
        n = len(pat.findall(md.read_text(encoding="utf-8")))
        if n:
            per_file[str(md)] = n
            total += n
    json.dump({"requirements": total, "per_file": per_file}, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


def cmd_scan_journal(args) -> int:
    """Extract Implementability signals from an OpenSpec journal.jsonl.

    Heuristics (the grader confirms/classifies — this only surfaces candidates):
      verifier.result note=fail  -> S5 candidate (count extra rounds per ref)
      task.blocked               -> S7 candidate (blocker if it halted on a spec defect)
      decision                   -> S1/S3/S4 candidate (impl decided alone)
    Escalation (S6) has no journal event; the grader must read the transcript.
    """
    path = Path(args.journal)
    if not path.exists():
        sys.stderr.write(f"error: not found: {path}\n")
        return 2

    fail_rounds = {}   # ref -> count of FAIL verdicts
    blocks = []
    decisions = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind = ev.get("event") or ev.get("type")
        if kind == "verifier.result" and ev.get("note") == "fail":
            ref = ev.get("ref", "?")
            fail_rounds[ref] = fail_rounds.get(ref, 0) + 1
        elif kind == "task.blocked":
            blocks.append({"ref": ev.get("ref"), "input": ev.get("input"), "output": ev.get("output")})
        elif kind == "decision":
            decisions.append({"input": ev.get("input"), "output": ev.get("output")})

    # S5 is counted per EXTRA round beyond the first fail per ref.
    s5_extra_rounds = sum(max(0, c - 1) for c in fail_rounds.values())
    out = {
        "s5_rework_candidates": {"per_ref_fail_counts": fail_rounds, "extra_rounds": s5_extra_rounds},
        "s7_blocker_candidates": blocks,
        "decision_candidates": decisions,
        "note": "Escalation (S6) is not journaled — read the run transcript for stakeholder questions.",
    }
    json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Spec Quality Index scorer")
    p.add_argument("--version", action="version", version=f"sqi {VERSION}")
    sub = p.add_subparsers(dest="cmd")

    sp = sub.add_parser("score", help="compute I/F/SQI/grade from a divergences JSON")
    sp.add_argument("input", help="path to JSON: {requirements, divergences:[{class,...}], ...}")
    sp.add_argument("--k", type=float, default=DEFAULT_K, help=f"penalty budget density (default {DEFAULT_K})")
    sp.add_argument("--blend", type=float, default=DEFAULT_BLEND, help=f"I vs F weight (default {DEFAULT_BLEND})")
    sp.set_defaults(func=cmd_score)

    cp = sub.add_parser("count-reqs", help="count `### Requirement:` headers")
    cp.add_argument("specs_dir", help="path to openspec/changes/<name>/specs (or any dir)")
    cp.set_defaults(func=cmd_count_reqs)

    jp = sub.add_parser("scan-journal", help="surface Implementability signals from journal.jsonl")
    jp.add_argument("journal", help="path to openspec/changes/<name>/journal.jsonl")
    jp.set_defaults(func=cmd_scan_journal)

    args = p.parse_args(argv)
    if not getattr(args, "cmd", None):
        p.print_help()
        return 1
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
