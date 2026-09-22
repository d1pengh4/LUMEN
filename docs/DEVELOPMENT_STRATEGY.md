# LUMEN development strategy

> **Layer 2 of `docs/ROADMAP.md` (the single master roadmap, v3): the governing
> method/discipline** for all new work. The master sequences WHAT to do; this doc
> defines HOW it must be done. Read together with `SESSION_STATE.md` each session.

Accepted by the user on 2026-09-09 after critical review. Read together with
`SESSION_STATE.md` at every session. This strategy governs new work; older roadmap
claims are historical and do not establish stronger evidence for new candidates.

## Objective

Develop defensible, experimentally testable FKBP12 candidate hypotheses for the
BMP/PAH program. Binding, BMP function, calcineurin/NFAT effects and FKBP12.6
selectivity are distinct questions. A perfect therapeutic structure cannot be
identified through surrogate score optimization alone.

## Method decisions

| Method | Decision | Requirements and limits |
|---|---|---|
| Reference-guided analogs | Conditional adoption | Verify structure, stereochemistry and activity provenance first. FK506/FKVP/oxtFK macrocycles require a separate model/filter applicability assessment. Do not invent reference SMILES. |
| Multi-objective/Pareto | Adopt now | Use measured or supported computable axes. Keep constraints, objective direction and front membership explicit. Missing BMP/selectivity evidence is unknown, not a favorable score. |
| Negative design | Staged adoption | Start with structural liability alerts. Calcineurin penalties require validated complex-based or experimental discrimination; distance alone is insufficient. |
| Docking robustness | Priority | Matched-protocol controls, redocking, multiple poses and receptor conformations. Consensus may share bias; retain disagreements. A smoke run is not benchmark validation. |
| Richer MD | Adopt after docking gate | Compare references and candidates with matched conditions and replicates. Contact occupancy, H-bond persistence and residue interactions precede water-bridge analysis. |
| Free energy | Conditional, late | MM/GBSA is a fallible cross-check. RBFE/FEP requires suitable congeneric transformations and retrospective controls; apply only to narrowed candidates. |
| Early ADMET | Partial adoption | Use descriptors/rule flags early. Solubility, logD, permeability, metabolic/CYP/hERG outcomes need validated models/measurements. Do not substitute logP for logD. |
| Synthesis | Priority | Preserve routes, stock identities, steps, stereochemistry and difficult transformations. Stock-dataset membership is not current purchasing availability or proof of synthesis. |
| Uncertainty | Priority | Store separate model AD and ensemble disagreement. Tree dispersion is a heuristic, not a calibrated interval. Random ChEMBL negatives cannot calibrate true binding probability. |
| Active learning | Conditional | Acquire new assay or validated computational labels. Do not retrain on the model's own predictions as if they were independent truth. Acquisition queues are not evidence of model improvement. |

## Execution order

1. Verify reference/data identities and freeze source/model/configuration hashes.
2. Generate a bounded, chemically motivated analog batch; retain parent/edit lineage.
3. Apply fixed early property/risk/domain filters and separate strict/exploratory tiers.
4. Rank with Pareto objectives and uncertainty-aware acquisition, without fake biological scores.
5. Validate matched controls through Colab CLI before accepting new GPU rankings.
6. Evaluate real route proposals and matched, replicated MD; escalate free energy only if justified.
7. Incorporate genuinely new evidence into the next design hypothesis and experimental handoff.

## Session protocol

Read the current state before starting. Inspect active jobs before relaunching.
Store runs in new directories; retain failures and historical results. Each report
must state completed work, numeric/artifact checks, inference limits and next steps.
Record session names and downloaded artifact paths; do not store credentials.
Use existing authorized Colab resources, T4 first. Do not purchase units, disclose
structures publicly or contact collaborators without corresponding user authorization.

## Gates and stop rules

The cycle-3 prospective thresholds are in
`research-log/2026-09-09-design-campaign-plan.md`. Do not reinterpret its local
strict filter as a full project pass. Stop blind generation when new evidence is
needed. Two comparable GNINA rounds improving by <0.1 trigger plateau review;
do not apply this rule to ML scores or unlike docking protocols. Missing hardware,
failed jobs and unmeasured biology remain explicit pending gates.


## Continued development mandate (user, 2026-09-17)

The user explicitly requests automatic continuation after GPU completion and
continued scientific development despite negative results. A failed benchmark
must trigger diagnosis, a revised testable hypothesis, and the next justified
validation work; it is not authorization to end the project with a methodology
summary. Stop rules still stop unsupported generation or repetitive failed
protocols, not the research program. Preserve negative evidence and frozen gates;
change methods using new evidence instead of relaxing thresholds. When waiting
on another GPU run, arrange continuation and record its watcher/session state.
External dependencies and unavailable evidence remain explicit; do not promise
success, fabricate measurements, purchase units, or contact others without the
corresponding authorization.
