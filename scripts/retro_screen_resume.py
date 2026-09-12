"""Resume route searches with atomic per-candidate checkpoints in a new directory.

Original results remain untouched. Run with the aizynth interpreter. A completed
checkpoint, not the existence of a route file, determines whether work is skipped.
"""
import argparse
import csv
import hashlib
import json
import random
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src/scoring"))
from retro_status import check_route


FIELDS = ["candidate_id", "smiles", "status", "solved", "steps", "error", "elapsed_s"]


def atomic_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    temporary.replace(path)


def checkpoint(out, result, routes):
    atomic_json(out / f"{result['candidate_id']}_checkpoint.json",
                {"result": result, "routes": routes})


def export_results(out, identities):
    """Rebuild exports from durable records, including after interrupted writes."""
    from rdkit import Chem
    rows = []
    for path in sorted(out.glob("*_checkpoint.json")):
        item = json.loads(path.read_text())
        row = item["result"]
        cid = row["candidate_id"]
        if identities.get(cid) != row["smiles"] or path.name != f"{cid}_checkpoint.json":
            raise ValueError("Checkpoint identity differs from frozen queue")
        if row["status"] not in ("solved", "not_found", "error", "timeout"):
            raise ValueError("Invalid route status")
        routes = item["routes"]
        if row["status"] in ("solved", "not_found"):
            if not isinstance(routes, list) or (row["status"] == "solved" and not routes):
                raise ValueError("Missing completed route payload")
            target = Chem.MolToSmiles(Chem.MolFromSmiles(row['smiles']))
            for tree in routes:
                molecule = Chem.MolFromSmiles(tree['smiles'])
                if molecule is None or Chem.MolToSmiles(molecule) != target:
                    raise ValueError('Route root differs from candidate structure')
            atomic_json(out / f"{cid}_routes.json", routes)
        rows.append(row)
    temporary = out / "results.csv.tmp"
    with temporary.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(out / "results.csv")
    return {row["candidate_id"]: row for row in rows}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    import numpy as np
    import pandas as pd
    import yaml
    from aizynthfinder.aizynthfinder import AiZynthFinder
    random.seed(42)
    np.random.seed(42)
    campaign = args.campaign.resolve()
    original = campaign / "retrosynthesis"
    out = (args.output or campaign / "retrosynthesis_resume").resolve()
    if out == original:
        raise ValueError("Resume output must differ from the original run")
    manifest = json.loads((original / "manifest.json").read_text())
    if hashlib.sha256((campaign / "gpu_queue.csv").read_bytes()).hexdigest() != manifest['input_sha256']:
        raise ValueError("Queue drift; refusing to mix provenance")
    config_path = original / "config.yml"
    if yaml.safe_load(config_path.read_text()) != manifest['config']:
        raise ValueError("Configuration differs from the original manifest")
    external = ROOT / "data/external/aizynth"
    # Integrity: the models this resume uses must match the original run's manifest.
    for name, digest in manifest["files"].items():
        with (external / name).open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != digest:
            raise ValueError(f"Model hash drift for {name}; refusing to mix provenance")
    queue = pd.read_csv(campaign / "gpu_queue.csv")
    if queue.candidate_id.duplicated().any():
        raise ValueError("Duplicate queue identities")
    queue["priority"] = queue.selection_tier.map({"strict": 0, "exploration": 1})
    queue = queue.sort_values(["priority", "sa_score", "candidate_id"])
    inputs = queue[["candidate_id", "smiles"]].to_dict("records")
    identities = {row['candidate_id']: row['smiles'] for row in inputs}
    identities['aspirin_control'] = 'CC(=O)Oc1ccccc1C(=O)O'
    resume_manifest = dict(manifest, inputs=inputs,
                           original_manifest_sha256=hashlib.sha256((original / 'manifest.json').read_bytes()).hexdigest(),
                           original_results_sha256=hashlib.sha256((original / 'results.csv').read_bytes()).hexdigest(),
                           seed_policy='42 at resume process start; resumed streams are not bitwise-equivalent')
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / 'manifest.json'
    if manifest_path.exists():
        if json.loads(manifest_path.read_text()) != resume_manifest:
            raise ValueError('Resume manifest drift')
    else:
        if list(out.iterdir()):
            raise ValueError('Unrecognized nonempty output directory')
        atomic_json(manifest_path, resume_manifest)
    shutil.copyfile(config_path, out / 'config.yml')
    # Import originals once; checkpoints contain result and routes together.
    with (original / 'results.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            if identities.get(row['candidate_id']) != row['smiles']:
                raise ValueError('Original result identity mismatch')
            if not (out / f"{row['candidate_id']}_checkpoint.json").exists():
                route_path = original / f"{row['candidate_id']}_routes.json"
                routes = json.loads(route_path.read_text()) if route_path.exists() else None
                checkpoint(out, row, routes)
    existing = export_results(out, identities)
    pending = [row for row in inputs if row['candidate_id'] not in existing]
    if not pending:
        print("No pending queue members; nothing to resume", flush=True)
        return 0
    print(f"Loading route backend for {len(pending)} pending members", flush=True)
    finder = AiZynthFinder(configfile=str(config_path))
    finder.stock.select("zinc")
    finder.expansion_policy.select(["uspto", "ringbreaker"])
    finder.filter_policy.select("uspto")
    errors = 0
    for row in pending:
        start = time.monotonic()
        result = check_route(finder, row["smiles"])
        routes = None
        if result["status"] in ("solved", "not_found"):
            routes = list(finder.routes.dicts)
        else:
            errors += 1
        result.update(candidate_id=row["candidate_id"], elapsed_s=round(time.monotonic() - start, 2))
        checkpoint(out, result, routes)
        export_results(out, identities)
        print(json.dumps(result), flush=True)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
