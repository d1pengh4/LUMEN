# PROVISIONAL PATENT APPLICATION — DRAFT

> **STATUS: attorney working draft, NOT a filing and NOT legal advice.** Prepared by the
> inventor's computational pipeline (LUMEN). All biological/affinity data herein are
> **in-silico predictions**; no compound has yet been synthesized or assayed. Synthesis
> and assay sections are **prophetic examples** (described, not yet performed), written in
> the conventional present tense. A patent attorney must (a) run a patent-literature
> prior-art / freedom-to-operate search (the scaffold is a common med-chem motif and may
> appear in unrelated-target patents — this determines whether composition-of-matter is
> available or the claims should center on method-of-use), and (b) set final claim scope.
> See "Attorney notes / gaps to close" at the end. Last updated: 2026-07-30.

---

## Title
Non-immunosuppressive FKBP12-binding N-(arylsulfonyl)-3-(arylmethoxy)piperidines and
methods of activating BMP signaling for the treatment of pulmonary arterial hypertension.

## Cross-reference to related applications
[none — original provisional]

## Field of the invention
Small-molecule ligands of the immunophilin FKBP12 (UniProt P62942) that engage the
bone-morphogenetic-protein (BMP) / BMPR2 signaling axis without recruiting calcineurin
(i.e., without immunosuppression), and their use in treating pulmonary arterial
hypertension (PAH) and related BMP-signaling-deficient disorders.

## Background
Loss of BMPR2 signaling drives PAH. Because most disease-associated BMPR2 variants are
loss-of-function (haploinsufficiency), the receptor is a poor direct drug target.
Tacrolimus (FK506) activates the same axis through a different node — FKBP12 — and has
shown BMP-axis activity, but FK506 is a potent immunosuppressant: its bound complex
recruits the phosphatase calcineurin (the FKBP12–FK506–calcineurin ternary complex, e.g.
PDB 1TCO), which is the basis of its immunosuppression and precludes chronic use in PAH.
The non-immunosuppressive FKBP12 ligand GPI-1046 (PDB 1F40) illustrates that FKBP12 can be
engaged without the calcineurin-recruiting effector surface. There is a need for FKBP12
ligands that retain BMP-axis engagement while (i) avoiding calcineurin recruitment
(non-immunosuppressive) and (ii) discriminating the closely related cardiac paralog
FKBP12.6 (P68106; 83% identical) for safety.

## Summary of the invention
Provided are compounds of Formula (I), pharmaceutical compositions thereof, and methods of
using them to activate BMP signaling and treat PAH.

**Formula (I):**

    Ar–S(=O)2–N(1)⟨piperidine ring⟩ , the piperidine bearing at its 3-position –O–CH2–Ar'

where:
- the ring is a 6-membered piperidine (nitrogen N1 sulfonylated; carbon C3 etherified);
- **Ar** is aryl or heteroaryl, optionally substituted with one or more of: halo (F, Cl),
  C1–C3 alkyl, C1–C3 alkoxy, cyano, trifluoromethyl;
- **Ar'** is phenyl, optionally substituted with one or more of: halo (F, Cl), C1–C3
  alkyl, cyano, trifluoromethyl;
- **the ether oxygen is at the 3-position (beta to N1)**; the 2-position (alpha) isomer,
  which forms a hydrolytically labile N,O-acetal (hemiaminal ether), is expressly excluded;

and pharmaceutically acceptable salts and single stereoisomers thereof.

**Preferred embodiments.** Ar' is 3,4-difluorophenyl (i.e., the ether is 3,4-difluoro-
benzyloxy). Ar is phenyl, 3,5-dichlorophenyl, a tolyl (2-, 3-, or 4-methylphenyl),
4-cyanophenyl, or 4-methoxyphenyl. The 3-position is of defined (R) configuration.

