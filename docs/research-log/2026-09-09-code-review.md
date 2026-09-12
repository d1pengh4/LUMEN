# Code review: failure propagation and inference limits (2026-09-09)

## Scope and outcome

Review of the current working tree, including the preceding integrity upgrade. No
production source, model, or canonical scientific result was changed during this review.
Six actionable findings remain. Reproductions use temporary files and simulated tool
failures, not GPU execution. They establish reachable failure paths, not that historical
candidate scores were actually corrupted.

## Findings, ordered by priority

### P1: GNINA can assign stale scores to different new molecules

`src/scoring/colab_gnina_improved.py:36-45` reuses `/content/gnina/cd.sdf`, ignores
execution status, then joins output to current molecules using reusable names `c0`,
`c1`, etc. The shell pipeline also masks the GNINA exit status behind `tail`.
Similar handling exists in `colab_gnina_gaopt.py:37-51` and other campaign scripts.

Reproduced with a preexisting benzene SDF named `c0`, affinity 9.9, a new ethanol
input named `c0`, and a simulated failed external call. The actual main function emits
`9.9\tnew_ethanol\tCCO` between complete candidate markers and returns None (normal
script exit). The MD stale-output repair did not cover this separate scoring path.

Required repair: isolated run directories, checked return status without a shell pipe,
verified output completeness, and molecule identity checks beyond positional names.

### P1: Mechanism and calcineurin-sparing conclusion is unconditional

`src/scoring/ontarget_engagement.py:83-86` always prints a therapeutic-mechanism and
calcineurin-sparing conclusion after computing distances to the 1B6C receptor. It
does not evaluate a calcineurin counter-screen, a functional response, or even a
threshold on the distances before printing that conclusion. The string also asserts
an 88% overlap without calculating it in this script.

Required repair: emit only the geometric observations and label them as hypotheses.
Any efficacy or immunosuppression conclusion requires separate evidence; the presence
of a pocket pose cannot supply it through an unconditional print statement.

### P2: MD summary accepts contradictory and under-sampled records

`src/md/summarize_md_logs.py:63-75` checks presence, finiteness, and nonnegativity but
does not verify frame count against duration/report interval or consistency among
mean/max/final values. Reproduced acceptance of a pilot reporting 5 ns, one frame,
RMSD mean 9, maximum 1, and final 8. This is a gap in the preceding upgrade.

Required repair: versioned protocol metadata and sample-count checks, metric ordering
constraints, and validation of identity/seed/platform where the protocol supplies them.
Preserve explicit legacy compatibility rather than silently treating new incomplete
records as old-format results. Acceptance here is into a summary, not an explicit
scientific PASS; the misleading provenance-backed row is nevertheless a problem.

### P2: Retrosynthesis execution errors become negative chemistry labels

`src/scoring/retro_screen.py:33-41` and `src/scoring/aizynth_worker.py:31-40` catch all
exceptions and return `solved=0, steps=-1`. Reproduced a simulated backend failure
being emitted as `(CCO, 0, -1)`. The batch output has no error/status field, while the
GA worker caches a false solvability response. Tool failure is not evidence that a
route does not exist; failure to find a route within a search budget is also limited
evidence rather than proof of impossibility.

Required repair: distinguish `solved`, `not_found`, `timeout`, and `error`, record the
cause, and keep execution failures out of negative scientific counts and GA caches.

### P2: Truncated generation logs become apparently complete candidate pools

`src/generation/score_and_gate.py:47-56` returns captured SMILES when the END marker
is absent. `score_colab_output.py` uses the same permissive pattern. Reproduced a log
with BEGIN and ethanol but no END being accepted as `['CCO']`. Larger partial outputs
can subsequently be scored and assessed for diversity/novelty as if complete.

Required repair: require one complete block and reconcile the declared molecule count.
If partial recovery is wanted, expose it as an explicit incomplete artifact that cannot
pass the full-pool gate.

### P2: Missing receptor silently falls back to another coordinate frame

`src/scoring/selectivity_handle_atomic.py:61-62` uses the default receptor when the
requested docking directory has no `receptor.pdb`. Ligand coordinates still come from
the requested directory. No alignment or frame check is performed before Euclidean
distances are calculated. A translated/rotated external pose can therefore acquire
meaningless contact counts without an error.

Required repair: require the matching receptor or an explicitly validated transform;
do not silently substitute a receptor for arbitrary coordinate input.

## Reproduction and existing tests

```bash
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python -B \
  results/validation/2026-09-09-code-review/reproduce.py
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python -B \
  -m unittest discover -s tests -v
```

The reproduction script loads only function definitions from the Colab GNINA script
to avoid its top-level `/content` mutation. It uses real RDKit SDF parsing and molecule
embedding, a temporary stale output, and a simulated nonzero external result. Other
reproductions call the actual parsers and batch retro checker directly.

Results are recorded in
`results/validation/2026-09-09-code-review/reproduction.json` (gitignored). These four
adversarial reproductions succeed in exposing the flaws. The six existing integrity
tests pass; they do not cover these newly demonstrated failures.

One read-only line-number lookup failed due to an invalid sed range; it was rerun with
the correct numeric range. No source execution failed during the reproductions.

## Limits on broader claims

- Matching old and new RF predictions verifies migration stability, not affinity,
  efficacy, or safety. The 0.30 applicability threshold remains a heuristic.
- The GNINA benchmark uses exhaustiveness 4 / one mode, whereas improved-candidate
  scoring uses exhaustiveness 8 / maximum across five modes. That benchmark alone
  does not validate numerical comparisons between these scoring configurations.
- MD periodic imaging and coordinate alignment warrant a separate numerical check.
  MDTraj and OpenMM are absent from the local lumen environment, so this review does
  not claim to validate those operations or invalidate historical RMSDs.
- No new biological, clinical, or patent conclusions were assessed here.
