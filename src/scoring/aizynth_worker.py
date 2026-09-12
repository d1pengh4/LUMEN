"""Persistent AiZynthFinder retrosynthesis worker (runs in the `aizynth` conda env).

Loads the USPTO models + ZINC stock ONCE (~35 s), then answers per-SMILES
catalog-route-solvability queries over a stdin/stdout line protocol so a genetic
algorithm in the `lumen` env can use real retrosynthesis as an in-loop gate
(instead of the weak SA-score proxy — see docs/research-log/2026-07-04-G4-*).

Protocol (marker-prefixed so it is robust to library stdout noise):
  stdout `###READY`                     once the finder is initialised
  stdin  `<canonical_smiles>`           one query per line
  stdout `###RES\t<JSON>`              smiles, status, solved, steps, error
An empty stdin line / EOF shuts the worker down. Responses are JSON with explicit status; errors have solved=null.
"""
import sys
import json
from retro_status import check_route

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
        result = check_route(finder, smi)
        print("###RES\t" + json.dumps(result), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