## Detailed description
The compounds of Formula (I) are designed to occupy the FK506-binding pocket of FKBP12
(the site occupied by FK506 in PDB 1FKF) while presenting a compact, non-protruding
substituent set that does not extend into the calcineurin-recruiting region engaged by the
FK506 effector arm, thereby engaging the BMP axis without immunosuppression. In silico,
representative compounds of Formula (I) project a smaller fraction of their atoms into the
calcineurin-contact zone (when superposed into the ternary-complex frame) than the
non-immunosuppressive reference GPI-1046, and far less than FK506 (Example 3). Selectivity
over FKBP12.6 is addressed structurally by contact to the FKBP12-specific residue Trp59
(which is Phe in FKBP12.6).

The azacycle is described above as piperidine; 5-membered (pyrrolidine) and 7-membered
(azepane) homologs are contemplated as alternative embodiments. Substituent lists are
illustrative and non-limiting.

## Biological rationale and utility
Compounds of Formula (I) bind FKBP12 and activate BMP/SMAD1/5 signaling in a
non-immunosuppressive manner, and are useful for treating PAH and other disorders of
deficient BMP signaling. Utility is supported by (i) the mechanistic rationale above, (ii)
in-silico affinity predictions (Example 2), and is to be confirmed by the assays of
Example 4 (prophetic).

---

## EXAMPLES

### Example 1 — Synthesis (prophetic)
Compounds of Formula (I) are prepared in one to two steps from commercially available
3-hydroxypiperidine, an aryl sulfonyl chloride, and an arylmethyl halide.

**Example 1a — Compound R3 (1 step).**
N-(phenylsulfonyl)-3-hydroxypiperidine is O-alkylated with 3,4-difluorobenzyl bromide
(NaH, DMF, 0 °C→rt) to give **(R)-1-(phenylsulfonyl)-3-[(3,4-difluorobenzyl)oxy]piperidine
(R3)**. SMILES: `O=S(=O)(c1ccccc1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1`.

**Example 1b — Compound R2 (2 steps).**
(i) 3-Hydroxypiperidine is sulfonylated with 3,5-dichlorobenzenesulfonyl chloride (base,
DCM) to give N-(3,5-dichlorophenylsulfonyl)-3-hydroxypiperidine. (ii) O-alkylation with
3,4-difluorobenzyl bromide (NaH, DMF) gives **(R)-1-(3,5-dichlorophenylsulfonyl)-3-[(3,4-
difluorobenzyl)oxy]piperidine (R2)**. SMILES:
`O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1`.

The two disconnections (N-sulfonylation; Williamson etherification) map onto the two
variable groups Ar and Ar', so the genus is combinatorially accessible from catalog aryl
sulfonyl chlorides and benzyl halides (Example 2 table).

### Example 2 — In-silico characterization (predicted)
Representative members were scored with a validated pipeline (GNINA CNN affinity ranker,
enrichment ROC-AUC 0.799; a domain-gated ligand-based potency model; developability
filters). Values are **predictions**, not measured.

| Cpd | Ar (sulfonyl) | Ar' (benzyl) | pred pchembl | QED | MW | novelty (Tanimoto to nearest known FKBP12 ligand) | route |
|-----|------|------|------|------|------|------|------|
| R2 | 3,5-diCl-phenyl | 3,4-diF | 6.38 | 0.69 | 436 | 0.33 | 2-step |
| R3 | phenyl | 3,4-diF | 6.24 | 0.81 | 367 | 0.38 | 1-step |
| — | 4-OMe-phenyl | 3,4-diF | 6.42 | 0.75 | 397 | 0.35 | 2-step |
| — | 4-Me-phenyl | 3,4-diF | 6.26 | 0.79 | 381 | — | 2-step |
| — | 4-CN-phenyl | 3,4-diF | 6.23 | 0.78 | 392 | 0.33 | 2-step |

Across a 12 (Ar) × 10 (Ar') enumeration of Formula (I), 104/120 members are developable and
within the model's applicability domain, of which 93 are novel (Tanimoto < 0.40 to any known
FKBP12 ligand), with predicted potency spanning pchembl 5.90–6.49 — indicating the claimed
genus is uniformly predicted-active rather than a few isolated points.

