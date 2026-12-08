"""Shared source for generated, self-contained Colab GNINA entry points.

Run scripts/build_gnina_jobs.py after editing. Scores describe this docking protocol,
not measured affinity. Candidate identity and completeness are checked before emission.
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import tempfile
import urllib.request
from pathlib import Path


def gnina_env():
    """gnina v1.3 links CUDA 12 runtime libs; some Colab VMs now default to
    CUDA 13. Build LD_LIBRARY_PATH from the CUDA-12 nvidia pip wheels plus a
    symlinked libnvToolsExt.so.1 (NVTX; absent from those wheels). No-op-safe when
    the libs are already resolvable on the default path (e.g. older VM images).
    Mirrors src/md/colab_md.py's _gnina_env (same underlying gnina binary)."""
    import glob
    env = dict(os.environ)
    dirs = sorted({os.path.dirname(p) for p in
                   glob.glob("/usr/local/lib/python*/dist-packages/nvidia/*/lib/*.so*")})
    linkdir = "/content/cudalibs"
    link = os.path.join(linkdir, "libnvToolsExt.so.1")
    if not os.path.exists(link):
        found = (glob.glob("/root/.julia/artifacts/*/lib/libnvToolsExt.so*")
                 + glob.glob("/usr/local/cuda*/lib64/libnvToolsExt.so*")
                 + glob.glob("/usr/lib/x86_64-linux-gnu/libnvToolsExt.so*"))
        if found:
            os.makedirs(linkdir, exist_ok=True)
            try:
                os.symlink(found[0], link)
            except FileExistsError:
                pass
    parts = [linkdir] + dirs + ([env["LD_LIBRARY_PATH"]] if env.get("LD_LIBRARY_PATH") else [])
    env["LD_LIBRARY_PATH"] = ":".join(parts)
    return env


def checked_run(command, work, timeout=3000):
    """Preserve full output; timeouts and nonzero exits cannot emit result markers."""
    log = work / "gnina.log"
    with log.open("w") as stream:
        subprocess.run(command, cwd=work, stdout=stream, stderr=subprocess.STDOUT,
                       timeout=timeout, check=True, env=gnina_env())


def prepare_inputs(data, work, seed):
    from rdkit import Chem
    from rdkit.Chem import AllChem
    expected = {}
    with Chem.SDWriter(str(work / "input.sdf")) as writer:
        for i, (smiles, label) in enumerate(data):
            mol = Chem.MolFromSmiles(smiles)
            if mol is None or mol.GetNumAtoms() == 0 or len(Chem.GetMolFrags(mol)) != 1:
                raise ValueError(f"Invalid/disconnected molecule at row {i}")
            name = f"m{i}"
            expected[name] = mol
            mol = Chem.AddHs(mol)
            if AllChem.EmbedMolecule(mol, randomSeed=seed, maxAttempts=50,
                                     useRandomCoords=True) != 0:
                raise RuntimeError(f"Embedding failed for {name}")
            status = AllChem.MMFFOptimizeMolecule(mol, maxIters=2000)
            if status != 0:
                raise RuntimeError(f"MMFF did not converge for {name}: {status}")
            mol.SetProp("_Name", name)
            writer.write(mol)
    if not expected:
        raise ValueError("Empty candidate set")
    return expected


def connectivity_smiles(molecule):
    """Compare hydrogen representations without discarding isotope or stereo evidence."""
    from rdkit import Chem
    parameters = Chem.RemoveHsParameters()
    parameters.removeDefiningBondStereo = True
    # This normalized copy is for connectivity only. Stereo is checked on the
    # original molecule below, and isotope-bearing hydrogens remain explicit.
    return Chem.MolToSmiles(Chem.RemoveHs(molecule, parameters), isomericSmiles=True)


def same_connectivity(first, second):
    from rdkit import Chem
    a, b = Chem.Mol(first), Chem.Mol(second)
    Chem.RemoveStereochemistry(a)
    Chem.RemoveStereochemistry(b)
    return connectivity_smiles(a) == connectivity_smiles(b)


def parse_scores(path, expected, num_modes):
    from rdkit import Chem
    import numpy as np
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError("Missing/empty GNINA output")
    best, counts = {}, {}
    for mol in Chem.SDMolSupplier(str(path), removeHs=True):
        if mol is None or not mol.HasProp("_Name") or not mol.HasProp("CNNaffinity"):
            raise ValueError("Malformed or unscored GNINA pose")
        name = mol.GetProp("_Name")
        if name not in expected:
            raise ValueError(f"Unknown output identity: {name}")
        reference = expected[name]
        if (not same_connectivity(mol, reference)
                or not mol.HasSubstructMatch(reference, useChirality=True)):
            raise ValueError(f"Molecule identity changed for {name}")
        if (mol.GetNumConformers() != 1
                or not np.isfinite(mol.GetConformer().GetPositions()).all()):
            raise ValueError(f"Missing pose for {name}")
        score = float(mol.GetProp("CNNaffinity"))
        if not math.isfinite(score):
            raise ValueError(f"Nonfinite score for {name}")
        counts[name] = counts.get(name, 0) + 1
        if counts[name] > num_modes:
            raise ValueError(f"Too many poses for {name}")
        best[name] = max(score, best.get(name, -math.inf))
    if best.keys() != expected.keys():
        raise ValueError(f"Incomplete GNINA output: {len(best)}/{len(expected)}")
    return best


