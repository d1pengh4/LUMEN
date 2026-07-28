"""Persistent AiZynthFinder retrosynthesis worker (runs in the `aizynth` conda env).

Loads the USPTO models + ZINC stock ONCE (~35 s), then answers per-SMILES
catalog-route-solvability queries over a stdin/stdout line protocol so a genetic
algorithm in the `lumen` env can use real retrosynthesis as an in-loop gate
(instead of the weak SA-score proxy — see docs/research-log/2026-07-04-G4-*).

Protocol (marker-prefixed so it is robust to library stdout noise):
  stdout `###READY`                     once the finder is initialised
  stdin  `<canonical_smiles>`           one query per line
  stdout `###RES\t<smiles>\t<0|1>\t<steps>`   solved flag + best-route steps
An empty stdin line / EOF shuts the worker down. Errors -> solved=0, steps=-1.
"""
import sys

CFG = "results/synthesis/aizynth/config_fast.yml"


def main() -> int:
    from aizynthfinder.aizynthfinder import AiZynthFinder
    finder = AiZynthFinder(configfile=CFG)
    finder.stock.select("zinc")
    finder.expansion_policy.select(["uspto", "ringbreaker"])
    finder.filter_policy.select("uspto")
    print("###READY", flush=True)

    for line in sys.stdin:
        smi = line.strip()
        if not smi:
            break
        try:
            finder.target_smiles = smi
            finder.tree_search()
            finder.build_routes()
            st = finder.extract_statistics()
            solved = 1 if st["is_solved"] else 0
            steps = st.get("number_of_steps", -1)
        except Exception:
            solved, steps = 0, -1
        print(f"###RES\t{smi}\t{solved}\t{steps}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
