# LUMEN — Master Project Log (complete, with numbers)

Purpose: single chronological record of every step with exact numbers, for the
paper and for the record. Authoritative summary; per-step detail lives in
`docs/research-log/*` and `docs/decisions/*`. Last updated: 2026-11-01.

Project: AI de novo design of a non-immunosuppressive small-molecule activator of
the BMP/BMPR2 axis (via FKBP12) for pulmonary arterial hypertension (PAH).
Repo: private GitHub `LUMEN` (owner d1pengh4). Compute: macOS local + Colab Pro GPU.

---

## PHASE 0 — Premise validation (target correction)
- Original proposal target = BMPR2. Rejected after literature check:
  - "0 remodeling-reversal drugs" → FALSE: **sotatercept (WINREVAIR)** FDA-approved
    **2024-03** (first disease-modifying PAH drug).
  - ~**68%** of BMPR2 PAH variants are truncating → NMD → haploinsufficiency →
    pocket-binder strategy invalid.
- Decision (ADR-001): pivot target to **FKBP12** (UniProt P62942, 108 aa).
  Precedent: FK506 activates BMP signaling via FKBP12 (JCI 2013). Goal =
  non-immunosuppressive (calcineurin-sparing) oral small molecule.
- Feasibility evidence: **GPI-1046** (non-immuno FKBP12 ligand) activates BMP/ALK3
  independent of calcineurin. Safety: FKBP12.6 (83% identical) counter-screen
  mandatory. Novelty reframed to "AI-designed non-immuno FKBP12 ligand for PAH".

## PHASE 1 — Structure, pocket, data
- Structures fetched (RCSB): 1FKF (FKBP12+FK506, drug pocket), 1B6C (FKBP12+ALK5
  proxy, ON-target), 1TCO (FKBP12+calcineurin, OFF-target), 2PPN (apo), 1F40
  (FKBP12+GPI-1046, non-immuno template). Identities verified from PDB headers.
- Pocket (fpocket on 1FKF, FK506 removed): **druggability 0.517, volume 277 Å³,
  hydrophobicity 61.2, polar SASA ≈ 0**. Pocket1 centroid 4.35 Å from native FK506
  (same site, verified).
- Interfaces (BioPython, 5 Å): ON-target 22 residues (overlap FK506 pocket);
  OFF-target (calcineurin) 23 residues incl. the "40s loop" (32–45) absent from
  the receptor interface → **selectivity rule: fill pocket, avoid 40s loop**.
- ChEMBL ligands (target CHEMBL1902): **821 activities → 725 unique** binders,
  pChEMBL 3.1–11.0 (median 6.71). Space skews macrocyclic (median MW 556, 243 >700 Da,
  QED median 0.284). **68 drug-like anchors** (MW≤500, QED≥0.5, pChEMBL≥6).

## SCORING TOOLS — build + validation (the key methodology)
### Docking (smina/Vina)
- Redock control: FK506 RMSD **0.81 Å** vs crystal (pose geometry OK).
- **Enrichment (20 actives / 40 decoys): ROC-AUC 0.455** (below random) → docking
  score has NO affinity-ranking power here. Retained for POSES only.
### ML scorer (RandomForest, ECFP4 2048)
- Binder triage: random-split CV ROC-AUC **0.987**, **scaffold-split 0.993**;
  external enrichment 1.000 (flagged EASY: actives Tanimoto 0.75 vs decoys 0.21).
- Potency regressor (pChEMBL): **scaffold-split Spearman 0.748**, R² 0.56, MAE ~0.66 log.
- Selectivity panel: FKBP5 standalone regressor scaffold-CV ρ 0.78, BUT
  FKBP12−FKBP5 selectivity prediction ρ ≈ **−0.01** → **selectivity NOT ML-solvable**;
  FKBP12 vs FKBP12.6 = 83% identical, known ligands don't discriminate (1/40).
- Classifier characterized: it's an FKBP-FAMILY binder detector (FKBP5 ligands
  score ~0.79), NOT FKBP12-specific. Determinism bug fixed (sorted scaffold groups).
### GNINA (CNN rescoring) — adopted ranker
- Smoke: actives 6.59/6.23 vs aspirin 4.52.
- **Enrichment GATE (60 mols): ROC-AUC 0.799** (vs docking 0.455; target ≥0.65) →
  PASS. Actives CNNaffinity 6.34 ± 0.36, decoys 5.80 ± 0.53. **Adopted as the
  affinity-ranking signal.** Applicability-domain gate = Tanimoto ≥ 0.30.

## PHASE 2 — Generation + candidate ranking
### A. BRICS (CPU baseline)
- 400 novel drug-like candidates. Scaffold diversity **11%** (weak), novelty
  (median max Tanimoto to known) 0.46, logP median 5.3. Negative control: random
  BRICS binder_prob 0.027 vs these 0.591. Hypotheses, no selectivity.
### B. DiffSBDD (GPU, pocket-conditioned) — batch 1
- 272 molecules. Strengthened gate PASS: **scaffold diversity 89%**, novelty 0.18,
  33 developable, PAINS 0%.
- GNINA-scored 37 (33 developable + 4 TIER-1): **best CNNaffinity 6.56** (TIER-1,
  also dock −8.5/seed-avg −7.5, QED 0.72, novel Tanimoto 0.20). Only **3/37 ≥ 6.3**.
- Synthetic-feasibility triage: top scorer (6.56) has 5 stereocenters (hard);
  practical lead = 6.34 candidate, SA 2.28, 0 stereocenters. 14/37 "synthesizable_easy".

## ROADMAP G1 — scale-up test ("does more help?")
- DiffSBDD batch 2: salvaged 271 molecules (session paused mid-run). Gate PASS
  (diversity 91%, novelty 0.17, 24 developable, PAINS 3%).
- GNINA of 24 new developable: **best 6.35, none ≥7.0** → doubling random generation
  did NOT beat 6.56. **Brute-force plateaus ~6.5.** → directed optimization needed.

## ROADMAP G2 — goal-directed optimization (GA, CPU/frugal)
Objective: maximize pred_pchembl s.t. in-domain 0.30≤ad≤0.65, QED≥0.55, MW 250–500.
### Round 1
- Attempt 1 FLAWED: seeded population with anchors → top ad=1.0 (known binders),
  best flat **8.39** = seed dominance (artifact). Recorded.
- Attempt 2 (novelty box, anchors as donors only): best pred_pchembl **5.16→7.34**;
  top novel (ad 0.44–0.52) BUT binder_prob only ~0.37 (regressor/classifier disagree).
- **GNINA validation (15 mols): best 7.06** (vs 6.56); 7/15 >6.56; 13/15 ≥6.3;
  **1** developable+novel ≥7.0. Top: `CC(C)(C)C(=O)C(=O)N1CCCCC1N1CCCC1N1CCC[C@H]1CC(N)=O`
  (7.06, ad 0.38, QED 0.72, SA 4.05, MW 392). Directed optimization beat brute-force,
  GNINA-confirmed. STOP (≥3 at ≥7.0): **1/3**.
