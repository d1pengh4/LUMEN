"""G4-breakthrough attempt: retrosynthesis-IN-THE-LOOP GA (local, CPU, frugal).

The project's central open problem (docs/research-log/2026-07-04-G4-retrosynthesis.md)
is an affinity<->synthesizability trade-off: the high-GNINA leads L1-L3 have novel
cores AiZynthFinder cannot route to catalog stock, while every readily-synthesizable
candidate caps at ~known-active affinity (and the best one fails MD). A prior attempt
(ga_optimize_synth.py) constrained on the SA *score* and failed: SA<=3.5 is a weak
proxy (9/10 SA-easy winners still had no catalog route). That log's own conclusion:

    "retrosynthesis (not SA) must be the in-loop filter to actually break it."

This script does exactly that. Same BRICS-GA machinery + hard developability/domain
gates as ga_optimize_synth, but the synthesizability gate is a REAL AiZynthFinder
catalog-route check (via a persistent worker in the `aizynth` env), and the fragment
pool is seeded with known catalog-routable molecules so recombination is biased toward
routable chemistry by construction. A hard binder_prob>=0.35 gate keeps the
regressor/classifier in agreement (the log flagged disagreement as untrustworthy).

Winners still need GNINA + MD + a selectivity-handle docking check downstream; this
script's job is to find developable, in-domain, model-agreed, potent, AND actually
catalog-routable molecules -- the class the pipeline has never produced.

Run:  conda run -n lumen python src/generation/ga_optimize_retro.py [--smoke]
Out:  results/phase2b/ga_retro_optimized.csv
"""
from __future__ import annotations

import itertools
import json
import selectors
import random
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import BRICS

RDLogger.DisableLog("rdApp.*")
random.seed(42)
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "scoring"))
from score_molecules import FKBP12Scorer  # noqa: E402
from pipeline_io import read_candidate_pool
from synth_feasibility import analyze  # noqa: E402

PROC = ROOT / "data" / "processed"
N_GEN = 6
POP = 40
OFFSPRING = 300
# v2: relaxed gates (v1 was too strict -> retro budget never reached the routable
# region). Key fix is in retro_filter: spend the expensive AiZynth budget on the
# LOWEST-SA (most-likely-routable) candidates first, not the highest-potency ones.
AD_MIN, AD_MAX, QED_MIN, BINDER_MIN = 0.30, 0.65, 0.50, 0.35
MW_MIN, MW_MAX = 250, 500
RETRO_PER_GEN = 20          # cap on (expensive) AiZynth calls per generation
SA_RETRO_MAX = 4.0          # don't waste a 60 s AiZynth timeout on obviously-hard SA

# Known catalog-routable molecules (AiZynthFinder-solved) -> fragment donors + seeds.
# 7 from the pool screen + 1 from the SA-constrained GA (see G4 retrosynthesis log).
SOLVED_SEEDS = [
    "O=C(O)CCCCN(CCO)c1cccc(F)c1F",
    "CC1([C@H](Cc2cccc(Cl)c2)OCCNC(=O)O)CCC1",
    "Cc1ccc(CN2CCC[C@@H](CCCC(=O)O)C2)cc1",
    "C1CCC(C[C@H]2CCCS2)CC1",
    "CCC(=O)CC[C@H](C)C(=O)O",
    "O=C(O)CNc1ccccc1",
    "O=C(O)Cc1ccccc1",
    "CC(C)(C)C(=O)C(=O)N1CCC[C@H]1c1cccc(-c2ccc(Cl)nc2)c1",
]


