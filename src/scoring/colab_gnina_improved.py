#!/usr/bin/env python
"""GNINA scoring of the 2026-08 IMPROVED analogs vs R2 control (rigidified + low-logP).
Tests whether today's lead-optimization (fewer rotatable bonds for pose stability;
lower logP for developability) preserves affinity. Anchors: R2 (control, prior 6.70),
L1 (prior 7.04), aspirin (negative). Same batched method as colab_gnina_retro.py.
Paste into Colab T4; salvage ===CAND_BEGIN===..===CAND_END===."""
import subprocess, urllib.request, json
from pathlib import Path
WORK = Path("/content/gnina"); WORK.mkdir(parents=True, exist_ok=True)
DATA = json.loads('[["O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](c2ccc(F)c(F)c2)C1","aryl_CC_rigid_rotB3"], ["O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](Oc2ccc(F)c(F)c2)C1","aryloxy_O_rigid_rotB4"], ["COc1ccc(S(=O)(=O)N2CCC[C@@H](OCc3ccc(F)c(F)c3)C2)cc1","4OMe_lowlogP_3.34"], ["N#Cc1ccc(S(=O)(=O)N2CCC[C@@H](OCc3ccc(F)c(F)c3)C2)cc1","4CN_backup"], ["O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1","R2_control_prior6.70"], ["CC(C)(C)C(=O)C(=O)N1CCCCC1N1CCCC1N1CCC[C@H]1CC(N)=O","L1_anchor_prior7.04"], ["CC(=O)Oc1ccccc1C(=O)O","aspirin_neg"]]')
def sh(cmd, timeout=None):
    r=subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    return r
def main():
    sh("pip -q install rdkit 2>/dev/null || true", timeout=300)
    from rdkit import Chem, RDLogger
    from rdkit.Chem import AllChem
    RDLogger.DisableLog("rdApp.*")
    if not (WORK/"rec.pdb").exists():
        raw=urllib.request.urlopen("https://files.rcsb.org/download/1FKF.pdb",timeout=60).read().decode()
        (WORK/"rec.pdb").write_text("\n".join(l for l in raw.splitlines() if l.startswith("ATOM"))+"\n")
        (WORK/"ref.pdb").write_text("\n".join(l for l in raw.splitlines() if l.startswith("HETATM") and l[17:20].strip()=="FK5")+"\n")
    if not (WORK/"gnina").exists():
        sh("wget -q https://github.com/gnina/gnina/releases/download/v1.3/gnina -O /content/gnina/gnina && chmod +x /content/gnina/gnina")
    print("STEP embedding", flush=True)
    w=Chem.SDWriter(str(WORK/"c.sdf")); order=[]
    for i,(smi,tag) in enumerate(DATA):
        m=Chem.MolFromSmiles(smi)
        if not m: continue
        m=Chem.AddHs(m)
        if AllChem.EmbedMolecule(m,randomSeed=42,maxAttempts=50,useRandomCoords=True)!=0: continue
        try: AllChem.MMFFOptimizeMolecule(m,maxIters=200)
        except Exception: pass
        m.SetProp("_Name",f"c{i}"); w.write(m); order.append((i,smi,tag))
    w.close(); print(f"embedded {len(order)}/{len(DATA)}", flush=True)
    out=WORK/"cd.sdf"; print("STEP gnina", flush=True)
    sh(f"timeout 2400 /content/gnina/gnina -r {WORK}/rec.pdb -l {WORK}/c.sdf --autobox_ligand {WORK}/ref.pdb -o {out} --cnn_scoring rescore --exhaustiveness 8 --num_modes 5 --seed 42 2>&1 | tail -2")
    best={}
    if out.exists():
        for mol in Chem.SDMolSupplier(str(out)):
            if mol is None: continue
            nm=mol.GetProp("_Name"); a=float(mol.GetProp("CNNaffinity")) if mol.HasProp("CNNaffinity") else None
            if a is not None and (nm not in best or a>best[nm]): best[nm]=a
    print("\n===CAND_BEGIN===", flush=True)
    for i,smi,tag in order: print(f"{best.get(f'c{i}')}\t{tag}\t{smi}", flush=True)
    print("===CAND_END===", flush=True)
if __name__=="__main__": raise SystemExit(main())
