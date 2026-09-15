# Benchmark-v2: prospective property-balance stress test (2026-09-15)

User authorized evaluation improvements and efficient GPU use on 2026-09-15.
This plan is frozen before new matching or GNINA scoring. Historical AUC >=0.70
and candidate >=7.0 gates remain unchanged. This is an additional stress test,
not replacement evidence or measured binding probability.

## Dataset and score-blind selection

- Preserve the exact 20 active structures from the completed cycle-4 control plan.
- Candidate decoys: local cached ChEMBL negatives, plus historical controls;
  exclude normalized known-ligand identities and duplicates. They are presumed
  negatives, never experimentally confirmed non-binders.
- Compute MW, logP, HBD, HBA, rotatable bonds, formal charge without GNINA scores.
- Assign two unique decoys per active globally, minimizing squared scaled property
  differences using linear assignment. Calipers: MW <=10% of active MW,
  |logP difference|<=1.0, |HBD difference|<=1, |HBA difference|<=2,
  |rotatable-bond difference|<=2, equal formal charge.
- Cost scales: 40 Da, 1 logP unit, 1 HBD, 2 HBA, 2 rotatable bonds.
  Sort structures deterministically to resolve input-order variation.
- No active dropping or caliper relaxation if coverage fails. Diagnose pool
  coverage and record failure; broaden only the decoy source pool under the same
  criteria, without consulting docking scores.
- Dataset acceptance: 20/20 actives each with two distinct decoys; pooled absolute
  standardized mean difference <=0.25 on all five matching descriptors; each
  single-descriptor AUC within [0.35,0.65]. Zero-variance equal groups have SMD=0;
  unequal zero-variance groups fail. Matched-source dependence remains explicit.
- A failed composition gate blocks GPU allocation for that set. Preserve attempted
  matching tables and do not tune selection to improve GNINA outcomes.

## Analysis and GPU budget

- Revalidate old source checkpoints; compute descriptor-only baselines and within-
  active potency correlation from existing scores first. Potency assay mixing,
  selected narrow ranges and reused active structures remain explicit limitations.
- If the composition gate passes, freeze exact identities, source hashes,
  selection code and plan. Use the same GNINA receptor/runtime/protocol (seed42,
  exhaustiveness8, 5 modes), T4 only. No new candidate generation in this task.
- Reuse only exact verified protocol-identical control batches, with explicit
  donor provenance; never mix historical protocols silently. Score at most 40 new
  decoys + required smoke/bridge controls; preserve per-batch checkpoints.
- The historical point-estimate AUC>=0.70 threshold is also reported on v2.
  Additional evidence criterion: positive paired-bootstrap lower 95% bound for
  GNINA AUC minus the best oriented single-descriptor AUC. Recompute strongest
  descriptor and direction within each bootstrap replicate. Resample active+its
  two matched decoys as clusters (10,000 replicates, seed20260915). This measures
  selected-set uncertainty, not population generalization or true inactive labels.
- Report GNINA-vs-descriptor differences even if the criterion fails. A failed
  test does not prove GNINA is useless; it blocks stronger ranking claims.
- Allocation: use existing appropriate project session if available; otherwise
  named T4. Do not purchase capacity. No indefinite retries if capacity unavailable.
  Stop the dedicated session after verified completion; record any incomplete job.

## Decision

Pass both numerical criteria: limited support for property-balanced active/assumed-
decoy separation; within-series potency and biological validation still pending.
Fail or incomplete: pause blind optimization, preserve failures, prioritize
benchmark/data quality or LIMITED reporting. No MD/candidate advancement solely
from this new test. No public structure disclosure or external collaborator contact.

## Pool expansion addendum — before remote collection

The initial cached pool (1,159 eligible distinct structures) assigned all 40 decoys
but failed composition balance: logP SMD=0.2784, HBD=0.4093, HBA=0.6799. The original
attempt is retained in `local_pool_v3/`; no GPU allocation is permitted for it.
Keep all original selection costs/calipers and acceptance limits. Expand the source
pool with a fixed sample of ten ChEMBL molecule pages (1,000 each), deterministic
random offsets in [0,400000), seed20260915, MW250–550 and QED>=0.4; merge the local
cache. No docking scores enter collection or matching. Preserve raw API responses
and request hashes. This is pool expansion under the original stop rule, not an
acceptance-threshold change. If the expanded pool still fails balance, retain that
failure and stop this GPU benchmark attempt pending a separately specified design.
