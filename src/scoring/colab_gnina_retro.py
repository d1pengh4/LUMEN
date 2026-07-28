#!/usr/bin/env python
"""GNINA validation of the routable LEAD SERIES / Markush genus (2026-07-28).

The batch retro screen (retro_screen.py) + scaffold_genus.py surfaced a catalog-routable,
model-agreed, novel chemical SERIES: N-(arylsulfonyl)-3-(3,4-difluorobenzyloxy)-azacycle
(pyrrolidine/piperidine), 9 developable members, best ML pred_pchembl 6.38. pred_pchembl
is only the fast ML proxy; the ADOPTED affinity ranker is GNINA CNNaffinity (enrichment
ROC-AUC 0.799). This script GNINA-rescores the whole genus to find which member is BOTH
routable AND high-affinity -- the compound class that breaks the affinity<->synthesizability
trade-off and would anchor a composition-of-matter provisional.

SAR note (resolved): the high-ML-confidence members (binder_prob 0.67-0.71) are the ones
labelled *_acetal below -- their ether sits alpha to the ring N, making a labile N,O-acetal
that is ALSO unroutable (deep retro fails). They are kept here only to see whether GNINA
also over-rates them (informative negative); the VIABLE sub-series is the 3-(arylmethoxy)
stable ethers (labelled *_routable / *_stable). Also included: R1 (the both-selectivity-
handles outlier, pred 7.02 but binder_prob 0.32), L1 anchor (prior GNINA 7.21), and aspirin
as a negative reference. STOP-criterion currency: CNNaffinity >= 7.0.
Paste into a Colab T4 session. Salvage the ===CAND_BEGIN===..===CAND_END=== block.
"""
import subprocess, urllib.request, json, os
from pathlib import Path
WORK = Path("/content/gnina"); WORK.mkdir(parents=True, exist_ok=True)
DATA = json.loads('[["O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1", "genus_routable_stable_pred6.38_bp0.41"], ["O=S(=O)(c1ccccc1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1", "genus_routable_stable_pred6.24_bp0.41"], ["O=S(=O)(c1ccccc1)N1CCCCC1OCc1ccc(F)c(F)c1", "genus_acetal_labile_pred6.12_bp0.71"], ["Cc1ccc(S(=O)(=O)N2CCCCC2OCc2ccc(F)c(F)c2)cc1", "genus_acetal_labile_pred6.13_bp0.70"], ["Cc1cccc(S(=O)(=O)N2CCCCC2OCc2ccc(F)c(F)c2)c1", "genus_acetal_labile_pred6.12_bp0.68"], ["O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCCCC1OCc1ccc(F)c(F)c1", "genus_acetal_labile_pred6.24_bp0.67"], ["Cc1ccc(S(=O)(=O)N2CCC[C@@H](OCc3ccc(F)c(F)c3)C2)cc1", "genus_stable_noRoute_pred6.26_bp0.41"], ["Cc1cccc(S(=O)(=O)N2CCC[C@@H](OCc3ccc(F)c(F)c3)C2)c1", "genus_stable_noRoute_pred6.26_bp0.40"], ["N#Cc1ccc(S(=O)(=O)N2CCC[C@@H](OCc3ccc(F)c(F)c3)C2)cc1", "genus_stable_noRoute_pred6.23_bp0.39"], ["CC(C)(C)C(=O)C(=O)N1CCC[C@H]1c1cccc(-c2ccc(Cl)nc2)c1", "R1_bothHandles_pred7.02_bp0.32"], ["CC(C)(C)C(=O)C(=O)N1CCCCC1N1CCCC1N1CCC[C@H]1CC(N)=O", "L1_ref_prior7.21"], ["CC(=O)Oc1ccccc1C(=O)O", "aspirin_neg_ref"]]')

def sh(cmd, check=False, timeout=None):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if r.stderr and check: print("[err]", r.stderr[-500:], flush=True)
    return r

def main():
    sh("pip -q install rdkit 2>/dev/null || true", timeout=300)
    from rdkit import Chem, RDLogger
    from rdkit.Chem import AllChem
    RDLogger.DisableLog("rdApp.*")
    if not (WORK / "rec.pdb").exists():
        raw = urllib.request.urlopen("https://files.rcsb.org/download/1FKF.pdb", timeout=60).read().decode()
        (WORK / "rec.pdb").write_text("\n".join(l for l in raw.splitlines() if l.startswith("ATOM")) + "\n")
        (WORK / "ref.pdb").write_text("\n".join(l for l in raw.splitlines() if l.startswith("HETATM") and l[17:20].strip() == "FK5") + "\n")
    if not (WORK / "gnina").exists():
        sh("wget -q https://github.com/gnina/gnina/releases/download/v1.3/gnina -O /content/gnina/gnina && chmod +x /content/gnina/gnina")
    print("STEP embedding candidates", flush=True)
    w = Chem.SDWriter(str(WORK / "cand.sdf")); order = []
    for i, (smi, src) in enumerate(DATA):
        m = Chem.MolFromSmiles(smi)
        if m is None: continue
        m = Chem.AddHs(m)
        if AllChem.EmbedMolecule(m, randomSeed=42, maxAttempts=50, useRandomCoords=True) != 0: continue
        try: AllChem.MMFFOptimizeMolecule(m, maxIters=200)
        except Exception: pass
        m.SetProp("_Name", f"c{i}"); w.write(m); order.append((i, smi, src))
    w.close()
    print(f"embedded {len(order)}/{len(DATA)}", flush=True)
    out = WORK / "cand_docked.sdf"
    print("STEP gnina docking candidates", flush=True)
    sh(f"timeout 3000 /content/gnina/gnina -r {WORK}/rec.pdb -l {WORK}/cand.sdf --autobox_ligand {WORK}/ref.pdb "
       f"-o {out} --cnn_scoring rescore --exhaustiveness 8 --num_modes 5 --seed 42 2>&1 | tail -3")
    print("STEP done, parsing", flush=True)
    best = {}
    if out.exists():
        for mol in Chem.SDMolSupplier(str(out)):
            if mol is None: continue
            nm = mol.GetProp("_Name"); a = float(mol.GetProp("CNNaffinity")) if mol.HasProp("CNNaffinity") else None
            if a is not None and (nm not in best or a > best[nm]): best[nm] = a
    print("\n===CAND_BEGIN===", flush=True)
    for i, smi, src in order:
        print(f"{best.get(f'c{i}')}\t{src}\t{smi}", flush=True)
    print("===CAND_END===", flush=True)

if __name__ == "__main__": raise SystemExit(main())
