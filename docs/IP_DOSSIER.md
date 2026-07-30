# LUMEN — IP dossier (composition-of-matter provisional prep)

Purpose: assemble, in one place, what a patent attorney needs to draft a
composition-of-matter provisional on the LUMEN lead series — the scaffold Markush, the
exemplars + their supporting data, and a prior-art/novelty position. Grounded in
`docs/PROJECT_LOG.md`; every number traces to a dated research log. Last updated:
2026-07-29.

> **Status of the molecules:** computational *hypotheses*. No compound here has been
> synthesized or assayed. Affinity evidence to date is the validated GNINA proxy + ML,
> not measured binding. This dossier is filing-preparation, not a claim of reduction to
> practice. File decisions and claim scope are the attorney's; this is the technical input.

---

## 1. The invention (one paragraph)
A genus of small molecules that bind the FKBP12 pocket to engage the BMP/BMPR2 signaling
axis (therapeutically relevant to pulmonary arterial hypertension) **without** the
immunosuppression that makes tacrolimus (FK506) unusable for PAH. FK506 activates the
BMP axis through FKBP12 but its effector arm recruits calcineurin (immunosuppression). The
LUMEN genus is designed to **fill only the FKBP12 pocket and avoid the calcineurin-
recruiting "40s loop"** — BMP-axis engagement without calcineurin recruitment — and to
exploit the two residues (Trp59, Ile90) that distinguish FKBP12 from its cardiac-safety
paralog FKBP12.6. Target rationale and the BMPR2→FKBP12 pivot: ADR-001.

## 2. Composition of matter — the Markush genus
Recurring, developable, catalog-routable, novel series identified across the generated
pool (`docs/research-log/2026-07-28-markush-genus.md`):

**Core:** an **N-(arylsulfonyl)piperidine bearing a 3-(arylmethoxy) group**
`Ar–SO2–N(piperidin-1-yl)`, C3 substituent `–O–CH2–Ar'`.

| position | variation explored in-silico |
|---|---|
| **Ar** (sulfonyl aryl) | phenyl; o/m/p-tolyl; 3,5-dichlorophenyl; 4-cyanophenyl |
| **Ar'** (ether benzyl aryl) | 3,4-difluorobenzyl (lead); other fluoro/halo patterns |
| **ether position** | **3- (beta): the claim** — stable + catalog-routable |
| *(exclude)* | 2- (alpha) isomer = N,O-acetal / hemiaminal ether → hydrolytically **labile** and un-routable; a designed-out liability, not a claim member |

**Lead exemplars (routable stable-ether sub-series):**
| tag | SMILES | ML pred_pchembl | binder_prob | QED | MW | SA | route |
|---|---|---|---|---|---|---|---|
| **R2** | `O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1` | 6.38 | 0.41 | 0.69 | 436 | 2.75 | 2-step ✓ |
| **R3** | `O=S(=O)(c1ccccc1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1` | 6.24 | 0.41 | 0.81 | 367 | 2.48 | 1-step ✓ |

Additional stable-ether members (tolyl / cyanophenyl variants) extend the exemplar set;
full table in `results/phase2b/scaffold_genus.csv`.

**Enabled exemplar library (breadth of enablement)** — `src/scoring/genus_enumerate.py`,
`results/phase2b/genus_library.csv`. The full 12 sulfonyl-aryl × 10 benzyl-aryl matrix
(120 members, all reachable by the same 2-step catalog route as R2/R3) was scored:
- **104 / 120 are developable + in-domain; 93 are novel (Tanimoto < 0.40).**
- **Predicted potency is stable across the whole genus (pred_pchembl 5.90–6.49, median
  6.25)** — i.e. this is a robust series, not two isolated points; the claimed R-group
  space is uniformly predicted-active. Good for Markush breadth.
- **Preferred embodiment:** model-agreement (binder_prob) is not uniform — it concentrates
  on the **3,4-difluorobenzyl ether** members (bp ~0.41, as in R2/R3), while most other
  benzyl variants have lower classifier agreement (matrix median bp 0.24). So claim the
  broad genus but designate the 3,4-difluorobenzyl-ether sub-series (and 3,5-diCl / 3-Cl /
  4-OMe sulfonyl) as preferred/lead embodiments.

*(A separate, chemically-distinct high-affinity lead set — L1–L3, novel proline-derived
bicyclic sulfonamide cores, GNINA 6.95–7.21, MD-stable — exists but needs custom synthesis;
see §5. Whether to claim it as a second genus is an attorney decision.)*

## 3. Novelty / prior-art position (`src/scoring/prior_art_check.py`)
Against the 725 known ChEMBL FKBP12 ligands (target CHEMBL1902):
- **0 / 725** known FKBP12 ligands contain the genus core (N-arylsulfonyl-3-(arylmethoxy)
  piperidine). The exact scaffold is **not prior art as an FKBP12 ligand.**
- Honest context: the *loose* N-arylsulfonyl-on-a-ring motif appears in 96/725 known
  ligands — arylsulfonamides are a known FKBP12 chemotype, so novelty rests on the
  specific 3-(arylmethoxy)piperidine arrangement, not on "a sulfonamide" per se.
- Nearest-known-neighbour ECFP4 Tanimoto: the routable exemplars are the **most novel**
  (R2 0.329, R3 0.377; all <0.40 "distinct scaffold"). Makeability and novelty converge.
