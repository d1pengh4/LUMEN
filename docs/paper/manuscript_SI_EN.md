# Supplementary Information

*Accompanies: "What de novo design can and cannot deliver on a hard target: an honest,
reproducible pipeline for non-immunosuppressive FKBP12 ligands against pulmonary arterial
hypertension." All tables below are transcribed directly from the result files named in
each caption, which live in `results/` in the project repository (gitignored; provenance
and generating scripts are in `docs/PROJECT_LOG.md` and `docs/research-log/`).*

---

## Table S1. Docking-benchmark validation set (redock control + drug-like anchors)

Source: `results/phase1/docking/docking_scores.csv`; §2.2, §4.4. FK506 is the native
redock control; the six anchors are the most potent drug-like (MW ≤ 500) FKBP12 ligands in
the curated ChEMBL set.

| Ligand | pChEMBL | Dock score (kcal/mol) |
|---|---|---|
| FK506 (native, redock) | high | **−10.30** |
| CHEMBL4090599 | 9.35 | −7.52 |
| CHEMBL4072643 | 8.15 | **−7.57** (best of the six anchors) |
| CHEMBL4075704 | 8.15 | −7.55 |
| CHEMBL4101268 | 8.15 | −6.93 |
| CHEMBL33094 | 9.00 | −6.85 |
| CHEMBL4102121 | 8.15 | −6.73 |

Note the ranking inversion discussed in §2.2: CHEMBL4090599 (pChEMBL 9.35, the most potent
anchor) does not score best; CHEMBL4072643 (pChEMBL 8.15) does. This six-molecule set
motivated the formal 60-molecule enrichment test (Table 1), which itself was later found to
need property-matching (Table S8).

---

## Table S2. Full 37-candidate GNINA-ranked pool (Route B, batch 1, first design cycle)

Source: `results/phase2b/FINAL_candidates.csv`; §2.3, §2.7, Fig. 1, Table 5. The 33
developable + 4 TIER-1 DiffSBDD candidates from generation batch 1, ranked by GNINA
CNNaffinity (exhaustiveness 4 screening pass, enrichment-era regime — §2.2). `ad_tanimoto`
is populated only for the `developable` source rows (the applicability-domain gate used for
the ML potency model, §2.2); `dock_score` is populated only for `tier1` rows (independently
flagged by docking + developability ahead of GNINA scoring, §2.3). Blank cells reflect which
upstream filter a molecule passed through, not missing data.

