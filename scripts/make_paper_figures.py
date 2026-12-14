"""Regenerate docs/paper/figures/*.png for manuscript_EN.md (2026-12-14 revision).

Every data point below is transcribed from a specific result file or research-log
entry (cited in each section's comment) -- nothing here is fit, smoothed, or
estimated. Run with the `lumen` conda env: `conda run -n lumen python3
scripts/make_paper_figures.py`.
"""
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

OUT = Path("docs/paper/figures")
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.size": 10, "figure.dpi": 150, "savefig.dpi": 200})


def fig1_tradeoff():
    # Cycle 1, 37-candidate pool: results/phase2b/FINAL_candidates.csv (SI Table S2).
    pool_gnina = [6.560, 6.336, 6.336, 6.273, 6.164, 6.155, 6.067, 5.941, 5.820, 5.803,
                  5.761, 5.647, 5.625, 5.620, 5.583, 5.580, 5.510, 5.476, 5.464, 5.183,
                  5.166, 5.137, 5.116, 5.060, 5.043, 4.878, 4.753, 4.657, 4.597, 4.459,
                  4.307, 4.289, 4.202, 4.027, 3.690, 3.434, 3.094]
    pool_sa = [4.39, 2.28, 3.10, 3.45, 3.43, 2.63, 3.46, 2.75, 3.07, 3.78,
               2.27, 2.92, 3.92, 3.86, 3.47, 3.71, 3.47, 3.55, 2.90, 3.20,
               3.59, 3.69, 3.43, 3.97, 3.86, 2.82, 3.42, 3.67, 3.77, 3.88,
               2.73, 3.56, 2.79, 1.45, 2.99, 1.21, 2.56]
    pool_routable = [False] * len(pool_gnina)
    pool_routable[1] = True  # the 6.336/SA2.28 row is the 1-step synthesizable hit (S1)

    # Cycle-1 leads: Table 2 (manuscript). Unroutable novel cores.
    leads = {"L1": (7.21, 4.34), "L2": (7.04, 4.05), "L3": (6.95, 4.39)}
    # S1 synthesizable-but-MD-failing control: Table 3/S3a.
    s1 = (6.34, 2.28)
    # Cycle 2 flagship (Markush genus, routable, patent-filed): PROJECT_LOG 2026-07-28/30.
    r2 = (6.70, 2.75)
    # Cycle 3 flagships: PROJECT_LOG 2026-09-12 (D90b unroutable; D06 routable, 4 steps).
    d90b = (7.10, 3.30)
    d06 = (6.77, None)  # SA not separately logged for D06; shown via annotation, not point

    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    ax.scatter(pool_sa, pool_gnina, c=["#888888" if not r else "#2b8a3e" for r in pool_routable],
               s=28, alpha=0.75, label="cycle-1 pool (37, routable=green)", zorder=2)
    lbl = dict(fontsize=8.5, fontweight="bold",
               bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    for name, (g, sa) in leads.items():
        ax.scatter([sa], [g], marker="*", s=260, color="#c92a2a", zorder=5)
        ax.annotate(name, (sa, g), textcoords="offset points", xytext=(8, 2), color="#c92a2a", **lbl)
    ax.scatter([s1[1]], [s1[0]], marker="X", s=140, color="#1971c2", zorder=5)
    ax.annotate("S1 (routable,\nMD-FAIL)", (s1[1], s1[0]), textcoords="offset points", xytext=(10, -30), color="#1971c2", **lbl)
    ax.scatter([r2[1]], [r2[0]], marker="P", s=160, color="#2b8a3e", zorder=5)
    ax.annotate("R2 (cycle 2,\nroutable,\nMARGINAL)", (r2[1], r2[0]), textcoords="offset points", xytext=(45, -10), color="#2b8a3e", **lbl)
    ax.scatter([d90b[1]], [d90b[0]], marker="D", s=120, color="#e8590c", zorder=5)
    ax.annotate("D90b (cycle 3,\nnot routable)", (d90b[1], d90b[0]), textcoords="offset points", xytext=(10, 10), color="#e8590c", **lbl)

    ax.axhspan(7.0, 7.4, xmin=0, xmax=(3.5 - 1.0) / (4.6 - 1.0), color="#ffd43b", alpha=0.2)
    ax.text(0.85, 7.9, "desirable region (high affinity, low SA, routable) -- empty",
            fontsize=8, color="#845903", va="center")
    ax.set_ylim(top=8.3)

    ax.set_xlabel("SA score (lower = easier synthesis)")
    ax.set_ylabel("GNINA CNNaffinity (orthogonal ranking signal, §2.2)")
    ax.set_title("Affinity vs. synthesizability, three chemotypes\n(gray/green = cycle-1 pool, routable in green)")
    ax.set_xlim(0.8, 4.8)
    fig.tight_layout()
    fig.savefig(OUT / "fig1_affinity_synth_tradeoff.png", bbox_inches="tight")
    plt.close(fig)


def fig2_md_stability():
    # SI Table S3b: results/md/2026-09-24-campaign/md_summary.json (exact per-seed values).
    data = {
        "L1\n(STABLE)": [2.37, 2.51, 4.91],
        "R2\n(genus)": [3.29, 2.87, 3.95],
        "D06": [3.76, 3.54, 3.48],
        "De3": [3.88, 5.09, 2.75],
        "C4_py_5F_3": [4.02, 4.26, 3.56],
        "C4_py_6Cl_3": [2.85, 4.05, 5.12],
        "D04de432f1ced\n(FAIL/DRIFT)": [3.98, 4.59, 4.60],
        "S1_synth\n(FAIL/DRIFT)": [3.36, 6.13, 8.11],
    }
    # SI Table S3c: D06_4MeS, 2/3 seeds obtained (research log 2026-12-08/09).
    data["D06_4MeS\n(2/3 seeds)"] = [4.42, 3.84]

    medians = {k: np.median(v) for k, v in data.items()}
    order = sorted(data.keys(), key=lambda k: medians[k])
    colors = []
    for k in order:
        m = medians[k]
        colors.append("#2b8a3e" if m <= 2.9 else ("#e8590c" if m <= 4.5 else "#c92a2a"))

    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    for i, k in enumerate(order):
        vals = data[k]
        ax.scatter([i] * len(vals), vals, color=colors[i], s=50, zorder=3)
        ax.scatter([i], [medians[k]], color="black", marker="_", s=400, zorder=4)
    ax.axhline(2.9, color="#2b8a3e", ls="--", lw=1, label="STABLE cutoff (2.9 Å)")
    ax.axhline(4.5, color="#e8590c", ls="--", lw=1, label="MARGINAL cutoff (4.5 Å)")
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels(order, rotation=40, ha="right", fontsize=8)
    ax.set_ylabel("Max ligand heavy-atom RMSD vs. docked pose (Å)")
    ax.set_title("Replicated-MD pose stability, all seeds\n(black tick = median; green/orange/red = STABLE/MARGINAL/FAIL)")
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "fig2_md_stability.png", bbox_inches="tight")
    plt.close(fig)


