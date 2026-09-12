# Authorized GPU checkpoint validation

User explicitly re-authorized GPU execution: “gpu 진행해봐”. This supersedes
the earlier hold. No active sessions were returned before allocating the dedicated
`lumen-checkpoint-validation` session. Hardware verified: **Tesla T4**, driver
580.82.07. Installed environment reports Python 3.13.15, RDKit 2026.03.6,
NumPy 2.1.3. Preserve those versions for replacement runtime comparisons.

Frozen plan: `results/design/2026-09-09-cycle3/checkpointed_gpu_v1/plan.json`, ID
`02a64cf62c8227c6643630c0dd1191c69b9204968949fac672594f7bfaea2db2`.
The plan contains smoke 3, controls 60, then candidates/references 29; candidate
evaluation requires complete controls with AUC >=0.70. No threshold was changed.

```bash
bash src/generation/colabx.sh new -s lumen-checkpoint-validation --gpu T4
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python -u scripts/run_checkpointed_colab.py run results/design/2026-09-09-cycle3/checkpointed_gpu_v1 --session lumen-checkpoint-validation --attempt first
```

Live local log: `/tmp/lumen-checkpoint-gpu-live.log`. Durable state and attempt
records are under `checkpointed_gpu_v1/`. Each accepted batch has its archive,
actual poses, score data and hashed checkpoint receipt. Inspect these before any
restart; never start a second runner. Same attempt resumes after CLI loss; a new
attempt is only for a confirmed stopped/lost prior VM. The dedicated session is
released after downloaded terminal outcomes; failures to poll/download require
manual recovery and must not be reported as released.

Execution started with the smoke batch. No scientific gate outcome is available
at launch. Append actual verified results and terminal session state below.
