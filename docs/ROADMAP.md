# LUMEN Roadmap — SINGLE SOURCE OF TRUTH (v3, consolidated)

Last updated: 2026-09-12. Supersedes the v2 (2026-07-02) plan preserved in git history.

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

## YOU ARE HERE (2026-09-10, honest)

- **Active batch:** cycle-3, **19 candidate hypotheses** (`results/design/2026-09-09-cycle3/`),
  generated + locally filtered under the Layer-2 discipline. Plus historical leads
  L1–L3 (July) and the R2 genus (August), carried as earlier, less-strictly-framed
  hypotheses — **not** stronger evidence for new candidates.
- **Full-project passes = 0.** Nothing has cleared the honest bar (matched-control
  docking + replicated MD + biology are all still pending). The July "STOP criterion
  nearly met (2/3 at GNINA ≥7.0)" framing is **superseded**: a local strict-filter
  pass is not a full-project pass (per `DEVELOPMENT_STRATEGY.md`).
- **Historical scorer evidence:** smina redock 0.81 Å and enrichment ROC-AUC
  0.455; GNINA enrichment AUC 0.799 on an earlier benchmark. These results do not
  validate the current protocol or quantitative affinity ranking within new analogs.
  AUC is a pairwise discrimination metric, not a candidate success probability.
  The tested selectivity models were inadequate; this does not establish that all
  ML selectivity prediction is impossible. Structural alerts do not prove selectivity.
- **GPU gate COMPLETE (2026-09-12):** controls AUC 0.76875 PASS; 19 candidates
  docked on the checkpointed protocol, T4 released. **Only 1/19 clears CNNaffinity
  ≥7.0 (`D90b7bb152662` 7.104) and it is route not_found (unmakeable); the 4
  route-solved candidates cap at ~6.79.** full_project_passes = 0 → **LIMITED**
  outcome. DECISION GATE (user): targeted cycle-4 redesign of the affinity↔synth
  trade-off. Evidence: `post_gpu_review/candidate_review.csv`.
- **Retrosynthesis (updated 2026-09-11):** 19/19 searched: **4 solved, 15 not_found**.
  Each solved candidate has one audited stock-complete four-reaction proposal.
  Actual synthesis and current starting-material availability remain unverified.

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

| Gate | What | Status (2026-09-10) |
|---|---|---|
| **G1** | Scale generation + GNINA rescore | DONE (historical); cycle-3 supersedes the batch |
| **G2** | Multi-objective / GA optimization under AD + developability gates | DONE (historical rounds); cycle-3 is the current batch |
| **G-val** | **Matched-control docking gate** (60 controls → AUC ≥0.70) then candidate GNINA | ✅ COMPLETE 2026-09-12: controls AUC 0.76875 PASS; 19 candidates docked → **1/19 ≥7.0 (D90b, unmakeable); 0 makeable ≥7.0** |
| **G3** | MD pose-stability (OpenMM), matched + **replicated** on GNINA survivors | PENDING (needs G-val survivors) |
| **G4** | Synthetic accessibility + retrosynthesis (AiZynthFinder) | SEARCH COMPLETE — 19/19; 4 audited proposals, 15 not_found; chemistry review pending |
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

## IMMEDIATE CRITICAL PATH (next-session ordering)

GPU is authorized and active; finish candidate scoring after the passed control gate.

1. **G4 search completed 2026-09-11** using:
   `conda run -n aizynth python scripts/retro_screen_resume.py results/design/2026-09-09-cycle3`
   → audit `retrosynthesis_resume/` → write `evidence_routes_v2.csv`, preserving v1.
   Completed searches, including not_found/error, remain distinct from synthesis proof.
2. **G-val (authorized, running):** finish the fixed-seed protocol
   (20 active + 40 presumed-decoy controls → AUC gate → candidates).
   Durable per-batch downloads and attempt isolation are now implemented and locally
   tested. Use `run_checkpointed_colab.py`; the 3,000-second deadline is
   per batch of at most five molecules. Real transport, smoke and all controls have
   now passed; preserve verified checkpoints while candidate batches finish.
   Exact bitwise reproduction across runtimes
   is not guaranteed by a fixed seed. No candidate work was lost.
3. **evidence_v2 + next-gate decision:** record success, control failure or execution
   failure. Rank candidates only after a passed control gate and complete valid outputs.
4. **G3 MD** on the GNINA survivors (matched + replicated), then G5/G7 as resourced.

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
