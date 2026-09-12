# Actual GPU progress and hydrogen-representation parser recovery

The detached supervisor made 52 allocation attempts, eventually obtained the T4,
and completed controls through offset 45. It then downloaded the completed
`controls_050` archive, recorded a post-docking parser failure and released the
dedicated session. Server listing confirms no active session at inspection.

The failing molecule is decoy global index 51 (batch index 1). Its input amidine
uses implicit hydrogen, while all five GNINA poses retain a stereo-defining explicit
hydrogen on the imine nitrogen. RDKit preserves such hydrogens by default when
reading SDF. The old canonical-string comparison misclassified this representation
difference as changed connectivity. Chirality-aware matching already passed.

## Correction and safeguards

Connectivity comparison now normalizes hydrogen representation on a copy after
removing stereo labels for that comparison only. Specified stereo is still checked
against the original pose. Isotope-bearing hydrogens remain significant. Tests
reject an E/Z inversion, isotope change and connectivity change.

The frozen docking runtime, input plan, seed, receptor, preparation parameters and
GNINA scores have not been changed. The raw archive remains intact. Local recovery
is allowed only for the narrowly recognized `parse_scores` identity exception
after docking. Every pose, molecule, finite coordinate/score, protocol and input
hash is rechecked; process/time-limit/preparation failures cannot use this path.
New `scores.json` is derived from the existing SDF and accompanied by raw archive
hash, original failed outcome and validator-source hash in `parser_recovery.json`.
Future occurrences can be handled by the runner without another GPU allocation.

## Verified result

- **Smoke 3/3; controls 55/60** validated in 12 local checkpoints.
- Next batch: `controls_055` (five remaining decoys).
- No partial AUC verdict and no candidate ranking emitted.
- Recovered archive:
  `results/design/2026-09-09-cycle3/checkpointed_gpu_v1/attempts/c2debee4f590b9e784694f22/controls_050.parser_recovered.tar.gz`.
- Original archive and failed remote exit are preserved alongside it.
- Full test suite **46 passed**; supervisor tests rechecked after persisting
  allocation intent before network requests and refreshing counts after runner exit.
- Nine standalone GNINA scripts regenerated; the existing frozen plan runtime is
  preserved. The updated local validator is used for checkpoint verification.

Supervisor restarted as **PID 17838**, same named session
`lumen-checkpoint-validation-r2`, same frozen plan. It will retry transient allocation
failures, resume only the last control batch, evaluate the unchanged AUC >=0.70
gate and run the 29 candidates/references only if that gate passes. GPU authorization
remains valid. Inspect `supervision/state.json` and `supervisor_process.json` before
intervention; do not start a competing runner.

The resumed supervisor's next allocation succeeded (cumulative attempt 53).
Matched-environment provisioning completed; attempt `supervised-e57ce1b5a4ec`
is executing `controls_055` on the dedicated T4. This supersedes the earlier
allocation-unavailable state, but does not establish a completed control gate.

## Complete control gate

Subsequently all **60/60 controls** downloaded and passed local archive/pose/protocol
verification. Recomputed tie-aware **AUC = 0.76875**, passing the unchanged **0.70**
gate. Saved `checkpointed_gpu_v1/control_gate_verified.json`.
The frozen 60 identities/labels exactly match `data/processed/enrichment_set.csv`
in order (SHA256 `a902bdbe64a4122eb63d4d9481428b806f1826997cae2f98acf860522e57a150`);
`control_source_audit.json` records this check and the presumed-decoy caveat.
No claim of affinity calibration, candidate success probability or biological
function follows from this AUC. Candidate/reference batch `candidates_000` has
started; 29 total candidate/reference scores remain to be assembled.
