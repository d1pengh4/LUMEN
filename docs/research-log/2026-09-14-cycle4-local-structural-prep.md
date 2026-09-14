# Cycle-4 local structural prep — docking, selectivity handles, non-immuno geometry, route review (2026-09-14)

Local (CPU) work done while the cycle-4 GPU campaign waits on T4 allocation.
Nothing here is an affinity claim — GNINA is still pending. These are the
Phase-3-A structural pre-checks run ahead of time so a hit can be triaged
immediately when GPU scores land.

## GPU campaign state at time of writing
- Supervisor relaunched 2026-09-14 23:29 KST after the 23:24 runtime loss
  (DNS resolution failure on the Colab proxy hostname = runtime reclaimed;
  `repair_required` → documented resume path, verified checkpoints intact).
- Resumed correctly at `controls_045` (10/18 verified: smoke + controls_000–040
  = 45/60 controls). Remaining: controls_045/050/055 + candidates_000–020 (8 batches).
- T4 allocation repeatedly 503 (Google-side capacity; no foreign session on the
  account). Supervisor auto-retries with backoff; cost while waiting = 0.

## What was done
1. `src/scoring/dock_cycle4.py` (new, follows `dock_routable.py`): smina poses
   for all 17 queue candidates → `results/selectivity/dock_cycle4/*_dock.sdf`.
   17/17 docked; dock scores −7.68 to −8.64 (pose only; score not used for ranking).
2. `selectivity_handle_atomic.py` on those poses →
   `results/selectivity/handle_atomic_cycle4.csv`.
3. `immunosuppression_geometry.py` extended with the sibling script's argv
   convention (`<dock_dir> <leads> <out.csv>`; default behaviour unchanged) →
   `results/selectivity/immunosuppression_geometry_cycle4.csv`.
4. `synth_feasibility.py` on the queue → `synth_feasibility_cycle4.csv`.
5. Consolidated local evidence table →
   `results/design/2026-09-12-cycle4/evidence_local_cycle4.csv`.

## Results
- **Selectivity handles:** all 17 contact Trp59's FKBP12-unique indole-2 ring
  (2–3 contacts, min 3.43–3.78 Å) — same handle coverage as L1–L3. None reach
  Ile90-CD1 (min 4.51–5.05 Å, 0 contacts), consistent with the prior atomic
  analysis: selectivity hypothesis still rests on Trp59 alone.
- **Non-immunosuppression geometry:** all 17 are FARTHER from calcineurin than
  both benchmarks — min distance 2.64–4.36 Å vs FK506 1.0 / GPI-1046 1.79;
  frac-atoms-engaging 0.35–0.47 vs FK506 0.68 / GPI-1046 0.50. The whole series
  clusters on the safe side of the non-immuno benchmark. Weakest margin:
  C4_py_5CN_2 (2.64 Å). Caveat unchanged: docked-pose plausibility argument,
  not a validated predictor; Tier-2 calcineurin/NFAT assay still required.
- **Developability:** 17/17 `synthesizable_easy` (SA 2.85–3.20, 1 stereocenter,
  no strained rings); QED 0.62–0.82; logP 2.10–4.14; MW 357–424;
  binder_prob 0.76–0.85; all `in_domain` (dual-AD). 7/17 novel (<0.40 Tanimoto
  to known ligands): bz_3Cl4F 0.382, py_6CN_3 0.346, py_5CN_2 0.371,
  py_5F_3 0.368, py_2F_3 0.373, py_6Cl_3 0.388, (bz_34diCl 0.400 boundary).
- **Route chemistry review (top-ranked AiZynth route per candidate):**
  all leaves in stock. Shared route skeleton = 4 steps:
  (i) double α-alkylation of 2-oxobutanoate with 1,4-dibromobutane → the
  1-methylcyclopentyl pyruvic-acid core (ringbreaker template, lowest policy
  prob 0.12 — the bespoke step, but a classic quaternary α-keto-acid method);
  (ii) keto-amide coupling of that acid onto (S)-pipecolate benzyl ester
  (stock, supplies the defined stereocenter — no resolution needed);
  (iii) benzyl ester hydrogenolysis; (iv) amide coupling with the
  arylmethylamine cap (all caps in stock individually).
  Flags: ketoacid couplings risk decarboxylation/hydration (needs mild
  conditions); H2/Pd debenzylation could partially reduce the α-ketoamide
  (alternative acid-chloride route exists for one candidate and generalizes);
  pyridylmethyl caps couple with lower precedent support (policy 0.06–0.16) —
  still standard amidation. Stock-complete ≠ currently purchasable or
  verified-synthesized; chemistry review by a medchemist remains open.

## Net
The cycle-4 series is locally clean on every checkable axis: routable (with a
coherent, precedent-backed route), developable, in-domain, Trp59-engaging, and
structurally non-immunosuppressive. The ONLY open question is the one the GPU
campaign answers: does any cap reach CNNaffinity ≥7.0.

## Addendum — full enumerated-space routability screen (same evening)
`scripts/retro_screen_space.py` screened the 119 unscreened in-domain variants
of the cycle-4 enumeration (4 acyl × 2 ring × 17 caps, minus the 17 frozen
queue members) → `results/design/2026-09-12-cycle4/retrosynthesis_space/`.
**119/119 solved; combined with the queue, 136/136 of the enumerated ketoamide
space is AiZynth-routable** (1–6 steps, all leaves in stock). Interpretation:
inside this chemotype, routability is saturated — the trade-off lever is
exhausted, so any further affinity push must come from the cap/GNINA direction,
not from finding a "more makeable" member. A bounded future cycle needs no new
retro work in this space.
