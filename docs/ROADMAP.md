# LUMEN Roadmap — SINGLE SOURCE OF TRUTH (v3, consolidated)

Last updated: 2026-09-15. Supersedes the v2 (2026-07-02) plan preserved in git history.

This is the **one authoritative roadmap**. It reconciles the three earlier planning
documents into three explicit layers and corrects stale status claims. The other
planning docs are now **subordinate layer references**, not competing roadmaps:

- `docs/DEVELOPMENT_STRATEGY.md` (2026-09-09) — **Layer 2, the governing method/discipline**
  for all new work. Read every session with `docs/SESSION_STATE.md`.
- `REALPLAN.md` (2026-09-09) — **Layer 3, the real-world validation & outreach plan**
  (expert review → synthesis → assay). Detailed Route/Track/Step breakdown.
- `docs/TECH_ROADMAP.md` (2026-08-01) — **business/platform layer** (molecule → platform
  company, capital & wet-lab phasing). Long-horizon; not the day-to-day plan.
- `docs/PROJECT_LOG.md` — the numeric single-source-of-truth for status; every number
  in this roadmap traces back to it.

Target: **FKBP12 (UniProt P62942)** — a non-immunosuppressive small-molecule activator
of the BMP/BMPR2 signaling axis for PAH. See ADR-001 and the FKBP12 target dossier.

---

## GOAL / DEFINITION OF DONE

Produce a **defensible, honestly-validated shortlist of de novo FKBP12 candidate
hypotheses** + a reproducible pipeline — sufficient for (a) a methodology paper and
(b) attracting a wet-lab collaborator/CRO to run the make-or-break assays.

"Done" for the computational program = a frozen candidate set that has cleared all
runnable computational gates (or has them explicitly resource-gated), with every
unevaluated biological question labeled as such. The **program** is only de-risked
once wet-lab data exists (Layer 3) — no computational result substitutes for that.

---

## YOU ARE HERE (2026-09-15)

- **Full-project passes = 0.** Cycle-3/4 checkpoints are complete (19/19 and
  18/18). Route proposals: 4/19 and 17/17. No strict candidate has both
  CNNaffinity≥7.0 and an audited route proposal. Replicated MD and biology remain
  pending. Historical short MD observations do not satisfy the current gate.
- Cycle-4 best score 6.860 (non-strict); best strict 6.788, with no improvement
  over the identical cycle-3 structure. Across the two campaigns there are
  36 candidate records but 33 unique isomeric structures.
- **Evaluation priority:** existing control AUC=0.76875 remains PASS, but MW-only
  AUC=0.82875 on the same controls reveals a property-biased benchmark. Neither
  result validates quantitative affinity ranking within new analogs.
- A separate score-blind property-matched benchmark is underway under the
  [frozen plan](research-log/2026-09-15-benchmark-v2-plan.md). The user authorized
  efficient GPU use. Composition must pass before allocation; historical gates
  are not changed. See SESSION_STATE for the actual job state.
- Route `not_found` means search exhaustion under its settings, not synthetic
  impossibility. Structural alerts and pose drift do not establish selectivity.

---

## THE THREE LAYERS

```
LAYER 1 — Computational validation (this doc, gates G1–G8)
  Turn generated structures into a defensible, gated candidate shortlist.
  Governed by ↓
LAYER 2 — Method & discipline (DEVELOPMENT_STRATEGY.md)
  HOW every Layer-1 step must be done: honest evidence, matched controls,
  no fake biology scores, pending stays pending, no self-labeling retrain.
LAYER 3 — Real-world validation (REALPLAN.md)
  Freeze candidates → prior-art/IP → expert review → custom synthesis → CRO assay.
  UNLOCKED ONLY when Layer 1 produces a "worth synthesizing" shortlist.
```

The single critical dependency: **Layer 1 must finish the current validation
(control gate → candidate GNINA → evidence_v2 → next-gate decision) before Layer 3
outreach is worth starting.** Everything else is parallelizable.

---

## LAYER 1 — Computational gates (G1–G8), reconciled status

Stage-gate dependencies are mandatory: candidate docking requires the matched
control gate; MD selection requires accepted docking evidence. Independent route
search and data/code audits may proceed while docking is pending. Record each
numeric/artifact gate in `docs/research-log/YYYY-MM-DD-*.md`.

| Gate | What | Status (2026-09-15) |
|---|---|---|
| **G1** | Scale generation + GNINA rescore | DONE (historical); cycle-3 supersedes the batch |
| **G2** | Multi-objective / GA optimization under AD + developability gates | DONE (historical rounds); cycle-3 is the current batch |
| **G-val** | **Matched-control docking gate** (60 controls → AUC ≥0.70) then candidate GNINA | COMPLETE cycle-3/4: AUC 0.76875 PASS within the biased benchmark; **0 strict ≥7.0 with a route proposal**; additional benchmark evaluation underway |
| **G3** | MD pose-stability (OpenMM), matched + **replicated** on GNINA survivors | PENDING (needs G-val survivors) |
| **G4** | Synthetic accessibility + retrosynthesis (AiZynthFinder) | SEARCH COMPLETE — cycle-3 4/19 proposals, cycle-4 17/17; chemistry review pending |
| **G5** | AlphaFold3 of FKBP12–ALK complex (supporting, no gate) | PENDING (free, interactive) |
| **G6** | MM-GBSA cross-check (optional) | PENDING (optional) |
| **G7** | Selectivity assessment; consider paired-target RBFE only for suitable congeneric series | PENDING — requires a validated protocol, reference anchors and a compute estimate; experimental counter-screen remains necessary |
| **G8** | Methodology paper (both decision branches converge here) | PENDING |

