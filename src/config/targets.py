"""FKBP12 reference configuration.

The registry documents target assumptions. Legacy standalone workflows still carry
explicit FKBP12 constants; adding a registry entry does not retarget those workflows.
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
    benchmark_complexes: tuple[str, ...] = ()  # affinity/safety calibration structures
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
        # 2FKE's title/citation identify L-685,818, but its deposited ligand uses the
        # same FK5 component/formula as 1FKF. Use its protein/pose context only until
        # the C18-OH/C21-ethyl chemistry is rebuilt and independently validated.
        benchmark_complexes=("1FKF", "1F40", "2FKE"),
        notes="Non-immunosuppressive BMP-axis activator for PAH. Pocket is shallow "
              "(druggability 0.517). Selectivity vs FKBP12.6 (Trp59->Phe, Ile90->Val) is "
              "structural, not ML-predictable. Adopted ranker: GNINA (ROC-AUC 0.799).",
    ),
    # New targets require explicit workflow integration and independent benchmarks.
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
