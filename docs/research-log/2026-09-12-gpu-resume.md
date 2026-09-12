# GPU resume and input stereo validation repair

On resuming, the local runner had stopped during verification of `controls_010`.
The archive and process log had already downloaded successfully. The old dedicated
session was absent from the server; no local runner/keep-alive process remained.

Cause: control batch offset 10, local molecule index 1 has unspecified stereocenters
in the frozen SMILES. RDKit's 3D realization assigned centers, so exact isomeric
SMILES equality incorrectly rejected it. Connectivity and all originally specified
stereochemistry match. Changed input verification to the same directional stereo
contract used by pose validation: identical connectivity plus chirality-aware
substructure matching against the reference. A specified stereocenter inversion
still fails; an unspecified center is not a claim of experimentally known isomer.

Nine checkpoint tests passed, including a new regression accepting unspecified
stereo realization while rejecting specified inversion/connectivity changes.
`controls_010.tar.gz` was accepted only after rechecking actual poses, scores,
receptor, command and hashes. **Recovered: smoke 3/3 and controls 15/60**.
Next batch is `controls_015`. No AUC verdict or candidate ranking yet.

Preserved environment fingerprint:
- GNINA SHA256 `c7e40b0258ff55941b0a0716d28ec9661b2917d809a04bcbab20c20a13b4beb9`
- RDKit `2026.03.6`, seed 42, MMFF max 2000 with mandatory convergence.
- Source SHA256 `0f1773ef6f462130abf13cb6b62a4c51c83b265c005c8d9c37c8dc0836fecd27`.

Attempted replacement dedicated T4 `lumen-checkpoint-validation-r2`; assignment
returned HTTP 503 Service Unavailable. This is allocation failure, not a failed
scientific control gate. User GPU authorization remains in force.

A second allocation after a pause and a no-active-sessions check also returned
HTTP 503. No replacement job was launched. Saved failure log:
`checkpointed_gpu_v1/allocation_retry_20260912.log`; nine-test log:
`checkpointed_gpu_v1/recovery_tests_20260912.log`. Durable status now explicitly
reports `allocation_unavailable`, four verified batches, next `controls_015`.
On the next authorized continuation, inspect sessions, obtain a dedicated T4,
install RDKit 2026.03.6 / NumPy 2.1.3, then use a new attempt name with the same
plan directory. Do not repeat the three smoke or fifteen control calculations.

## Persistent continuation requested

User requested “이제 멈추지 말고 계속 진행해줘”. Implemented
`scripts/supervise_checkpointed_gpu.py` and launched detached PID **8792**.
Its named session is `lumen-checkpoint-validation-r2`; it rechecks server sessions
before T4 allocation, backs off 60/120/240/300 seconds on transient failures,
installs the matched environment, runs the checkpoint runner, exports to
`results/design/2026-09-09-cycle3/gpu_evidence_checkpointed`, and confirms release
after terminal evidence. It does not retry permission or integrity failures as
capacity problems; such failures are preserved as `repair_required` for inspection.
Two offline tests cover 503→allocation→run→export and non-retry of a 403 failure.

State: `checkpointed_gpu_v1/supervision/state.json`; process identity:
`checkpointed_gpu_v1/supervisor_process.json`; log: `checkpointed_gpu_v1/supervisor.log`.
Do not start competing manual allocation/retry processes. First supervised allocation
also returned 503; the process is in automatic retry wait, not stopped or successful.

```bash
python scripts/supervise_checkpointed_gpu.py --plan results/design/2026-09-09-cycle3/checkpointed_gpu_v1 --campaign results/design/2026-09-09-cycle3 --output results/design/2026-09-09-cycle3/gpu_evidence_checkpointed --session lumen-checkpoint-validation-r2
```
