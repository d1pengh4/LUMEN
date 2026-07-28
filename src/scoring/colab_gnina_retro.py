#!/usr/bin/env python
"""GNINA validation of the retrosynthesis-screen ROUTABLE candidates (2026-07-28).

The batch retro screen (src/scoring/retro_screen.py) found 7 catalog-routable molecules
in the developable/in-domain pool, best ML pred_pchembl 7.02. pred_pchembl is only the
fast ML proxy; the ADOPTED affinity ranker is GNINA CNNaffinity (enrichment ROC-AUC
0.799). This script GNINA-rescores those 7 routable molecules to see whether any is
BOTH catalog-routable AND high-affinity -- the compound class the pipeline has never
produced (would break the affinity<->synthesizability trade-off).

Anchor: L1 (the current best lead, prior GNINA 7.21) is included as an in-run reference so
the routable candidates are calibrated against a known high-GNINA molecule in the same run.
STOP-criterion currency: CNNaffinity >= 7.0. Same batched method as colab_gnina_hq.py.
Paste into a Colab T4 session. Salvage the ===CAND_BEGIN===..===CAND_END=== block.
"""
import subprocess, urllib.request, json, os
from pathlib import Path
WORK = Path("/content/gnina"); WORK.mkdir(parents=True, exist_ok=True)
DATA = json.loads('[["CC(C)(C)C(=O)C(=O)N1CCC[C@H]1c1cccc(-c2ccc(Cl)nc2)c1", "routable_pred7.02"], ["O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1", "routable_pred6.38"], ["Cc1ccc(CN2CCC[C@@H](CCCC(=O)O)C2)cc1", "routable_pred6.25"], ["O=S(=O)(c1ccccc1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1", "routable_pred6.24"], ["CCc1cccc(C2CCCN2S(=O)(=O)c2ccc(C3(C)CCCC3)cc2)c1", "routable_pred6.21"], ["CC1(c2ccc(S(=O)(=O)N3CCCC3c3cc(F)c(F)cc3F)cc2)CCCC1", "routable_pred6.21"], ["CC(C)(C)C(=O)C(=O)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1", "routable_pred6.18"], ["CC(C)(C)C(=O)C(=O)N1CCCCC1N1CCCC1N1CCC[C@H]1CC(N)=O", "L1_ref_prior7.21"]]')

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
