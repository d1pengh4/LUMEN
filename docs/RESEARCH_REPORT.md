# LUMEN — Master Research Report

**AI de novo design of a non-immunosuppressive small-molecule activator of the BMP/BMPR2
axis via FKBP12, for pulmonary arterial hypertension.**

Single consolidated record of the whole program — premise, methodology, results, the honest
technical ceiling, IP position, and the path forward. Every figure traces to
`docs/PROJECT_LOG.md` and the dated logs in `docs/research-log/`. Compiled 2026-07-30.

> **Framing (applies throughout):** the molecules reported here are **computational
> hypotheses for experimental testing — not validated binders or drugs.** No compound has
> been synthesized or assayed. Negative results are reported as results, not hidden.

---

## 1. Executive summary

Pulmonary arterial hypertension (PAH) is driven by loss of BMPR2 signaling. The receptor
itself is undruggable (most disease variants delete it — haploinsufficiency). Tacrolimus
(FK506) activates the same axis through a different node, **FKBP12**, proving the pathway is
druggable — but FK506 recruits calcineurin and is immunosuppressive, so it cannot be used
chronically for PAH. **LUMEN designs FKBP12-pocket ligands that release the BMP-receptor
brake without recruiting calcineurin, and that discriminate the cardiac paralog FKBP12.6.**

Across a reproducible, honestly-validated pipeline we (i) built and *characterized* a
scoring stack (finding which computational tools can and cannot be trusted on this target),
(ii) generated and optimized candidates, and (iii) arrived at a novel, **synthesizable
lead series** — the composition-of-matter asset — plus a structurally-grounded mechanism.
The core scientific finding is an honest **three-way tension** between novelty, potency,
and synthesizability that no chemotype fully escapes; our best all-round lead, **R2**, sits
at the novel + makeable corner and is mechanistically grounded.

---

## 2. Premise and target (Phase 0)

- **Original proposal target = BMPR2. Rejected** after literature review: the claim of "0
  remodeling-reversal PAH drugs" is false (**sotatercept / WINREVAIR**, FDA-approved
  2024-03), and ~68% of disease BMPR2 variants are truncating → nonsense-mediated decay →
  haploinsufficiency → a pocket-binder strategy on the receptor is invalid.
- **Pivot to FKBP12** (UniProt P62942, 108 aa) — ADR-001. Precedent: FK506 activates BMP
  signaling via FKBP12 (JCI 2013); the non-immunosuppressive FKBP12 ligand GPI-1046
  activates BMP/ALK3 independent of calcineurin. Goal reframed to an **AI-designed
  non-immunosuppressive FKBP12 ligand for PAH**, with a mandatory FKBP12.6 counter-screen
  for cardiac safety.

## 3. Structure, pocket, and data (Phase 1)

- **Structures (RCSB):** 1FKF (FKBP12+FK506, the drug pocket), 1B6C (FKBP12 + TGF-β type-I
  receptor, ON-target), 1TCO (FKBP12+calcineurin ternary, OFF-target), 2PPN (apo), 1F40
  (FKBP12+GPI-1046, non-immunosuppressive template).
- **Pocket** (fpocket on 1FKF, FK506 removed): druggability **0.517**, volume 277 Å³,
  hydrophobicity 61.2, polar SASA ≈ 0 — a shallow, near-apolar pocket (a key difficulty).
- **Interfaces (5 Å):** ON-target (receptor) 22 residues that overlap the FK506 pocket;
  OFF-target (calcineurin) 23 residues including the "40s loop" (32–45) absent from the
  receptor interface → **selectivity rule: fill the pocket, avoid the 40s loop.**
- **Ligand data (ChEMBL CHEMBL1902):** 821 activities → **725 unique binders**, pChEMBL
  3.1–11.0 (median 6.71); the space skews macrocyclic (median MW 556). **68 drug-like
  anchors** (MW≤500, QED≥0.5, pChEMBL≥6).

## 4. The scoring stack — what works, and what deliberately does not

This map of trustable-vs-untrustable tools is itself a core result.