| CNNaffinity | source | SMILES | binder_like | QED | SA | logP | MW | AD Tanimoto | dock (kcal/mol) |
|---|---|---|---|---|---|---|---|---|---|
| 6.560 | tier1 | `CCC[C@@H]1CC(=O)N[C@@]2(C)[C@H](C1)[C@@H](Cc1ccc(F)cc1N)CC[C@@H]2O` | True | 0.719 | 4.39 | 3.42 | 362.2 | — | −8.54 |
| 6.336 | developable | `O=C(O)CCCCN(CCO)c1cccc(F)c1F` | True | 0.711 | 2.28 | 2.02 | 273.1 | 0.224 | — |
| 6.336 | tier1 | `CC1([C@H](Cc2cccc(Cl)c2)OCCNC(=O)O)CCC1` | True | 0.754 | 3.10 | 3.73 | 311.1 | — | −7.58 |
| 6.273 | developable | `CCSC1=NCC[C@@H](CN(CF)C(=O)NCCc2ccccc2)N1` | False | 0.742 | 3.45 | 2.64 | 352.2 | 0.338 | — |
| 6.164 | tier1 | `OCCCC[C@H]1CCCC[C@H](CC2c3ccccc32)N1` | False | 0.776 | 3.43 | 3.59 | 273.2 | — | −7.57 |
| 6.155 | developable | `C=C(C)NNS(=O)(=O)c1ccccc1Cc1ncccn1` | False | 0.788 | 2.63 | 1.38 | 304.1 | 0.197 | — |
| 6.067 | developable | `O=C1[C@@H](Cc2ccccc2)C[C@H]2C[C@H]2N1CC1CCOCC1` | False | 0.855 | 3.46 | 2.89 | 299.2 | 0.291 | — |
| 5.941 | developable | `Cc1ccc(Cn2ccnn2)cc1NC=C1CC1` | False | 0.893 | 2.75 | 2.72 | 240.1 | 0.213 | — |
| 5.820 | developable | `CCCCCN[C@@H]1[C@@H](c2ccccc2)CCCC[C@@H]1O` | False | 0.610 | 3.07 | 3.85 | 275.2 | 0.333 | — |
| 5.803 | developable | `NCCCCS[C@H]1[C@H](N2CCCCC2)CCCS1(=O)=O` | False | 0.757 | 3.78 | 1.85 | 320.2 | 0.169 | — |
| 5.761 | developable | `Cc1ccc(CN2CCC[C@@H](CCCC(=O)O)C2)cc1` | False | 0.864 | 2.27 | 3.46 | 275.2 | 0.328 | — |
| 5.647 | tier1 | `C[C@H]1CCCN(c2ccc(F)cc2)[C@@H]1CCCCC(=O)O` | False | 0.804 | 2.92 | 4.08 | 293.2 | — | −7.34 |
| 5.625 | developable | `C[C@]1(c2cccc(O)c2)CCOC[C@H](CC#N)N1` | False | 0.836 | 3.92 | 1.90 | 246.1 | 0.191 | — |
| 5.620 | developable | `CNC(=O)[C@H]1CCO[C@H](C[C@H]2CCCO2)[C@@H]1c1ccc(C#N)cc1` | False | 0.921 | 3.86 | 2.36 | 328.2 | 0.222 | — |
| 5.583 | developable | `C[C@H]1CC[C@@H]([C@@]2(O)CCC[C@H](N)C2)CC1` | False | 0.700 | 3.47 | 2.45 | 211.2 | 0.159 | — |
| 5.580 | developable | `CCCOC[C@@H]1CC[C@H](O)C[C@@H]1NCC(=O)C1CCCC1` | False | 0.675 | 3.71 | 2.29 | 297.2 | 0.222 | — |
| 5.510 | developable | `Nc1cc(F)ccc1[C@@H]1CCCC[C@@H](C=CC(=O)O)CO1` | False | 0.662 | 3.47 | 3.30 | 293.1 | 0.208 | — |
| 5.476 | developable | `C[C@H]1CCC[C@@](Oc2ccccc2)(C(=O)NCC(=O)O)[C@@H]1O` | False | 0.759 | 3.55 | 1.19 | 307.1 | 0.286 | — |
| 5.464 | developable | `O=C(O)CCCN1Cc2cc(F)ccc2[C@H](F)C1` | False | 0.898 | 2.90 | 2.52 | 255.1 | 0.228 | — |
| 5.183 | developable | `C1CCC(C[C@H]2CCCS2)CC1` | False | 0.628 | 3.20 | 3.85 | 184.1 | 0.173 | — |
| 5.166 | developable | `NC(=O)CCO[C@@H]1CC[C@H]2C[C@@H]2CC(=O)C1` | False | 0.776 | 3.59 | 1.03 | 225.1 | 0.206 | — |
| 5.137 | developable | `NC(=O)[C@@H]1CCCCCCc2c(OOF)cccc2O1` | False | 0.683 | 3.69 | 2.62 | 283.1 | 0.219 | — |
| 5.116 | developable | `CC[C@@H]1C[C@@]1(C)c1ccc(F)cc1N` | False | 0.717 | 3.43 | 3.10 | 193.1 | 0.176 | — |
| 5.060 | developable | `Nc1ccc(Cl)c(CC2NOCS2)c1` | False | 0.764 | 3.97 | 2.02 | 230.0 | 0.150 | — |
| 5.043 | developable | `CCCC[C@H]1CC=C[C@H]2CC[C@@H](C(=O)O)C[C@@H]12` | False | 0.752 | 3.86 | 3.87 | 236.2 | 0.212 | — |
| 4.878 | developable | `NCCc1cccc2c1C(=O)SC2=O` | False | 0.792 | 2.82 | 1.22 | 207.0 | 0.137 | — |
| 4.753 | developable | `COC(=O)N1CCC[C@@H]1C1=CCC=CC1=O` | False | 0.676 | 3.42 | 1.67 | 221.1 | 0.274 | — |
| 4.657 | developable | `CCCCCN1OC(=O)CCC12CC2` | False | 0.647 | 3.67 | 2.26 | 197.1 | 0.172 | — |
| 4.597 | developable | `CC[C@@H](CCC(=O)O)N(C(=O)O)[C@@H]1C(=O)[C@H]1C` | False | 0.730 | 3.77 | 1.20 | 243.1 | 0.188 | — |
| 4.459 | developable | `C[C@@H]1SCC[C@@H]1C(=O)O` | False | 0.604 | 3.88 | 1.21 | 146.0 | 0.170 | — |
| 4.307 | developable | `CCC(=O)CC[C@H](C)C(=O)O` | False | 0.659 | 2.73 | 1.47 | 158.1 | 0.191 | — |
| 4.289 | developable | `C[C@@H]1C(=O)COC(F)(F)[C@H]1c1ccccc1` | False | 0.735 | 3.56 | 2.60 | 226.1 | 0.226 | — |
| 4.202 | developable | `FC(F)(F)O[C@@H](c1ccccc1)C1CC1` | False | 0.748 | 2.79 | 3.67 | 216.1 | 0.230 | — |
| 4.027 | developable | `O=C(O)CNc1ccccc1` | False | 0.682 | 1.45 | 1.18 | 151.1 | 0.277 | — |
| 3.690 | developable | `C=C(C)N(CCC)C(=O)O` | False | 0.655 | 2.99 | 1.91 | 143.1 | 0.155 | — |
| 3.434 | developable | `O=C(O)Cc1ccccc1` | False | 0.665 | 1.21 | 1.31 | 136.1 | 0.343 | — |
| 3.094 | developable | `CN1COc2ccc(O)cc21` | False | 0.604 | 2.56 | 1.18 | 151.1 | 0.216 | — |

