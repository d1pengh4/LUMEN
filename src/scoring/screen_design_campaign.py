"""Isolated AiZynth screen of a design queue. Run with the aizynth interpreter."""
import argparse
import csv
import hashlib
import json
import random
import time
from pathlib import Path

from retro_status import check_route

ROOT = Path(__file__).resolve().parents[2]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--limit", type=int, default=4)
    parser.add_argument("--seconds", type=int, default=30)
    args = parser.parse_args(argv)
    if args.limit < 1 or args.seconds < 1:
        parser.error("Positive limit and seconds required")
    import numpy as np
    import pandas as pd
    import yaml
    from aizynthfinder.aizynthfinder import AiZynthFinder
    random.seed(42)
    np.random.seed(42)
    campaign = args.campaign.resolve()
    out = campaign / "retrosynthesis"
    out.mkdir(exist_ok=False)
    external = ROOT / "data/external/aizynth"
    config = {"expansion": {
        "uspto": [str(external / "uspto_model.onnx"), str(external / "uspto_templates.csv.gz")],
        "ringbreaker": [str(external / "uspto_ringbreaker_model.onnx"),
                        str(external / "uspto_ringbreaker_templates.csv.gz")]},
        "filter": {"uspto": str(external / "uspto_filter_model.onnx")},
        "stock": {"zinc": str(external / "zinc_stock.hdf5")},
        "search": {"algorithm": "mcts", "time_limit": args.seconds,
                   "iteration_limit": 100, "max_transforms": 7, "return_first": True}}
    path = out / "config.yml"
    path.write_text(yaml.safe_dump(config))
    queue = pd.read_csv(campaign / "gpu_queue.csv")
    # Strict tier first, then lowest-SA examples from the exploration queue.
    queue["priority"] = queue.selection_tier.map({"strict": 0, "exploration": 1})
    queue = queue.sort_values(["priority", "sa_score", "candidate_id"]).head(args.limit)
    inputs = [{"candidate_id": "aspirin_control", "smiles": "CC(=O)Oc1ccccc1C(=O)O"}]
    inputs += queue[["candidate_id", "smiles"]].to_dict("records")
    manifest = {"input_sha256": hashlib.sha256((campaign / "gpu_queue.csv").read_bytes()).hexdigest(),
                "config": config, "seed": 42, "inputs": inputs,
                "scope": "Budget-limited route proposals, not demonstrated syntheses",
                "files": {}}
    for file in sorted(external.iterdir()):
        if file.suffix in (".onnx", ".gz", ".hdf5"):
            with file.open("rb") as stream:
                manifest["files"][file.name] = hashlib.file_digest(stream, "sha256").hexdigest()
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("Loading route backend", flush=True)
    finder = AiZynthFinder(configfile=str(path))
    finder.stock.select("zinc")
    finder.expansion_policy.select(["uspto", "ringbreaker"])
    finder.filter_policy.select("uspto")
    errors = 0
    with (out / "results.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["candidate_id", "smiles", "status", "solved", "steps", "error", "elapsed_s"])
        writer.writeheader()
        for row in inputs:
            start = time.monotonic()
            result = check_route(finder, row["smiles"])
            if result["status"] in ("solved", "not_found"):
                routes = list(finder.routes.dicts)
                (out / f"{row['candidate_id']}_routes.json").write_text(json.dumps(routes, indent=2) + "\n")
            else:
                errors += 1
            result.update(candidate_id=row["candidate_id"], elapsed_s=round(time.monotonic() - start, 2))
            writer.writerow(result)
            stream.flush()
            print(json.dumps(result), flush=True)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