**STOP criterion for the generate↔optimize loop** (unchanged in spirit, stricter in
bookkeeping): ≥3 candidates at **GNINA CNNaffinity ≥7.0** that are also developable
(SA ≤4, QED ≥0.6, logP 1–4, no PAINS) and novel (Tanimoto <0.4 to known) — **and now
additionally** carrying matched-control-validated docking, not a local-filter pass.
Plateau safety-stop: if 2 comparable GNINA rounds don't raise the best CNNaffinity by
≥0.1, declare plateau and carry the best honestly. Frugal cap: ~3–4k molecules total.
Do NOT apply the plateau rule to ML scores or unlike docking protocols.

**DECISION GATE (after G3–G7, before G8) — data picks the endgame:**
- **STRONG** (≥3 developable/novel at validated GNINA ≥7.0, MD-stable, synthesizable,
  selectivity not-ruled-out) → Layer 3 in earnest: provisional patent → wet-lab/CRO →
  paper alongside IP. See `TECH_ROADMAP.md` for the platform framing.
- **LIMITED** (plateau below target, or MD/selectivity failures, or scoring ceiling) →
  wrap up as a **methodology paper**: the honest pipeline + negative findings are the
  contribution. No overclaiming.
Both are legitimate outcomes by design.

---

## LAYER 3 — Real-world validation (summary; full plan in REALPLAN.md)

Unlocks after Layer 1 yields a "worth synthesizing" shortlist. Ordered steps:
1. **Candidate freeze** — version each finalist (L1-v1.0 …); freeze SMILES/InChI/hashes.
2. **Computation audit** — re-check prep/protonation/docking/MD/ML-leakage/retro.
3. **Reference benchmark** — FK506 & known analogs through the same pipeline.
4. **Prior art / IP** — PubChem, ChEMBL, SciFinder, Reaxys, patents (do NOT publicly
   disclose novel structures before this; Layer-2 rule).
5. **Medicinal-chemistry review** — "is any of this worth making?"
6. **Biological review** — "what minimum assay tests the hypothesis?"
7. **Institutional / commercial** — KBIOHealth & similar; custom-synthesis + CRO RFQs.
8. **Go / Modify / No-Go**, then synthesize one → identity/purity → first assay.

Five parallel tracks (Scientific / Institutional / Commercial / IP / Partnership) and
the full Route A–P contact map live in `REALPLAN.md`. First real milestone =
**Compound identity + FKBP12 binding + calcineurin/NFAT counter-screen + FKBP12.6
counter-screen** — the single dataset that converts the computational program into
a real asset.

---

## IMMEDIATE CRITICAL PATH

1. Complete the property-balance stress test under the frozen benchmark-v2 plan.
   Preserve the original AUC gate and report performance versus descriptor-only
   baselines; no candidate advancement from presumed-decoy separation alone.
2. Review whether within-series potency ranking is supported. Existing active-only
   Spearman is 0.280 (20 selected direct-binding records), not an independent test.
3. Decide a bounded next design hypothesis or LIMITED methodology reporting from
   the evidence. Do not restart the completed cycle-4 supervisor or blindly launch
   another cap enumeration. Model scores do not replace BMP/selectivity evidence.
4. Candidates must satisfy applicable docking gates before matched replicated MD;
   actual synthesis and biological validation remain distinct downstream gates.

---

## GOVERNING PRINCIPLES (Layer 2, condensed — full text in DEVELOPMENT_STRATEGY.md)

- **Stage-gate, mandatory** — pass the concrete gate before advancing; no skipping.
- **Honest evidence** — missing BMP/selectivity/ADMET is *unknown*, never a favorable
  score. A local strict-filter pass is not a full-project pass. Pending stays pending.
- **Validated scorers only, within the demonstrated scope** — distinguish pose
  recovery, active/decoy discrimination and affinity ranking; no unsupported
  selectivity score.
- **Matched controls before trusting any new GPU ranking**; retain disagreements.
- **No self-labeling retraining** — don't retrain on the model's own predictions.
- **Frugal GPU** — T4 first, batched, detached; inspect active jobs before relaunching;
  escalate cost only where a gate demands it.
- **Provenance & reproducibility** — new runs in new directories; retain failures and
  historical results; freeze source/model/config hashes; log every work unit with
  exact numbers in `PROJECT_LOG.md` + a dated research log.
- **No public disclosure** of novel structures / no collaborator contact without
  explicit user authorization (protects future IP).
- Every candidate carries its applicability-domain caveat and "hypothesis, not a drug"
  framing. Negative findings are results, not failures. Reply to user in Korean.
