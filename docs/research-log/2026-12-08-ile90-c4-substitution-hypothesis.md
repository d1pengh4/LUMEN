# Ile90 selectivity handle: a stereospecific C4-pipecolamide substitution reaches it (local docking only) — 2026-12-08

## Motivation
Every prior lead/candidate in this project (L1-L3, the routable genus, the full cycle-5
di-cap library of 102 molecules) contacts only the Trp59 FKBP12-vs-FKBP12.6 selectivity
handle; none has ever contacted Ile90-CD1 (cycle-5 log: "all still miss Ile90-CD1
(4.5-5.0 A, 0 contacts)"). D06 itself sits at Ile90-CD1 4.57-4.58 A — just outside the
4.5 A contact cutoff. This session mapped D06's docked-pose atom coordinates against the
receptor's FKBP12-unique atoms (`src/scoring/selectivity_handle_atomic.py` geometry) and
found the **closest ligand atom to Ile90-CD1 is not the aryl cap (the part every prior
SAR cycle varied) but the pipecolamide ring itself, specifically C4** (the ring carbon
two bonds from both the ring nitrogen and the C2 stereocenter) — a position no design
cycle has substituted.

## What was tested
Six C4-substituted D06 analogs (gem-diF, Me, F, Et, OH, plus the unsubstituted control),
built with RDKit/SMILES edits, docked locally (smina, same protocol/box as
`src/scoring/dock_cycle4.py`: receptor `results/phase1/docking/receptor.pdbqt`, box
centered on 1FKF's native FK506, exhaustiveness 8). Measured with the project's existing,
unmodified `selectivity_handle_atomic.py` (4.5 A contact cutoff).

Single-seed screen: only **D06_4Me reached Ile90-CD1 (3.77 A, 1 contact)**; gem-diF/F/Et/OH
all stayed at 4.6-4.7 A (0 contacts), i.e. a small methyl specifically closed the gap that
a difluoro, a bigger ethyl, or a polar OH did not.

## Robustness check (3 docking seeds, both C4 stereoisomers, explicit SMILES)
The first screen left the new C4 stereocenter unspecified (obabel picks arbitrarily), so
this was re-run with explicit (R)- and (S)-C4-methyl SMILES, 3 smina seeds each, plus the
control re-docked 3x for a determinism check:

| Candidate | seeds | Trp59 min (A) | Ile90-CD1 min (A) | Ile90 contact |
|---|---|---|---|---|
| D06 (control) | 3/3 | 3.60-3.61 (reproducible) | 4.57-4.58 | 0/3 |
| D06_4Me, (R)-C4 | 3/3 | 3.71-3.73 | 5.25-5.30 | 0/3 |
| D06_4Me, (S)-C4 | 3/3 | 3.08-3.10 | 3.73-3.80 | **3/3** |

The control reproduces to within 0.01 A across seeds (confirms the local smina protocol
is deterministic enough here for this comparison). The two C4 epimers cleanly diverge:
**(S)-C4-methyl robustly contacts Ile90-CD1 (~3.7-3.8 A) in all 3 seeds; (R)-C4-methyl
does not (~5.3 A) in any.** This is a stereospecific, reproducible local-docking signal,
not a single lucky pose. Docking score (smina, not an affinity measure per this project's
own established finding, enrichment ROC-AUC 0.455) stayed reasonable: D06_4Me -7.63 vs
control -8.21 kcal/mol (not pocket-ejected).

## What this is and is not
This is the first candidate structure in the project's history to geometrically contact
**both** FKBP12-selectivity handles (Trp59 AND Ile90-CD1) simultaneously, via a position
(pipecolamide C4) no prior design cycle touched. It is a **local-docking structural
hypothesis only**:
- Single scoring method (smina pose, not GNINA-validated affinity, not MD pose-stability).
- (S)-4-methylpipecolic acid is itself a known/catalog chiral building block class, so this
  substitution should not, on its face, break the established 4-step catalog route — but
  that has not been checked with AiZynthFinder.
- Contact distance (3.7-3.8 A) is a geometric proxy for a selectivity hypothesis, not a
  measured or even GNINA-ranked affinity/selectivity value. No biological conclusion
  follows from this alone.
- Not yet GNINA-scored, not MD-tested, not retro-synthesized.

## Wider C4-substituent scan (local docking, explicit S-stereo)
Methyl was the first substituent tried, not necessarily the best. Docked 5 more
C4-(S) analogs (same protocol, seed 42) to check:

| substituent | Trp59 min (A) | Ile90-CD1 min (A) | Ile90 contacts | smina score |
|---|---:|---:|---:|---:|
| Me (original) | 3.09 | 3.77 | 1 | -7.63 |
| Et | 3.80 | 4.04 | 2 | -8.23 |
| iPr | 3.90 | 3.92 | 2 | -8.17 |
| CH2F | 3.76 | 3.84 | 2 | -8.04 |
| CF3 | 3.59 | **4.90 (0 contacts)** | 0 | -8.64 |
| vinyl | 3.82 | 3.85 | 2 | -8.14 |
| cPr | 3.54 | **3.81 (3 contacts, best)** | 3 | -8.15 |

Larger/more polarizable groups (Et, iPr, CH2F, vinyl, cPr) all reach Ile90-CD1
with *more* contacts and *better* smina scores than methyl -- methyl was not
the optimum, just the first thing tried. CF3 is the exception: too
electron-poor/differently-shaped, loses the contact entirely. cPr gives the
best geometric profile (3 contacts).

**Routability check (AiZynth) on the top candidates:**
- **Et (S): solved, 4 steps** -- same step count as parent D06, no penalty at
  all (better than methyl's 5 steps).
- **cPr (S): NOT solved** (`status=not_found`) -- best geometry, but not
  catalog-routable under this search.
- iPr not checked (AiZynth run hung on this batch and was killed; not retried).

**Net: D06_4Et_S is now the most balanced candidate found this session** --
Ile90 contact (2, at 4.04 A) better than methyl's single marginal contact,
better smina score (-8.23 vs -7.63), AND stays at D06's own 4-step route (no
synthetic cost at all for the added selectivity handle). It has not yet been
GNINA-rescored or MD-tested (that was done for the methyl isomer, not ethyl) --
those checks are the natural follow-up before treating it as the lead
candidate over D06_4MeS.

## Next steps
1. **AiZynth route-check — DONE (2026-12-08).** Fixed a stale absolute path in
   `results/synthesis/aizynth/config_fast.yml` (referenced the pre-move repo
   location `/Users/choieuro/Documents/PROJECT/LUMEN/...`; all required model/stock
   files actually live under the current repo at `data/external/aizynth/` — a
   config bug, not a missing-asset problem). With the worker fixed:
   - D06 (control): `solved=1, steps=4` — matches the project's established route.
   - **D06_4Me_S (the Ile90-reaching candidate): `solved=1, steps=5`** — still
     catalog-routable; the extra methyl costs exactly one additional step and does
     not break the route. This is the first candidate in the project's history to
     pass both the Ile90-contact geometric screen AND retrosynthesis in the same
     molecule.
2. **GNINA rescoring — DONE (2026-12-08, Colab T4, 3 seeds: 42/101/202).**
   New campaign `colab_gnina_ile90` (`src/config/gnina_campaigns.json` ->
   `src/scoring/colab_gnina_ile90.py`), scoring D06_ctrl, D06_4MeS, D06_4MeR, the
   L1 historical anchor, and aspirin together each run.

   | molecule | seed42 | seed101 | seed202 | median |
   |---|---:|---:|---:|---:|
   | D06_ctrl | 6.828 | 6.751 | 6.769 | **6.77** (matches prior cycle-4 6.769/6.77 almost exactly) |
   | D06_4MeS (Ile90 contact) | 7.071 | 7.196 | 7.412 | **7.23** |
   | D06_4MeR (no Ile90 contact) | 6.734 | 7.096 | 7.329 | 7.10 |
   | L1 (anchor, historical 7.21) | 6.542 | 6.721 | 6.924 | **6.72** |
   | aspirin (neg ref) | 4.316 | 4.394 | 4.326 | 4.33 (consistent with historical ~4.5) |

   **Encouraging, consistent signal:** D06_4MeS scores above D06_ctrl in all 3
   seeds (median +0.46), and above D06_4MeR in all 3 seeds too (+0.34, +0.10,
   +0.08 — real but narrowing). GNINA (which has no knowledge of the Ile90-contact
   geometry) independently ranks the Ile90-contacting (S) isomer above the
   non-contacting (R) isomer every time — a second, orthogonal signal agreeing
   with the docking-based hypothesis, though the margin shrinks with seed and
   should not be oversold.

   **Important caveat — the L1 anchor did NOT reproduce its historical value.**
   L1 scored 6.54-6.92 (median 6.72) here vs the established **7.21** from the
   2026-07-02 HQ rescore, consistently low across all 3 seeds (not a single bad
   draw). D06_ctrl and aspirin, by contrast, matched their historical values
   closely. Likely cause: this ad-hoc VM had a freshly pip-installed RDKit
   (2026.09.3), not the version-pinned/frozen environment the historical GNINA
   campaigns used; L1 is a larger, more flexible multi-ring scaffold than D06,
   so a different ETKDG conformer seed landing is more consequential for it.
   **Consequence: absolute scores from this run are not directly comparable to
   the historical ≥7.0 STOP-criterion currency** (which was already uncalibrated
   per benchmark-v2/v3 — this adds a second, independent reason not to read
   D06_4MeS's 7.07-7.41 as "clearing 7.0" in the historical sense). The
   *within-run, same-environment* ordering (D06_4MeS > D06_4MeR > D06_ctrl) is
   self-consistent and interpretable; the cross-run absolute comparison is not,
   until re-run in a version-pinned environment matching the historical pipeline.
3. **MD pose-stability — PARTIAL (2/3 seeds, 2026-12-08/09, Colab T4).** Ran the
   established 1 ns pilot protocol (`src/md/colab_md.py`) on D06_4MeS.

   | seed | max RMSD to docked pose (A) | verdict |
   |---|---:|---|
   | 42 | 4.42 | MARGINAL |
   | 101 | 3.84 | MARGINAL |
   | 303 (replacement for a lost 202) | -- | not obtained (see below) |

   Both completed seeds land **MARGINAL** (STABLE<=2.9, MARGINAL<=4.5), the same
   tier as D06 itself (3.54) and the whole makeable series -- no regression from
   the extra methyl, consistent with the rest of this chemotype never reaching
   STABLE. **The third replicate (seed 202, then its seed-303 replacement) was
   not obtained**: the first attempt's client connection dropped mid-run
   ("Connection was lost" from the colab-cli websocket) after the remote
   computation had already started, and killing the stale local client did not
   recover a result (no `--result-file` was used for this ad-hoc run, so the
   only output channel was the now-lost stdout stream); a second replacement
   attempt (seed 303) hit the identical connection-drop failure mode. This
   is an infrastructure flakiness pattern (repeated local<->Colab websocket
   drops this session, independent of the molecule or protocol), not a
   scientific result -- 2/3 is reported honestly rather than padded or silently
   dropped. Session released after the second failure rather than continuing
   to retry against an unreliable connection.
4. This remains the natural next-generation candidate for the makeable series
   (first ever to geometrically address both selectivity handles, stay
   catalog-routable, AND show a consistent, orthogonal GNINA uplift) but the
   evidence is layered with real caveats above — still requires the same
   experimental validation cascade (Tier 1-2) as D06; does not change the
   program's LIMITED/plateau computational status or reduce the need for
   wet-lab data. Infra: fixed a project-wide gnina CUDA-12-on-CUDA-13-VM issue
   in the shared `src/scoring/gnina_runtime.py` (mirrors the existing fix in
   `src/md/colab_md.py`) -- benefits every `colab_gnina_*.py` script, not just
   this one.

Files: `results/selectivity/dock_ile90_explore/{*_dock.sdf, ile90_explore_contacts.csv,
ile90_robustness.csv}`. Candidate SMILES recorded in-script
(`/tmp/ile90_candidates.csv`, `/tmp/ile90_robust.csv` — not committed, regenerate from
this log's SMILES if needed): D06_4Me (S) =
`CC1(C(=O)C(=O)N2CC[C@H](C)C[C@H]2C(=O)NCc2cnc(F)c(F)c2)CCCC1`.
D06_4Et (S) = `CC1(C(=O)C(=O)N2CC[C@H](CC)C[C@H]2C(=O)NCc2cnc(F)c(F)c2)CCCC1`
(4-step route confirmed; not yet GNINA/MD-tested).

## D06_4Et_S GNINA rescoring — DONE (2026-12-12, Colab T4, 3 seeds: 42/101/202)
New campaign `colab_gnina_ile90_et` scoring D06_ctrl, D06_4Et_S, L1, aspirin together.

| molecule | seed42 | seed101 | seed202 | median |
|---|---:|---:|---:|---:|
| D06_ctrl | 6.828 | 6.751 | 6.769 | 6.769 |
| D06_4Et_S (Ile90 contact, 4-step route) | 7.289 | 6.926 | 6.769 | 6.926 |
| D06_4Me_S (for comparison, from the 2026-12-08 run) | 7.071 | 7.196 | 7.412 | **7.196** |
| L1 (anchor, historical 7.21) | 6.542 | 6.721 | 6.924 | 6.721 |
| aspirin (neg ref) | 4.316 | 4.394 | 4.326 | 4.326 |

**Honest comparison, not cherry-picked:** D06_4Et_S's single best seed (7.29) is
higher than D06_4Me_S's best seed (7.41 is actually higher, so not even that —
7.29 < 7.41), and across all 3 seeds **D06_4Me_S has both the higher median
(7.196 vs 6.926) and the more consistent uplift over D06_ctrl** (+0.43 vs
+0.16). So on GNINA evidence alone, the methyl isomer is the stronger
candidate, not the ethyl one — this reverses the impression the single
seed-42 value (7.29 > 7.07) gave before the other two seeds came in. The two
candidates now present a genuine trade-off: **D06_4Me_S has the better/more
consistent GNINA signal; D06_4Et_S has the better local-docking Ile90 geometry
(2 contacts at 4.04 A vs 1 contact at 3.77 A) and the shorter route (4 steps,
matching D06 itself, vs 5 for methyl).** Neither dominates the other.
L1 again reproduces its established 6.5-6.9 range here (not 7.21), confirming
the anchor drift is a stable property of this RDKit-version environment, not
a one-off — same caveat as before applies to all absolute-score comparisons.

## D06_4Et_S MD pose-stability — NOT OBTAINED (2026-12-12, infra failure)
Set up the MD environment on the same Colab session used for GNINA (saved a
re-allocation) and launched the same 3-seed 1 ns pilot protocol used for
D06_4Me_S. The env install itself completed (verified: `openmm 8.6.1.dev`
importable, conda env directory 7.6 GB) but took unusually long (~50 min vs
the typical ~20-30 min) with the local `colabx.sh exec` client appearing
stalled — the same local/remote I/O disconnect pattern seen in the
2026-12-08/09 MD sessions recurred, this time more severely: the first seed's
run never returned a result even after ~1 hour, remote diagnostic queries
kept timing out (kernel reported busy/unresponsive rather than idle), and
killing the stuck local client did not recover a result. **No MD data was
obtained for D06_4Et_S this session.** Session released rather than continuing
to retry against what appears to be a degraded connection/VM this time,
distinct from (and worse than) the transient drops seen earlier this week.
This is an infrastructure limitation, not a result -- D06_4Et_S's pose
stability remains an open question, to retry in a fresh session later.

## Correction (2026-12-14): the "L1 anchor" above was actually L2
The molecule used as the historical-reference anchor in both GNINA runs above
(`CC(C)(C)C(=O)C(=O)N1CCCCC1N1CCCC1N1CCC[C@H]1CC(N)=O`) was labeled
`L1_ref_prior7.21` in `src/config/gnina_campaigns.json`. Checked against
`results/phase2b/FINAL_leads.csv` (authoritative): this SMILES is **L2**
(historical CNNaffinity **7.0432**), not L1 (7.2066) — a mislabel inherited from
the 2026-07-28 `colab_gnina_retro` campaign and copied into this session's two
new campaigns. A separate 2026-08-01 campaign (`colab_gnina_improved`) already
had this same molecule correctly labeled `L2_anchor_historical7.04`.
Re-reading the two sections above with the correct reference: the anchor scored
6.54/6.72/6.92 (median 6.72) on both 2026-12-08 and 2026-12-12 vs the correct
historical **7.0432** (Δ≈−0.32), not vs 7.21 (Δ≈−0.49 to −0.67) as written above.
The drift is real but smaller than stated; the qualitative conclusion (this
ad-hoc environment's absolute GNINA scores are not comparable to the
version-pinned historical ≥7.0 currency) is unchanged. Label fixed in
`gnina_campaigns.json`; dependent scripts regenerated. See
`docs/PROJECT_LOG.md` 2026-12-14 entry.

## Remaining work (not done this session)
- MD pose-stability for **D06_4Et_S** (attempted, failed on infra -- see above).
- Third MD replicate for D06_4MeS (blocked by repeated Colab connection drops
  on 2026-12-08/09, not retried since).
- AiZynth check for D06_4iPr_S (batch was killed after hanging; not retried).
- Given the GNINA comparison above, **D06_4Me_S is now the better-evidenced
  candidate of the two** (stronger, more consistent GNINA signal) despite its
  one extra synthesis step; D06_4Et_S remains interesting on docking/route
  grounds but is less supported pending its own MD data.
- None of this changes the program's LIMITED/plateau computational status or
  the decisive need for wet-lab FKBP12 binding data.
