"""Bounded, lineage-preserving local design campaign; outputs are hypotheses."""
import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import rdFingerprintGenerator

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src/scoring"))
from score_molecules import FKBP12Scorer
from developability_panel import profile
import design_nextgen2 as polar
import design_ketoamide as keto

RDLogger.DisableLog("rdApp.*")
FP = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)


def canonical(smiles):
    mol = Chem.MolFromSmiles(smiles) if isinstance(smiles, str) else None
    if (mol is None or not mol.GetNumAtoms() or len(Chem.GetMolFrags(mol)) != 1
            or any(a.GetAtomicNum() == 0 for a in mol.GetAtoms())):
        return None
    return Chem.MolToSmiles(mol)


def edits(smiles):
    """Single atom edits; explicit parent stereochemistry is retained by RDKit."""
    mol = Chem.MolFromSmiles(smiles)
    for atom in mol.GetAtoms():
        idx = atom.GetIdx()
        replacements = []
        if atom.GetIsAromatic() and atom.GetAtomicNum() == 6 and atom.GetTotalNumHs() == 1:
            replacements = [7]
        elif atom.GetIsAromatic() and atom.GetAtomicNum() == 7 and atom.GetTotalNumHs() == 0:
            replacements = [6]
        elif atom.GetAtomicNum() in (9, 17) and atom.GetDegree() == 1:
            replacements = [17 if atom.GetAtomicNum() == 9 else 9, None]
        elif atom.GetAtomicNum() == 6 and not atom.GetIsAromatic() and atom.GetTotalNumHs() == 3:
            replacements = [None]
        for replacement in replacements:
            rw = Chem.RWMol(mol)
            if replacement is None:
                rw.RemoveAtom(idx)
            else:
                target = rw.GetAtomWithIdx(idx)
                target.SetAtomicNum(replacement)
                target.SetNumExplicitHs(0)
                target.SetNoImplicit(False)
            try:
                product = rw.GetMol()
                Chem.SanitizeMol(product)
                Chem.AssignStereochemistry(product, cleanIt=True, force=True)
                value = canonical(Chem.MolToSmiles(product))
                if value and value != smiles:
                    yield value, f"atom_{idx}_{atom.GetSymbol()}_to_{replacement or 'H'}"
            except (ValueError, RuntimeError):
                continue


def enumerate_templates():
    sulfonyls = dict(polar.SULF)
    sulfonyls.update({"3CN": "c1cccc(C#N)c1", "4py": "c1ccncc1"})
    for (sn, sulf), (pn, pos), (rn, ring) in itertools.product(
            sulfonyls.items(), polar.POS.items(),
            {"piperidine": "N1CCC[C@@H]({P})C1", "pyrrolidine": "N1CC[C@@H]({P})C1"}.items()):
        yield f"O=S(=O)({sulf})" + ring.format(P=pos), "azacycle", f"{sn}/{pn}/{rn}"
    for (an, acyl), (rn, (ring,)), (pn, arm) in itertools.product(
            keto.ACYL.items(), keto.RINGS.items(), keto.ARM.items()):
        yield keto.build(acyl, ring, arm), "ketoamide", f"{an}/{rn}/{pn}"


def annotate(rows, scorer):
    table = pd.DataFrame(rows)
    scores = scorer.score(table.smiles.tolist())
    table = table.merge(scores, on="smiles", validate="one_to_one")
    props = pd.DataFrame([profile(s) for s in table.smiles])
    table = table.merge(props.drop(columns=["valid", "mw", "qed"]), on="smiles", validate="one_to_one")
    reasons = []
    for row in table.itertuples():
        failed = []
        for label, ok in (("domain", row.in_domain), ("classifier", row.binder_prob >= .40),
                          ("sa", row.sa_score <= 4), ("qed", row.qed >= .60),
                          ("logp", 1 <= row.logp <= 4), ("mw", 250 <= row.mw <= 500),
                          ("rules", row.lipinski_pass and row.veber_pass),
                          ("pains", not row.pains_alert), ("novelty", row.ad_tanimoto < .40)):
            if not ok:
                failed.append(label)
        reasons.append(";".join(failed))
    table["strict_rejections"] = reasons
    table["strict_pass"] = table.strict_rejections == ""
    table["exploration_pass"] = (table.in_domain & (table.binder_prob >= .40)
                                 & (table.sa_score <= 4.5) & (table.qed >= .55)
                                 & table.logp.between(0, 4.5) & table.mw.between(250, 500)
                                 & ~table.pains_alert)
    table["evidence_stage"] = "local_model_hypothesis"
    return table