Only the top 3 rows clear the active-like threshold (≥ 6.3); the remaining 34 score at or
below decoy level (5.80 ± 0.53, Table 1) — the honest majority outcome of pocket-conditioned
generation referenced in §2.3.

---

## Table S3. Molecular-dynamics raw trajectory data, all candidates, all seeds

Source: `results/md/md_runs_clean.csv` (first-cycle single-seed runs), `results/md/
2026-09-24-campaign/md_summary.json` (replicated 3-seed campaign), `docs/research-log/
2026-12-08-ile90-c4-substitution-hypothesis.md` (Ile90-analog MD attempts); §2.6, §2.8,
Fig. 2. STABLE/MARGINAL/FAIL tiers: median-across-seeds max RMSD ≤ 2.9 / ≤ 4.5 / > 4.5 Å.

**S3a. First-cycle leads, single 1-ns seed (pre-replication).**

| Lead | CNNaffinity* | Heavy atoms (ligand) | RMSD mean (Å) | RMSD max (Å) | RMSD final (Å) | Verdict |
|---|---|---|---|---|---|---|
| L1 | 7.21 | 32 | 1.15 | 1.70 | 1.67 | PASS (not yet replicated here; see S3b) |
| L2 | 7.04 | 28 | 1.70 | 2.91 | 1.52 | PASS (not yet replicated) |
| L3 | 6.95 | 32 | 1.05 | 1.60 | 0.59 | PASS (not yet replicated) |
| aryl\_CC (R2-optimized) | 6.85 | 25 | 2.66 | 3.72 | 2.25 | MARGINAL (not yet replicated) |
| S1 (synthesizable backup, §2.7) | 6.34 | 19 | 2.93 | 6.04 | 5.45 | FAIL (single seed; see S3b for the replicated value) |

**S3b. Replicated 3-seed campaign (seeds 42/101/202), all values in Å.**

| Candidate | seed 42 (mean/max/final) | seed 101 (mean/max/final) | seed 202 (mean/max/final) | Median max | Verdict |
|---|---|---|---|---|---|
| L1 | 1.88 / 2.37 / 2.19 | 1.94 / 2.51 / 1.87 | 3.24 / 4.91 / 4.74 | **2.51** | STABLE |
| R2 (Markush genus) | 2.13 / 3.29 / 3.07 | 1.83 / 2.87 / 1.84 | 2.78 / 3.95 / 2.78 | **3.29** | MARGINAL |
| D06 | 2.42 / 3.76 / 1.65 | 2.65 / 3.54 / 2.95 | 2.60 / 3.48 / 2.45 | **3.54** | MARGINAL |
| De3 | 3.30 / 3.88 / 3.77 | 4.27 / 5.09 / 3.99 | 2.23 / 2.75 / 2.49 | **3.88** | MARGINAL |
| C4\_py\_5F\_3 | 3.41 / 4.02 / 3.74 | 3.04 / 4.26 / 2.45 | 2.72 / 3.56 / 2.96 | **4.02** | MARGINAL |
| C4\_py\_6Cl\_3 | 1.97 / 2.85 / 2.85 | 3.24 / 4.05 / 3.38 | 3.69 / 5.12 / 3.57 | **4.05** | MARGINAL |
| D04de432f1ced | 2.77 / 3.98 / 2.61 | 2.97 / 4.59 / 2.66 | 2.96 / 4.60 / 2.53 | **4.59** | FAIL/DRIFT (just past cutoff) |
| S1\_synth | 2.40 / 3.36 / 2.67 | 4.68 / 6.13 / 4.83 | 6.07 / 8.11 / 8.11 | **6.13** | FAIL/DRIFT |