### Example 3 — Predicted non-immunosuppression (structural)
When docked into FKBP12 and superposed into the FKBP12–calcineurin ternary frame (PDB
1TCO), R2 projects ~0.33 of its heavy atoms into the calcineurin-contact zone, versus ~0.50
for the non-immunosuppressive reference GPI-1046 and ~0.68 for the immunosuppressant FK506
— predicting a non-immunosuppressive profile. (Structural prediction; to be confirmed by
Example 4b.)

### Example 4 — Biological assays (prophetic)
**4a. FKBP12 binding.** FK506-competition fluorescence-polarization and/or PPIase
(rotamase) inhibition; SPR/ITC for Kd. A compound of Formula (I) binds FKBP12 with
micromolar or better affinity.
**4b. Non-immunosuppression counter-screen.** Calcineurin phosphatase / NFAT-luciferase (or
T-cell IL-2) assay with compound + FKBP12; a compound of Formula (I) does not recruit
calcineurin / does not suppress NFAT signaling, in contrast to FK506.
**4c. FKBP12.6 selectivity counter-screen.** Repeat 4a on FKBP12.6; a compound of Formula
(I) binds FKBP12 in preference to FKBP12.6.
**4d. BMP-axis activation.** BMP/SMAD1/5 phosphorylation or BRE-luciferase reporter in
pulmonary-artery smooth-muscle cells (or C2C12); a compound of Formula (I) activates BMP
signaling without immunosuppression.

---

## Example claims (starting points for the attorney)
1. A compound of Formula (I) as defined above, or a pharmaceutically acceptable salt or
   single stereoisomer thereof.
2. The compound of claim 1 wherein Ar' is 3,4-difluorophenyl.
3. The compound of claim 2 wherein Ar is selected from phenyl, 3,5-dichlorophenyl,
   2-/3-/4-methylphenyl, 4-cyanophenyl, and 4-methoxyphenyl.
4. The compound of claim 1 which is R2 or R3 (as named in Example 1), or a salt thereof.
5. A pharmaceutical composition comprising a compound of any preceding claim and a
   pharmaceutically acceptable carrier.
6. A method of activating BMP signaling in a cell, comprising contacting the cell with a
   compound of any of claims 1–4. *(method-of-use — may be the stronger claim family; see
   attorney notes)*
7. A method of treating pulmonary arterial hypertension in a subject in need thereof,
   comprising administering an effective amount of a compound of any of claims 1–4.
8. The compound/method wherein the compound binds FKBP12 in preference to FKBP12.6 and does
   not recruit calcineurin.

## Abstract
N-(arylsulfonyl)-3-(arylmethoxy)piperidines that bind FKBP12 and activate BMP/BMPR2
signaling without recruiting calcineurin (non-immunosuppressive), with structural
selectivity handles toward FKBP12 over FKBP12.6, useful for treating pulmonary arterial
hypertension. Preferred compounds carry a 3,4-difluorobenzyloxy group and are accessible in
one to two steps from catalog materials.

---

## Attorney notes / gaps to close (NOT part of the specification)
- **Prior-art / FTO search (critical, not yet done):** only ChEMBL FKBP12 bioactivity was
  checked (0/725 known FKBP12 ligands contain the core). The N-arylsulfonyl-3-benzyloxy-
  piperidine scaffold is a generic med-chem motif and may appear in patents for other
  targets; that determines whether composition-of-matter (claims 1–5) is available or
  whether to lead with method-of-use (claims 6–8).
- **No reduction to practice:** all data are computational. Provisional locks priority; the
  12-month window should be used to obtain Example-4a/4b data (real binding +
  non-immunosuppression) before the non-provisional.
- **Predicted potency is modest (pchembl ~6.4, ~µM) and pocket is shallow** — set
  expectations on claim strength; consider claiming the method/use broadly.
- **Model-agreement** for the genus concentrates on the 3,4-difluorobenzyl-ether members;
  hence the preferred-embodiment framing.
- **Disclosure control:** do not publish the blog/manuscript or make the repo public before
  filing.