def fig3_selectivity_contacts():
    # SI Table S4a (atomic resolution): results/selectivity/handle_atomic_contacts.csv.
    leads = {"L1": (3.44, 5.79), "L2": (3.87, 5.00), "L3": (3.73, 4.59)}
    # SI Table S4b: results/selectivity/dock_ile90_explore/{ile90_robustness,ile90_scan2}_contacts.csv.
    d06_series = {
        "D06 (ctrl)": (3.605, 4.575),
        "D06_4MeR": (3.723, 5.27),
        "D06_4MeS": (3.09, 3.767),
        "D06_4EtS": (3.80, 4.04),
        "D06_4iPrS": (3.90, 3.92),
        "D06_4CH2FS": (3.76, 3.84),
        "D06_4CF3": (3.59, 4.90),
        "D06_4vinylS": (3.82, 3.85),
        "D06_4cPrS": (3.54, 3.81),
    }
    fig, ax = plt.subplots(figsize=(7.6, 5.4))
    ax.axvspan(0, 4.5, color="#ffe3e3", alpha=0.5)
    ax.axhspan(0, 4.5, color="#e7f5ff", alpha=0.5)
    ax.axvline(4.5, color="gray", ls=":", lw=1)
    ax.axhline(4.5, color="gray", ls=":", lw=1)

    for name, (trp, ile) in leads.items():
        ax.scatter([trp], [ile], marker="*", s=240, color="#c92a2a", zorder=5)
        ax.annotate(name, (trp, ile), textcoords="offset points", xytext=(6, 4), fontsize=9, color="#c92a2a")
    nudges = {"D06_4CH2FS": (5, 6), "D06_4vinylS": (5, -10), "D06_4iPrS": (5, -3)}
    for name, (trp, ile) in d06_series.items():
        contacts = ile <= 4.5
        ax.scatter([trp], [ile], marker="o", s=80, color="#2b8a3e" if contacts else "#495057", zorder=4)
        dx, dy = nudges.get(name, (5, -3))
        ax.annotate(name.replace("D06_", ""), (trp, ile), textcoords="offset points",
                    xytext=(dx, dy), fontsize=7, color="#2b8a3e" if contacts else "#495057")

    ax.set_xlabel("Min. distance to Trp59 indole-2 ring (Å) -- all chemotypes contact (<4.5 Å)")
    ax.set_ylabel("Dist. to Ile90-CD1 (Å) -- only (S)-C4 pipecolamide analogs contact")
    fig.subplots_adjust(left=0.13)
    ax.set_title("FKBP12-vs-FKBP12.6 selectivity-handle engagement\n(lower-left quadrant = both handles contacted)")
    ax.set_xlim(2.8, 4.3)
    ax.set_ylim(3.5, 6.1)
    fig.savefig(OUT / "fig3_selectivity_contacts.png", bbox_inches="tight")
    plt.close(fig)


