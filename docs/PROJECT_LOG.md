# LUMEN — Master Project Log (complete, with numbers)

Purpose: single chronological record of every step with exact numbers, for the
paper and for the record. Authoritative summary; per-step detail lives in
`docs/research-log/*` and `docs/decisions/*`. Last updated: 2026-07-28.

Project: AI de novo design of a non-immunosuppressive small-molecule activator of
the BMP/BMPR2 axis (via FKBP12) for pulmonary arterial hypertension (PAH).
Repo: private GitHub `LUMEN` (owner d1pengh4). Compute: macOS local + Colab T4 (frugal).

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
