"""Colab driver for the upgraded MD protocol's infrastructure smoke test.

This validates setup, docking, NVT/NPT context reinitialization, production, and metric
emission. The 0.02 ns trajectory is not scientific evidence and must never be promoted
to a candidate result.
"""
import subprocess

SMILES = "COc1ccc(S(=O)(=O)N2CCC[C@@H](c3ccc(F)c(F)c3)C2)cc1"
CMD = [
    "/content/bin/micromamba", "run", "-p", "/content/mm/envs/md",
    "python", "/content/colab_md.py", SMILES, "0.02", "1101",
    "--run-kind", "smoke",
]


def main() -> int:
    print("STEP upgraded-MD smoke: R2-v2, 0.02 ns, seed 1101", flush=True)
    result = subprocess.run(CMD, text=True, capture_output=True)
    if result.stdout:
        print(result.stdout, flush=True)
    if result.stderr:
        print("[stderr]", result.stderr, flush=True)
    ok = (result.returncode == 0
          and result.stdout.count("===MD_RESULT_BEGIN===") == 1
          and result.stdout.count("===MD_RESULT_END===") == 1)
    print("===MD_SMOKE_OK===" if ok else "===MD_SMOKE_FAIL===", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