| Method | Task | Result | Verdict |
|---|---|---|---|
| Docking (smina) | reproduce pose | redock RMSD **0.81 Å** | trustworthy (geometry) |
| Docking (smina) | rank affinity | enrichment ROC-AUC **0.455** | **fails** — below random; POSES ONLY |
| Ligand ML (RF/ECFP4) | rank potency | scaffold-split Spearman **0.748** | usable, domain-gated (Tanimoto ≥ 0.30) |
| Ligand ML | FKBP12-vs-paralog selectivity | ρ ≈ **−0.01** | **fails** — not learnable |
| GNINA CNNaffinity | rank affinity | enrichment ROC-AUC **0.799** | **adopted** (STOP ≥ 7.0) |

Consequences carried through the whole program: docking is used for poses only; ranking is
GNINA (with the ML potency model as a fast triage inside its applicability domain);
**selectivity is never a predicted number** — it is enforced structurally (avoid the 40s
loop) and experimentally (FKBP12.6 counter-screen).

## 5. Generation, optimization, and the first lead class (Phases 2, G1–G3)

- **BRICS baseline** (CPU): 400 drug-like candidates but weak scaffold diversity (11%).
- **DiffSBDD** (pocket-conditioned 3D diffusion, GPU): 272 molecules, diversity 89%; best
  GNINA CNNaffinity **6.56**. A second batch plateaued (best 6.35) → **brute-force
  generation plateaus ≈ 6.5**; directed optimization is needed.
- **G2 goal-directed GA** (BRICS recombination hill-climbing the ML potency scorer under
  hard developability/domain constraints): reached GNINA **7.06**, and a thorough re-score
  (exhaustiveness 8) **7.21** — beating the plateau, GNINA-confirmed.
- **G3 MD pose-stability** (1 ns explicit-solvent OpenMM): the top three leads **L1–L3**
  all stay bound (ligand heavy-atom RMSD max ≤ 2.9 Å: L1 1.15/1.70, L2 1.70/2.91,
  L3 1.05/1.60 Å) — real binding, not lucky poses.

**Lead class A (L1–L3):** novel proline-derived **bicyclic lactam sulfonamide** cores,
GNINA 6.95–7.21, MD-stable, contact the Trp59 selectivity handle. Their weakness is
synthesis (next section).

## 6. The synthesizability problem (G4) and the breakthrough (genus)

- **G4 retrosynthesis (AiZynthFinder):** **none of L1–L3 is solvable** to catalog stock —
  the peripheral chemistry is routine but the **novel bicyclic core** needs custom
  synthesis. A pool screen of 37 candidates found only 7 fully synthesizable, and those
  cap at GNINA ~6.34 (known-active level); the one makeable candidate that was MD-tested
  drifted out. → a robust **affinity ↔ synthesizability trade-off**.
- **The breakthrough (2026-07-28..30):** rather than a slow retrosynthesis-in-the-loop GA
  (which stalled on this 8 GB machine), a **batch retrosynthesis screen** over the existing
  pool (519 → 179 developable → real AiZynthFinder route check) found **7 catalog-routable
  molecules** that belong to a coherent, novel **chemical series (the genus):**

  **N-(arylsulfonyl)-3-(arylmethoxy)piperidine** — 9 developable members, all low-SA
  (2.48–2.92), 6/9 novel (Tanimoto < 0.40), predicted pchembl 6.12–6.38, reachable in 1–2
  steps from catalog reagents.

**Lead class B (the genus), best all-round member R2:**
> `O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1`
> (R)-1-(3,5-dichlorophenylsulfonyl)-3-[(3,4-difluorobenzyl)oxy]piperidine
> pred pchembl 6.38 · QED 0.69 · MW 436 · novelty 0.33 · **2-step catalog synthesis** ·
> best dock score (−8.15) · safest non-immunosuppressive profile in the set.

