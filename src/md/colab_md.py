#!/usr/bin/env python
"""G3: MD pose-stability pilot on Colab GPU (detached).
Short trajectories characterize pose drift; they do not establish binding affinity.

Pipeline (self-contained on the VM):
  1. install openmm + openmmforcefields + openff-toolkit + pdbfixer + mdtraj + rdkit
  2. fetch 1FKF, protein = chain A (ATOM); clean with PDBFixer (add H, pH 7)
  3. download gnina, dock the lead SMILES into the pocket (autobox on FK506) -> top pose
  4. SystemGenerator (ff14SB + GAFF-2.11 + TIP3P), build protein+ligand complex, solvate
  5. minimize; NVT/NPT equilibration; production MD (default 1 ns)
  6. print RMSD and contact metrics between markers for subsequent review

Honest: heavy dependency stack; expect iteration. Every step prints a STEP marker.
Args: SMILES, production ns, random seed. The result reports both docked-pose and
production-frame RMSD plus pocket-contact metrics. --work-dir must be a new path;
otherwise a unique directory is created under /content/md_runs. --run-kind smoke
marks infrastructure checks for exclusion from candidate summaries.
"""
import argparse
import math
import os
import subprocess
import tempfile
import urllib.request
from pathlib import Path

# The Colab kernel exports MPLBACKEND=module://matplotlib_inline...; the conda
# env's matplotlib (pulled in transitively by openff) rejects it. Force a headless
# backend before any import chain touches matplotlib.
os.environ["MPLBACKEND"] = "Agg"

DEFAULT_SMILES = "C=C[C@H]1CN(c2cccc(NCC)c2)C(=O)[C@@H]2CCC[C@H]1N2S(=O)(=O)c1ccc(C)cc1"
NVT_PS, NPT_PS = 100, 500


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Isolated FKBP12 MD run")
    parser.add_argument("smiles", nargs="?", default=DEFAULT_SMILES)
    parser.add_argument("ns", nargs="?", type=float, default=1.0)
    parser.add_argument("seed", nargs="?", type=int, default=42)
    parser.add_argument("--work-dir", type=Path, help="New directory; existing paths are rejected")
    parser.add_argument("--run-kind", choices=("pilot", "smoke"), default="pilot")
    parser.add_argument("--result-file", type=Path, default=None,
                        help="Also write the MD_RESULT block here (survives lost stdout).")
    args = parser.parse_args(argv)
    if not math.isfinite(args.ns) or args.ns < 0.02:
        parser.error("production ns must be finite and >= 0.02 (two saved frames)")
    if not 1 <= args.seed <= 2147483647:
        parser.error("seed must be between 1 and 2147483647")
    return args


def create_work_dir(path=None):
    if path is not None:
        path = Path(path).resolve()
        path.mkdir(parents=True, exist_ok=False)
        return path
    parent = Path("/content/md_runs")
    parent.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix="run_", dir=parent))


def _gnina_env():
    """gnina v1.3 links CUDA 12 runtime libs; some Colab VMs now default to
    CUDA 13. Build LD_LIBRARY_PATH from the CUDA-12 nvidia pip wheels plus a
    symlinked libnvToolsExt.so.1 (NVTX; absent from those wheels). No-op-safe when
    the libs are already resolvable on the default path (e.g. older VM images)."""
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


def dock_ligand(work, seed):
    output = work / "lig_docked.sdf"
    if output.exists():
        raise FileExistsError(f"Refusing stale docking output: {output}")
    command = [str(work / "gnina"), "-r", "protein.pdb", "-l", "lig_init.sdf",
               "--autobox_ligand", "ref.pdb", "-o", output.name,
               "--cnn_scoring", "rescore", "--exhaustiveness", "8",
               "--num_modes", "1", "--seed", str(seed)]
    result = subprocess.run(command, cwd=work, capture_output=True, text=True,
                            timeout=3000, env=_gnina_env())
    (work / "docking.log").write_text(result.stdout + "\n" + result.stderr)
    result.check_returncode()
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("GNINA did not produce a nonempty lig_docked.sdf")
    return output