### Round 2 (seeded from round-1 winners)
- best pred_pchembl **7.34→7.78**; **binder_prob 0.50–0.65** (models now AGREE →
  more trustworthy). Top novel (ad 0.48–0.58), QED 0.66–0.72, recurrent nitrile
  (CC#N) arm on the diketopiperazine-sulfonamide core.
  Top: `COC[C@H]1CN(CC#N)C(=O)[C@@H]2CCC[C@H]1N2S(=O)(=O)c1cccc(C)c1` (pred 7.78).
- **GNINA validation: IN PROGRESS** (15 molecules, session 'gar2').

## STATUS vs LOCKED CRITERIA — CURRENT (2026-07-30)
(Older 07-02 snapshot preserved in git history; the dated sections below carry the detail.)
- **Track: STARTUP / PATENT** chosen (not paper); leads NOT publicly disclosed → composition-
  of-matter open. Do not make repo/blog public or publish before a provisional is filed.
- STAGE-GATES passed: scoring (GNINA 0.799), G1, G2 (GNINA 7.21), G3 (MD, 3 leads stable),
  G4 (CONDITIONAL — custom synthesis), G7-precursor (selectivity feasible).
- **Flagship result:** broke affinity↔synthesizability as a SERIES — the routable, novel
  **genus** (3-(arylmethoxy)-N-(arylsulfonyl)piperidine); best all-round lead **R2**
  (pred 6.38, 2-step catalog synth, Tanimoto 0.33, safest non-immuno profile, Trp59-selective).
- **Mechanism grounded:** FK506 pocket = 88% of the BMP/TGF receptor-inhibitory surface; all
  leads occupy it → positioned to release the receptor brake (FK506-like, calcineurin-sparing).
- **Honest technical ceiling:** novelty × potency × synthesizability is a robust 3-way tension;
  no chemotype wins all corners. Predicted potency capped ~pred 6.4 (shallow pocket); covalent
  lever rejected (Cys22 10.7 Å from pocket).
- **GNINA DONE (2026-07-30, Colab T4 via CLI):** anchors pass (L1 7.04≈prior, aspirin 4.51).
  **R2 validated at CNNaffinity 6.70** — ~1 SD above the known-active mean (6.34), and higher
  than its ML proxy (6.38). No makeable member reaches the 7.0 STOP threshold (only the
  unmakeable L1 anchor does) → honest ceiling: the genus is a solid binder-level, makeable,
  novel series, not a >7.0 lead. Confirmed: R1's ML hype false (GNINA 6.17); N,O-acetals
  don't beat R2 and stay excluded. Log `docs/research-log/2026-07-30-genus-gnina-validation.md`.
- **R2 MD DONE (2026-07-30, Colab T4 via CLI): MARGINAL.** 1 ns, same G3 protocol as L1–L3.
  Ligand RMSD **mean 2.90 / max 4.30 / final 3.29 Å** — does NOT dissociate (vs the failed
  backup's 6.04 max) but does NOT hold the docked pose like L1–L3 (max ≤ 2.9); relaxes to a
  nearby minimum. Honest: a soft-fail/marginal, consistent with GNINA 6.70 < L1 7.04 on a
  shallow pocket. R2 stays the best *makeable* lead but with an asterisk on pose retention.
  Single 1 ns run → real uncertainty. Log `docs/research-log/2026-07-30-R2-MD.md`.
- **Still needed (wet-lab, decisive):** real binding + calcineurin + FKBP12.6 counter-screens.
  Optional compute: replicate/longer MD on R2, or MD the near-affinity backups (4-CN 6.64).
- Deliverables: `docs/IP_DOSSIER.md`, `docs/patent/provisional_draft.md`, one-page technical
  brief (Artifact).

## NEXT (real, mostly off-keyboard)
1. **File a provisional** on the genus before any disclosure (dossier + draft ready).
2. **GNINA + MD** of the genus on Colab GPU; add data within the provisional year.
3. **Wet-lab go/no-go:** FKBP12 binding → calcineurin/NFAT counter-screen → FKBP12.6
   counter-screen (PATH_TO_VALIDATION Tier 1–2). This is the decisive, fundable data.
4. (Optional, GPU) a retro+novelty-rewarded 3D generator to attack the 3-way ceiling.


## LEAD OPTIMIZATION (2026-08-01) — aryl_CC and R2-v2, a validated Pareto front
Two GNINA+MD-validated cycles on R2 (Colab GPU via CLI). aryl_CC (3-aryl direct, rotB 3):
GNINA 6.85 (>R2 6.70) AND MD 2.66/3.72 (>R2 2.90/4.30) — rigidification improved BOTH affinity
and pose; best new lead on potency/pose (logP 4.84). R2-v2 (4-OMe sulfonyl on the rigid
scaffold): GNINA 6.28, logP 3.54, QED 0.83, LLE 2.74 — best developability, but pose marginal
(2.71/4.30) and affinity lower (affinity↔logP tradeoff GNINA-confirmed). No single dominant
winner → a Pareto front (aryl_CC affinity/pose ↔ R2-v2/aryloxy LLE/logP). All novel, makeable,
0 tox alerts. Also: target-config layer (platform engine). Detail:
docs/research-log/2026-08-01-*.md; leads in results/gnina/, results/md/g3_md_rmsd.csv.

## KEY FILES
- Startup/IP deliverables: `docs/IP_DOSSIER.md`, `docs/patent/provisional_draft.md`.
- Genus/leads (2026-07-28..30): `results/phase2b/scaffold_genus.csv` (the 9-member series),
  `retro_screen_routable.csv` (7 routable hits), `genus_library.csv` (120-member enumeration),
  `ketoamide_library.csv` (alpha-ketoamide class), `prior_art_novelty.csv`.
- Validation of leads: `results/selectivity/{immunosuppression_geometry,handle_atomic_contacts,
  routable_handle_contacts,ontarget_engagement}.csv`; poses in `results/selectivity/dock*/`.
- GNINA (pending, GPU): `src/scoring/colab_gnina_retro.py`.
- Earlier paper-track candidates: `results/phase2b/FINAL_candidates.csv`, `FINAL_leads.csv`
  (L1–L3), `gaopt_full.csv`, `ga_optimized_r2.csv`, `gen600_developable.csv`.
- Decisions/logs: `docs/decisions/ADR-001*`, `docs/research-log/2026-*`, `docs/ROADMAP.md`.

## HQ RESCORE (exhaustiveness 8) — legitimate improvement (2026-07-02)
Re-scored top 10 candidates with thorough GNINA (exh 8, num_modes 5; NOT threshold fudging).
- Best CNNaffinity: exh4 7.06 → **exh8 7.21** (better sampling raised it).
- **≥7.0 & novel & developable: 2/3** (up from 1); all 10 ≥6.34 (known-active level), 9 ≥6.56.
- STOP criterion (≥3 at ≥7.0): 2/3 — strong lead set; 3rd candidate at 6.95 (borderline).
- Leads: `results/phase2b/FINAL_leads.csv`. Proceeding to G3 (MD) as the decisive test.

## ROADMAP G3 — MD pose-stability (2026-07-03) — PASS
Made the run reproducible first: committed a micromamba conda bootstrap
(`src/md/colab_md_setup.py`; the "see bootstrap" that never existed — root cause of
attempt-1 being unsalvageable), fixed the arm64 Colab-CLI wrapper, and fixed two
`colab_md.py` bugs (MPLBACKEND; ligand selected by known atom block since OpenFF
names it "UNK" which mdtraj counts as protein → RMSD was nan).
- 1 ns explicit-solvent MD (ff14SB + GAFF-2.11 + TIP3P, 0.15 M NaCl, ~20.5k atoms,
  T4/OpenCL) of the top 3 leads. Ligand heavy-atom RMSD (protein-CA aligned):
  **L1 mean 1.15 / max 1.70; L2 1.70 / 2.91; L3 1.05 / 1.60 Å**.
- **All 3 stay bound (max ≤ 2.9 Å) → G3 PASS for the whole lead set.** Real binding,
  not lucky poses. Files: `results/md/g3_md_rmsd.csv`, `results/md/L{1,2,3}_1ns.log`.
- Now: 3 developable+novel leads that are high-GNINA AND MD-stable — strongest
  pipeline result to date. STOP-criterion evidence strengthened. Next gate: G4
  retrosynthesis (mostly CPU), then G5 AF3 / G7 selectivity FEP (resource-gated).

## ROADMAP G4 — retrosynthesis (2026-07-04) — CONDITIONAL
AiZynthFinder 4.4.1 (local CPU, USPTO models + ZINC 17.4 M stock) on L1/L2/L3, deep
search (500-iter, ~4 min/lead). **None solved.** Peripheral steps are standard and
templated (4/5–5/6 precursors are catalog compounds), but the irreducible not-in-stock
precursor is the **novel de novo core itself** (fused proline-derived diaza-bicyclic
sulfonamide L1/L3; oligo-pyrrolidine L2). SA moderate (4.05–4.39). So: peripheral
decoration is routine, the core needs **custom synthesis** — a synthesizability risk
flagged for the wet-lab/CRO stage, not a silent pass (cf. resource-gated FEP), not a
hard stop. Also a concrete generator objective: bias toward catalog-reachable scaffolds.
Files: `results/synthesis/aizynth/leads_retro_summary.csv`, `*_routes*.json.gz`;
detail in `docs/research-log/2026-07-04-G4-retrosynthesis.md`.
- Pool synth screen (37 GNINA-ranked cands): **7/37 fully synthesizable**, but a clear
  affinity↔synthesizability trade-off — solvable set caps at GNINA ~6.34; top-GNINA
  leads are the un-synthesizable novel cores. Best synthesizable candidate
  `O=C(O)CCCCN(CCO)c1cccc(F)c1F` (GNINA 6.34, SA 2.28, 1-step) was **MD-tested → FAIL**
  (RMSD final 5.45 Å, drifts out). Net: no clean synthesizable+stable+high-affinity
  lead in the pool; L1–L3 (high-affinity, MD-stable, custom-synthesis) remain the leads.

## ROADMAP G7 (precursor) — FKBP12 vs FKBP12.6 selectivity feasibility (2026-07-04)
Before expensive FEP, asked the prerequisite: do the pockets even differ? Aligned
P62942 vs P68106 (both 108 aa): **83.3% identical, 18 diffs; only 2 pocket residues
differ, both conservative — Trp59→Phe and Ile90→Val** (FKBP12.6 slightly smaller/less
aromatic at both). This explains the prior negatives (ligand-ML ρ≈0; known ligands
1/40). Verdict: FKBP12-selectivity is **physically possible but hard** and now
**specific** — the only handles are Trp59 (extra indole) and Ile90 (extra methyl),
present in FKBP12 but not 12.6; a selective ligand must gain contact energy there.
FEP is the right tool for this small-ΔΔG regime but remains resource-gated (free-tier
can't complete it). Files: `results/selectivity/fkbp12_vs_126_pocket_diff.csv`,
`docs/research-log/2026-07-04-G7-selectivity-feasibility.md`.
- Lead-level: re-docked L1–L3 (smina) and measured contact to the 2 differing residues.
  **All 3 contact Trp59; L2/L3 contact both Trp59 and Ile90** (3.4–3.9 Å). So selectivity
  is structurally addressable for our actual leads, not just the target. Contact ≠ ΔΔG
  (still needs FEP/experiment), but the chain holds end-to-end. Files:
  `results/selectivity/leads_handle_contacts.csv`, `results/selectivity/dock/`.

## STARTUP/PATENT PIVOT (2026-07-28)
Direction changed from paper-track to **startup/patent-track** (want a stronger result
first). IP checked: lead structures are **not publicly disclosed** (velog blog has no
structures; GitHub repo private) → composition-of-matter novelty intact, provisional
still possible. Do not make repo/blog public before filing. Flagship goal: break the
affinity↔synthesizability trade-off with a *catalog-routable* lead (see below).

## G7 EXTENSION — non-immunosuppression geometry (2026-07-28)
Quantified the central safety claim (previously only an asserted design rule). Superposed
FK506 (1FKF, immunosuppressant) and GPI-1046 (1F40, non-immuno) into the 1TCO ternary
frame (align RMS 0.54–0.57 Å) and measured each ligand's reach into the calcineurin-
recruiting zone. **FK506 frac-atoms-engaging 0.68 (min dist 1.0 Å) vs GPI-1046 0.50; all
three leads cluster with the safe ligand: L1 0.50, L2 0.43, L3 0.47.** Survives size
normalization → not an artifact. **L2 safest** (0.43) and also the both-handles/most-
drug-like lead. Honest scope: n=2 crystal anchors, docked poses, static geometry — a
structural plausibility argument (strengthens the prior for the Tier-2 calcineurin/NFAT
assay), not a validated predictor. Files: `results/selectivity/immunosuppression_geometry.csv`,
`docs/research-log/2026-07-28-non-immunosuppression-geometry.md`.

## G7 REFINEMENT — atomic-resolution selectivity handles (2026-07-28)
Sharpened the FKBP12-vs-12.6 handle check to the atoms actually lost in the Trp59→Phe /
Ile90→Val substitutions. **All 3 leads contact Trp59's unique indole-2 ring (3 contacts
each, 3.4–3.9 Å) — real handle; but NONE contact Ile90's unique CD1 methyl (4.6–5.8 Å,
0 contacts).** Corrects the prior residue-level "contacts both" over-claim: selectivity
rests on **Trp59 alone**; reaching Ile90-CD1 is a concrete next-cycle design objective.
Files: `results/selectivity/handle_atomic_contacts.csv`,
`docs/research-log/2026-07-28-selectivity-handle-atomic.md`.

## G4 BREAKTHROUGH ATTEMPT — retrosynthesis-in-the-loop GA (2026-07-28)
The G4 log's own nominated next cycle: put *real* AiZynthFinder catalog-route solvability
INSIDE the GA loop (not the weak SA proxy that let 9/10 SA-easy winners through without a
route). `src/generation/ga_optimize_retro.py` (lumen env) + persistent
`src/scoring/aizynth_worker.py` (aizynth env) oracle; fragment pool seeded with known
catalog-routable molecules. Cross-env handshake verified.
- **v1 (strict gates, potency-ordered retro): 0 routable — INCONCLUSIVE.** Sampling bias:
  retro budget (38 calls) spent on highest-pred (= novel-core = unroutable) candidates,
  never reached the routable region. Not a clean proof the trade-off is unbreakable.
- **v2 (SA-prioritised retro): abandoned** — still blocked serially on 60 s searches,
  ~25% after 69 min with opaque ETA. Replaced by a batch screen (below).
Detail: `docs/research-log/2026-07-28-retro-in-loop-GA.md`.

## G4 BREAKTHROUGH — batch retro screen + local validation (2026-07-28)
Direct question instead of a slow GA: does our existing chemical space hold a potent AND
routable molecule? Pooled 519 prior candidates → 179 developable/in-domain → 2-worker
parallel AiZynthFinder (30 s cap). **7/179 catalog-routable; best ML pred_pchembl 7.02
(> prior synthesizable ceiling 6.34).** Trade-off BENDS, not absolute. Caveats: the 7.02
hit is not new (in G4 ga_synth) and has binder_prob 0.32 (model disagreement). Best
*model-agreed* routable = **R2** `O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1`
(pred 6.38, binder_prob 0.41, QED 0.69, SA 2.75, **2-step**, novel Tanimoto 0.33).
Local validation of top-3 (docked into FKBP12):
- Dock scores R1 −7.66 / **R2 −8.15** / R3 −7.95 (all pocket-occupying).
- **Selectivity handles**: R1 contacts BOTH Trp59+Ile90 (first molecule to hit Ile90-CD1,
  total 7); R2/R3 hit Trp59 ×5 (> prior leads' ×3).
- **Non-immuno geometry**: **R2 safest overall** (frac 0.33 vs GPI-1046 0.50, FK506 0.68);
  R1 reaches calcineurin at 0.92 Å (closer than FK506 — a flag).
Net: **R2 = best-balanced NEW candidate** (routable+model-agreed+novel+safest+Trp59-select);
R1 = high-interest but model-disagreement + close calcineurin approach. Nothing confirmed
until GNINA: `src/scoring/colab_gnina_retro.py` ready (Colab T4, anchored on L1=prior 7.21).
Detail: `docs/research-log/2026-07-28-retro-screen-and-validation.md`.

## G4 → IP ASSET — routable lead SERIES / Markush genus (2026-07-28)
R2/R3 are not isolated: substructure search of the 179 pool finds a coherent series of **9
members** — **N-(arylsulfonyl)-3-[(3,4-difluorobenzyl)oxy]-azacycle** (pyrrolidine/
piperidine). All low-SA (2.48–2.92), 8/9 model-agreed, 6/9 novel (Tanimoto<0.4), 2
confirmed routable, pred 6.12–6.38. **SAR axis (corrected):** all 9 are 6-membered
(piperidine); the real split is **ether position**. The 4 high-binder_prob members
(0.67–0.71) have the ether **alpha to N = labile N,O-acetals**, and **deep retro confirms
all 4 unroutable** (not a timeout) — the ML confidence there is a stability/chemistry
mirage. The viable sub-series is the **3-(arylmethoxy) stable ethers** (bp 0.39–0.41, the 2
routable members). So retrosynthesis and chemical stability AGREE and both point away from
the ML-preferred members — a concrete validation of retro-as-reality-check. This
3-(arylmethoxy)-N-(arylsulfonyl)piperidine sub-series is the composition-of-matter
provisional asset (a genus, not a point). GNINA script scores the whole genus (tagged
acetal/stable) + R1 + L1 + aspirin in one Colab run.
Detail: `docs/research-log/2026-07-28-markush-genus.md`.

## EVIDENCE REFRESH + BENCHMARK HARDENING (2026-09-03)
- Deep literature review completed (`report-source.md`). Core PAH mechanism remains
  supported preclinically, but the 23-patient FK506 phase IIa trial did not establish
  clinical efficacy.
- **Benchmark correction:** recent head-to-head TR-FRET evidence reproduced strong
  FKBP12 binding for Q-2361/L-685,818 (~2 nM), while GPI-1046 binding was weak and
  assay-dependent. Added **PDB 2FKE** as the primary high-affinity non-immunosuppressive
  benchmark; retained 1F40/GPI-1046 as a mechanism/template control.
- **2FKE identity caveat:** its title/citation say L-685,818, but both 2FKE and 1FKF use
  PDB component `FK5` / C44H69NO12. Literature-defined C18-OH/C21-ethyl chemistry is not
  represented as a distinct deposited component. Do not use 2FKE as a chemically exact
  Q-2361 input until the ligand is rebuilt and identity-checked.
- **Selectivity correction:** FKBP12.6 also forms a conserved ALK2 complex. FKBP12.6
  avoidance is therefore a hypothesized RyR2-safety lever with a possible BMP-efficacy
  cost, not an unconditional benefit. Future gates must measure both functions.
- **Data-pipeline hardening:** ChEMBL ingestion now preserves assay-level records,
  prefers Ki/Kd for quantitative affinity, aggregates repeats by median rather than
  maximum, and retains measurement dispersion/count. The regressor prefers direct-binding
  data when sample size is sufficient.
- Verification: compilation and synthetic aggregation checks PASS. Structure refresh
  fetched all 6 entries; 2FKE = **114,534 B / 960 atom records**.
- **Assay-aware model gate PASS:** ChEMBL refresh retained 819 assay records / 725 unique
  ligands / **512 direct Ki/Kd ligands**. Direct-binding regressor scaffold-CV Spearman
  **0.749**, R² **0.570**, MAE **0.67** (prior 0.748/~0.56/~0.66): rigor improved with no
  material performance loss. Six cycle-2 candidates retained rank Spearman **0.943**;
  maximum score shift **0.19**, below model error. New model accepted, still triage-only.
- Compute constraint updated: **Colab Pro available**. Next computational gate can use
  replicated/longer MD and a congeneric RBFE network rather than single 1 ns trajectories.
- **MD provenance repair:** malformed `g3_md_rmsd.csv` was left untouched. New
  `src/md/summarize_md_logs.py` reconstructed 6 valid runs into `md_runs_clean.csv` from
  complete marker blocks. Incomplete R2 setup and R2-v2 wrapper logs were skipped; the
  stored R2-v2 RMSD claim is not provenance-complete and requires a fresh run.
- Detail: `docs/research-log/2026-09-03-deep-research-and-benchmark-hardening.md`.
- **Replicated-MD code prepared, execution PAUSED:** `colab_md.py` now uses explicit seeds,
  100 ps NVT + 500 ps NPT equilibration, docked-pose and production RMSD, and pocket
  distance/contact metrics. Local compilation and legacy parsing PASS. A fresh Colab T4
  bootstrap was stopped at the user's requested endpoint before any success marker;
  therefore **no new MD result exists**. First resume gate = short smoke test of the new
  barostat/context path, then R2-v2 across ≥3 seeds.
- **2FKE caveat strengthened:** entry title/citation says L-685,818, but deposited ligand
  uses the same `FK5` component/formula as 1FKF. No speculative Q-2361 SMILES was created;
  exact stereochemical identity remains a required gate before using it in docking/FEP.

## PIPELINE INTEGRITY UPGRADE (2026-09-09)
- Model artifacts now preserve per-model training references and a shared training ID.
  Retrained/adopted models reproduce scaffold Spearman **0.749**, R² **0.570**, MAE
  **0.67**; comparison over 731 molecules changes predictions by at most **2.665e-15**.
  Prior models are backed up under `results/validation/2026-09-09-upgrade/previous_models`.
- `in_domain` now requires classifier AND regressor reference similarity >=0.30, and
  ten downstream selection paths enforce it. Known-ligand `ad_tanimoto` remains the
  novelty metric. Cycle-2 **3-Cl aryloxy** now fails the potency-domain gate (0.297 vs
  known-ligand 0.330); five of six cycle-2 candidates remain in-domain. This changes
  computational triage only; historical scored CSVs are preserved.
- MD campaigns isolate and preserve per-seed artifacts, reject stale/failed docking,
  and distinguish smoke runs from candidate pilots. Recursive summary parsing retains
  six legacy runs and excludes invalid/ambiguous/nonfinite/smoke logs.
- Local integrity tests: **6 PASS**. Source/test syntax: **53 files PASS**. No new GPU
  MD run; real Colab smoke remains required before the replicated pilot.
- Commands, artifact hashes, and caveats:
  `docs/research-log/2026-09-09-pipeline-integrity-upgrade.md`.

## CODEBASE HARDENING (2026-09-09)
- Closed the six code-review failure modes: stale GNINA output, unsupported biological
  conclusions, inconsistent MD summaries, backend errors labeled as synthesis failures,
  truncated generation logs, and mismatched receptor fallback.
- Added generated/shared GNINA runtime, checked local docking, strict artifact boundaries,
  worker lifecycle checks, corrected candidate substitution identity and reproducible anchors.
- Adopted a corrected RF pair after removing normalized negative duplicates (1,179 negatives).
  Over 731 molecules classifier probabilities shift at most **0.045**; regression differs
  only by floating-point noise. Scaffold regressor Spearman **0.749**, R² **0.570**, MAE
  **0.67**; classifier scaffold AUC **0.993**. This is a triage correction, not a new
  biological result. Prior models are backed up in the hardening validation directory.
- Separate local design reruns retain **0 / 2 / 18 / 60** rows for nextgen / nextgen2 /
  rigidified / ketoamide. Historical candidate snapshots and negative results are preserved.
- Real Open Babel/smina smoke completed. Six legacy MD logs remain parseable. No new GPU
  campaign or experimental validation was performed.
- Final local regression suite: **21 PASS**; all **56** source modules passed import
  inspection. Generated GNINA scripts match their shared source.
- Commands, hashes, coverage, and remaining execution boundaries:
  `docs/research-log/2026-09-09-codebase-hardening.md`.

## EVIDENCE-DRIVEN CONTINUATION (2026-09-10)
- Documented the critically reviewed development strategy and per-session continuity
  protocol in `DEVELOPMENT_STRATEGY.md`, `SESSION_STATE.md`, and AGENTS.md.
- Bounded cycle-3 baseline: **412** structures, **10** strict local-filter passes,
  **19** diverse strict/exploratory queue members. None is a full-project pass.
- Added uncalibrated RF tree dispersion, structural liability alerts and explicit
  missing biological/ADMET evidence. No predictions were recycled as training labels.
- Actual AiZynth screen: three of four selected candidates have a saved four-reaction
  stock-complete proposal; one not_found. Chemistry and current availability unverified.
- Fixed insufficient MMFF iteration allowance after exact-input preflight; **92/92**
  smoke/control/candidate-reference inputs now converge with a 2,000-iteration cap.
- Colab T4 allocation succeeded after two HTTP 503 failures. Control-first GPU
  validation is in session `lumen-cycle3-validation`; final outcome and session
  release are recorded in SESSION_STATE.md after collection.
- Local regression suite **27 PASS**. Full details:
  `research-log/2026-09-10-evidence-driven-development.md`.
# HANDOFF REVIEW AND ROUTE COMPLETION (2026-09-11)

- 2026-09-12 **G-val controls completed: 60/60, AUC 0.76875 >=0.70 (PASS)**.
  Actual archives/poses and frozen control identities reverified locally. Candidate
  evaluation (19 new + 10 historical references) is now running. This is active/decoy
  discrimination evidence, not biological efficacy or calibrated affinity.

- Later 2026-09-12 continuation: real GPU advanced to **55/60 controls validated**
  (smoke 3/3). Recovered an explicit/implicit hydrogen representation parser failure
  from original SDF, preserving isotope and specified-stereo checks. **46 tests
  passed**. Supervisor restarted PID 17838 to finish five controls before candidate
  gating. See `research-log/2026-09-12-hydrogen-parser-recovery.md`.

- 2026-09-12 GPU recovery: corrected input validation for originally unspecified
  stereo while retaining rejection of specified inversions; nine checkpoint tests
  passed. Recovered downloaded control batch: **smoke 3/3, controls 15/60** now
  validated locally. Replacement T4 allocation failed twice (HTTP 503); no AUC
  decision or candidate scores. See `research-log/2026-09-12-gpu-resume.md`.
- Persistent continuation: detached supervisor PID 8792 now automatically retries
  transient T4/transport failures, resumes verified batches, exports terminal
  evidence and confirms session release. **44 tests passed**. Last verified state:
  second supervised allocation returned 503, retry wait 120 seconds. No new GPU
  calculation or scientific success is claimed while awaiting allocation.

- Follow-up: implemented checkpointed Colab execution with 19 frozen batches,
  atomic verified downloads, attempt isolation and unchanged control-first gating.
  **41 tests passed**, nine generated jobs verified, 19 workers compiled locally.
  GPU remains on hold; no new scientific docking evidence. Procedure and limits:
  `research-log/2026-09-11-checkpointed-gpu-recovery.md`.

- Critically reviewed Claude handoff; corrected control counts (20/40), AUC
  interpretation, universal ML-selectivity claims and exact-reproduction claims.
- Repaired destructive resume bookkeeping and missing route-evidence integration.
  Original artifacts preserved; 33 tests passed.
- Cycle-3 route searches now **19/19: 4 solved, 15 not_found, 0 errors**. Four
  stock-complete four-reaction proposals independently audited; chemistry review
  and current material availability remain unverified. New hit: D06f130eb01ce.
- Current table: `results/design/2026-09-09-cycle3/evidence_routes_v2.csv`.
  Full-project passes = 0; GPU relaunch remains on hold, no new allocation.
- Details: `research-log/2026-09-11-claude-handoff-review.md`.

## CYCLE-3 CANDIDATE GNINA — VALIDATION COMPLETE (2026-09-12)
- Checkpointed control-first GPU validation finished: **19/19 batches verified**,
  `status: scores_complete`, dedicated T4 released (no active sessions). Result set:
  `results/design/2026-09-09-cycle3/post_gpu_review/{candidate_review.csv,review.json,provenance.json}`
  (all input/route/review SHA-256 recorded in provenance.json).
- **Control gate: 60/60, tie-aware AUC 0.76875 >= 0.70 (PASS)** — the scorer is
  matched-control-validated, so candidate CNNaffinity is trustworthy for ranking.
- **19 candidates docked (+ L1–L10 historical references). Only 1/19 clears the
  STOP target CNNaffinity >= 7.0: `D90b7bb152662` = 7.104** (QED 0.78, SA 3.3,
  strict tier) — **but its route is `not_found` (not synthesizable).**
- The 4 route-solved (stock-complete, 4-reaction) candidates all fall below 7.0:
  D04de432f1ced 6.79, D06f130eb01ce 6.77, De3f21a808b86 6.73, D07eb9cd0e7bb 6.57.
  **`strict_cnn_hits_with_route_proposals = 0`.** Score span 6.39–7.10, clustered
  ~6.7 — consistent with the shallow-pocket ceiling seen historically (~6.5–7.2).
- **Outcome = LIMITED, not STRONG** (STOP criterion needed >=3 developable/novel
  AND synthesizable at >=7.0). **full_project_passes = 0.** The affinity↔synthesizability
  trade-off is now explicit in matched-control-validated data: the best binder is
  unmakeable; the makeable ketoamides cap at ~6.79.
- Unassessed (unchanged, deferred to experiment): BMP_function, calcineurin_NFAT,
  FKBP12.6_selectivity, full_ADMET, replicated_MD. No invented biological scores.
- **DECISION GATE (user, 2026-09-12): targeted cycle-4 redesign** attacking the
  trade-off — make the D90b-class binder synthesizable and/or push the makeable
  ketoamide scaffold (D04 family) to >=7.0. Not blind regeneration; informed by
  this cycle. Note D90b vs D04 differ only in the benzylamine cap (difluoropyridyl
  vs chlorofluorobenzyl), so the cap building-block routability is the lever.
- Details: `research-log/2026-09-12-progress-report.md`, `-post-gpu-review-plan.md`.

## MEGAPLAN — PHASE 0 COMPLETE; CYCLE-4 SUPERVISOR LIVE, T4-WAIT (2026-09-13)
- `docs/MEGAPLAN.md` written (user-approved: full-program scope, Phase 0 cleanup
  included, doc under docs/). Phase 0 executed end-to-end: 93 uncommitted items
  → 8 work-unit commits (.gitignore, C1 governance, C2 data/model integrity,
  C3 codebase hardening, C4 cycle-3 campaign, C5 GPU infra, C6 cycle-4 redesign,
  SESSION_STATE compression). Safety snapshot branch verified then deleted.
- Session dumps (`co.md`, `codex-session-*.md`, `codexhavetoreadthis.txt`,
  `IP_DOSSIER 2.md` — verified strictly older) moved to gitignored `attic/`.
  SESSION_STATE compressed to one screen; history archived verbatim.
- Phase 1 launch attempts — all failure modes fixed, no scientific output yet:
  colab-cli auth already valid; 412 quota contention (foreign session `dv_l6`,
  never touched) and transient `[?]` assignments now retried with backoff;
  two nohup supervisor deaths traced to **machine reboots** → supervisor now
  managed by launchd (`ai.lumen.cycle4-supervisor` + `run_supervisor_guard.sh`
  PATH fix). Remaining blocker: `assign` returns **503** with zero sessions on
  the account — Google-side T4 supply exhaustion (115+ attempts, ≤300 s backoff).
- **Verified at close:** state `retry_wait`, verified_batches = 0,
  next_batch = smoke_000; plan hashes unchanged; **51 tests PASS**;
  `git status` clean. No GPU compute yet — no cycle-4 evidence claimed.
- Detail + next-session entry point:
  `research-log/2026-09-13-megaplan-phase0-phase1.md`.

## CYCLE-4 GPU CAMPAIGN COMPLETE — AFFINITY CEILING CONFIRMED (2026-09-15)
- T4 returned 2026-09-15 ~18:19 KST; checkpointed resume ran the remaining
  8/18 batches on one session; **18/18 verified**, session released.
- **Control gate PASS: AUC 0.76875 ≥0.70** (identical to cycle-3 — same 60
  matched controls, deterministic GNINA). REF anchors reproduce cycle-3
  within 0.003 (D90b 7.1037 vs 7.104; D04 6.788; De3 6.729; D07 6.571).
- **0/17 cycle-4 candidates reach CNNaffinity ≥7.0.** Span 6.296–6.860;
  best C4_bz_34diCl 6.860 (non-strict: logp;novelty), best strict
  C4_bz_3Cl4F 6.788. All 17 route_solved (4–5 proposed reactions, all
  leaves in stock snapshot — still route proposals, not verified synthesis).
- `strict_cnn_target_passes = 0`; `strict_cnn_hits_with_route_proposals = 0`;
  `full_project_passes = 0` → **LIMITED** again;
  `next_step = review_shortfall_before_next_design`.
- **The trade-off is now bounded in both directions:** 136/136 of the
  enumerated ketoamide space is AiZynth-routable, yet the 17 measured caps
  ceiling ~0.24 log below the unroutable parent D90b. Within this scaffold
  class, ≥7.0 affinity tracks the cap context that also defeats route search.
- Pipeline fix recorded: cycle-4's minimal `gpu_queue.csv` lacked the
  gate/evidence columns the cycle-3 export path expects;
  `summarize_design_evidence.py` now sources them from `uncertainty.csv`
  (explicit dtype casting, cycle-3 path unchanged);
  `review_completed_campaign.py` accepts `retrosynthesis/` alongside
  `retrosynthesis_resume/`. 51 tests PASS.
- Evidence: `results/design/2026-09-12-cycle4/{gpu_evidence_checkpointed,
  post_gpu_review}`; log `research-log/2026-09-15-cycle4-gpu-complete.md`.
- Unassessed (unchanged): BMP_function, calcineurin_NFAT, FKBP12.6
  selectivity (counter-dock ranker only), full_ADMET, replicated_MD.


## PROJECT DEEP AUDIT — BENCHMARK SCOPE AND UNIQUE CANDIDATES (2026-09-15)

- Revalidated actual cycle-3/4 checkpoint + export + route evidence: 19/19 and
  18/18 batches; canonical AUC gates remain PASS at 0.76875; full_project_passes=0.
- **New descriptor baseline on the same frozen 60 controls: MW-only ROC-AUC
  0.82875** (higher MW ranks active). Active/decoy median MW 431.8445/358.8230.
  This reveals benchmark property imbalance; it does not prove GNINA uses only
  MW or establish a statistically significant difference. Active/decoy AUC alone
  does not validate quantitative affinity ranking within prospective analogs.
- Exploratory GNINA AUC class-stratified molecule bootstrap: 10,000 resamples,
  seed=20260915, percentile 95% 0.644969–0.875000. Not scaffold-aware; does not
  alter the prospective point-estimate gate.
- Correction to aggregate design counts: **36 candidate records, 33 unique
  isomeric canonical structures**; D04/D07/De3 reappear in cycle-4 and reproduce
  their exact scores. Best route-proposed score improves +0.071632; best strict
  route-proposed score improves 0.0. This supports scoped plateau review, not a
  universal affinity ceiling across all 136 enumerated structures/scaffolds.
- RF/GNINA Spearman within selected candidate sets: cycle-3 0.019307 (n=19),
  cycle-4 0.137988 (n=17). Neither is an experimental truth label.
- Terminology correction: historical `unmakeable` / `non-synthesizable` labels for
  route `not_found` exceed evidence. Solved routes are proposals; current observed
  trade-off is between docking proxy and route-search success, not measured
  affinity versus proven synthetic impossibility.
- 51 tests PASS. Cached activity confidence_score missing 819/819. L1–L3 paralog
  SDF hydrogen/stereo representations require follow-up; index/bond mapping exists,
  so atom reordering is not established. New MD and biological gates stay pending.
- Log: `research-log/2026-09-15-project-deep-analysis.md`. Exact audit artifacts:
  `results/analysis/2026-09-15-deep-audit/{audit.json,data_audit.json,overlap.csv,
  paralog_atom_mapping.csv,lead_pose_identity.json,cycle3_review/,cycle4_review/}`.
  No active Colab sessions; no GPU launch or external disclosure in this audit.


## BENCHMARK-V2 — PROPERTY-MATCHED CONTROLS, 8/13 VERIFIED, PAUSED ON T4 CAPACITY (2026-09-15)

- Follow-up to the deep-audit confound (MW-only AUC 0.82875 on historical
  controls). Frozen benchmark-v2: 60 structures = 20 reused actives + 40
  property-matched presumed decoys from 10,130 eligible sources; all five
  descriptor balance gates pass (MW-only AUC 0.505, max |SMD| 0.20057).
  Composition/diagnostics: `research-log/2026-09-15-benchmark-v2-plan.md`.
- Checkpointed T4 execution (`scripts/supervise_checkpointed_gpu.py`, session
  `lumen-benchmark-v2`): 5/13 batches reused with donor provenance; 8/13
  verified when paused. Remaining: controls_035–055 (25 decoys, 5 batches).
- controls_030 remote failure diagnosed as a GNINA/obabel writer artifact:
  a charge-separated sulfoxide input `S+–O-` was written as `S+=O-`, leaving
  5 records unsanitizable (coordinates/properties intact). Narrow local
  recovery `repair_charge_bond_records` (demote ±1 charge-pair multiple bonds
  only, stereo reassigned from 3D, all other malformed records rejected) +
  `recover_parser_archive`; raw tar preserved, provenance in
  `parser_recovery.json`. Repaired batch passed full checkpoint verification;
  60 tests PASS.
- Pause cause is external: Colab assign returned repeated 503s; supervisor
  exited cleanly at `allocation_limit_reached`. No data loss; resume at
  controls_035 after resetting the persisted allocation counter.
- Outcome remains pending: control AUC>=0.70 gate plus clustered paired-
  bootstrap advantage over the strongest oriented descriptor baseline are
  not yet measured. Candidate generation stays blocked until then.
- Log: `research-log/2026-09-15-benchmark-v2-evaluation.md`.
- Companion result: D90b FKBP12/FKBP12.6 pose comparison repaired (converter
  normalization: aromaticity/stereo/H-count stripping, skeleton-conformer
  RMSD). Both poses pass identity; symmetry-aware pose RMSD 6.68 A —
  selectivity-favorable structural signal only. See
  `research-log/2026-09-15-d90b-paralog-pose.md`.


## BENCHMARK-V2 COMPLETE — CONTROL GATE FAILED ON PROPERTY-MATCHED CONTROLS (2026-09-16)

- All 13/13 checkpointed batches verified and exported
  (`gpu_evidence/{evidence.csv,decision.json,manifest.json}`; session released).
- **GNINA AUC = 0.55375 (95% CI 0.406-0.699) vs gate 0.70 -> FAIL.** Best
  oriented descriptor AUC 0.54375; GNINA advantage +0.010 with paired
  bootstrap 95% CI [-0.159, +0.149] — no incremental signal over descriptors.
- Interpretation: the historical 0.76875 control AUC was materially a
  property-imbalance artifact (MW-only baseline 0.82875). On matched controls
  GNINA does not discriminate known actives from presumed decoys (score
  ranges fully overlap; top decoy 7.42 > top active 7.27). Decoys are
  presumed-not-measured negatives, so this bounds rather than proves null
  discrimination, but it removes the enrichment evidence the CNNaffinity
  >=7.0 ranking currency rested on.
- Consequence: `next_step = review_scoring_limitations_before_design`;
  candidate ranking claims and generation cycles stay blocked until an
  alternative validated ranking signal exists. full_project_passes = 0.
- The matched-benchmark procedure itself is a defensible methodology
  contribution: bias detection -> matched rebuild -> honest gate failure.
- Log: `research-log/2026-09-15-benchmark-v2-evaluation.md`.
- Same day: paralog pose-drift normalized to verified skeleton identity +
  symmetry-aware RMSD; 21/21 pairs pass identity, L1-L3 confirmed drifters
  (4.37/5.32/6.87 A), FK506 retains 0.78 A
  (`research-log/2026-09-16-paralog-pose-drift-normalization.md`).


## BENCHMARK-V3 FROZEN — POTENCY-RANKING QUESTION (2026-09-16, not yet run)

- Post-v2-failure pivot: instead of active/decoy discrimination, test whether
  CNNaffinity ranks MEASURED potency. 20 reused verified actives + 120 new
  stratified ChEMBL binding-potency molecules (Ki/Kd/IC50 only, median
  pChEMBL, 5 bins x 24, seed 20260916) = 140 mols / 29 batches.
- Predeclared gate: Spearman rho >= 0.30 AND lower 95% bootstrap CI > 0.
  Exploratory n=20 probe on reused actives: rho 0.234 (p 0.32) — underpowered.
- Interpretation bound: mixed-assay medians attenuate rho (conservative);
  pass restores a bounded ranking signal, fail demotes GNINA to pose-only.
- Plan: `results/validation/2026-09-16-benchmark-v3/checkpointed_v1/`
  (plan_id 9502cd7d..., 5 batches reused with donor provenance).
  Script: `scripts/benchmark_v3_potency.py`. No GPU launched yet.
- Log: `research-log/2026-09-16-benchmark-v3-potency-ranking.md`.


## 2026-09-17 — Benchmark-v3 resumption audit

- v2 AUC independently recomputed as **0.55375**, FAIL unchanged; donor
  checkpoint verification 13/13, v3 reuse 5/5. V3 frozen selection: 140 unique
  identities, new five bins ×24, all source medians and hashes checked.
- Local frozen-runtime preparation **29/29 PASS**, including MMFF convergence
  and SDF identity/stereo; local RDKit 2026.03.3 differs from frozen GPU 2026.03.6.
- Corrected v3 completion/export dispatch; regression suite **62 PASS**.
  Launched dedicated T4 supervisor `lumen-benchmark-v3`; current allocation/job
  status is in SESSION_STATE and the persisted supervision state.
- Scope correction: selected records are assay B 148 + A 3, confidence missing
  151/151. Mixed assays do not guarantee conservative correlation. RF 0.749
  describes retrospective scaffold-CV with measured labels, not new candidate
  experimental validation. Generation remains locked; no new scientific pass.
- Artifacts: `results/validation/2026-09-16-benchmark-v3/{local_preflight_20260917,
  audit_20260917.json,tests_20260917.log,supervisor_20260917.log}`.
- Detail: `research-log/2026-09-17-benchmark-v3-resumption-audit.md`.


### 2026-09-17 — RF scaffold-excluded comparison and GPU recovery

RF training identity overlap with v3 is 101/140; deployed predictions are not a
valid holdout test. Fixed RF400 scaffold-excluded crossfit: rho 0.736229 overall,
0.753508 new-only, 0.793032 direct B Ki/Kd; fixed-prediction scaffold-bootstrap
95% [0.623258, 0.816575]. All five folds exclude evaluation scaffold/identity.
Retrospective diagnostic only; candidate generation remains locked. No model
replacement. GNINA remains pending: 6/29 verified, DNS interruption recovered
on T4 allocation 2/3, session lumen-benchmark-v3. See
`research-log/2026-09-17-rf-crossfit-and-gpu-recovery.md` for artifacts/commands.


## 2026-09-22 — Benchmark-v3 resumed after T4-exhaustion pause (Claude Code)

- The 2026-09-17 supervisor (PID 57100) and Codex wake watcher (PID 57110) both
  died with host churn. The v3 campaign was left in `supervision/state.json` as
  **`paused_clean`, verified 11/29, next `potency_030`, allocation_attempts 3,
  session released** — the "live 10/29" wording in the 09-17 SESSION_STATE/log
  entries did not reflect the real (paused, no-process) state. Corrected in
  SESSION_STATE.
- Re-launched `scripts/supervise_checkpointed_gpu.py` under Claude Code (frozen
  plan/session `lumen-benchmark-v3` unchanged; allocation counter **preserved,
  not reset** — cap raised 3→8, so attempt 4). **T4 allocated on attempt 4** (no
  503): status `running_batches`, Tesla T4 / RDKit 2026.03.6 / NumPy 2.1.3,
  scoring `potency_030`. Continuation is now the Claude Code background process
  (auto-reinvokes on exit) + a 20-min cron self-check; Codex watcher retired.
- No new scientific result yet: verified count unchanged at 11/29; the frozen
  gate (Spearman ρ ≥ 0.30 AND lower 95% bootstrap CI > 0) is still pending on
  29/29 + export. Local regression suite **68 PASS**. Committed the previously
  uncommitted 2026-09-17 resumption-audit / RF-crossfit work unit alongside this
  reality correction. Resume log:
  `results/validation/2026-09-16-benchmark-v3/supervisor_resume_20260922.log`.


## BENCHMARK-V3 COMPLETE — POTENCY-RANKING GATE PASS (2026-09-24)
- 29/29 verified; `gpu_evidence/decision.json`: **Spearman rho 0.512** (n=140,
  p 1.0e-10), 95% bootstrap CI **[0.373, 0.629]** → predeclared gate
  (rho>=0.30 AND lower CI>0) **PASS**. `next_step=use_ranking_within_bounded_scope`.
- Confound check (the reason v2 failed): GNINA 0.512 **beats every descriptor
  baseline** — MW 0.427, HBA 0.373, logP 0.361, HBD 0.353, rotB 0.109; scaffold-
  clustered bootstrap [0.327, 0.660] excludes 0. Subsets: new-only(120) 0.629,
  assay-B(137) 0.526, direct-B Ki/Kd(100) 0.454, reuse(20) 0.280.
- RF vs GNINA on identical 140: RF 0.736 vs GNINA 0.512; paired bootstrap
  (RF-GNINA) +0.224 [0.100, 0.357] → RF significantly stronger retrospective
  ranker; GNINA is the weaker but scaffold-general physics cross-check.
- Meaning: a bounded, evidence-backed potency-RANKING signal is restored (removed
  after v2). NOT calibrated affinity, NOT enrichment; the >=7.0 currency stays
  uncalibrated. Generation unlocked within scope (RF primary in-domain + GNINA
  orthogonal). Biology (BMP/calcineurin/FKBP12.6) + ADMET still unknown.
- Campaign spanned 3 Colab accounts (T4 exhaustion → authorized switches);
  checkpointed resume lossless. Transient classifier hardened: 404/401,
  TimeoutError, closed-WS, SSLEOFError. Detail:
  `research-log/2026-09-24-benchmark-v3-complete-gate-pass.md`.


## G3 REPLICATED-MD COMPLETE — makeable series is MARGINAL (2026-09-24)
- Replicated MD (3 seeds, 1 ns, 100ps NVT+500ps NPT, gnina dock, OpenCL/T4) on the
  v3-selected makeable α-ketoamide shortlist + matched anchors. 24/24 verified.
- **Protocol validated (controls in expected tiers):** L1 median max **2.51 STABLE**,
  R2_genus **3.29 MARGINAL**, S1_synth **4.75 FAIL/DRIFT** (seed 6.13). Correct
  ordering L1 < R2 ≈ candidates < S1 → candidate verdicts trustworthy.
- **All 5 makeable candidates MARGINAL, none STABLE:** D06 3.54 (best/tightest),
  De3 3.88, C4_py_5F_3 4.02, C4_py_6Cl_3 4.05, D04 4.60 (marginal→fail boundary).
  They stay pocket-bound but relax ~3.5–4.6 Å from the docked pose, clustering with
  R2 (marginal), not L1 (stable). Consistent with modest predicted potency.
- **Decision gate = LIMITED / plateau (not STRONG):** no makeable + MD-stable +
  high-affinity lead exists; ≥7.0 currency is uncalibrated (v3). NOT a hard fail —
  a novel, catalog-routable (shared 4-step, chiral-pool) α-ketoamide genus that
  MD-holds at the marginal level (R2-class) and stays bound. Defensible as "worth an
  experimental FKBP12-binding look with an MD-marginal caveat"; D06 is the best pick.
- Decisive gates remain experimental & unknown: FKBP12 binding, BMP function,
  calcineurin/NFAT, FKBP12.6 selectivity, ADMET.
- Infra: 4 MD bugs fixed (MMFF cap, gnina CUDA-12 on CUDA-13 VMs, stdout-loss result
  recovery, hung-exec force-kill) + supervisor hardening; checkpointed resume kept
  24/24 lossless across repeated session drops. Detail:
  `research-log/2026-09-24-md-campaign-results.md`; `results/md/2026-09-24-campaign/`.


## CYCLE-5 (di-cap library) — HONEST NEGATIVE, PLATEAU CONFIRMED (2026-09-24)
- Bounded hypothesis-driven cycle after G3 MD (marginal) + G7 (Trp59-only). Scored
  on v3-validated signals (RF + smina dock + atomic handles), GPU-free.
- 102 di-substituted pyridylmethyl caps enumerated (design_ketoamide_cycle5.py), all
  developable/in-domain. **RF pred caps at 5.53 = no gain over mono (5.68).**
- 6 docked (dock −7.9..−8.3): **all still miss Ile90-CD1 (4.5–5.0 Å, 0 contacts)**,
  Trp59-only, same as mono series.
- Both cycle-5 hypotheses refuted: di-cap improves neither predicted potency (the
  D90b "gap" was uncalibrated GNINA) nor the Ile90 selectivity handle (cap vector is
  committed to Trp59). No candidate warrants GPU MD. **Confirms LIMITED/plateau by
  fresh test.** Decisive next move = experimental (wet-lab FKBP12 binding on D06);
  Ile90 needs a non-cap scaffold change (future). Detail:
  `research-log/2026-09-24-cycle5-dicap-negative.md`; `results/design/2026-09-15-cycle5/`.

## 2026-11-01 — Current-status audit: MD completion and tier correction

- Local campaign matrix check found **23/24**, not 24/24, complete planned
  MD result blocks. `S1_synth_seed202_1ns.log` has a TimeoutError/no result.
  Extra `D04_seed42_1ns.log` is outside the named 8-member campaign matrix;
  the supervisor counts completed globs rather than member/seed identities.
  Existing "24/24 verified" and fully replicated-control PASS claims above
  are superseded. No missing measurement was accepted as passed.
- Completed planned logs report **1 ns / pilot**, not a 2 ns production run.
  Candidates: **4 MARGINAL + D04de432f1ced FAIL/DRIFT (median max 4.59 Å)**;
  none STABLE. D06 remains 3/3, median max **3.54 Å**, MARGINAL. The prior
  "all 5 MARGINAL" wording is superseded. S1 has 2/3 results; its full
  replicated-control assessment remains incomplete. Thresholds unchanged.
- v3 stored decision unchanged: rho **0.511966**, n=140, CI
  **[0.373467, 0.629148]**, ranking PASS; supervisor complete/released.
  full_project_passes remains **0**. Binding, BMP function, calcineurin/NFAT,
  FKBP12.6 selectivity and full ADMET remain unknown.
- Outreach tracker records **8 sent on 2026-10-03, 16 verified, 1 todo**;
  no reply/meeting outcome recorded; mailbox not inspected. Filing record
  locally states KR **10-2026-0186259**, D0 **2026-09-29** (not independently
  checked against an official receipt in this audit).
- Current Colab CLI account lists only **v2b / L4**, purpose unknown;
  no `lumen-*` session listed or matching local LUMEN supervisor/watcher
  observed. Other accounts and remote processes unchecked. No GPU launch,
  session modification, code/model/gate change, or external contact.
- Next: correct matrix-based MD counting and investigate S1 seed 202;
  advance D06 chemistry review/experimental handoff with actual outreach
  replies when available. No blind generation.
- Evidence: `results/analysis/2026-11-01-status-audit/audit.json`;
  detail: `research-log/2026-11-01-current-status-audit.md`.

## 2026-12-06 — G3 replicated-MD matrix completed (23/24 → 24/24)

- Recovered the missing `S1_synth` seed 202 run flagged by the 2026-11-01
  audit (prior client-side `TimeoutError`, no result marker). New T4 session
  (`lumen-md3`), resume-safe sweep ran only the missing run (548 s), session
  released immediately after.
- **S1_synth (fail-control anchor) is now 3/3: median max RMSD 6.13 Å**
  (seeds 3.36 / 6.13 / 8.11), verdict **FAIL/DRIFT** — corrects the prior
  2/3-seed value (4.745 Å), which understated drift by missing the worst seed
  (202, 8.11 Å). Matches the script's own design expectation (~6.0).
- **Full replicated-control gate now genuinely complete, correct ordering:**
  L1 (STABLE, 2.51) < R2_genus (MARGINAL, 3.29) ≈ candidates (MARGINAL,
  3.54–4.59, D06 best) < S1_synth (FAIL, 6.13). No candidate reaches STABLE;
  **D06 remains the best makeable candidate.** Decision gate unchanged:
  LIMITED/plateau. This closes an integrity gap, not a new biological result.
- FKBP12 binding, BMP function, calcineurin/NFAT, FKBP12.6 selectivity, ADMET
  remain unmeasured. Detail: `research-log/2026-12-06-md-matrix-completion.md`.

## 2026-12-08 — Ile90 selectivity hypothesis: first candidate to reach both handles AND stay routable

- Mapped D06's docked-pose atoms against the FKBP12-unique selectivity handles
  (Trp59, Ile90) and found the pipecolamide ring's **C4 position** — untouched by
  every prior SAR cycle — is the closest atom to Ile90-CD1 (4.57 Å, just outside
  the 4.5 Å contact cutoff).
- Built 6 C4-substituted D06 analogs, docked locally (smina). **D06_4Me (S)-isomer
  robustly contacts Ile90-CD1 (3.73–3.80 Å, 1 contact) across 3 docking seeds;**
  the (R)-epimer does not (5.25–5.30 Å, 0/3) — a reproducible, stereospecific
  signal, not a lucky pose. First candidate in project history to geometrically
  address both FKBP12-vs-FKBP12.6 handles simultaneously.
- **AiZynth route-check: still solved, 5 steps** (vs D06's 4) — the extra methyl
  does not break the catalog route. (Fixed a stale pre-repo-move absolute path in
  `results/synthesis/aizynth/config_fast.yml` that was silently failing before
  this check could run.)
- **GNINA rescoring done (Colab T4, 3 seeds): D06_4MeS beats D06_ctrl in all 3
  seeds (median 7.23 vs 6.77) and beats the non-contacting D06_4MeR epimer in
  all 3 (median 7.10)** — an orthogonal signal (GNINA knows nothing about the
  Ile90 geometry) agreeing with the docking-based hypothesis, though the S>R
  margin narrows with seed (+0.34, +0.10, +0.08).
- **Caveat: the L1 historical anchor did not reproduce (6.54-6.92 here vs
  established 7.21), consistently low across all 3 seeds** — likely a fresh
  pip-installed RDKit (2026.09.3) vs the historical frozen/pinned environment.
  D06_ctrl and aspirin matched their historical values fine. This means
  absolute scores from this run are NOT comparable to the historical ≥7.0
  currency (already uncalibrated per benchmark-v2/v3); only the within-run
  ordering is trustworthy. Not GNINA-scored-and-confirmed in the historical
  sense; not MD-tested; not a biological result. Does not change
  LIMITED/plateau status. Fixed a project-wide gnina CUDA-12-on-CUDA-13-VM bug
  in `src/scoring/gnina_runtime.py` (affects every `colab_gnina_*.py` script).
  Detail: `research-log/2026-12-08-ile90-c4-substitution-hypothesis.md`.

## 2026-12-12 — D06_4Et_S GNINA done (reverses prior impression); MD failed on infra

- **GNINA (3 seeds): D06_4Me_S is actually the stronger candidate, not
  D06_4Et_S.** D06_4Et_S median 6.93 (vs D06_ctrl 6.77, +0.16) < D06_4Me_S
  median 7.20 (+0.43) — the single-seed snapshot that made ethyl look better
  (7.29 vs methyl's 7.07) did not hold up once seeds 101/202 came in. Genuine
  trade-off remains: ethyl has better local-docking Ile90 geometry (2 contacts
  vs 1) and a shorter route (4 vs 5 steps); methyl has the stronger/more
  consistent GNINA signal. L1 anchor reproduced its established 6.5-6.9 (not
  7.21) again, confirming the RDKit-version anchor drift is stable, not noise.
- **MD for D06_4Et_S: not obtained.** Same Colab session, env installed fine
  (verified), but the MD run itself stalled for ~1 hour with no recoverable
  result — worse than the transient connection drops seen 2026-12-08/09.
  Session released. This is an infra failure, not a scientific finding;
  D06_4Et_S's pose stability remains unknown.
  Detail: `research-log/2026-12-08-ile90-c4-substitution-hypothesis.md`.
- **MD pose-stability PARTIAL (2/3 seeds):** D06_4MeS lands MARGINAL in both
  completed seeds (4.42, 3.84 Å max RMSD) — same tier as D06 itself, no
  regression. Third replicate not obtained after two repeated Colab
  websocket connection drops (infra flakiness, not a scientific result);
  session released rather than continuing to retry.
- **Wider C4-substituent scan (local docking, explicit S-stereo):** methyl was
  not optimal. Et/iPr/CH2F/vinyl/cPr all reach Ile90-CD1 with more contacts and
  better smina scores than methyl; CF3 loses the contact. **D06_4Et_S stays at
  D06's own 4-step AiZynth route** (no synthetic cost) while improving the
  Ile90 contact — the most balanced candidate so far, though not yet
  GNINA/MD-tested. D06_4cPr_S has the best geometry (3 contacts) but AiZynth
  returns `not_found` (not routable).

## 2026-12-08 — Outreach batch 2: 46 new contacts, 14/15 sent, 2/8 batch-1 replies found

- Subagent-researched 46 new verified/todo contacts (new categories: calcineurin/
  NFAT/RyR2-FKBP12.6 safety experts, PASMC/iPSC vascular biology) added to
  `docs/outreach/mailmerge/targets_seed.csv`.
- Batch-1 reply check: Morrell (retired, recommends Spiekerkoetter) and Injune Kim
  (non-opinion) replied; 6/8 still silent.
- Sent 15 of the 34 verified batch-2 contacts (all 7 D-group, all 4 Korea, 4 of 5
  B-group) individually via Gmail, each verified by screenshot before send.
  **14 delivered, 1 bounced** (`heitman@duke.edu`, hard bounce, flagged not
  resent-to-guess). Identity disclosure changed mid-session to full (name/school/
  age 16) per user instruction. Detail: `research-log/2026-12-08-outreach-batch2.md`.

## 2026-12-14 — Correction: the Dec 8/12 "L1 anchor drift" was actually L2

- While drafting the manuscript, found `src/config/gnina_campaigns.json`'s
  `colab_gnina_retro` (2026-07-28), `colab_gnina_ile90`, and `colab_gnina_ile90_et`
  (2026-12-08/12) entries labeled the molecule
  `CC(C)(C)C(=O)C(=O)N1CCCCC1N1CCCC1N1CCC[C@H]1CC(N)=O` as
  **`L1_ref_prior7.21`**. Cross-checked against `results/phase2b/FINAL_leads.csv`
  (authoritative): this SMILES is **L2** (historical HQ-rescore CNNaffinity
  **7.0432**, not L1's 7.2066). A separate, later campaign
  (`colab_gnina_improved`, 2026-08-01) already had this same molecule correctly
  labeled `L2_anchor_historical7.04` — the mislabel in `colab_gnina_retro` predates
  this session and was carried forward into the two new Dec 2026 campaigns by
  reuse of that row as a template.
- **Corrected interpretation of the 2026-12-08/12 "anchor drift" finding:** the
  molecule scored 6.54/6.72/6.92 (seed42/101/202, median 6.72) on 2026-12-08 and
  reproduced the same 6.54–6.92 range on 2026-12-12 was **L2** (historical 7.0432),
  not L1 (historical 7.2066). The drift is real (median 6.72 vs historical 7.04,
  Δ≈−0.32) but **smaller than previously stated** (the logs' Δ≈−0.49 to −0.67 was
  computed against the wrong historical reference). The qualitative conclusion —
  this ad-hoc environment's GNINA scores for this anchor are not directly
  comparable to the historical, version-pinned ≥7.0 currency — is unchanged; only
  the magnitude and the anchor's identity are corrected.
- Fixed the three mislabeled JSON entries (`L1_ref_prior7.21` → `L2_ref_prior7.04`)
  and regenerated the dependent `colab_gnina_retro.py`, `colab_gnina_ile90.py`,
  `colab_gnina_ile90_et.py` scripts via `scripts/build_gnina_jobs.py`. No rerun
  needed — this is a label/documentation fix, not a new measurement; the raw
  scores and D06_4MeS/D06_4EtS conclusions (which never depended on the anchor's
  correct identity, only on its presence as a drift sentinel) are unaffected.
  Detail appended to `research-log/2026-12-08-ile90-c4-substitution-hypothesis.md`.

## 2026-12-14 — Manuscript rewrite: methodology-paper outcome, integrating 3 months of evidence

- Per the user's direction ("develop further; raise it to publication quality;
  target a credible venue"), and because the program's own pre-registered
  decision gate (`docs/ROADMAP.md` DECISION GATE) routes the confirmed
  LIMITED/plateau status to exactly this outcome (G8, methodology paper), did a
  substantial rewrite of `docs/paper/manuscript_EN.md` (the Sep-15 draft had not
  integrated anything after that date).
- Integrated: the benchmark-v2 FAIL / benchmark-v3 PASS GNINA-validation
  correction (replaces the retracted enrichment ROC-AUC 0.799 claim); the
  synthesizability-first Markush-genus cycle (R2, patent-filed); the
  independent cycle-3/4 GPU campaign and D06; the cycle-5 honest negative; the
  full 3-seed replicated-MD campaign across all chemotypes (Table 3-equivalent,
  STABLE/MARGINAL/FAIL ordering); and the Ile90 C4-substitution hypothesis
  (D06_4MeS/D06_4EtS) with its full caveats (anchor-drift correction above,
  partial MD, GNINA trade-off between the two analogs).
- New Abstract/Results/Discussion/Methods throughout; new Tables 1,3,4,5 and a
  rewritten Table 2; added an explicit IP-disclosure-timing note for the Ile90
  analogs (not covered by the existing provisional) distinct from the existing
  L1/L3 prior-art-collision note. Figures 1-3 flagged as needing regeneration
  (captions updated, PNGs not yet regenerated); a new Figure 4
  (Ile90 stereospecificity) specified but not yet rendered.
- Not yet done: `manuscript_KO.md` and both `manuscript_SI_{EN,KO}.md` remain
  at the Sep-15 state (not mirrored to this revision); figures 1-4 not
  regenerated; no journal-specific formatting or cover letter yet. Target venue
  (user-selected): a computational-chemistry/cheminformatics specialist journal
  (e.g. *Journal of Cheminformatics*, *J. Chem. Inf. Model.*), not a
  general-science venue, given this is a wet-lab-free computational methodology
  paper. **Per the project's own standing disclosure rule and this session's IP
  note, actual submission/preprint posting should wait for patent-attorney
  clearance, specifically regarding the undisclosed Ile90 C4 analogs** — drafting
  and local revision carry no disclosure risk and are unaffected by this.

## 2026-12-14 (cont.) — SI rewrite + regenerated figures 1-4

- Rewrote `docs/paper/manuscript_SI_EN.md` to match the new manuscript: S3
  (MD) now has per-seed raw data for the full replicated 3-seed campaign
  (`results/md/2026-09-24-campaign/md_summary.json`) plus the Ile90-analog MD
  attempts; S4 (selectivity) now uses atomic-resolution contact data
  (`results/selectivity/handle_atomic_contacts.csv` — corrects L2/L3's earlier
  "contacts Ile90" over-claim to "no contact", 5.00/4.59 A vs the 4.5 A cutoff)
  plus the full Ile90 C4-substituent scan
  (`results/selectivity/dock_ile90_explore/*.csv`); S7 extended with the new
  reproducibility fixes (gnina CUDA, RDKit anchor drift, the L1/L2 mislabel,
  stale AiZynth path); new S8 (per-seed GNINA raw scores, cycles 2-4 + Ile90
  extension). Main text's Table 3 "D04" verdict corrected to **FAIL/DRIFT**
  (4.59 A, just past the 4.5 A cutoff) to match the authoritative
  `md_summary.json` verdict field -- was previously softened to "MARGINAL/FAIL
  boundary" in the first pass of the rewrite.
- Wrote `scripts/make_paper_figures.py` (reproducible, not a throwaway script)
  and regenerated all 4 figures from verified source tables/files: Fig 1
  (affinity/SA across 3 cycles), Fig 2 (full replicated-MD per-seed plot), Fig
  3 (atomic-resolution selectivity contacts, all chemotypes), Fig 4a/b (new --
  2D structure + distance comparison of the D06_4Me R/S epimers). All data
  points traced to specific result files, no fitted/estimated values.
- Not yet done: `manuscript_KO.md` and `manuscript_SI_KO.md` remain at the
  Sep-15 state.

## 2026-12-14 (cont. 2) — Journal-submission formatting pass (target: J. Cheminformatics)

- Per user direction, checked current *Journal of Cheminformatics* (Springer/
  BMC) author guidelines directly (web fetch, since house knowledge could be
  stale) rather than assuming format. Found two concrete, binding
  requirements the manuscript did not meet:
  1. Abstract must be <=350 words AND include an explicit "Contribution"
     subheading. Prior abstract was 406 words with no Contribution section.
     Trimmed Background/Results/Conclusions and added a 3-point Contribution
     paragraph; final count 345 words.
  2. All declarations must sit under one "## Declarations" heading, in the
     order: Ethics approval and consent to participate, Consent for
     publication, Availability of data and materials, Competing interests,
     Funding, Authors' contributions, Acknowledgements, Authors' information
     (optional). Restructured the previously separate "Data and code
     availability / Author contributions / Competing interests /
     Acknowledgements" headings into this exact structure; split Funding out
     from Acknowledgements (were merged); added the two Not-applicable
     declarations (no human/animal subjects) and an Authors' information
     paragraph.
- Confirmed via a second check that both "Introduction" and "Background" are
  used as the first main-text heading in actual published J Cheminform
  articles, so the existing "## 1. Introduction" heading needs no change.
- Wrote `docs/paper/cover_letter_jcheminform.md` -- a draft cover letter
  (explicit HTML-comment header marking it NOT ready to send: held pending
  the patent-attorney clearance already noted for the Ile90 analogs). Content
  covers fit-to-journal, the three Contribution points, reproducibility
  statement, and administrative boilerplate (not under review elsewhere, sole
  author, competing-interest disclosure, age/independent-researcher context
  offered as information not as a request for different standards, and a
  placeholder for optional suggested reviewers -- left blank rather than
  naming real people without the user's explicit confirmation).
- Open items before actual submission: (i) patent-attorney clearance on the
  Ile90 analogs (standing item); (ii) decide and fill in the repository
  public/private timing (cover letter and Availability-of-data declaration
  both currently say "to be added at submission"); (iii) manuscript_KO.md /
  SI_KO.md remain un-mirrored (user-deprioritized this session in favor of
  submission prep, since target venues are English-only).

## 2026-12-14 (cont. 3) — IMPORTANT manuscript correction + preliminary prior-art
## search for D06 (patent-attorney prep work, not a substitute for one)

- **Correction:** while doing patent-prep work, found the manuscript's IP
  section and Competing-interests declaration wrongly attributed the actual
  filed provisional to the R2 Markush genus (§2.4). Checked
  `docs/patent/FILING_RECORD.md` directly: the real filing (KR
  10-2026-0186259, D0 2026-09-29) is titled "(S)-피페콜아마이드 화합물" and is
  built around **D06** (§2.5), not R2. R2 was prior-art-checked and drafted
  toward filing in July/August but was **not** the series ultimately filed.
  Fixed every mention across `manuscript_EN.md` (banner, preprint note,
  abstract, §2.4/§2.5 body text, the IP note in §3, Competing interests) and
  `manuscript_SI_EN.md` (S8a) and `cover_letter_jcheminform.md`.
- **New preliminary prior-art search for D06's actual core** (pipecolamide +
  cycloalkyl-glyoxylyl/alpha-ketoamide), requested by the user explicitly
  ("변리사 업무도 최대한 해봐"). This had never been done -- the filed
  provisional's own draft states "Prior-art / FTO: not done." Web search
  (Google Patents) found this pharmacophore is one of the oldest, most
  thoroughly patented FKBP-ligand motifs in the field (it is structurally
  close to our own cited GPI-1046 precedent): two 1996-97 patent families --
  Guilford's "Heterocyclic esters and amides" (WO1998013355/EP0934287) and a
  "small molecule inhibitors of rotamase enzyme activity" family (US
  5,786,378; US 7,960,570 B2 and national-phase siblings) -- claim 5-7
  membered azacycles with a dioxoalkyl N-acyl group and BOTH ester and amide
  2-position linkers, i.e. essentially D06's ring/acyl chemistry. These
  families are very likely expired (bears on freedom-to-operate, NOT on
  novelty -- expired patents remain valid prior art indefinitely). No exact
  match for D06's specific substituents turned up, so species-level novelty
  isn't ruled out, but **the provisional's broad genus claim looks likely to
  face a real novelty/obviousness problem on conversion** (deadline
  2027-11-29) -- materially more urgent than the filing draft's own
  unchecked assumption. Full writeup, search queries, and sources:
  `docs/patent/prior_art_preliminary_D06.md` (paired with the existing R2
  memo, `prior_art_preliminary.md`).
- **This is explicitly NOT a substitute for actual licensed patent-attorney
  review** -- it is a non-exhaustive keyword/Google-Patents search, exactly
  like the earlier R2 memo's own stated limits. Recorded as an explicit
  recommendation: engage an actual 변리사 for a structure-based
  SciFinder/Reaxys + KIPO/USPTO/EPO search well before 2027-11-29, and
  revisit claim scope (likely narrowing from the broad genus to D06 itself
  plus specific, data-backed analogs) before that conversion.
- Does not change the program's computational LIMITED/plateau status. Does
  not, by itself, resolve the standing disclosure-timing question for the
  Ile90 C4 analogs (§3) -- if anything it reinforces why that decision needs
  real attorney input, not just AI-assisted prep.

## 2026-12-14 (cont. 4) — Korean manuscript + SI mirrored to the Dec revision

- Rewrote `docs/paper/manuscript_KO.md` and `docs/paper/manuscript_SI_KO.md`
  as full, faithful Korean translations of the now-current
  `manuscript_EN.md`/`manuscript_SI_EN.md` (previously both stuck at the
  2026-09-15 state, same as the English pair before this session). All
  numbers, SMILES, and table contents are identical to the English version;
  prose follows the terminology/register already established in the prior
  Korean draft. Includes the corrected D06-not-R2 patent attribution and the
  new prior-art finding, the Declarations restructuring (translated as
  "선언사항" with the same subsection order), and the abstract's Contribution
  paragraph.
- This closes the last item from the earlier "not yet done" list. Remaining
  open items are unchanged: (i) patent-attorney engagement (standing,
  elevated in urgency by the new prior-art finding); (ii) the
  disclosure-timing decision for the Ile90 analogs; (iii) figures 1-4 are
  generated but not yet professionally typeset/embedded for a specific
  journal's production system; (iv) repository public/private timing.

## 2026-12-14 (cont. 5) — DECISION: patent pursuit abandoned, full public disclosure

- User decision, explicit and twice-confirmed in chat: publish everything
  including the Ile90 analogs ("전부 공개 (Ile90 유사체 포함)", chosen after
  being shown the exact consequence -- loss of patent-protection option
  outside the US -- via AskUserQuestion), then unambiguously: **"특허권
  포기할거야"** (giving up patent rights). Decision made with the 2026-12-14
  prior-art finding (`prior_art_preliminary_D06.md`) already in hand, not
  before it.
- **Before executing, discovered the GitHub repo (`d1pengh4/LUMEN`) has
  actually been public since 2026-07-20** (last push before this session),
  left over from the original paper-track plan, and was never set back to
  private when the project pivoted to startup/patent-track on 2026-07-28 --
  meaning that pivot's own stated premise ("GitHub repo private") was already
  false by the time of this decision, and has been the whole time since.
  Confirmed `results/phase2b/FINAL_leads.csv` and `manuscript_{EN,KO}.md`
  (an old, pre-pivot version) were already exposed; confirmed D06 and the
  Ile90 analogs were NOT (they postdate the July 20 last-push date). So this
  session's push is what actually discloses D06/Ile90 for the first time,
  not the L1-L3 chemotype (already long public, unnoticed).
- Updated `docs/patent/FILING_RECORD.md`: logged the no-conversion decision,
  corrected the stale "repo private" assumption, marked the disclosure-caution
  section resolved.
- Updated `manuscript_EN.md`/`manuscript_KO.md` (banner, preprint note, §3
  closing paragraphs, Competing interests, repo-URL footnote) and
  `cover_letter_jcheminform.md` to state the decision plainly rather than
  leaving the disclosure question open; filled in the real repo URL
  (https://github.com/d1pengh4/LUMEN) everywhere it was a placeholder.
- Pushed local master (129 commits ahead of origin, including this entire
  session's manuscript rewrite, SI, figures, KO mirror, and IP correction) to
  `origin/master`. This is the actual act of public disclosure for D06 and
  the Ile90 analogs.
- Scientific/computational status unchanged (LIMITED/plateau,
  full_project_passes=0). This decision is a project-direction change
  (startup/IP track -> pure open-publication track), not a new result.

## 2026-12-14 (cont. 6) — Independent peer-review assessment + revision pass

- User asked for an honest check of whether the manuscript is at an
  acceptable quality level. Spawned a fresh, context-free general-purpose
  agent to read `manuscript_EN.md` + `manuscript_SI_EN.md` + figures cold
  and review as a skeptical *Journal of Cheminformatics* referee (deliberately
  not self-reviewed, to avoid authorial bias). Verdict: not a desk-reject,
  would go to review, realistic outcome **major revision** (not
  minor-revision-only). Named 7 concrete, ranked concerns; full text relayed
  to the user verbatim.
- User response: fix it, using my own judgment on what to cut -- content that
  is "무조건 필요한" (unconditionally necessary) regardless of generic length
  norms may be kept even if a reviewer would trim it.
- Verified two new citations by live search before adding them (project
  convention): Verdonk et al. 2004 (doi:10.1021/ci034289q, "artificial
  enrichment") and Mysinger et al. 2012 (DUD-E, doi:10.1021/jm300687e) --
  added as refs [29]-[30], cited in §2.2's confound discussion and the
  Discussion's generalization paragraph, reframing contribution (i) as a
  concrete demonstration of a known failure mode rather than implying
  discovery.
- Computed the reviewer-requested quantitative trade-off statistic from the
  existing SI Table S2 data: Spearman rho(SA, GNINA CNNaffinity) = 0.235
  (p=0.13, n=42 pooled) / 0.118 (p=0.49, n=37 pool-only) -- weak, NOT
  significant. Reported this honestly rather than a stronger result:
  reframed the trade-off claim as a separation at the extremes (routable
  hits cap at GNINA <=6.77 in every cycle; high-GNINA molecules cluster at
  high SA), not a smooth pool-wide inverse correlation. Added to §2.7.
- Cited ref [18] (Ertl & Schuffenhauer, SA score) at its first formal mention
  in §4.4 -- previously defined but never cited in-body.
- Added two new Limitations sentences: the MD STABLE/MARGINAL/FAIL tier
  cutoffs are defined by the same two anchors (L1, S1) used to validate the
  tiering (a circularity the manuscript hadn't flagged); benchmark-v3 mixes
  Ki/Kd/IC50 via pChEMBL normalization without discussing assay-type
  comparability.
- Consolidated the patent/IP narrative, which the reviewer correctly flagged
  as repeated 4x (banner, preprint footnote, §3, Declarations) and
  disproportionate (~740 words in §3 alone): cut §3's IP note from ~800 to
  ~370 words (kept all the load-bearing facts: L1/L3 Guilford collision,
  D06-not-R2 correction, the two 1996-97 prior-art families, the
  abandonment decision), shrank the banner and preprint-footnote copies to
  one-line pointers to §3, left the required Declarations/Competing-interests
  statement as-is (that one isn't redundant, it's the formally required
  disclosure).
- Shortened the title from ~26 to ~15 words across manuscript_EN.md,
  manuscript_SI_EN.md, cover_letter_jcheminform.md, and both KO mirrors.
  Abstract re-trimmed to 334/350 words (was 348, near the wire).
- Deliberately did NOT cut the seed-dominance/proxy-overfitting
  reward-hacking narrative in §2.3, despite its length -- the same
  independent reviewer flagged it as a genuine strength ("concrete,
  specific, transferable, citable lessons"), so per the user's "preserve
  what's necessary" instruction this was judged necessary, not padding.
  Net effect: body length is roughly unchanged in total words (cuts in
  IP/banner/abstract were offset by the new citations/stat/limitations),
  i.e. this was a redundancy-and-rigor pass, not a bulk word-count cut --
  judged the better trade given the instruction to preserve necessary
  content over chasing a generic length target.
- All changes mirrored into manuscript_KO.md (title, abstract, IP section,
  citations 29-30 + in-text use, Spearman stat, two limitations, SA
  citation). Pushed to origin/master.

## 2026-12-14 (cont. 7) — Re-review verification, two reconciliation fixes

- User asked for re-review. Spawned a second fresh, context-free agent to
  verify the prior revision's 8 fixes one by one against the actual current
  text (not taking the author's own change-log at face value), plus scan
  for problems introduced by the editing pass itself.
- Result: 6/8 solidly VERIFIED-FIXED (IP narrative, lit-grounding citations,
  ref [18], the Spearman stat, assay-mixing limitation, title). 2/8
  PARTIALLY-FIXED: (i) overall length unchanged in aggregate (13,064 words)
  by deliberate choice, a known trade-off not a defect; (ii) the new MD
  tier-circularity limitation sentence was appended to Discussion but left
  §2.6's own prose ("the decisive validation," "a trustworthy... not an
  artifact" verdict on D06) unreconciled -- a real internal-consistency gap.
- New issue found by the re-reviewer: the References section's own preamble
  still said "All 28 references... No new external citations were required
  for this revision," directly contradicted three lines later by the
  manuscript's own "[20]-[30]" resequencing note -- a leftover from adding
  refs 29-30 without updating the surrounding claim.
- Fixed both: (1) updated the References preamble (28->30, acknowledged the
  two new citations) in EN and KO; (2) softened §2.6's heading ("validates
  the capability ordering" -> "orders the chemotypes consistently") and its
  two overconfident passages to explicitly acknowledge the L1/S1
  threshold-circularity inline, rather than leaving that acknowledgment
  only in the Discussion's Limitations paragraph -- while still explaining
  why the three-way STABLE/MARGINAL/FAIL separation is more structure than
  chance, so the softening doesn't gut the result, just makes its epistemic
  status accurate throughout. Mirrored into manuscript_KO.md.
- Re-reviewer's updated verdict (before these two final fixes): moved from
  "major revision" to "minor revision, contingent on these fixes." Both are
  now applied.

## 2026-12-17 — Byline changed to "Euro Choi"; AI-tool disclosure genericized

- User request: change the published byline from Yulho Choi (최율호) to
  "Euro Choi" (consistent with the eurochoic@gmail.com address already used
  throughout), and remove the AI-tool-usage disclosure. On the second point,
  flagged a real risk before acting -- many BMC/Springer journals (the
  target venue) require AI-use disclosure, and KSEF is a judged minor's
  science-fair submission where understating AI involvement could be an
  integrity problem if discovered, not just a style choice -- and asked the
  user to choose explicitly rather than silently complying or refusing.
  User chose: keep the disclosure substantively, drop only the "Claude
  Code, Anthropic" brand name for a generic "AI-assisted coding tools"
  phrasing.
- Applied both changes across every publication-facing file: `manuscript_EN.md`,
  `manuscript_KO.md`, `cover_letter_jcheminform.md` (pushed to the public
  repo), and `docs/ksef/build_paper.js` + `build_deck.js` (local-only, per
  the earlier .gitignore decision) -- byline, Declarations/저자 기여 blocks,
  and every slide/figure caption that named the author. Did NOT touch
  `docs/patent/FILING_RECORD.md` or any other record of the actual KIPO
  filing, which already contains no literal name string to change and is a
  real legal document, not a publication byline.
- Regenerated all four deliverable artifacts (ChemRxiv manuscript_EN/KO.pdf;
  KSEF docx/pptx and their PDF exports, renamed `..._EuroChoi_...`) and
  spot-checked the rendered title pages.
- User later confirmed cleanup: deleted the superseded prior-name KSEF files
  (docx/pdf/pptx/abstract) now that full-parity replacements existed; also
  found and fixed the standalone 800-char KSEF abstract
  (`N5_연구초록_800자.txt`), which had the same staleness problem (no Ile90
  finding, overclaimed active patent pursuit) and had been missed in the
  first KSEF pass -- rewrote within the 800-character limit (796 chars) and
  renamed to the EuroChoi convention.

## 2026-12-18 — README brought current; blog post drafted (not published)

- User asked whether the blog and project page (README) reflected recent
  activity. Honest answer: no -- README's "Current evidence" section was
  still dated 2026-09-15, describing the pre-benchmark-v2/v3,
  pre-D06/Ile90, pre-publication, pre-patent-decision state; the velog blog
  series had not been touched this session either.
- User supplied the blog's admin credentials (d1pengh4-log.vercel.app,
  password) to log in directly. Declined: entering a password to
  authenticate on the user's behalf is a hard rule, not a judgment call,
  and applies even when the user explicitly supplies the credential in
  chat. Offered instead to draft the post content for the user to paste in
  and publish themselves.
- Rewrote README.md's "Current evidence (2026-09-15)" section in full,
  replacing the stale cycle-3/4-only summary with the actual final state:
  the benchmark-v2 FAIL / benchmark-v3 PASS correction, the three-cycle
  trade-off replication (L1-L3 / R2 / D06), the Ile90 stereospecific
  finding with its open caveats, and the patent-filed-then-abandoned
  decision -- each pointing to the finished paper for full detail rather
  than duplicating it. Updated the footer to the current byline and
  public/published status.