class RetroWorker:
    """Persistent AiZynthFinder solvability oracle (runs in the `aizynth` env)."""

    def __init__(self) -> None:
        self.p = subprocess.Popen(
            ["conda", "run", "--no-capture-output", "-n", "aizynth",
             "python", "-u", "src/scoring/aizynth_worker.py"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            bufsize=0, cwd=str(ROOT))
        self._buffer = b""
        if self._response("###READY", 180) != "###READY":
            raise RuntimeError("AiZynth worker never reported READY")
        self.cache: dict[str, bool] = {}
        self.calls = 0

    def solved(self, smi: str) -> bool:
        if smi in self.cache:
            return self.cache[smi]
        self.calls += 1
        self.p.stdin.write((smi + "\n").encode())
        self.p.stdin.flush()
        line = self._response("###RES", 180)
        result = json.loads(line.split("\t", 1)[1])
        if result.get("smiles") != smi or result.get("status") not in ("solved", "not_found"):
            self.close()
            raise RuntimeError(f"Unusable retrosynthesis response: {result}")
        res = result['status'] == 'solved'
        self.cache[smi] = res
        return res

    def _response(self, marker, timeout):
        # A text-buffered stream can hide unread lines from select(), so the
        # worker uses a binary, unbuffered pipe and this reader keeps its own buffer.
        deadline = time.monotonic() + timeout
        with selectors.DefaultSelector() as selector:
            selector.register(self.p.stdout, selectors.EVENT_READ)
            while True:
                while b"\n" in self._buffer:
                    raw, self._buffer = self._buffer.split(b"\n", 1)
                    line = raw.decode().strip()
                    if line.startswith(marker):
                        return line
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    self.close()
                    raise TimeoutError("AiZynth worker response timed out")
                chunk = self.p.stdout.read(4096)
                if not chunk:
                    self.close()
                    raise RuntimeError("AiZynth worker exited before response")
                self._buffer += chunk

    def close(self) -> None:
        try:
            self.p.stdin.write(b"\n")
            self.p.stdin.flush()
        except Exception:
            pass
        self.p.terminate()
        try:
            self.p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.p.kill()
            self.p.wait(timeout=5)
        self.p.stdin.close()
        self.p.stdout.close()


def canon(smis: list[str]) -> list[str]:
    out, seen = [], set()
    for smi in smis:
        m = Chem.MolFromSmiles(smi)
        if m:
            c = Chem.MolToSmiles(m)
            if c not in seen:
                seen.add(c)
                out.append(c)
    return out


def seed_smiles() -> list[str]:
    s = list(SOLVED_SEEDS)
    for p in [ROOT / "results" / "phase2b" / "gaopt_full.csv",
              ROOT / "results" / "phase2b" / "ga_optimized_r2.csv",
              ROOT / "results" / "phase2b" / "ga_synth_optimized.csv",
              ROOT / "results" / "phase2b" / "gen600_developable.csv"]:
        if p.exists():
            s += read_candidate_pool(p)["smiles"].tolist()
    return canon(s)


def fragments(pop: list[str]) -> list:
    frags = set()
    for smi in pop:
        m = Chem.MolFromSmiles(smi)
        if m:
            try:
                frags |= set(BRICS.BRICSDecompose(m))
            except Exception:
                pass
    return [m for m in (Chem.MolFromSmiles(f) for f in sorted(frags)) if m is not None]


_DONOR_FRAGS = None


def donor_fragments() -> list:
    """Anchor + known-routable fragments, to bias breeding toward catalog chemistry."""
    global _DONOR_FRAGS
    if _DONOR_FRAGS is None:
        p = PROC / "fkbp12_druglike_anchors.csv"
        anchors = pd.read_csv(p)["canonical_smiles"].tolist() if p.exists() else []
        _DONOR_FRAGS = fragments(anchors) + fragments(SOLVED_SEEDS)
    return _DONOR_FRAGS


def breed(pop: list[str], n: int) -> list[str]:
    frags = fragments(pop) + donor_fragments()
    if len(frags) < 2:
        return []
    # Use the seeded run-level RNG; never reseed from system entropy.
    builder = BRICS.BRICSBuild(frags, onlyCompleteMols=True, scrambleReagents=True)
    kids, seen = [], set()
    for m in itertools.islice(builder, n * 8):
        if m is None:
            continue
        try:
            Chem.SanitizeMol(m)
        except Exception:
            continue
        smi = Chem.MolToSmiles(m)
        if smi not in seen:
            seen.add(smi)
            kids.append(smi)
        if len(kids) >= n:
            break
    return kids


def cheap_gate(scorer: FKBP12Scorer, smis: list[str]) -> pd.DataFrame:
    df = scorer.score(smis)
    df = df[df.valid]
    ok = df[df.in_domain & (df.ad_tanimoto >= AD_MIN) & (df.ad_tanimoto <= AD_MAX) &
            (df.qed >= QED_MIN) & (df.binder_prob >= BINDER_MIN) &
            (df.mw >= MW_MIN) & (df.mw <= MW_MAX)].copy()
    if len(ok):
        ok["sa_score"] = ok.smiles.map(lambda s: analyze(s).get("sa_score", 99))
    return ok.sort_values("pred_pchembl", ascending=False)


def retro_filter(cur: pd.DataFrame, worker: RetroWorker, budget: int) -> pd.DataFrame:
    """Keep only catalog-routable rows. Spend the expensive AiZynth budget on the
    LOWEST-SA (most-likely-routable) candidates first -- the v1 bug was checking the
    highest-potency (=novel-core=unroutable) ones and never reaching the routable region."""
    if not len(cur):
        return cur
    keep = []
    spent = 0
    # already-known-routable rows are free to keep
    for _, row in cur.iterrows():
        if worker.cache.get(row.smiles) is True:
            keep.append(row)
    # spend budget on uncached, SA-eligible candidates, easiest-to-make first
    todo = cur[(~cur.smiles.isin(worker.cache)) & (cur.sa_score <= SA_RETRO_MAX)]
    for _, row in todo.sort_values("sa_score").iterrows():
        if spent >= budget:
            break
        spent += 1
        if worker.solved(row.smiles):
            keep.append(row)
    return pd.DataFrame(keep) if keep else cur.iloc[0:0].copy()


def main() -> int:
    random.seed(42)
    BRICS.random.seed(42)
    (ROOT / "results" / "phase2b").mkdir(parents=True, exist_ok=True)
    smoke = "--smoke" in sys.argv
    scorer = FKBP12Scorer()
    print("[init] starting AiZynth worker (loads ZINC stock, ~35 s)...", flush=True)
    worker = RetroWorker()
    try:
        return run_search(scorer, worker, smoke)
    finally:
        worker.close()


def run_search(scorer, worker, smoke):
    print("[init] worker READY", flush=True)

    if smoke:
        for smi in ["CC(=O)Oc1ccccc1C(=O)O",                       # solvable
                    "C=C[C@H]1CNC(=O)[C@@H]2CCC[C@H]1N2"]:         # unsolvable core
            t = time.time()
            print(f"[smoke] solved={worker.solved(smi)} ({time.time()-t:.1f}s) {smi}", flush=True)
        return 0

    CAND_POOL = 150            # SA-prioritised retro searches this many top-potency cands
    seeds = seed_smiles()
    print(f"[seed] {len(seeds)} unique seeds", flush=True)
    cur = cheap_gate(scorer, seeds)
    cur = retro_filter(cur.head(CAND_POOL), worker, RETRO_PER_GEN)
    print(f"[gen 0] routable seeds kept: {len(cur)} "
          f"(best pred {cur.pred_pchembl.max():.3f})" if len(cur) else "[gen 0] no routable seeds",
          flush=True)

    best_hist = []
    for gen in range(N_GEN):
        t0 = time.time()
        base = list(cur.smiles.head(POP)) if len(cur) else seeds
        kids = breed(base, OFFSPRING)
        scored = cheap_gate(scorer, kids)
        merged = pd.concat([cur, scored], ignore_index=True).drop_duplicates("smiles")
        merged = merged.sort_values("pred_pchembl", ascending=False)
        # SA-prioritised retro over a wide potency pool, keep only routable
        merged = retro_filter(merged.head(CAND_POOL), worker, RETRO_PER_GEN)
        cur = merged.sort_values("pred_pchembl", ascending=False).head(POP).reset_index(drop=True)
        best = cur.pred_pchembl.max() if len(cur) else float("nan")
        best_hist.append(best)
        print(f"[gen {gen+1}] routable pop {len(cur)}, best pred_pchembl {best:.3f}, "
              f"AiZynth calls total {worker.calls}, {time.time()-t0:.0f}s", flush=True)

    out = ROOT / "results" / "phase2b" / "ga_retro_optimized.csv"
    cur.to_csv(out, index=False)
    print(f"\n[traj] best pred_pchembl: {[round(x, 2) for x in best_hist]}", flush=True)
    print(f"[done] wrote {len(cur)} catalog-routable molecules -> {out}", flush=True)
    if len(cur):
        cols = ["pred_pchembl", "binder_prob", "qed", "ad_tanimoto", "mw", "smiles"]
        print("\nTop 10 (routable + model-agreed + developable + in-domain):", flush=True)
        print(cur.head(10)[cols].to_string(index=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
