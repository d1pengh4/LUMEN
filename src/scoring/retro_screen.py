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


def _init():
    global _finder
    from aizynthfinder.aizynthfinder import AiZynthFinder
    _finder = AiZynthFinder(configfile=CFG)
    _finder.stock.select("zinc")
    _finder.expansion_policy.select(["uspto", "ringbreaker"])
    _finder.filter_policy.select("uspto")


def _check(smi):
    try:
        _finder.target_smiles = smi
        _finder.tree_search()
        _finder.build_routes()
        st = _finder.extract_statistics()
        return smi, (1 if st["is_solved"] else 0), st.get("number_of_steps", -1)
    except Exception:
        return smi, 0, -1


def main() -> int:
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    import pandas as pd
    smis = pd.read_csv(CAND)["smiles"].tolist()      # already SA-ascending
    n = len(smis)
    print(f"[screen] {n} candidates, {k} workers, 30 s cap", flush=True)
    t0 = time.time()
    done = solved = 0
    with Pool(k, initializer=_init) as pool, open(OUT, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["smiles", "solved", "steps"])
        fh.flush()
        for smi, sv, steps in pool.imap_unordered(_check, smis):
            done += 1
            solved += sv
            wr.writerow([smi, sv, steps])
            fh.flush()
            if sv or done % 10 == 0:
                print(f"[{done}/{n}] solved_total={solved} "
                      f"({'ROUTABLE' if sv else 'no'} steps={steps}) "
                      f"{time.time()-t0:.0f}s", flush=True)
    print(f"[done] {solved}/{n} routable in {time.time()-t0:.0f}s -> {OUT}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
