# Claude handoff review and route-evidence continuation

## Objective and scope

Review `codexhavetoreadthis.txt` against code and artifacts, repair the handoff,
and finish the 15 unsearched cycle-3 route queries. Keep the original 19-candidate
queue and thresholds fixed. GPU relaunch remains on hold: the transcript records
the user's explicit answer **“지금은 대기”**. Technical work takes priority over
the deferred REALPLAN outreach tasks. No external messages or new GPU allocation.

## Review verdict

Adopt the consolidated roadmap, preservation of negative results, explicit GPU
interruption status and watcher `TimeoutExpired` handling. Do not adopt every
explanation or run the proposed resume script unchanged.

| Finding | Decision / correction |
|---|---|
| Transcript says controls are 12 positive / 48 negative | Frozen `gnina_campaigns.json` and `gnina_validation.control_gate` specify **20 / 40**, total 60. Decoys are presumed negatives, not experimentally proven nonbinders. |
| AUC 0.799 described as ~20% wrong candidates | Incorrect: AUC assesses pairwise ranking, not error rate, precision or candidate binding probability. The historical benchmark does not establish current analog affinity-ranking accuracy. |
| “ML cannot solve selectivity” | Tested models failed; a universal impossibility claim is unsupported. Keep current selectivity fields unassessed. |
| FKBP12 described as directly locking BMPR2 | The cited FK506 work concerns release from **type I receptors ALK1/2/3**, contributing to BMP signaling. FKBP12 binding alone does not establish this function for new molecules. |
| Fixed seed described as exact reproduction | Same seed/config helps repeatability; hardware, libraries and stochastic search history can differ. Exact bitwise reproduction is not established. |
| Runtime reclamation described as proven root cause | The transcript supports kernel inaccessibility, session-record loss and interruption. It does not establish provider-side reclamation causality; no completed local control artifact exists. |
| Every gate must precede every other gate | Overly serial: route searches and audits can run before docking; candidate docking still requires controls, and MD selection requires accepted docking evidence. |
| G7 presented as merely expensive FEP | Protocol suitability, paired-target interpretation, reference anchors and retrospective validation are also prerequisites; compute alone cannot establish selectivity. |
| More generation is called active learning | Generation/screening alone is not active learning; acquisition of independent labels and model update/evaluation are required. Neither exponential false positives nor guaranteed benefit follows just from generation count. |

Primary references checked 2026-09-11:
- [Original FK506/BMP study](https://www.jci.org/articles/view/65592): type I receptor mechanism, not a functional result for LUMEN candidates.
- [scikit-learn metric definitions](https://scikit-learn.org/stable/modules/model_evaluation.html#roc-metrics): discrimination and probability calibration are different questions.

## Code defects repaired

The supplied `scripts/retro_screen_resume.py` claimed append behavior but opened
`results_resume.csv` with `w`. Restarting after partial work would drop earlier
rows while skipping their existing route files. File existence also did not prove
a valid completed result. It checked model hashes but not queue/config drift.
Finally, the evidence join read only original `retrosynthesis/results.csv`, so
new route results would remain silently unassessed.

The runner now writes `retrosynthesis_resume/`, preserving the original directory.
It validates queue/config/model provenance, imports original results, and stores
each result plus route trees in one atomic checkpoint. CSV and route exports are
rebuilt from checkpoints; candidate identity and root stereochemical structure
are checked. Errors/timeouts remain explicit and are not silently retried as
successes. The recorded seed policy does not promise identical resumed RNG streams.

`summarize_design_evidence.py --retro-directory` explicitly selects the new data;
`finalize_colab_evidence.py --evidence --retro-directory` can consume the matching
updated evidence and route audit when GPU evidence becomes available. The original
evidence table is preserved.

## Execution / validation

```bash
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python -m unittest discover -s tests -v
/usr/local/Caskroom/miniforge/base/envs/aizynth/bin/python -u scripts/retro_screen_resume.py results/design/2026-09-09-cycle3
```

33 tests passed, including three new regressions for interrupted exports, changed
candidate/route identities and missing solved-route payloads. Test log:
`/tmp/lumen-tests-20260911.log`. Actual route run log:
`/tmp/lumen-retro-resume-20260911.log` (copied into the run on completion).

Read-only `colab sessions` returned `dv-d1` (T4), unrelated to the named LUMEN run.
It was neither reused nor stopped. Old LUMEN watcher/completion processes were
absent; the previous “no sessions at all” handoff statement is historical only.

## Next GPU engineering gate

Before any authorized relaunch: preserve intermediate result artifacts outside
the VM, record attempt identities, and test recovery without mixing protocols.
Review the current 3,000-second whole-batch docking timeout against observed
37/60 progress; increasing it alone does not protect against lost runtimes.
Do not relaunch the old script verbatim or compute AUC from incomplete controls.

## Completed route results and decision

All 15 pending candidates completed: one additional solved proposal and 14
not_found. Combined queue: **19 searched, 4 solved, 15 not_found, zero errors**.
The aspirin control is separate from these counts. Independent tree audit found
exactly one stock-complete four-reaction route for each of D04de432f1ced,
D07eb9cd0e7bb, De3f21a808b86 and new hit **D06f130eb01ce**. No complete route was
found among the other 15. This does not prove their synthetic impossibility.

```bash
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python scripts/audit_route_proposals.py results/design/2026-09-09-cycle3/retrosynthesis_resume
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python scripts/summarize_design_evidence.py results/design/2026-09-09-cycle3 --retro-directory results/design/2026-09-09-cycle3/retrosynthesis_resume --output results/design/2026-09-09-cycle3/evidence_routes_v2.csv
```

Artifacts: `retrosynthesis_resume/results.csv`, atomic checkpoints, route trees,
`route_audit.json`, and `evidence_routes_v2.csv` with its source-hash manifest.
Original route/evidence files retained. Full-project passes remain **zero**;
GPU, replicated MD, BMP function and selectivity are still unassessed.

Decision: retain all 19 frozen candidates; prioritize the four proposed routes
for chemistry review, without claiming affinity superiority or rejecting the 15
as impossible to make. Next engineering task is GPU intermediate artifact recovery
and attempt isolation before an authorized relaunch. Do not generate another blind
batch or start MD from route success alone.
