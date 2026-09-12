"""Strict boundaries for local pipeline artifacts; no scientific interpretation."""
import re
import hashlib
import json
from pathlib import Path


def parse_generation_log(path: Path) -> list[str]:
    text = path.read_text()
    begin, end = '===LUMEN_SMILES_BEGIN===', '===LUMEN_SMILES_END==='
    if text.count(begin) != 1 or text.count(end) != 1:
        raise ValueError('Expected exactly one complete generation block')
    start, stop = text.index(begin), text.index(end)
    if stop <= start:
        raise ValueError('Generation markers are out of order')
    lines = text[start + len(begin):stop].splitlines()
    header = lines[0].strip()
    match = re.fullmatch(r'\((\d+) molecules\)', header) if header else None
    if header and match is None:
        raise ValueError('Malformed generation count header')
    smiles = [line.strip() for line in lines[1:] if line.strip()]
    if not smiles or (match and len(smiles) != int(match.group(1))):
        raise ValueError('Empty or count-mismatched generation block')
    from rdkit import Chem
    for value in smiles:
        mol = Chem.MolFromSmiles(value)
        if (mol is None or not mol.GetNumAtoms() or len(Chem.GetMolFrags(mol)) != 1
                or any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms())):
            raise ValueError('Invalid molecule in completed generation block')
    return smiles


def record_gate(path: Path, passed: bool):
    """Record whether this shortlist may be consumed after the latest attempt."""
    status = {"passed": passed}
    if passed:
        status["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(".gate.json").write_text(json.dumps(status) + "\n")


def read_candidate_pool(path: Path):
    """Reject a failed or changed gated artifact, including a leftover old CSV."""
    import pandas as pd
    status_path = path.with_suffix(".gate.json")
    if status_path.exists():
        status = json.loads(status_path.read_text())
        if (status.get("passed") is not True
                or status.get("sha256") != hashlib.sha256(path.read_bytes()).hexdigest()):
            raise ValueError(f"Candidate gate failed or artifact changed: {path}")
    table = pd.read_csv(path)
    if not {"smiles", "canonical_smiles"}.intersection(table.columns):
        raise ValueError(f"No explicit SMILES column: {path}")
    return table