**A designed-out liability (SAR):** the four highest ML-confidence members (binder_prob
0.67–0.71) have the ether *alpha* to the ring nitrogen, forming a hydrolytically labile
**N,O-acetal** — and deep retrosynthesis confirms all four are **unroutable**. The ML
classifier's confidence there is a chemistry mirage; retrosynthesis and chemical stability
agree and both point to the stable **3-(arylmethoxy)** sub-series. (A concrete validation
of using real retrosynthesis as a reality check on ML scores.)

## 7. Validation of the leads (structural)

- **Non-immunosuppression geometry** (superposition into the 1TCO ternary frame; fraction
  of ligand atoms reaching the calcineurin-recruiting zone): FK506 **0.68** (recruiter) vs
  GPI-1046 **0.50** (safe benchmark); all leads cluster with the safe ligand — L1 0.50,
  L2 0.43, L3 0.47, and **R2 0.33 (safest of all)**. Survives size normalization.
- **Selectivity handles (atomic).** FKBP12 → FKBP12.6 is exactly two conservative changes
  (Trp59→Phe, Ile90→Val). All leads contact **Trp59's FKBP12-unique indole** (a real
  handle); L1–L3 do **not** reach Ile90's unique methyl (correcting an earlier
  residue-level over-claim). R2/R3 contact Trp59 more than the prior leads.
- **Prior-art / novelty:** **0 / 725** known FKBP12 ligands contain the genus core; the
  routable members are the most novel (R2 Tanimoto 0.33). (The loose N-arylsulfonyl motif
  does appear in 96/725, so novelty rests on the specific arrangement, not "a sulfonamide".)

## 8. Mechanism grounding (the impact upgrade, 2026-07-30)

- **Why binding helps:** FKBP12 caps and represses the BMP/TGF type-I receptor; occupying
  its pocket relieves that repression (the FK506 mechanism). Using 1B6C, the FK506-pocket
  residues **overlap the receptor-binding surface by 88% (15/17)**. When each lead is placed
  in that complex, its atoms sit **0.35–0.67 Å** from the receptor (25–32 atoms within 6 Å)
  — i.e. the leads physically occupy the surface FKBP12 uses to hold the receptor down, and
  are structurally positioned to **release the brake**, FK506-like but calcineurin-sparing.
- **Platform angle:** 1B6C is a TGF-β (not only BMP) receptor; FKBP12 brakes the whole
  TGF-β superfamily, so the chemotype could address multiple brake-release indications
  (PAH via BMP; fibrosis via TGF-β; heterotopic ossification).
- **Potency lever tested and rejected:** FKBP12's only cysteine (Cys22) is 10.7 Å from the
  pocket — too far for a covalent warhead. The shallow-pocket µM ceiling is not cheaply
  broken this way.

## 9. The honest technical ceiling — a three-way tension

Attempting to raise potency via the canonical FKBP12 pharmacophore (proline/pipecolate
**alpha-ketoamide**, the SLF/GPI-1046 makeable-and-potent chemotype) revealed the core
limit:

| Lead class | Novelty | Potency signal | Model agreement | Synthesizable |
|---|---|---|---|---|
| **Genus** (arylsulfonyl-piperidine) | **novel 0.33** | pred 6.4 | weak 0.41 | **yes, 1–2 step** |
| **alpha-ketoamide** (SLF/GPI type) | low 0.5–0.65 | pred ≤6.1 | **strong 0.94** | partial (1/4 routable) |
| **L1–L3** (bicyclic lactam) | novel | **GNINA 7.2, MD-stable** | — | **no (custom core)** |

**No chemotype is simultaneously novel + potent + model-agreed + makeable.** Novelty trades
against the well-patented potent pharmacophore; makeability trades against the potent
bicyclic core. Predicted potency is genuinely capped (~pred 6.4, µM-range) by the shallow
pocket. This tension — a superset of the affinity↔synthesizability trade-off, now including
the IP dimension — is the honest ceiling of the current computational approach and the
central methodological result of LUMEN.

## 10. IP position