Note on S1\_synth: the seed-202 run (8.11 Å) was recovered on 2026-12-06 after an earlier
client-side `TimeoutError` had left it missing from a prior 2-of-3-seed tally (4.75 Å
median at that point); the corrected 3/3 value (6.13 Å) is used throughout this manuscript.
An orphaned extra log, `D04_seed42_1ns.log` (bare "D04", 1 seed only, mean/max/final
2.11/2.96/1.98), is a leftover from an earlier naming convention, not a fourth distinct
molecule, and is excluded from the campaign tally above (it is outside the named 8-member
matrix; see `docs/research-log/2026-11-01-current-status-audit.md`).

**S3c. Ile90 C4-substituent analogs (§2.8), same protocol.**

| Candidate | seed 42 | seed 101 | seed 202/303 | Verdict |
|---|---|---|---|---|
| D06\_4MeS | max 4.42 | max 3.84 | not obtained (connection failures, both the original seed-202 attempt and a seed-303 replacement) | MARGINAL (2/3 seeds; same tier as D06) |
| D06\_4EtS | attempted, stalled ~1 h, no result | not attempted (session released after seed-42 failure) | not attempted | **not obtained — open question** |

---

## Table S4. Selectivity-handle contact geometry, atomic resolution (corrected)

Source: `results/selectivity/handle_atomic_contacts.csv` (first-cycle leads, atomic
resolution — corrects the coarser residue-centroid pass in `leads_handle_contacts.csv`,
which had over-called Ile90 contact for L2/L3), `results/selectivity/dock_ile90_explore/
{ile90_robustness.csv, ile90_scan2_contacts.csv}` (D06 and the C4-substituent analogs);
§2.8, Table 4, Fig. 3, Fig. 4. Contact threshold ≤ 4.5 Å at atomic resolution (not
residue-centroid).

**S4a. First-cycle leads (corrected).**

| Lead | Dock score (kcal/mol)* | Trp59-indole2 min. dist. (Å) | Trp59 contacts | Ile90-CD1 min. dist. (Å) | Ile90 contacts |
|---|---|---|---|---|---|
| L1 | −7.70 | 3.44 | 3 | 5.79 | 0 |
| L2 | −6.90 | 3.87 | 3 | 5.00 | 0 |
| L3 | **−9.00** | 3.73 | 3 | 4.59 | 0 |

\*Dock scores are from the original residue-level pass and are unaffected by the
atomic-resolution correction (which concerns only the contact-distance definition, not the
docking itself). All three leads contact only Trp59 at atomic resolution — the
"L2/L3 contact both handles" claim in earlier reporting is retracted (§2.8).

**S4b. D06 and the Ile90 C4-substituent series (local smina docking, explicit stereochemistry where noted).**

| Candidate | Trp59 min. dist. (Å) | Trp59 contacts | Ile90-CD1 min. dist. (Å) | Ile90 contacts | Seeds (n) |
|---|---|---|---|---|---|
| D06 (control) | 3.60–3.61 | 2 | 4.57–4.58 | 0 | 3/3 |
| D06\_4Me, (R)-C4 | 3.71–3.73 | 3 | 5.25–5.30 | 0 | 3/3 |
| D06\_4Me, (S)-C4 | 3.08–3.10 | 6–7 | 3.73–3.80 | **1** | 3/3 |
| D06\_4Et (S) | 3.80 | 3 | 4.04 | **2** | 1 |
| D06\_4iPr (S) | 3.90 | 2 | 3.92 | **2** | 1 |
| D06\_4CH2F (S) | 3.76 | 3 | 3.84 | **2** | 1 |
| D06\_4CF3 (S) | 3.59 | 3 | 4.90 | 0 | 1 |
| D06\_4vinyl (S) | 3.82 | 3 | 3.85 | **2** | 1 |
| D06\_4cPr (S) | 3.54 | 2 | **3.81** | **3 (best geometry)** | 1 |

