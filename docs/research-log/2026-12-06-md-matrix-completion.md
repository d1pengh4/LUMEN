# G3 replicated-MD matrix: S1 seed 202 recovered, 24/24 complete (2026-12-06)

User asked to continue computational work via Colab Pro CLI. Per
SESSION_STATE's "NEXT EXECUTABLE STEP" (2026-11-01 audit), the first
justified action was recovering the missing `S1_synth` seed 202 run — the
2026-09-24 campaign had 23/24 planned result blocks, not 24/24, because that
run's `colab exec` client timed out mid-trajectory
(`TimeoutError: Timeout waiting for output`), leaving no `===MD_RESULT_END===`
marker in its log.

## What was done
- Checked `bash src/generation/colabx.sh sessions`: no active sessions (prior
  campaign was fully released, consistent with 2026-11-01 audit).
- Allocated a new T4 session (`lumen-md3`), uploaded `src/md/colab_md.py`, ran
  `src/md/colab_md_setup.py` (micromamba + openmm env; slow conda solve, ~tens
  of minutes, completed with `openmm 8.6.1.dev` importable).
- Ran `scripts/run_md_campaign.sh lumen-md3` (resume-safe: skips any
  `<name>_seed<seed>_1ns.log` that already has `===MD_RESULT_END===`). It
  correctly skipped all 23 complete runs and executed only the missing
  `S1_synth` seed 202 (wallclock 548 s).
- Released the session (`colabx.sh stop -s lumen-md3`) immediately after —
  frugal-GPU discipline, no idle T4 time.
- Re-ran `scripts/summarize_md_campaign.py` to regenerate
  `results/md/2026-09-24-campaign/md_summary.json` from the complete log set.

## Result
`S1_synth` (the fail-control anchor) is now **3/3 seeds, median max RMSD
6.13 Å, verdict FAIL/DRIFT** (seeds: 42→3.36, 101→6.13, 202→8.11 Å). The
previously reported 2/3 value (4.745 Å) understated the drift because it was
missing exactly the worst seed (202, 8.11 Å). The corrected value (6.13 Å)
matches the script's own docstring expectation ("S1 fail ~6.0") — i.e. this
recovery makes the anchor behave as originally designed, not a new finding
about S1 itself.

**Full replicated-control gate is now genuinely complete (24/24, matching the
named 8-member × 3-seed matrix):**

| Member | n_seeds | median max RMSD (Å) | verdict |
|---|---:|---:|---|
| L1 (stable anchor) | 3/3 | 2.51 | STABLE |
| R2_genus (marginal anchor) | 3/3 | 3.29 | MARGINAL |
| D06f130eb01ce | 3/3 | 3.54 | MARGINAL |
| De3f21a808b86 | 3/3 | 3.88 | MARGINAL |
| C4_py_5F_3 | 3/3 | 4.02 | MARGINAL |
| C4_py_6Cl_3 | 3/3 | 4.05 | MARGINAL |
| D04de432f1ced | 3/3 | 4.59 | FAIL/DRIFT |
| S1_synth (fail anchor) | 3/3 | 6.13 | FAIL/DRIFT |

Anchor ordering is now fully correct and fully replicated: L1 (STABLE) <
R2_genus (MARGINAL) ≈ candidates (MARGINAL) < S1_synth (FAIL) — the protocol
validates cleanly end to end. **No candidate reaches STABLE; D06 remains the
best makeable candidate (3.54 Å).** This does not change the LIMITED/plateau
decision gate from 2026-09-24/2026-11-01 — it closes the one open integrity
gap (an incomplete control run) that the 2026-11-01 audit flagged as
unresolved.

## Known pre-existing clutter (not touched)
`results/md/2026-09-24-campaign/D04_seed42_1ns.log` is a stray log outside the
named matrix (parses as member "D04", distinct from "D04de432f1ced") and was
already present before this session; it still appears as a 9th, non-matrix
entry in `md_summary.json` (`"D04"`, n_seeds=1). This is cosmetic — it does
not affect any of the 8 real matrix members — and was left as-is per the
project's surgical-change convention; not in scope for this fix.

## Scope / what remains unknown
This closes a replicated-MD *bookkeeping* gap, not a biological one. FKBP12
binding, BMP function, calcineurin/NFAT, FKBP12.6 selectivity, and ADMET
remain **unmeasured** — unchanged from every prior entry. The ≥7.0 GNINA
currency remains uncalibrated (per benchmark-v3). No new candidates were
generated; no models were retrained; no biological score was invented.

Artifacts: `results/md/2026-09-24-campaign/{S1_synth_seed202_1ns.log,
md_summary.json, setup_resume_*.log, setup_wait_*.log, resume_sweep_*.log}`.
