# Iterative design campaign — prospective plan, 2026-09-09

Objective: propose experimentally testable FKBP12 candidates for the project's
BMP/PAH hypothesis while preserving calcineurin/NFAT and FKBP12.6 as unresolved
counter-screen requirements. FKBP12 binding alone does not establish BMP activation;
the [original FK506 study](https://www.jci.org/articles/view/65592) found a dual
mechanism and unequal responses to different FKBP12-binding compounds.

This campaign implements the user's request to continue structure generation.
It complements REALPLAN.md's experimental pathway. It does not replace it or
make the historical conditional gates into unconditional successes.

## Frozen local selection criteria

- Valid single-component structure, no dummy atoms; canonical identities retained.
- Both model domains >=0.30; classifier probability >=0.40 (triage heuristic).
- Strict design set: SA<=4, QED>=0.60, logP 1–4, MW 250–500, Lipinski/Veber,
  no PAINS; known-ligand Tanimoto <0.40. No potency cutoff inferred from GNINA.
- Supporting exploration set: SA<=4.5, QED>=0.55, logP 0–4.5, MW 250–500,
  both model domains and classifier filter; no PAINS. These are not strict passes.
- Pareto ranking within each set: maximize predicted pChEMBL/QED, minimize SA and
  rotatable bonds. Choose structurally varied examples instead of one scalar maximum.
- Keep full rejection reasons, parent/edit lineage, source/model hashes and all scores.
  Similarity novelty is relative to the cached ligand dataset, not patent novelty.

## Sequence

1. Re-score L1–L3 and R2 references under the current models; retain historical
   GNINA and MD results as separately labeled observations.
2. Round 1: enumerate rigid aryl/aryloxy azacycles and alpha-ketoamides; add
   single-site edits of the historical leads (aromatic C/N, F/Cl/H or terminal methyl).
3. Round 2: use the first round's diverse Pareto parents for single-site edits.
   Canonical deduplication spans both rounds and existing project candidates.
   Local cap 2,000 new molecules per campaign; this is a bounded proposal batch,
   not an endless search against a surrogate model.
4. Run an isolated real AiZynth search on a small prioritized subset, including a
   simple toolchain control. Record route trees/config hashes; distinguish search
   exhaustion from errors. A found route is a proposal requiring chemistry review.
5. Prepare standalone Colab GNINA jobs with controls and all selected structures.
   Execute the new-protocol smoke and same-protocol control benchmark before
   accepting candidate rankings. GNINA >=7 on >=3 strict candidates remains a
   computational target, not measured affinity.
6. Only after docking passes: replicated MD, then selectivity-control/FEP planning
   and an explicit experimental handoff. GPU-dependent steps remain pending until
   a runnable GPU environment supplies complete artifacts.

## Iteration and stop rules

Do not change numeric gates after viewing results. Rejection patterns guide the
next structural hypothesis. Two comparable GNINA rounds improving by <0.1 trigger
a plateau review under the existing roadmap. Do not apply that GNINA rule to ML
scores. Stop local generation at the batch cap or when new evidence is required;
continue the project through the next gate rather than repeating unvalidated ML
optimization. No candidate is called perfect or therapeutically validated.

No external disclosure, purchase or collaborator contact is part of this campaign.