The control (D06, unsubstituted) reproduces to within 0.01 Å across all 3 seeds, confirming
the local docking protocol is deterministic enough for the R/S divergence above to be read
as a real stereochemical effect rather than seed noise. D06\_4cPr has the best Ile90 geometry
of any candidate tested but is not AiZynthFinder-routable (§2.8); D06\_4Et is the best
geometry/route balance (2 contacts, D06's own 4-step route, no synthetic cost).

---

## Table S5. Structural/synthesizability triage of the first-cycle leads

Source: `results/synthesis/leads_synth_feasibility.csv`; §2.7, §4.7. `synthesizable_easy`
requires SA ≤ 3.5 among other criteria (§4.4); all three leads fail this strict triage even
before retrosynthesis is attempted, foreshadowing the AiZynthFinder result (§2.7). D06 and
the Markush-genus candidate R2, by contrast, were retrosynthesis-screened directly rather
than through this proxy (§2.4, §2.5), which is why they do not appear in this
proxy-based table.

| Lead | SA score | Stereocenters | Total rings | Aromatic rings | Max ring size | Strained ring | Spiro centers | "Easy" synthesizability |
|---|---|---|---|---|---|---|---|---|
| L1 | 4.34 | 3 | 4 | 2 | 7 | No | 0 | No |
| L2 | 4.05 | 3 | 3 | 0 | 6 | No | 0 | No |
| L3 | 4.39 | 3 | 4 | 2 | 7 | No | 0 | No |

---

## Table S6. Developability panel across the first-cycle generation pools

Source: `docs/research-log/2026-07-01-developability-and-verification.md`
(`results/developability/*.csv`); §2.3, §2.10. RDKit-only rule-based developability proxy
(QED, SA, Lipinski/Veber, PAINS — §4.4), applied before any docking or GNINA filtering, on
an early pilot scale distinct from the full gated batches in Table 5.

| Pool | n | developable (SA≤4.5, QED≥0.5, Lipinski+Veber, no PAINS) | SA (median) | QED (median) | PAINS alerts |
|---|---|---|---|---|---|
| Route A, top 50 (BRICS) | 50 | 3 | 4.64 | 0.60 | 0 |
| Route B, all docked (DiffSBDD pilot) | 49 | 16 | 4.75 | 0.57 | 0 |
| Route B, dock-promising subset | 8 | 4 | 4.88 | 0.72 | 0 |

Only half of even the dock-promising DiffSBDD subset is simultaneously easily
synthesizable — an early, smaller-scale confirmation of the affinity↔synthesizability
tension formalized later at full scale in §2.7 and Fig. 1.

---

## Table S7. Extended reproducibility notes (see also §S1–S4 in the main text's Supplementary Methods)

| Issue | Symptom | Resolution |
|---|---|---|
| gnina binary size | Setup appeared to hang | 1.28 GB download, not a stall; added progress logging |
| `obabel --gen3d` | Hangs on certain SMILES | Switched to RDKit ETKDG embedding |
| Long synchronous Colab execs | Dropped on WebSocket disconnect | Run detached (`nohup`), poll, download on completion |
| Reused output filenames | Silent log corruption across runs | Unique filenames per run/session |
| arm64 Colab CLI wrapper | Forced x86_64 Python.framework; `cryptography` wheel failed to `dlopen` | Switched to native uv-installed `colab` binary |
| Mid-run VM reclaim | ~40 min synchronous `colab exec` lost the whole VM (L2's first MD attempt) | Prefer harness-tracked background execution that keeps the client connected |
| `gnina` v1.3 vs. CUDA-13 VM images | `libcudart.so.12: cannot open shared object file` | Built explicit `LD_LIBRARY_PATH` from pip CUDA-12 wheels + symlinked `libnvToolsExt.so.1` (`src/scoring/gnina_runtime.py:gnina_env()`), applied project-wide |
| Unpinned RDKit on an ad-hoc analysis VM (2026.09.3) | Reference anchor (L2, historical CNNaffinity 7.04) scored 0.3 units low across 3 seeds, twice | Documented as an environment-version effect; absolute scores from unpinned environments are not compared to the pinned-environment historical currency (§S3 of the main text) |
| Config mislabel (unrelated to the RDKit issue above) | `gnina_campaigns.json` labeled the L2 anchor "L1\_ref\_prior7.21" in 3 campaigns, inflating the apparent drift | Corrected to "L2\_ref\_prior7.04"; dependent scripts regenerated; see `docs/PROJECT_LOG.md`, 2026-12-14 |
| Stale absolute path in `results/synthesis/aizynth/config_fast.yml` | Pre-repository-move path, silently failed route searches that used it | Path corrected to the current repository location |
| Repeated Colab websocket drops, Dec 2026 | Blocked the 3rd MD replicate for D06\_4MeS and all MD data for D06\_4EtS | Reported as missing data rather than retried indefinitely or silently omitted (§2.8) |

---

## Table S8. GNINA campaign raw scores, cycles 2–4 and the Ile90 extension

Source: `src/config/gnina_campaigns.json` (`colab_gnina_retro`, `colab_gnina_improved`),
cycle-3/4 GPU-evidence exports, and `docs/research-log/
2026-12-08-ile90-c4-substitution-hypothesis.md`; §2.4, §2.5, §2.8.

**S8a. Markush-genus discovery and lead-optimization (cycle 2), CNNaffinity.**

| Candidate | Role | CNNaffinity |
|---|---|---|
| R2 (`O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1`) | routable genus lead (drafted toward filing, not the series ultimately filed -- see main text §3) | 6.70 |
| aryl\_CC (`O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](c2ccc(F)c(F)c2)C1`) | rigidified analog | 6.85 |
| R2-v2 (4-OMe sulfonyl analog) | most drug-like analog | 6.28 |
| L2 (historical anchor, included for cross-run comparability) | reference | 7.04 (6.54–6.92 on an unpinned-RDKit VM; §S7) |
| aspirin | negative reference | 4.3–4.5 |

**S8b. Cycle-3/4 GPU campaign (α-ketoamide/pipecolamide chemotype), selected candidates.**

| Candidate | Cycle | CNNaffinity | Route | Note |
|---|---|---|---|---|
| D90b | 3 | **7.10** | not\_found | only strict ≥7.0 hit; unroutable |
| D06 | 3 | 6.77 | **solved, 4 steps** | adopted as the chemotype's working lead |
| De3 | 3 | 6.73 | solved | |
| D07 | 3 | 6.57 | solved | |
| D04 | 3 | 6.79 | solved | |
| C4\_bz\_34diCl | 4 | 6.86 | solved | best of 17 cycle-4 candidates (non-strict) |
| C4\_bz\_3Cl4F | 4 | 6.79 | solved | best strict cycle-4 candidate |

All cycle-3/4 values were computed under the control gate later shown to be
property-confounded (§2.2); D06's practical standing rests on the independent replicated-MD
result (Table S3b), not on this GNINA value being calibrated affinity.

**S8c. Ile90 extension (D06 chemotype), 3-seed GNINA, per seed.**

| Molecule | seed 42 | seed 101 | seed 202 | Median | Campaign |
|---|---:|---:|---:|---:|---|
| D06\_ctrl | 6.828 | 6.751 | 6.769 | 6.769 | both |
| D06\_4MeS (Ile90 contact, 5-step route) | 7.071 | 7.196 | 7.412 | **7.196** | `colab_gnina_ile90` |
| D06\_4MeR (no Ile90 contact) | 6.734 | 7.096 | 7.329 | 7.096 | `colab_gnina_ile90` |
| D06\_4EtS (Ile90 contact, 4-step route) | 7.289 | 6.926 | 6.769 | 6.926 | `colab_gnina_ile90_et` |
| L2 (anchor; mislabeled "L1" at run time, §S7) | 6.542 / 6.542 | 6.721 / 6.721 | 6.924 / 6.924 | 6.721 (both campaigns, consistent) | both |
| aspirin (negative reference) | 4.316 / 4.316 | 4.394 / 4.394 | 4.326 / 4.326 | 4.326 (both, consistent) | both |

D06\_4MeS and D06\_4EtS were scored in separate campaigns (different GPU sessions, 2026-12-08
and 2026-12-12 respectively) and were never directly rescored against each other in a single
run; the comparison in §2.8 (methyl stronger/more consistent, ethyl better route/geometry) is
therefore an across-campaign comparison, stabilized by the shared D06\_ctrl, L2, and aspirin
references reproducing closely between the two runs.

---

*End of Supplementary Information. All source CSVs/logs referenced above are in the
project repository's `results/` and `docs/research-log/` directories.*
