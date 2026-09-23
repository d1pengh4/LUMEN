#!/usr/bin/env python
"""Aggregate the 2026-09-24 MD campaign: per-member 3-seed pose-stability judgment.

Parses each ...<name>_seed<seed>_1ns.log MD_RESULT block, computes the median
max docked-pose RMSD across seeds, and classifies vs the matched anchors
(L1 stable ~1.7 / R2 marginal ~4.3 / S1 fail ~6.0). Descriptive only; not a
biological result.
"""
import glob
import json
import re
import statistics
from pathlib import Path

OUT = Path("results/md/2026-09-24-campaign")
PAT = re.compile(
    r"ligand_RMSD_to_docked_A mean=([0-9.]+) max=([0-9.]+) final=([0-9.]+)")


def classify(median_max):
    if median_max <= 2.9:
        return "STABLE"
    if median_max <= 4.5:
        return "MARGINAL"
    return "FAIL/DRIFT"


def main():
    runs = {}
    for log in sorted(glob.glob(str(OUT / "*_seed*_1ns.log"))):
        name = re.search(r"/([^/]+)_seed(\d+)_1ns\.log$", log)
        if not name:
            continue
        member, seed = name.group(1), int(name.group(2))
        text = Path(log).read_text(errors="ignore")
        if "===MD_RESULT_END===" not in text:
            continue
        m = PAT.search(text)
        if not m:
            continue
        runs.setdefault(member, []).append(
            {"seed": seed, "mean": float(m.group(1)),
             "max": float(m.group(2)), "final": float(m.group(3))})

    summary = {}
    for member, rs in sorted(runs.items()):
        maxes = [r["max"] for r in rs]
        med = statistics.median(maxes)
        summary[member] = {
            "n_seeds": len(rs),
            "seeds": sorted(r["seed"] for r in rs),
            "median_max_rmsd": round(med, 2),
            "min_max": round(min(maxes), 2),
            "max_max": round(max(maxes), 2),
            "median_mean_rmsd": round(statistics.median(r["mean"] for r in rs), 2),
            "verdict": classify(med),
            "runs": rs,
        }

    (OUT / "md_summary.json").write_text(json.dumps(summary, indent=2))
    print(f"members with data: {len(summary)}  "
          f"(total run logs: {sum(v['n_seeds'] for v in summary.values())})")
    print(f"{'member':18} seeds  med_max  range        verdict")
    for member, v in summary.items():
        print(f"{member:18} {v['n_seeds']}x     {v['median_max_rmsd']:5}   "
              f"{v['min_max']}-{v['max_max']:<5}   {v['verdict']}")
    print("\nanchors: L1 ~1.7 STABLE | R2 ~4.3 MARGINAL | S1 ~6.0 FAIL")
    print(f"written: {OUT/'md_summary.json'}")


if __name__ == "__main__":
    main()