def run_campaign(data, config, argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-dir", type=Path, help="New path only; no reuse")
    parser.add_argument("--gnina", type=Path, help="Existing executable instead of download")
    parser.add_argument("--source-pdb", type=Path, help="Frozen source instead of downloading 1FKF")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)
    if not 1 <= args.seed <= 2147483647:
        parser.error("seed must be 1..2147483647")
    if args.work_dir:
        work = args.work_dir.resolve()
        work.mkdir(parents=True, exist_ok=False)
    else:
        parent = Path("/content/gnina_runs")
        parent.mkdir(parents=True, exist_ok=True)
        work = Path(tempfile.mkdtemp(prefix=config["name"] + "_", dir=parent))
    print(f"STEP work_dir={work}", flush=True)
    expected = prepare_inputs(data, work, args.seed)
    if args.source_pdb:
        raw = args.source_pdb.read_bytes()
    else:
        with urllib.request.urlopen("https://files.rcsb.org/download/1FKF.pdb", timeout=60) as response:
            raw = response.read()
    (work / "source.pdb").write_bytes(raw)
    lines = raw.decode().splitlines()
    protein = [l for l in lines if l.startswith("ATOM") and l[21:22] == "A"]
    ligand = [l for l in lines if l.startswith("HETATM") and l[21:22] == "A"
              and l[17:20].strip() == "FK5"]
    if not protein or not ligand:
        raise ValueError("Missing protein/reference ligand in source PDB")
    (work / "rec.pdb").write_text("\n".join(protein) + "\nEND\n")
    (work / "ref.pdb").write_text("\n".join(ligand) + "\nEND\n")
    binary = args.gnina.resolve() if args.gnina else work / "gnina"
    if not args.gnina:
        with urllib.request.urlopen(
                "https://github.com/gnina/gnina/releases/download/v1.3/gnina", timeout=120) as response:
            with binary.open("wb") as stream:
                while chunk := response.read(1024 * 1024):
                    stream.write(chunk)
        binary.chmod(0o755)
    command = [str(binary), "-r", "rec.pdb", "-l", "input.sdf", "--autobox_ligand",
               "ref.pdb", "-o", "docked.sdf", "--cnn_scoring", "rescore",
               "--exhaustiveness", str(config["exhaustiveness"]),
               "--num_modes", str(config["num_modes"]), "--seed", str(args.seed)]
    with binary.open("rb") as stream:
        binary_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    from rdkit import rdBase
    manifest = {"schema_version": 1, "config": config, "seed": args.seed,
                "rdkit_version": rdBase.rdkitVersion,
                "preparation": {"mmff_max_iterations": 2000, "require_convergence": True},
                "data": data, "command": command,
                "source_sha256": hashlib.sha256(raw).hexdigest(),
                "input_sha256": hashlib.sha256((work / "input.sdf").read_bytes()).hexdigest(),
                "gnina_sha256": binary_hash,
                "score_scope": "protocol-specific computational proxy"}
    (work / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    checked_run(command, work)
    scores = parse_scores(work / "docked.sdf", expected, config["num_modes"])
    rows = [{"index": i, "smiles": s, "label": label, "cnnaffinity": scores[f"m{i}"]}
            for i, (s, label) in enumerate(data)]
    (work / "scores.json").write_text(json.dumps(rows, indent=2) + "\n")
    kind = config["kind"]
    marker = {"gate": "GNINA_GATE", "smoke": "GNINA_SMOKE", "candidate": "CAND"}[kind]
    print("PROTOCOL " + json.dumps(config), flush=True)
    print(f"==={marker}_BEGIN===", flush=True)
    for row in rows:
        if kind == "gate":
            print(f"{row['index']}\t{row['label']}\t{row['cnnaffinity']}", flush=True)
        elif kind == "smoke":
            print(f"{row['label']}\tproxy\tCNNaffinity={row['cnnaffinity']}", flush=True)
        else:
            print(f"{row['cnnaffinity']}\t{row['label']}\t{row['smiles']}", flush=True)
    print(f"==={marker}_END===", flush=True)
    print("Complete protocol-specific scores; no binding/selectivity claim.", flush=True)
    return 0