def diverse_pareto(table, count=12):
    """Peel nondominated fronts, then diversify within each front."""
    remaining = table.sort_values("candidate_id").copy()
    selected, fingerprints = [], []
    while len(remaining) and len(selected) < count:
        values = remaining[["pred_pchembl", "qed", "sa_score", "rot_bonds"]].to_numpy()
        values *= np.array([1, 1, -1, -1])
        front = [i for i, v in enumerate(values)
                 if not np.any(np.all(values >= v, axis=1) & np.any(values > v, axis=1))]
        for idx in remaining.iloc[front].sort_values(["pred_pchembl", "candidate_id"], ascending=[False, True]).index:
            row = remaining.loc[idx]
            fp = FP.GetFingerprint(Chem.MolFromSmiles(row.smiles))
            if fingerprints and max(DataStructs.BulkTanimotoSimilarity(fp, fingerprints)) > .85:
                continue
            selected.append(idx)
            fingerprints.append(fp)
            if len(selected) == count:
                break
        remaining = remaining.drop(remaining.iloc[front].index)
    return table.loc[selected].copy()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    scorer = FKBP12Scorer()
    history, source_hashes = set(), {}
    for path in sorted((ROOT / "results/phase2b").glob("*.csv")):
        source_hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
        table = pd.read_csv(path)
        if "smiles" in table:
            history.update(filter(None, map(canonical, table.smiles)))
    leads = pd.read_csv(ROOT / "results/phase2b/FINAL_leads.csv")
    seeds = [canonical(s) for s in leads.smiles]
    references = annotate([{"smiles": s, "candidate_id": f"L{i+1}", "round": 0,
                            "parent": "historical_lead", "edit": "reference"}
                           for i, s in enumerate(seeds)], scorer)
    references.to_csv(out / "reference_rescore.csv", index=False)
    seen, records, lineage = set(), [], []

    def add(smiles, parent, edit, round_id):
        value = canonical(smiles)
        if not value:
            return
        identity = "D" + hashlib.sha256(value.encode()).hexdigest()[:12]
        lineage.append({"candidate_id": identity, "smiles": value, "parent": parent,
                        "edit": edit, "round": round_id})
        if value in seen or len(records) >= 2000:
            return
        seen.add(value)
        records.append({"smiles": value, "candidate_id": identity, "round": round_id,
                        "parent": parent, "edit": edit, "seen_in_project": value in history})

    for smiles, family, label in enumerate_templates():
        add(smiles, family, label, 1)
    for seed in seeds:
        for smiles, edit in edits(seed):
            add(smiles, seed, edit, 1)
    first = annotate(records, scorer)
    first.to_csv(out / "round1.csv", index=False)
    parents = diverse_pareto(first[first.exploration_pass], 24)
    print(f"Round 1: {len(first)} structures; strict={first.strict_pass.sum()}; exploration={first.exploration_pass.sum()}", flush=True)
    before = len(records)
    for row in parents.itertuples():
        for smiles, edit in edits(row.smiles):
            add(smiles, row.candidate_id, edit, 2)
    second = annotate(records[before:], scorer) if len(records) > before else first.iloc[:0].copy()
    second.to_csv(out / "round2.csv", index=False)
    all_rows = pd.concat([first, second], ignore_index=True)
    all_rows.to_csv(out / "all_candidates.csv", index=False)
    pd.DataFrame(lineage).to_csv(out / "lineage.csv", index=False)
    strict = diverse_pareto(all_rows[all_rows.strict_pass & ~all_rows.seen_in_project], 12)
    explore = diverse_pareto(all_rows[all_rows.exploration_pass & ~all_rows.strict_pass & ~all_rows.seen_in_project], 12)
    strict.to_csv(out / "strict_shortlist.csv", index=False)
    explore.to_csv(out / "exploration_shortlist.csv", index=False)
    selected = pd.concat([strict.assign(selection_tier="strict"), explore.assign(selection_tier="exploration")])
    selected.to_csv(out / "gpu_queue.csv", index=False)
    data = [[row.smiles, row.candidate_id] for row in selected.itertuples()]
    data += [[s, f"historical_L{i+1}_control"] for i, s in enumerate(seeds)]
    # Same-protocol controls; old scores are not substituted for new measurements.
    frozen = json.loads((ROOT / "src/config/gnina_campaigns.json").read_text())
    control = frozen["colab_gnina_gate"]["data"]
    config = {"name": out.name, "kind": "candidate", "exhaustiveness": 8, "num_modes": 5}
    runtime = (ROOT / "src/scoring/gnina_runtime.py").read_text()
    for name, batch in (("colab_candidates.py", data), ("colab_controls.py", control)):
        (out / name).write_text(runtime + "\nDATA = " + repr(batch) + "\nCONFIG = " + repr(config)
                               + "\nif __name__ == '__main__':\n    run_campaign(DATA, CONFIG)\n")
    manifest = {"stage": "awaiting_route_and_gpu_validation", "rounds": 2,
                "generated_unique": len(all_rows), "new_to_project": int((~all_rows.seen_in_project).sum()),
                "strict_pass": int(all_rows.strict_pass.sum()), "strict_new_selected": len(strict),
                "exploration_selected": len(explore), "source_hashes": source_hashes,
                "model_hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in (ROOT / "models").glob("fkbp12_rf_*.joblib")},
                "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "success_claim": False}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k: v for k, v in manifest.items() if not isinstance(v, dict)}, indent=2), flush=True)


if __name__ == "__main__":
    main()