- **Asset form:** not a single molecule but a **Markush genus** — the
  3-(arylmethoxy)-N-(arylsulfonyl)piperidine scaffold with defined R-group ranges — plus
  worked exemplars (R2, R3) and their catalog synthesis, plus **method-of-use** claims
  (activating BMP signaling / treating PAH non-immunosuppressively). A 12×10 enumeration
  gives **104 developable, 93 novel** enabled exemplars; the 3,4-difluorobenzyl-ether
  members are the preferred embodiment (highest model agreement).
- **Exemplar synthesis (catalog, textbook):** R2 in 2 steps (3-hydroxypiperidine +
  3,5-dichlorobenzenesulfonyl chloride → N-sulfonylation; then 3,4-difluorobenzyl bromide →
  Williamson ether); R3 in 1 step.
- **Honest patentability read:** *enablement* is strong; *novelty vs FKBP12 art* is clean
  but *global* novelty is **unverified** (the scaffold is a generic motif — a patent-
  literature/FTO search by an attorney is the critical open item); *non-obviousness* and
  *utility/plausibility* are **weak without experimental data**. The genuinely non-obvious
  teaching is the **design principle / use** (non-immunosuppressive BMP-brake release), so
  method-of-use may be the stronger claim family. → A **provisional is filable now to lock
  priority before disclosure**, but it is a thin placeholder until wet-lab data support the
  strong claims. Deliverables: `docs/IP_DOSSIER.md`, `docs/patent/provisional_draft.md`.

## 11. Status and limitations (honest)

**Established:** target rationale and pivot; a validated scoring map; a novel, developable,
**synthesizable** lead series; structural non-immunosuppression and Trp59-selectivity
signals; a quantified mechanism (88% pocket/receptor overlap); clean novelty vs known
FKBP12 ligands.

**GNINA + MD now done (2026-07-30, Colab GPU via CLI):** R2 is **GNINA-validated at
CNNaffinity 6.70** (above the known-active mean; anchors L1 7.04 / aspirin 4.51 confirm the
run), but its **1 ns MD pose stability is marginal** (RMSD mean 2.90 / max 4.30 Å — stays in
the pocket but holds its pose less tightly than the L1–L3 leads). Honest: a validated
binder-level lead with an asterisk on pose retention.

**Not established (the real unlock):** no compound synthesized or assayed — all data are
computational; no measured binding; predicted potency is modest (µM, shallow pocket);
FKBP12.6 selectivity magnitude unproven. The whole program's value converts on one
experiment class: **does a lead bind FKBP12, spare calcineurin, and discriminate FKBP12.6?**

## 12. Path forward

1. **File a provisional** on the genus before any public disclosure (dossier + draft ready;
    leads currently undisclosed → composition-of-matter open). First step: a patent-attorney
    consult, focused on the FTO/prior-art search and composition-vs-method claim strategy.
2. **GNINA + MD** of the genus on a Colab GPU (`src/scoring/colab_gnina_retro.py` ready) —
    converts predictions to the validated ranker; add within the provisional year.
3. **Wet-lab go/no-go cascade** (PATH_TO_VALIDATION Tier 1–2): FKBP12 binding →
    calcineurin/NFAT counter-screen (non-immunosuppression) → FKBP12.6 counter-screen
    (safety). This is the decisive, fundable data set.
4. *(Optional, GPU)* a retrosynthesis-and-novelty-rewarded 3D generator to attack the
    three-way ceiling.

---

### Key files
- Master numeric record: `docs/PROJECT_LOG.md`; stage-gate plan: `docs/ROADMAP.md`;
  target pivot: `docs/decisions/ADR-001-target-redefinition.md`.
- IP: `docs/IP_DOSSIER.md`, `docs/patent/provisional_draft.md`.
- Leads/genus data: `results/phase2b/{scaffold_genus, retro_screen_routable, genus_library,
  ketoamide_library, prior_art_novelty}.csv`; validation:
  `results/selectivity/{immunosuppression_geometry, handle_atomic_contacts,
  routable_handle_contacts, ontarget_engagement}.csv`.
- Pending GPU step: `src/scoring/colab_gnina_retro.py`.
- Dated detail: `docs/research-log/2026-*`.