def fig4_ile90_stereospecificity():
    from rdkit import Chem
    from rdkit.Chem import Draw, AllChem
    from rdkit.Chem.Draw import rdMolDraw2D

    smiles = {
        "D06 (control)": "CC1(C(=O)C(=O)N2CCCC[C@H]2C(=O)NCc2cnc(F)c(F)c2)CCCC1",
        "D06_4Me (R)\nIle90: 5.25-5.30 Ang, 0/3 seeds": "CC1(C(=O)C(=O)N2CC[C@@H](C)C[C@H]2C(=O)NCc2cnc(F)c(F)c2)CCCC1",
        "D06_4Me (S)\nIle90: 3.73-3.80 Ang, 3/3 seeds": "CC1(C(=O)C(=O)N2CC[C@H](C)C[C@H]2C(=O)NCc2cnc(F)c(F)c2)CCCC1",
    }
    mols, legends = [], []
    for label, smi in smiles.items():
        m = Chem.MolFromSmiles(smi)
        AllChem.Compute2DCoords(m)
        mols.append(m)
        legends.append(label)

    img = Draw.MolsToGridImage(mols, molsPerRow=3, subImgSize=(300, 280), legends=legends, useSVG=False)
    img.save(str(OUT / "fig4a_structures.png"))

    # Companion distance panel: SI Table S4b robustness data (3 seeds each).
    fig, ax = plt.subplots(figsize=(4.2, 4.2))
    groups = {
        "D06\n(ctrl)": [4.57, 4.58, 4.57],
        "D06_4Me\n(R)": [5.26, 5.25, 5.30],
        "D06_4Me\n(S)": [3.75, 3.73, 3.80],
    }
    colors = ["#495057", "#c92a2a", "#2b8a3e"]
    for i, ((k, vals), c) in enumerate(zip(groups.items(), colors)):
        ax.scatter([i] * len(vals), vals, color=c, s=70, zorder=3)
        ax.scatter([i], [np.median(vals)], color="black", marker="_", s=300, zorder=4)
    ax.axhline(4.5, color="gray", ls="--", lw=1, label="4.5 Å contact cutoff")
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels(groups.keys())
    ax.set_ylabel("Min. distance to Ile90-CD1 (Å), 3 docking seeds")
    ax.set_title("C4 stereocenter controls\nIle90 engagement")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "fig4b_distances.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig1_tradeoff()
    fig2_md_stability()
    fig3_selectivity_contacts()
    fig4_ile90_stereospecificity()
    print("Wrote figures to", OUT)
