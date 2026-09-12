"""Rebuild a schema-valid MD summary from immutable Colab run logs.

Only logs containing a complete MD_RESULT marker block are accepted. Incomplete runs are
reported to stderr and never promoted into the summary. This prevents manually appended,
column-shifted rows from becoming canonical evidence.

Usage: python src/md/summarize_md_logs.py [output.csv] [--log-dir results/md]
Searches recursively; smoke, ambiguous, and nonfinite results are excluded.
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MD_DIR = ROOT / "results" / "md"
DEFAULT_OUT = MD_DIR / "md_runs_clean.csv"

LABELS = {
    "L1_1ns": "L1",
    "L2_1ns": "L2",
    "L3_1ns": "L3",
    "S1_synthesizable_1ns": "S1_synth",
    "r2_md_run": "R2_genus_lead",
    "arylcc_md_run": "aryl_CC_rigid",
    "r2v2_md_run": "R2v2_4OMe_aryl",
}

BLOCK = re.compile(r"===MD_RESULT_BEGIN===(.*?)===MD_RESULT_END===", re.S)
META = re.compile(r"ns=(\S+) frames=(\d+) lig_heavy_atoms=(\d+)(?: seed=(\d+))?")
RMSD_OLD = re.compile(r"ligand_RMSD_A mean=(\S+) max=(\S+) final=(\S+)")
RMSD_DOCKED = re.compile(r"ligand_RMSD_to_docked_A mean=(\S+) max=(\S+) final=(\S+)")
RMSD_PROD = re.compile(r"ligand_RMSD_production_A mean=(\S+) max=(\S+) final=(\S+)")
POCKET_DIST = re.compile(r"pocket_min_distance_A mean=(\S+) max=(\S+) final=(\S+)")
POCKET_CONTACT = re.compile(r"pocket_contacts_4p5A mean=(\S+) min=(\d+) final=(\d+)")


def parse_log(path: Path) -> dict | None:
    text = path.read_text(errors="replace")
    # One file must identify exactly one run, never an aggregate wrapper log.
    if (text.count("===MD_RESULT_BEGIN===") != 1
            or text.count("===MD_RESULT_END===") != 1):
        return None
    block = BLOCK.search(text)
    if block is None:
        return None
    body = block.group(1)
    # Duplicate fields can conceal contradictory metadata even in a single block.
    keys = [line.split("=", 1)[0] for line in body.splitlines() if "=" in line]
    if len(keys) != len(set(keys)):
        return None
    kind = re.search(r"^run_kind=(\S+)$", block.group(1), re.M) if block else None
    if kind and kind.group(1) != "pilot":
        return None
    meta = META.search(block.group(1)) if block else None
    old_rmsd = RMSD_OLD.search(block.group(1)) if block else None
    docked_rmsd = RMSD_DOCKED.search(block.group(1)) if block else None
    prod_rmsd = RMSD_PROD.search(block.group(1)) if block else None
    smiles = re.search(r"^smiles=(.+)$", block.group(1), re.M) if block else None
    if not (block and meta and (old_rmsd or docked_rmsd) and smiles):
        return None
    primary = docked_rmsd or old_rmsd
    pocket_dist = POCKET_DIST.search(block.group(1))
    pocket_contact = POCKET_CONTACT.search(block.group(1))
    modern = bool(docked_rmsd or prod_rmsd or kind)
    if modern and not (kind and docked_rmsd and prod_rmsd and pocket_dist and pocket_contact
                     and meta.group(4)):
        return None
    try:
        numeric = [float(meta.group(1))]
        for match in (primary, prod_rmsd, pocket_dist, pocket_contact):
            if match:
                numeric.extend(float(v) for v in match.groups())
    except ValueError:
        return None
    if (any(not math.isfinite(v) or v < 0 for v in numeric)
            or numeric[0] <= 0 or int(meta.group(2)) < 1 or int(meta.group(3)) < 1):
        return None
    # Printed metrics have two decimal places; allow rounding at the boundary.
    for match in (primary, prod_rmsd, pocket_dist):
        if match:
            mean, maximum, final = map(float, match.groups())
            if max(mean, final) > maximum + 0.011:
                return None
    if pocket_contact:
        mean, minimum, final = map(float, pocket_contact.groups())
        if mean + 0.051 < minimum or final < minimum:
            return None
    if modern:
        if "protocol_version=2 report_interval_ps=10 timestep_fs=4" not in body:
            return None
        step_match = re.search(r"^production_steps=(\d+)$", body, re.M)
        if not step_match:
            return None
        steps = int(step_match.group(1))
        if (steps != int(float(meta.group(1)) * 1e6 / 4)
                or int(meta.group(2)) != steps // 2500
                or int(meta.group(2)) < 2
                or not 1 <= int(meta.group(4)) <= 2147483647):
            return None
    if modern:
        from rdkit import Chem
        mol = Chem.MolFromSmiles(smiles.group(1).strip())
        if mol is None or mol.GetNumHeavyAtoms() != int(meta.group(3)):
            return None
    platform = re.findall(r"STEP platform = (\S+)", text)
    return {
        "lead": LABELS.get(path.stem, path.stem),
        "source_log": path.name,
        "run_kind": kind.group(1) if kind else "legacy",
        "ns": float(meta.group(1)),
        "frames": int(meta.group(2)),
        "lig_heavy_atoms": int(meta.group(3)),
        "seed": int(meta.group(4)) if meta.group(4) else None,
        "rmsd_reference": "docked_pose" if docked_rmsd else "production_frame_0",
        "rmsd_mean_A": float(primary.group(1)),
        "rmsd_max_A": float(primary.group(2)),
        "rmsd_final_A": float(primary.group(3)),
        "production_rmsd_max_A": float(prod_rmsd.group(2)) if prod_rmsd else None,
        "production_rmsd_final_A": float(prod_rmsd.group(3)) if prod_rmsd else None,
        "pocket_min_distance_max_A": float(pocket_dist.group(2)) if pocket_dist else None,
        "pocket_min_distance_final_A": float(pocket_dist.group(3)) if pocket_dist else None,
        "pocket_contacts_min": int(pocket_contact.group(2)) if pocket_contact else None,
        "pocket_contacts_final": int(pocket_contact.group(3)) if pocket_contact else None,
        "production_rmsd_mean_A": float(prod_rmsd.group(1)) if prod_rmsd else None,
        "pocket_min_distance_mean_A": float(pocket_dist.group(1)) if pocket_dist else None,
        "pocket_contacts_mean": float(pocket_contact.group(1)) if pocket_contact else None,
        "platform": platform[-1] if platform else "unknown",
        "smiles": smiles.group(1).strip(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--log-dir", type=Path, default=MD_DIR)
    args = parser.parse_args()
    output = args.output
    rows = []
    for path in sorted(args.log_dir.rglob("*.log")):
        record = parse_log(path)
        if record is None:
            print(f"[SKIP incomplete/invalid/non-candidate] {path}", file=sys.stderr)
        else:
            record["source_log"] = str(path.relative_to(args.log_dir))
            rows.append(record)
    if not rows:
        print("No complete MD_RESULT blocks found.", file=sys.stderr)
        return 1
    output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output, index=False)
    print(f"wrote {len(rows)} provenance-backed MD runs -> {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
