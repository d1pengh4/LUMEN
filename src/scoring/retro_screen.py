"""Parallel batch retrosynthesis screen (runs in the `aizynth` conda env).

Reads results/phase2b/retro_screen_candidates.csv (SA-ascending) and asks AiZynthFinder,
in parallel, which are catalog-routable. Writes each result immediately (unbuffered) so
progress is monitorable. RAM-limited machine -> few workers; 30 s/molecule cap (screen
fidelity; winners re-verified with a deep search later).

Out: results/phase2b/retro_screen_results.csv  (smiles, solved, steps)
"""
import csv
import sys
import time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CFG = str(ROOT / "results" / "synthesis" / "aizynth" / "config_screen.yml")
CAND = ROOT / "results" / "phase2b" / "retro_screen_candidates.csv"
OUT = ROOT / "results" / "phase2b" / "retro_screen_results.csv"

_finder = None
_init_error = None


def _init():
    global _finder, _init_error
    try:
        from aizynthfinder.aizynthfinder import AiZynthFinder
        _finder = AiZynthFinder(configfile=CFG)
        _finder.stock.select("zinc")
        _finder.expansion_policy.select(["uspto", "ringbreaker"])
        _finder.filter_policy.select("uspto")
        _init_error = None
    except Exception as exc:
        # Let the worker report errors; Pool otherwise endlessly respawns a
        # worker whose initializer raises (e.g. a missing model/configuration).
        _init_error = f"{type(exc).__name__}: {exc}"


def _check(smi):
    from retro_status import check_route
    if _init_error is not None:
        return {"smiles": smi, "status": "error", "solved": None,
                "steps": None, "error": _init_error}
    return check_route(_finder, smi)


def main() -> int:
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    import pandas as pd
    smis = pd.read_csv(CAND)["smiles"].tolist()      # already SA-ascending
    n = len(smis)
    print(f"[screen] {n} candidates, {k} workers, 30 s cap", flush=True)
    t0 = time.time()
    done = solved = errors = 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if not smis or k < 1:
        raise ValueError("Nonempty input and positive worker count required")
    with Pool(k, initializer=_init) as pool, open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=['smiles', 'status', 'solved', 'steps', 'error'])
        wr.writeheader()
        fh.flush()
        for result in pool.imap_unordered(_check, smis):
            done += 1
            solved += result['status'] == 'solved'
            errors += result['status'] in ('error', 'timeout')
            wr.writerow(result)
            fh.flush()
            print(f"[{done}/{n}] {result['status']} solved={solved} errors={errors}", flush=True)
    print(f"[done] {solved}/{n} routable in {time.time()-t0:.0f}s -> {OUT}", flush=True)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