- Not yet done (attorney/searcher scope): a full patent-literature (not just ChEMBL/
  bioactivity) freedom-to-operate and prior-art search.

## 4. Supporting data (computational, honestly scoped)
- **Affinity (validated ranker):** R2 **GNINA CNNaffinity 6.70** — above the known-active
  mean (6.34 ± 0.36) and below the 7.0 "strong" threshold; run calibrated by anchors
  (L1 7.04, aspirin 4.51). GNINA (enrichment ROC-AUC 0.799) is the adopted ranker; it
  scores R2 *higher* than the ML proxy (6.38). So R2 is a validated binder-level lead, not
  a >7.0 potent one — consistent with the shallow pocket. (`results/gnina/genus_gnina_scored.tsv`)
- **Pose stability (MD):** 1 ns explicit-solvent MD of R2 = ligand RMSD mean 2.90 / max
  4.30 Å — R2 stays in the pocket (does not dissociate) but holds its docked pose **less
  tightly** than the L1–L3 leads (max ≤ 2.9). An honest **marginal** result; a single 1 ns
  run carries real uncertainty. (`docs/research-log/2026-07-30-R2-MD.md`)
- **Selectivity (structural):** all routable exemplars contact Trp59's FKBP12-unique
  indole atoms (the atoms lost in FKBP12.6's Trp59→Phe); `routable_handle_contacts.csv`.
- **Non-immunosuppression (structural):** superposed into the 1TCO ternary frame, R2/R3
  reach *less* into the calcineurin-recruiting zone than the non-immunosuppressant
  benchmark GPI-1046 (R2 frac 0.33 vs GPI-1046 0.50 vs FK506 0.68);
  `immunosuppression_geometry.csv`. n=2 crystal anchors → plausibility argument.
- **Synthesizability:** AiZynthFinder catalog routes confirmed for the exemplars (R2
  2-step, R3 1-step); building blocks in §5.

## 5. Synthesis (exemplar routes)
AiZynthFinder catalog routes; all building blocks in the ZINC stock. Textbook chemistry
(N-sulfonylation + Williamson ether). Source: `results/synthesis/aizynth/r2r3_routes.json.gz`.

**R2 — 2 steps, 3 catalog building blocks (all in stock):**
1. N-sulfonylation: `O[C@@H]1CCCNC1` (3-hydroxypiperidine) + `O=S(=O)(O)c1cc(Cl)cc(Cl)c1`
   (3,5-dichlorobenzenesulfonyl) → N-(3,5-dichlorophenylsulfonyl)-3-hydroxypiperidine.
2. Williamson O-alkylation: + `Fc1ccc(CBr)cc1F` (3,4-difluorobenzyl bromide) → **R2**.

**R3 — 1 step, 2 catalog building blocks (all in stock):**
1. Williamson O-alkylation: `O=S(=O)(c1ccccc1)N1CCC[C@@H](O)C1`
   (N-(phenylsulfonyl)-3-hydroxypiperidine) + `Fc1ccc(CBr)cc1F` → **R3**.

Both derive from cheap 3-hydroxypiperidine; the genus R-groups (sulfonyl aryl, benzyl aryl)
map directly onto the two disconnections, so the exemplar table is combinatorially
accessible from catalog sulfonyl chlorides + benzyl halides — good for both CRO synthesis
and a broad, enabled Markush.

## 6. Methodology (potential method claim / trade-secret)
The pipeline itself is defensible and possibly separately protectable: a validated map of
which scorers work on this shallow apolar pocket (docking fails to rank affinity,
ROC-AUC 0.455; GNINA works, 0.799; ligand-ML cannot do selectivity, ρ≈0), selectivity-by-
avoidance design, and — the novel element this session — **retrosynthesis used as an
in-loop / screening reality check on ML potency**, which here exposed that the ML
classifier's high-confidence members were labile N,O-acetals (chemistry the model rewarded
but that cannot be made or would hydrolyze). Attorney to advise: method claim vs keep as
trade secret.

## 7. Risk register (from PATH_TO_VALIDATION §7, unchanged)
- No measured binding yet (computational proxies only).
- Selectivity magnitude vs FKBP12.6 unproven (only 2 conservative residues differ).
- Shallow pocket (druggability 0.517) → potency may be hard to push; genus pred caps ~6.4.
- The most makeable/novel members carry only the single Trp59 selectivity handle (the
  both-handle molecule R1 is non-genus, model-disagreed, and approaches calcineurin
  closely — a flagged, not-recommended, outlier).

## 8. Recommendation / sequencing
1. **File a provisional now** on the 3-(arylmethoxy)-N-(arylsulfonyl)piperidine genus
   (core + R-group table + R2/R3 exemplars + this novelty position) **before any public
   disclosure** — repo/blog stay private; the methodology paper is a disclosure and must
   wait. (Leads are currently undisclosed — confirmed.)
2. In parallel, run the pending **GNINA** validation; a member clearing CNNaffinity ~7.0
   strengthens the exemplar data (can be added within the provisional year).
3. Then the wet-lab go/no-go cascade (bind → calcineurin/NFAT counter-screen → FKBP12.6
   counter-screen): PATH_TO_VALIDATION §4. Tier-1/2 data converts the provisional into a
   fundable position.
