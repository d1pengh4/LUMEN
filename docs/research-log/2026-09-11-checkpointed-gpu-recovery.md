# Checkpointed Colab recovery — local engineering validation

## Scope and outcome

GPU remains on hold by user decision. No Colab allocation, submission or GPU
calculation was performed. Implemented a new batch runner and validated recovery
logic locally. This is engineering evidence, not a docking result.

The previous whole-stage job kept results on the VM until the final archive. The
new plan contains **19 batches / 92 inputs**: one three-molecule smoke batch,
12 five-molecule control batches (20 active + 40 presumed decoys), and six candidate
batches (19 queue candidates + 10 historical references, final batch has four).
The previous frozen driver is retained; no partial old scores can enter this plan.

## Implementation

- `scripts/gnina_checkpoints.py`: freeze source PDB, runtime source, queue/reference
  hashes, seed, protocol and batch boundaries. Validate downloaded archives against
  frozen identities, source-derived receptor/reference files, actual SDF poses,
  score JSON, command, preparation and input hashes. GNINA binary hash and RDKit
  version must match the first accepted batch across resumed sessions.
- Each completed archive is extracted into a temporary directory. A checkpoint
  becomes visible only after validation and atomic directory rename. Receipts hash
  every saved file; reuse rechecks both receipt hashes and molecular evidence.
- `scripts/run_checkpointed_colab.py`: local prepare/status/export commands and an
  explicit `run --session --attempt` command. No allocation capability. A local
  process lock prevents competing runners; a remote exclusive launch marker avoids
  duplicate submission after a lost CLI acknowledgement. Detached remote workers
  continue independently of the local connection. Dead workers are reported explicitly.
- Every batch is downloaded and verified before the next launch. A failed batch
  preserves diagnostics; successful completion or a failed control gate releases
  the explicitly supplied dedicated session. Transport/integrity failures retain
  the attempt for inspection, without claiming that the session was released.
- Complete controls must pass the unchanged AUC >=0.70 gate before candidates.
  Export creates a new evidence directory and keeps biological unknowns and zero
  full-project passes. Candidate scores never appear after a failed control gate.
- `gnina_runtime.py` accepts a frozen `--source-pdb` and records RDKit version;
  regenerated all nine existing standalone jobs from this source. Legacy frozen
  artifacts were not overwritten.

## Checks performed

```bash
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python -m unittest discover -s tests -v
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python scripts/build_gnina_jobs.py --check
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python scripts/run_checkpointed_colab.py prepare results/design/2026-09-09-cycle3 results/design/2026-09-09-cycle3/checkpointed_gpu_v1 --source data/raw/structures/1FKF.pdb
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python scripts/run_checkpointed_colab.py status results/design/2026-09-09-cycle3/checkpointed_gpu_v1
```

**41 tests passed**, including eight new offline tests: interrupted download,
checkpoint reuse/corruption, mixed binaries, changed receptor/score/command,
incomplete or failed controls, duplicate remote launch, unsafe archives, and
evidence export retaining unknown biology/rejecting changed sources. Synthetic test
poses were isolated temporary fixtures and were never placed in campaign evidence.
All nine generated jobs matched their sources. All 19 generated batch workers
compiled; `offline_preflight.json` records `gpu_executed: false`.

## Resume procedure when GPU is later authorized

Use an explicitly dedicated LUMEN session with Python/RDKit/NumPy installed. Inspect
existing sessions before any allocation; do not reuse unrelated `dv-d1`. Preserve
the same RDKit version on replacement runtimes. The runner downloads GNINA v1.3 if
its shared binary is absent; accepted batches pin the observed binary hash.

```bash
# Only after GPU re-authorization and dedicated session provisioning:
python scripts/run_checkpointed_colab.py run results/design/2026-09-09-cycle3/checkpointed_gpu_v1 --session DEDICATED_LUMEN_SESSION --attempt first
# After CLI disconnect: same command / same attempt, inspect before retrying.
# After confirmed VM loss: new dedicated session and new --attempt;
# keep the same plan directory to reuse verified local checkpoints.
python scripts/run_checkpointed_colab.py export results/design/2026-09-09-cycle3/checkpointed_gpu_v1 --campaign results/design/2026-09-09-cycle3 --destination results/design/2026-09-09-cycle3/gpu_evidence_checkpointed
```

The new protocol still requires a real smoke/control validation. Batching can
change stochastic trajectories; fixed seed does not prove bitwise equivalence to
the historical whole-stage job. Hardware/driver equivalence and real Colab transport
have not been validated offline. The 3,000-second process deadline now applies to
at most five molecules; local observation is capped at one hour per batch. A hard
VM loss may still lose the current undownloaded batch, but previously accepted local
checkpoints survive. A crash between launch lock and PID persistence is deliberately
not auto-relaunched; inspect the attempt rather than risk duplicate work.

Next step: after GPU authorization, run the real smoke batch through the new
transport and inspect its downloaded checkpoint, then continue control-first.
Until then the scientific GPU/MD/biological evidence gates remain pending.
