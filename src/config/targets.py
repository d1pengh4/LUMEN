"""Target configuration layer — turns LUMEN from a single-target project into a
target-agnostic design engine.

The scoring/generation/MD scripts historically hardcoded the FKBP12 specifics (PDB codes,
the autobox ligand, the ChEMBL target, pocket/off-target/on-target structures, selectivity
handles). This module captures all of that in one declarative `Target`, so the same gated
pipeline can be pointed at a new target by adding one entry here — the concrete
demonstration that LUMEN is a platform, not a one-off.

Usage:
    from config.targets import TARGETS
    t = TARGETS["FKBP12"]
    t.rcsb_url(t.pocket_pdb)          # -> download URL for the pocket structure
    t.autobox_ligand                  # -> ligand resname to autobox GNINA/docking on
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Target:
    name: str
    uniprot: str
    chembl_id: str                      # ChEMBL target for ligand collection
    pocket_pdb: str                     # structure defining the drug pocket
    autobox_ligand: str                 # HET resname in pocket_pdb to box docking on
    pocket_residues: tuple[int, ...]    # residues lining the pocket (1-indexed)
    on_target_pdb: str = ""             # complex defining the therapeutic (ON) interface
    on_target_chain: str = ""           # receptor/partner chain in on_target_pdb
    off_target_pdb: str = ""            # complex defining the OFF (avoid) interface
    off_target_chains: tuple[str, ...] = ()
    avoid_residues: tuple[int, ...] = ()          # surface to avoid (selectivity/safety)
    selectivity_handles: dict = field(default_factory=dict)  # {label: (resn, resi, {atoms})}
    notes: str = ""

    def rcsb_url(self, pdb: str) -> str:
        return f"https://files.rcsb.org/download/{pdb}.pdb"


# --- registry -------------------------------------------------------------------
TARGETS: dict[str, Target] = {
    "FKBP12": Target(
        name="FKBP12",
        uniprot="P62942",
        chembl_id="CHEMBL1902",
        pocket_pdb="1FKF",                      # FKBP12 + FK506
        autobox_ligand="FK5",
        pocket_residues=(26, 36, 37, 42, 46, 53, 54, 55, 56, 59, 82, 87, 90, 91, 99),
        on_target_pdb="1B6C",                   # FKBP12 + TGF-beta type-I receptor
        on_target_chain="B",
        off_target_pdb="1TCO",                  # FKBP12 + calcineurin (ternary)
        off_target_chains=("A", "B"),
        avoid_residues=tuple(range(32, 46)),    # calcineurin-recruiting "40s loop"
        selectivity_handles={                    # atoms unique to FKBP12 vs FKBP12.6
            "Trp59_indole2": ("TRP", 59, {"NE1", "CE3", "CZ2", "CZ3", "CH2"}),
            "Ile90_CD1":     ("ILE", 90, {"CD1"}),
        },
        notes="Non-immunosuppressive BMP-axis activator for PAH. Pocket is shallow "
              "(druggability 0.517). Selectivity vs FKBP12.6 (Trp59->Phe, Ile90->Val) is "
              "structural, not ML-predictable. Adopted ranker: GNINA (ROC-AUC 0.799).",
    ),
    # To add a target: copy the block above, fill the fields, and the gated pipeline
    # (structure fetch -> pocket -> ligand collection -> scoring -> gates) applies as-is.
    # e.g. an ALK2 (ACVR1) program would set pocket_pdb / autobox_ligand / chembl_id and
    # reuse the same engine — the platform claim, made concrete.
}


def get(name: str) -> Target:
    if name not in TARGETS:
        raise KeyError(f"unknown target {name!r}; known: {list(TARGETS)}")
    return TARGETS[name]


if __name__ == "__main__":
    for n, t in TARGETS.items():
        print(f"[{n}] UniProt {t.uniprot} | ChEMBL {t.chembl_id} | pocket {t.pocket_pdb}"
              f"/{t.autobox_ligand} | {len(t.pocket_residues)} pocket res | "
              f"handles {list(t.selectivity_handles)}")
        print(f"     pocket URL: {t.rcsb_url(t.pocket_pdb)}")
