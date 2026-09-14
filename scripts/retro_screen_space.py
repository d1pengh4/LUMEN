"""Routability screen over the remaining cycle-4 enumerated ketoamide space.

Same machinery as retro_screen_cycle4.py (frozen cycle-3 AiZynth config/models,
shared check_route, incremental results so an interruption loses at most one
query), parameterized on queue + output dir. Pre-screens routability across the
full cap/acyl/ring enumeration so a bounded cycle-5 needs no new retro work.
This is a synthesizability screen, not affinity evidence.

Usage: <aizynth python> scripts/retro_screen_space.py <queue.csv> <out_dir>
"""
import csv
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src/scoring"))
from retro_status import check_route

CONFIG = ROOT / "results/design/2026-09-09-cycle3/retrosynthesis/config.yml"
FIELDS = ["candidate_id", "cap", "smiles", "status", "solved", "steps", "error", "elapsed_s"]


def main():
    queue_path, out = Path(sys.argv[1]), Path(sys.argv[2])
    queue = list(csv.DictReader(queue_path.open()))
    out.mkdir(parents=True, exist_ok=True)
    results_path = out / "results.csv"
    done = {}
    if results_path.exists():
        done = {r["candidate_id"]: r for r in csv.DictReader(results_path.open())}
    pending = [q for q in queue if q["candidate_id"] not in done]
    print(f"space routability: {len(done)} done, {len(pending)} pending", flush=True)
    if not pending:
        print("nothing pending", flush=True)
        return 0
    from aizynthfinder.aizynthfinder import AiZynthFinder
    finder = AiZynthFinder(configfile=str(CONFIG))
    finder.stock.select("zinc")
    finder.expansion_policy.select(["uspto", "ringbreaker"])
    finder.filter_policy.select("uspto")
    for q in pending:
        start = time.monotonic()
        res = check_route(finder, q["smiles"])
        if res["status"] in ("solved", "not_found"):
            (out / f"{q['candidate_id']}_routes.json").write_text(
                json.dumps(list(finder.routes.dicts), indent=2) + "\n")
        res.update(candidate_id=q["candidate_id"], cap=q["cap"],
                   elapsed_s=round(time.monotonic() - start, 2))
        done[q["candidate_id"]] = res
        with results_path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            for cid in [x["candidate_id"] for x in queue if x["candidate_id"] in done]:
                writer.writerow({k: done[cid].get(k, "") for k in FIELDS})
        print(json.dumps({k: res.get(k) for k in ("candidate_id", "cap", "status", "steps", "elapsed_s")}), flush=True)
    solved = sum(1 for r in done.values() if r.get("status") == "solved")
    print(f"DONE space routability: {solved}/{len(done)} solved", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
