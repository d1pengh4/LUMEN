# Cycle-5 (di-substituted cap library) — honest negative, plateau confirmed (2026-09-24)

A bounded, hypothesis-driven design cycle on the makeable α-ketoamide genus, run
after G3 MD (makeable = MARGINAL) and G7 selectivity (Trp59-only). Two testable
hypotheses, both scored on the **v3-validated** signals (RF potency ranker + local
smina docking + atomic selectivity handles), GPU-free:

1. **Affinity** — does a *di*-substituted pyridylmethyl cap (the D90b parent's cap
   type, never in cycle-4's mono-only enumeration) improve predicted potency?
2. **Selectivity** — does the second ring substituent reach the FKBP12-unique
   **Ile90-CD1** handle that every mono-cap candidate misses?

## Enumeration + scoring
- `design_ketoamide_cycle5.py` enumerated **102 di-substituted caps** (py2/py3/py4
  regioisomers × unordered {F,Cl,CN} pairs) on the D90b context (1Me-cyclopentyl
  acyl + pipecolate). All 102 pass developability + in-domain + model-agreement
  gates.
- RF pred_pChEMBL of the whole library caps at **5.53** (top: py3-F1Cl3 5.53;
  binder_prob ~0.72–0.76). The mono-cap makeable series was 5.43–5.68 → **no gain**.
- Docked 6 diverse top candidates (smina, FK506 box; dock scores −7.9 to −8.3) and
  measured Trp59-indole2 / Ile90-CD1 atomic contacts:

| di-cap | Trp59 (Å / contacts) | Ile90-CD1 (Å / contacts) |
|---|---|---|
| py2-F2F3 | 3.62 / 2 | 4.56 / 0 |
| py2-F2F4 | 3.65 / 3 | 5.04 / 0 |
| py3-CN1CN3 | 3.74 / 3 | 5.00 / 0 |
| py3-F1Cl3 | 3.75 / 3 | 4.98 / 0 |
| py4-Cl1CN6 | 3.65 / 2 | 4.54 / 0 |
| py4-F1CN6 | 3.59 / 2 | 4.58 / 0 |

## Result — both hypotheses refuted on the validated signals

- **Affinity:** di-substitution does NOT improve RF-predicted potency (5.53 ≈ mono
  5.68). The apparent "affinity gap" to the unroutable D90b (GNINA 7.104) was a
  GNINA number, and v3 showed GNINA ≥7.0 is uncalibrated — so there was no real gap
  for the validated ranker to close.
- **Selectivity:** every di-cap still misses Ile90-CD1 (4.5–5.0 Å, 0 contacts),
  identical to the mono series. The cap vector is geometrically committed to Trp59;
  a second ring substituent does not project toward Ile90 (which sits on a different
  pocket face — reaching it would require a substituent off a *different* part of the
  scaffold, not the cap).

## Consequence — plateau confirmed; the honest path is experimental

Cycle-5 is a clean negative: cap variation (mono or di) does not move predicted
potency or add the Ile90 handle on the makeable α-ketoamide chemotype. No candidate
warrants a GPU MD run. This **confirms the LIMITED / plateau decision-gate verdict**
with a fresh, control-consistent test rather than assertion: the makeable genus is a
genuine computational plateau (novel, routable, MD-marginal, Trp59-selective, modest
predicted potency), and further cap-space design has diminishing returns.

The decisive next move is therefore **experimental**, not computational: a wet-lab
FKBP12-binding assay on the best makeable candidate (D06, MD-best 3.54,
catalog-routable, Trp59-selective) resolves more than additional docking/MD. The
only computational design vector left with any upside — reaching Ile90 for dual
selectivity — needs a non-cap scaffold modification and is a future objective, not a
cheap next cycle. Output: `results/design/2026-09-15-cycle5/`,
`results/selectivity/dock_cycle5/`. Frozen gates, thresholds, and the generation
lock unchanged; no result was promoted past its evidence.
