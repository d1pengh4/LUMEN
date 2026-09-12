# Post-GPU review plan and automatic local handoff

Prepared while candidate evaluation is incomplete (15/29 candidate/reference
entries verified; `candidates_015` running). This does not change the prospective
strict property filters or CNNaffinity >=7.0 criterion.

After a complete exported GPU result, `scripts/review_completed_campaign.py`:
1. Revalidates checkpoint receipts, molecular poses and the full control AUC.
2. Compares exported candidate scores with raw checkpoint-derived values.
3. Re-audits actual route-tree identities/stock completeness against route statuses.
4. Records two descriptive Pareto fronts: all 19 candidates, and the strict subset.
   Axes are maximize protocol-specific CNNaffinity and QED, minimize SA score.
   No weighted total score or invented BMP/selectivity/ADMET measurement is added.
5. Preserves model-domain/uncertainty information and flags chemistry/vendor review
   as pending. Reports original strict CNN gate counts separately from fronts.

Pareto membership describes this finite candidate set; it is not experimental
validation, proof of affinity ordering, or an alternative relaxed pass criterion.

Two tests passed for dominance/tradeoffs/ties and refusal to rank missing axes.
Actual full-data review remains pending until all 29 scores are exported.

Detached local review watcher: **PID 19000**. It performs no GPU actions and waits
for the export manifest. If the GPU supervisor reports repair_required, it exits
with an explicit pending-review error. Do not start another watcher.

```bash
python scripts/review_completed_campaign.py results/design/2026-09-09-cycle3 --export results/design/2026-09-09-cycle3/gpu_evidence_checkpointed --output results/design/2026-09-09-cycle3/post_gpu_review --watch
```

Log: `results/design/2026-09-09-cycle3/post_gpu_review.log`.
Expected outputs: `post_gpu_review/candidate_review.csv`, `review.json`,
`provenance.json`. These outputs do not exist until the review actually completes.