def validate_pose(path, smiles):
    from rdkit import Chem
    import numpy as np
    poses = list(Chem.SDMolSupplier(str(path), removeHs=True))
    reference = Chem.MolFromSmiles(smiles)
    if len(poses) != 1 or poses[0] is None or poses[0].GetNumConformers() != 1:
        raise ValueError("GNINA output must contain one valid pose")
    pose = poses[0]
    if (Chem.MolToSmiles(pose, isomericSmiles=False)
            != Chem.MolToSmiles(reference, isomericSmiles=False)
            or not pose.HasSubstructMatch(reference, useChirality=True)
            or not np.isfinite(pose.GetConformer().GetPositions()).all()):
        raise ValueError("GNINA pose identity or coordinates do not match the requested ligand")


def sh(cmd, check=True, timeout=None):
    print(f"$ {cmd}", flush=True)
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if r.stdout: print(r.stdout[-1500:], flush=True)
    if r.stderr: print("[stderr]", r.stderr[-1500:], flush=True)
    if check and r.returncode:
        raise RuntimeError(f"failed rc={r.returncode}: {cmd}")
    return r


def main():
    args = parse_args()
    LIG_SMILES, NS, SEED = args.smiles, args.ns, args.seed
    WORK = create_work_dir(args.work_dir)
    print(f"STEP work_dir = {WORK}", flush=True)
    print("STEP nvidia-smi", flush=True); sh("nvidia-smi -L", check=False)
    # deps come from the conda env this script is launched with (see bootstrap);
    # no pip install here (openff-toolkit / pdbfixer / ambertools are conda-only).

    # ---- protein prep ----
    print("STEP fetch+prep protein (1FKF chain A)", flush=True)
    raw = urllib.request.urlopen("https://files.rcsb.org/download/1FKF.pdb", timeout=60).read().decode()
    (WORK/"prot_raw.pdb").write_text("\n".join(l for l in raw.splitlines() if l.startswith("ATOM") and l[21:22] == "A") + "\nEND\n")
    (WORK/"ref.pdb").write_text("\n".join(l for l in raw.splitlines() if l.startswith("HETATM") and l[17:20].strip()=="FK5" and l[21:22] == "A") + "\nEND\n")
    from pdbfixer import PDBFixer
    from openmm.app import PDBFile
    fixer = PDBFixer(filename=str(WORK/"prot_raw.pdb"))
    fixer.findMissingResidues(); fixer.findMissingAtoms(); fixer.addMissingAtoms()
    fixer.addMissingHydrogens(7.0)
    PDBFile.writeFile(fixer.topology, fixer.positions, open(WORK/"protein.pdb","w"))
    print("  protein.pdb written", flush=True)

    # ---- dock lead to get a pocket pose ----
    print("STEP dock lead (gnina)", flush=True)
    if not (WORK/"gnina").exists():
        urllib.request.urlretrieve(
            "https://github.com/gnina/gnina/releases/download/v1.3/gnina", WORK / "gnina")
        (WORK / "gnina").chmod(0o755)
    from rdkit import Chem, RDLogger
    from rdkit.Chem import AllChem
    RDLogger.DisableLog("rdApp.*")
    m = Chem.MolFromSmiles(LIG_SMILES)
    if m is None or m.GetNumAtoms() == 0:
        raise ValueError("Invalid or empty ligand SMILES")
    m = Chem.AddHs(m)
    if AllChem.EmbedMolecule(m, randomSeed=SEED, maxAttempts=50, useRandomCoords=True) != 0:
        raise RuntimeError("Ligand embedding failed")
    # 2000-iter cap (matches the established preflight fix). A return of 1 means
    # "not fully converged within maxIters", which is still an acceptable MD start
    # for flexible ligands — the solvated energy minimization below corrects it;
    # only -1 (force-field setup failure) is a real error.
    if AllChem.MMFFOptimizeMolecule(m, maxIters=2000) == -1:
        raise RuntimeError("Ligand MMFF setup failed")
    Chem.MolToMolFile(m, str(WORK/"lig_init.sdf"))
    docked_path = dock_ligand(WORK, SEED)
    validate_pose(docked_path, LIG_SMILES)

    # ---- parameterize + build complex ----
    print("STEP parameterize + solvate (SystemGenerator)", flush=True)
    from openff.toolkit import Molecule
    from openmmforcefields.generators import SystemGenerator
    from openmm import app, unit, LangevinMiddleIntegrator, Platform, MonteCarloBarostat
    import openmm as mm
    import mdtraj as md
    import numpy as np

    lig = Molecule.from_file(str(WORK/"lig_docked.sdf"))
    protein = app.PDBFile(str(WORK/"protein.pdb"))
    ff_kwargs = dict(constraints=app.HBonds, rigidWater=True, removeCMMotion=True,
                     hydrogenMass=3*unit.amu)
    sysgen = SystemGenerator(forcefields=["amber/ff14SB.xml", "amber/tip3p_standard.xml"],
                             small_molecule_forcefield="gaff-2.11",
                             molecules=[lig], forcefield_kwargs=ff_kwargs)
    modeller = app.Modeller(protein.topology, protein.positions)
    n_prot = modeller.topology.getNumAtoms()  # protein atoms are added first
    lig_top = lig.to_topology().to_openmm(); lig_pos = lig.conformers[0].to_openmm()
    n_lig = lig_top.getNumAtoms()
    modeller.add(lig_top, lig_pos)
    modeller.addSolvent(sysgen.forcefield, model="tip3p", padding=1.0*unit.nanometer,
                        ionicStrength=0.15*unit.molar)
    system = sysgen.create_system(modeller.topology, molecules=[lig])
    integ = LangevinMiddleIntegrator(300*unit.kelvin, 1/unit.picosecond, 0.004*unit.picoseconds)
    integ.setRandomNumberSeed(SEED)
    # conda OpenMM CUDA build can mismatch the Colab driver (CUDA_ERROR_UNSUPPORTED_PTX_VERSION);
    # try CUDA -> OpenCL -> CPU and use the first platform that builds a Context.
    sim = None
    for pname in ("CUDA", "OpenCL", "CPU"):
        try:
            plat = Platform.getPlatformByName(pname)
            sim = app.Simulation(modeller.topology, system, integ, plat)
            print(f"STEP platform = {pname}", flush=True)
            break
        except Exception as e:
            print(f"  platform {pname} failed: {str(e)[:120]}", flush=True)
            integ = LangevinMiddleIntegrator(300*unit.kelvin, 1/unit.picosecond, 0.004*unit.picoseconds)
            integ.setRandomNumberSeed(SEED)
    if sim is None:
        raise RuntimeError("no usable OpenMM platform")
    sim.context.setPositions(modeller.positions)

    print("STEP minimize", flush=True)
    sim.minimizeEnergy()
    sim.context.setVelocitiesToTemperature(300*unit.kelvin, SEED)

    print(f"STEP equilibrate NVT {NVT_PS} ps", flush=True)
    sim.step(int(NVT_PS * 1000 / 4))
    barostat = MonteCarloBarostat(1*unit.bar, 300*unit.kelvin, 25)
    barostat.setRandomNumberSeed(SEED)
    system.addForce(barostat)
    sim.context.reinitialize(preserveState=True)
    print(f"STEP equilibrate NPT {NPT_PS} ps", flush=True)
    sim.step(int(NPT_PS * 1000 / 4))

    print(f"STEP MD {NS} ns", flush=True)
    steps = int(NS * 1e6 / 4)  # ns -> number of 4 fs steps
    dcd = str(WORK/"traj.dcd")
    sim.reporters.append(app.DCDReporter(dcd, 2500, enforcePeriodicBox=False))  # every 10 ps
    top_pdb = str(WORK/"complex.pdb")
    with open(top_pdb, "w") as stream:
        app.PDBFile.writeFile(modeller.topology, modeller.positions, stream)
    sim.step(steps)
    print("  MD done", flush=True)

    # ---- ligand RMSD ----
    print("STEP RMSD analysis", flush=True)
    t = md.load(dcd, top=top_pdb)
    docked = md.load(top_pdb)
    import numpy as np
    # ligand atoms are known by construction: modeller stacks protein, then ligand,
    # then solvent, so the ligand is the contiguous block [n_prot, n_prot+n_lig).
    # (Can't use mdtraj "protein" selection here: OpenFF names the ligand residue
    # "UNK", which mdtraj classifies as a protein residue -> ligand would be missed.)
    lig_idx = list(range(n_prot, n_prot + n_lig))
    lig_heavy = [i for i in lig_idx if t.topology.atom(i).element.symbol != "H"]
    prot_ca = np.array([a.index for a in t.topology.atoms
                        if a.index < n_prot and a.name == "CA"])
    # Preserve two distinct questions: drift from the pre-MD docked pose and
    # stability within the equilibrated production basin.
    # Keep whole, unwrapped molecule coordinates in the DCD. Compute periodic
    # distances BEFORE rotating xyz (superpose does not rotate the unit cell).
    pocket_resseq = {26, 36, 37, 42, 46, 53, 54, 55, 56, 59, 82, 87, 90, 91, 99}
    pocket_heavy = [a.index for a in t.topology.atoms
                    if a.index < n_prot and a.residue.resSeq in pocket_resseq
                    and a.element.symbol != "H"]
    if not pocket_heavy or len(prot_ca) < 3 or not lig_heavy:
        raise ValueError("Missing protein alignment or ligand/pocket atoms")
    pairs = np.array([(li, pi) for li in lig_heavy for pi in pocket_heavy])
    distances = md.compute_distances(t, pairs, periodic=True) * 10
    frame_min = distances.min(axis=1)
    contact_count = (distances < 4.5).sum(axis=1)
    t.superpose(docked, 0, atom_indices=prot_ca)
    docked_ref = docked.xyz[0, lig_heavy]
    rmsd_docked = np.sqrt(((t.xyz[:, lig_heavy] - docked_ref)**2).sum(axis=2).mean(axis=1)) * 10
    production_ref = t.xyz[0, lig_heavy].copy()
    rmsd_production = np.sqrt(
        ((t.xyz[:, lig_heavy] - production_ref)**2).sum(axis=2).mean(axis=1)
    ) * 10

    expected_frames = steps // 2500
    if t.n_frames != expected_frames or t.n_frames < 2:
        raise ValueError("Production frame count is incomplete or too small")
    if not all(np.isfinite(v).all() for v in (rmsd_docked, rmsd_production, frame_min)):
        raise ValueError("Nonfinite MD metrics")
    block = "\n".join([
        "===MD_RESULT_BEGIN===",
        f"run_kind={args.run_kind}",
        "protocol_version=2 report_interval_ps=10 timestep_fs=4",
        f"production_steps={steps}",
        f"ns={NS} frames={t.n_frames} lig_heavy_atoms={len(lig_heavy)} seed={SEED}",
        f"equilibration_ps nvt={NVT_PS} npt={NPT_PS}",
        f"ligand_RMSD_to_docked_A mean={rmsd_docked.mean():.2f} "
        f"max={rmsd_docked.max():.2f} final={rmsd_docked[-1]:.2f}",
        f"ligand_RMSD_production_A mean={rmsd_production.mean():.2f} "
        f"max={rmsd_production.max():.2f} final={rmsd_production[-1]:.2f}",
        f"pocket_min_distance_A mean={frame_min.mean():.2f} max={frame_min.max():.2f} "
        f"final={frame_min[-1]:.2f}",
        f"pocket_contacts_4p5A mean={contact_count.mean():.1f} "
        f"min={contact_count.min()} final={contact_count[-1]}",
        f"smiles={LIG_SMILES}",
        "===MD_RESULT_END===",
    ])
    print("\n" + block, flush=True)
    # Also persist to a file so a lost/timed-out stdout stream cannot drop the result.
    if args.result_file:
        args.result_file.parent.mkdir(parents=True, exist_ok=True)
        args.result_file.write_text(block + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
