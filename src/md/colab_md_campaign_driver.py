"""Run a provenance-preserving R2-v2 replicated-MD pilot in one Colab session.

Three 5 ns replicas are a protocol/variance pilot, not the final stability gate. Each
replica gets an independent embedding, docking, velocity seed, trajectory, and log.
Successful logs are stored under /content/md_campaign for explicit download.
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

SMILES = "COc1ccc(S(=O)(=O)N2CCC[C@@H](c3ccc(F)c(F)c3)C2)cc1"
SEEDS = (1101, 2202, 3303)
NS = 5.0
OUT = Path("/content/md_campaign")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    campaign = Path(tempfile.mkdtemp(prefix="R2v2_", dir=OUT))
    print(f"STEP campaign_dir = {campaign}", flush=True)
    failures = []
    for seed in SEEDS:
        print(f"STEP replica seed={seed} production_ns={NS}", flush=True)
        command = [
            "/content/bin/micromamba", "run", "-p", "/content/mm/envs/md",
            "python", "/content/colab_md.py", SMILES, str(NS), str(seed),
            "--work-dir", str(campaign / f"seed{seed}"), "--run-kind", "pilot",
        ]
        result = subprocess.run(command, text=True, capture_output=True)
        log = campaign / f"R2v2_seed{seed}_{NS:g}ns.log"
        log.write_text(result.stdout + ("\n[stderr]\n" + result.stderr if result.stderr else ""))
        if result.stdout:
            marker = result.stdout.split("===MD_RESULT_BEGIN===")[-1]
            print(marker[-2000:], flush=True)
        if (result.returncode != 0
                or result.stdout.count("===MD_RESULT_BEGIN===") != 1
                or result.stdout.count("===MD_RESULT_END===") != 1):
            failures.append(seed)
            print(f"[FAIL] seed={seed} rc={result.returncode} log={log}", flush=True)
        else:
            print(f"[PASS infrastructure] seed={seed} log={log}", flush=True)
    print(f"===MD_CAMPAIGN_DONE=== replicas={len(SEEDS)} failures={failures}", flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
