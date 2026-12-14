# What de novo design can and cannot deliver: an FKBP12 pipeline for pulmonary arterial hypertension

> **Status — 2026-12-14.** This revision integrates three design cycles and two
> benchmark corrections that postdate the 2026-09-15 draft. Headline changes: (i)
> the original enrichment-based validation of the GNINA affinity ranker
> (ROC-AUC 0.799) was found to be a property-imbalance artifact on
> property-matched controls (AUC 0.554, FAIL) and was replaced by a
> redesigned, measured-potency ranking benchmark that restores a smaller,
> bounded signal (Spearman ρ = 0.512, PASS); (ii) three independent generation
> cycles (the original BRICS/DiffSBDD-GA leads L1–L3; a retrosynthesis-in-the-loop
> screen yielding the routable Markush genus R2; and a GPU-scale
> pipecolamide/α-ketoamide campaign yielding the lead **D06**, the chemotype
> actually taken forward for patent filing) each reproduce the
> same affinity↔synthesizability↔MD-stability trade-off, strengthening the
> target-class generalization claim; (iii) a newly identified substituent vector
> (D06's pipecolamide C4 position) is, for the first time, shown to reach the
> second FKBP12-vs-FKBP12.6 selectivity handle (Ile90), stereospecifically and
> with orthogonal GNINA support, though this remains an open, MD-incomplete
> hypothesis. `full_project_passes = 0` throughout; the program's own
> pre-registered decision gate (`docs/ROADMAP.md`) routes a LIMITED/plateau
> outcome to exactly this kind of methodology paper. No wet-lab data exist for
> any compound reported here. A D06 provisional patent application was filed
> but, per the prior-art finding and decision in §3, will not be pursued; the
> manuscript and repository are published openly on that basis.

**Author:** Yulho Choi¹*
**Affiliation:** ¹Independent Researcher (Hwasan Middle School, Jeonbuk, South Korea)
**\*Correspondence:** eurochoic@gmail.com

*Preprint draft — LUMEN project. All quantitative results trace to the project record
(`docs/PROJECT_LOG.md`) and dated research logs; code and result tables are openly available
in the project repository (https://github.com/d1pengh4/LUMEN). Candidate molecules reported
here are computational hypotheses for experimental testing, not validated binders or drugs.
See §3 for the status of a D06 provisional patent application and the author's decision,
informed by a prior-art finding, not to pursue patent protection on any compound reported
here.*

---

## Abstract

**Background.** Reduced BMPR2 signaling drives pulmonary arterial hypertension (PAH), but
most disease *BMPR2* variants are loss-of-function, making the receptor a poor direct
target. FKBP12 — through which tacrolimus (FK506) activates BMP signaling — is a
mechanistically attractive alternative, provided FK506's calcineurin-mediated
immunosuppression is avoided.

**Results.** We built and repeatedly stress-tested a de novo design pipeline for FKBP12
pocket ligands sparing the calcineurin-recruiting "40s loop." Docking reproduces the
crystallographic pose (0.81 Å) but cannot rank affinity (ROC-AUC 0.455). A ligand-based ML
model ranks potency on a scaffold-excluded benchmark (ρ = 0.736, n = 140) but not
FKBP12-versus-paralog selectivity (ρ ≈ 0). A CNN rescorer (GNINA) was validated by
active/decoy enrichment (ROC-AUC 0.799) and adopted — but property-matched controls showed
this was substantially a molecular-weight confound (matched AUC 0.554, below gate); a
measured-potency redesign restores a real but weaker-than-RF signal (ρ = 0.512, CI
[0.373, 0.629]), used thereafter only as a cross-check. Across three independent generation
cycles the same tension recurs: the one replicated-MD-stable chemotype collides with older
FKBP-ligand patents and is not catalog-synthesizable, while every routable chemotype
(a Markush genus; an independent pipecolamide series, lead D06) is only MD-marginal, never
stable. FKBP12 and paralog FKBP12.6 differ at only two pocket residues (Trp59, Ile90); every
lead reaches Trp59, and a new substituent on D06's ring (C4) is — stereospecifically, with
GNINA support — the first to also reach Ile90, though its MD stability is not yet fully
measured. No compound has been synthesized or assayed.

**Contribution.** This work (i) demonstrates, with full before/after numbers on a real
campaign, the known but easily missed property-imbalance confound in active/decoy enrichment
benchmarks and the matched-control fix for it; (ii) shows the
affinity↔synthesizability↔stability trade-off recurring across three independent chemotypes,
not one run; and (iii) reports a stereospecific, falsifiable selectivity substitution with its
validation gaps stated, not smoothed over.

**Conclusions.** We present a reproducible pipeline, a self-corrected benchmark confound, a
replicated trade-off, and an open selectivity hypothesis — the honest negatives and the
self-correction, not the candidates alone, are the contribution.

**Keywords:** pulmonary arterial hypertension; FKBP12; BMPR2; de novo drug design;
molecular dynamics; retrosynthesis; selectivity; GNINA; benchmark confounding; honest
benchmarking.

---

## 1. Introduction

Pulmonary arterial hypertension (PAH) is a progressive vasculopathy in which reduced
BMPR2 signaling drives pulmonary vascular remodeling [1,2]. Approximately two-thirds of
heritable *BMPR2* variants are truncating and undergo nonsense-mediated decay, producing
haploinsufficiency rather than a druggable altered protein [3]; direct pocket-binding of
the mutant receptor is therefore ill-founded. The 2024 approval of sotatercept, an
activin-signaling ligand trap, established that rebalancing the BMP/TGF-β axis is
disease-modifying [4], but leaves room for orthogonal, orally available mechanisms.

Tacrolimus (FK506) activates BMP signaling and reverses experimental pulmonary
hypertension by binding FKBP12 and relieving its inhibition of BMP type-I receptors [5].
Mechanistically, FKBP12 acts as a constitutive repressor bound to the GS domain shared by
the type-I BMP/TGF-β receptors (ALK1, ALK2, ALK3); FK506 displaces it, permitting receptor
autophosphorylation and downstream SMAD1/5 (and MAPK/ID1) signaling. FK506 engages all
three ALK receptors, whereas rapamycin — which acts through a distinct FKBP12–mTOR
interaction rather than receptor displacement — engages this axis only via FKBP12 bound to
ALK2, a narrower and mechanistically distinct effect [5].

Its therapeutic use is precluded by immunosuppression: the FK506–FKBP12 complex recruits
calcineurin through an effector surface adjacent to the FKBP12 "40s loop." A precise point
matters here and is easy to over-simplify: FK506 activates BMP signaling through **both** a
calcineurin-dependent and a calcineurin-independent (FKBP12-displacement) arm [5], so
avoiding calcineurin is not a free benefit — a calcineurin-sparing ligand captures only the
displacement arm and may therefore deliver **partial** efficacy relative to FK506 itself.
This is an honest efficacy–toxicity trade-off, not a pure win, and we return to it as an
open risk in §3. The trade-off is de-risked, though not eliminated, by direct precedent:
GPI-1046, a non-immunosuppressive FKBP12 ligand from the neuroimmunophilin class, has been
reported to induce ALK3 transcription and BMP-responsive signaling to a comparable degree
independent of calcineurin modulation [6] — evidence that the displacement arm alone can be
sufficient, at least in the systems it was tested in. Non-immunosuppressive FKBP ligands are
therefore not a novel chemical concept (the neuroimmunophilin program dates to the late
1990s and included compounds that later had mixed clinical results and reports of
FKBP12-independent activity); what is novel here is the combination of this known design
principle with de novo generative design purpose-built for the PAH BMP-axis, multi-ALK
engagement, and FKBP12.6 selectivity — a narrower and more defensible claim than "first
FKBP12 ligand," and the one we make throughout.

This motivates a specific
design objective: **fill the FKBP12 FK506 pocket while avoiding the calcineurin-recruiting
40s loop (residues 32–45)**, and discriminate the 83%-identical paralog FKBP12.6 (FKBP1B).
The latter is not a generic selectivity nicety: FKBP12.6 physically tethers the cardiac
ryanodine receptor RyR2, and its displacement has been mechanistically linked to
arrhythmia and pulmonary-hypertension-related cardiac dysfunction, making FKBP12.6
cross-reactivity a specific safety liability to design against, not merely an
off-target-affinity concern. On the competitive landscape: sotatercept is an injectable
ligand trap; FK506 is the immunosuppressive mechanistic comparator; and at least one other
oral small-molecule BMP-axis enhancer with a distinct mechanism — an inhibitor of the
E3 ubiquitin ligase SMURF1, which normally targets BMP receptors and SMADs for degradation
— is already in PAH clinical trials (LTP001, ClinicalTrials.gov NCT05135000,
NCT05764265), underscoring that oral BMP-axis restoration is an active area of competing
mechanisms, not a hypothetical niche.

De novo generative design is often reported through its successes. Here we instead report
a fully documented, **repeatedly stress-tested** pipeline on FKBP12 — a shallow,
hydrophobic, low-druggability pocket with a near-identical paralog — because knowing which
computational instruments are trustworthy on such a target, and *catching when our own
validation of them is itself confounded*, is a transferable result in its own right. Our
contributions are (i) a reproducible generation-to-validation pipeline exercised across
three independent design cycles; (ii) an explicit capability map of docking, ligand-ML, CNN
rescoring, MD, retrosynthesis, and structural selectivity analysis on this target,
**including a documented instance of catching and correcting a property-imbalance confound
in our own affinity-ranking benchmark**; (iii) a target-class trade-off (affinity ↔
synthesizability ↔ MD stability) that we show is not an accident of one chemotype by
reproducing it across three independently generated chemical series; and (iv) a concrete,
falsifiable, not-yet-fully-validated selectivity-improving substitution hypothesis.

**Related work.** Two families of methods dominate directed molecular optimization:
policy-gradient reinforcement learning over a generative prior, exemplified by REINVENT
[20], and evolutionary search directly over molecular graphs, exemplified by graph-based
genetic algorithms (GB-GA) [21]. We adopt the latter (§2.3, §4.5) because it needs orders
of magnitude fewer reward evaluations to converge — a deliberate fit to a frugal,
GPU-constrained compute budget rather than a claim of general superiority. Our
developability filters follow established medicinal-chemistry heuristics — quantitative
drug-likeness (QED) [22], the Lipinski rule-of-five [23], and the Veber rules [24] — and
our fragment-recombination baseline and structural-alert screen use, respectively, the
BRICS fragmentation scheme [25] and PAINS filters [26], both applied on ECFP4/Morgan
fingerprints [27] via RDKit [28]. Unlike most generative-design case studies, which report
a single successful scoring/generation stack, we report the stack that *did not* work
(docking-score ranking, ligand-based selectivity, and — on closer inspection — our own
first affinity-ranking benchmark) alongside the one that did, in the belief that negative
capability results generalize better across targets than positive ones, and that showing a
benchmark being corrected is more useful to a reader than showing only the benchmark that
survived.

## 2. Results

### 2.1 Target, pocket, and the structural selectivity rule

After a premise correction (from BMPR2 to FKBP12; §4.1), we assembled a five-structure
reference set from the RCSB, each serving a distinct role: **1FKF** (FKBP12–FK506 [19]) defines
the drug pocket itself; **1B6C** (FKBP12–ALK5 GS-domain peptide) is the on-target proxy
interface, since no experimental FKBP12–ALK1/2/3 structure exists; **1TCO**
(FKBP12–FK506–calcineurin) is the off-target interface whose avoidance defines the
selectivity rule; **2PPN** is the apo structure (pocket geometry without a bound ligand);
and **1F40** (FKBP12–GPI-1046) is the non-immunosuppressive template precedent showing
that pocket occupancy without calcineurin recruitment is structurally achievable. Chain and
residue identities were verified against each PDB header before use.

With FK506 removed from 1FKF, fpocket identified the FK506 site as
the top pocket (druggability 0.517, volume 277 Å³, hydrophobicity 61.2, polar SASA ≈ 0;
pocket centroid 4.35 Å from native FK506) — a shallow, hydrophobic, moderately druggable
site. Interface mapping (BioPython, 5 Å) against the on-target proxy (1B6C; 22
residues, overlapping the pocket) and the off-target calcineurin complex (1TCO; 23
residues) showed the calcineurin interface uniquely uses the 40s-loop patch (Thr27, Asp32,
Lys34/35, Ser38, Arg40, Asn43, Lys44, Pro45), absent from the receptor interface. This
yields the design rule used throughout: **occupy the pocket, avoid the 40s loop.**

From ChEMBL (CHEMBL1902) we assembled 725 unique FKBP12 binders (821 activities, pChEMBL
3.1–11.0, median 6.71); the space skews macrocyclic (median MW 556), leaving 68 drug-like
anchors (MW ≤ 500, QED ≥ 0.5, pChEMBL ≥ 6) as fragment donors.

### 2.2 A capability map, including a confound we found and corrected (Table 1)

We benchmarked each scoring instrument before using it for candidate ranking — and, for
GNINA, benchmarked our own benchmark a second time after a routine audit raised a concern.

**Table 1. Validated capabilities and limits of the scoring stack.**

| Method | Task | Metric | Verdict |
|--------|------|--------|---------|
| smina docking | reproduce pose | FK506 redock RMSD **0.81 Å** | trustworthy (geometry) |
| smina docking | rank affinity | enrichment ROC-AUC **0.455** | **fails** (poses only) |
| RF/ECFP4 classifier | binder triage | scaffold-split ROC-AUC **0.993** | trustworthy (vs random) |
| RF/ECFP4 regressor | rank potency (in-sample scaffold-split) | ρ **0.748** (R² 0.56, n=68) | usable, domain-gated |
| RF/ECFP4 regressor | rank potency (independent, scaffold-excluded, measured-potency) | ρ **0.736** (n=140, 95% CI [0.623, 0.817]) | **confirmed** on a held-out benchmark |
| RF/ECFP4 | FKBP12 vs paralog selectivity | ρ ≈ **−0.01** | **fails** (not learnable) |
| GNINA CNNaffinity | active/decoy discrimination (original 60-control benchmark) | enrichment ROC-AUC **0.799** | **retracted** — see below |
| GNINA CNNaffinity | active/decoy discrimination (property-matched controls, benchmark-v2) | ROC-AUC **0.554** (95% CI [0.406, 0.699]) | **fails** vs the 0.70 gate |
| GNINA CNNaffinity | rank measured potency (benchmark-v3, 140 molecules) | Spearman ρ **0.512** (95% CI [0.373, 0.629]) | **adopted**, as a weaker, orthogonal cross-check |

Four conclusions are load-bearing, and each is worth unpacking mechanistically rather than
taken at face value.

**Why docking score fails here.** The redock control shows the *pose* is right (FK506, the
native high-affinity macrocycle, scores best at −10.3 kcal/mol and reproduces the
crystallographic geometry to 0.81 Å), so receptor preparation and the search itself are not
the problem. What fails is *ranking*: among the six most potent drug-like anchors, the
compound with the highest reported potency (pChEMBL 9.35) does **not** score best by Vina;
scores cluster tightly (−6.7 to −7.6 kcal/mol) regardless of measured affinity. On the
formal 20-active/40-decoy enrichment set this compresses to ROC-AUC 0.455 with negligible
early enrichment (EF@10% = 1.18, EF@20% = 1.07 — both close to the chance value of 1.0);
active and decoy mean scores are statistically indistinguishable (−7.28 vs. −7.33
kcal/mol). The mechanistic reading: FKBP12's pocket is shallow and almost entirely
hydrophobic (polar SASA ≈ 0), so the Vina/smina scoring function — which rewards
hydrophobic contact area — cannot distinguish a true binder from any other molecule that
merely fills the same greasy cavity. This is a target-class property (shallow apolar
pockets defeat contact-count scoring functions generically), not an implementation error,
which is why we report it rather than tune around it.

**Why the ligand-based ML model is a family detector, not an FKBP12-specific one, but does
genuinely rank potency.** The classifier and regressor were trained on 725 ChEMBL FKBP12
binders against 1,200 random drug-like ChEMBL decoys, with the 60-molecule enrichment set
held out entirely from training to prevent leakage. Scaffold-split cross-validation on the
68-anchor training pool is one useful number (ρ = 0.748), but a naive external-test
ROC-AUC of 1.000 on the same pool is misleadingly easy: a similarity audit showed the
enrichment actives sit at median Tanimoto 0.75 to the training positives versus 0.21 for
decoys, so that number mostly reflects "near-FKBP12 chemical space vs. random space," not
fine-grained discrimination. The decisive check is therefore an **independently assembled,
scaffold-excluded benchmark of 140 molecules with directly measured (Ki/Kd/IC50) potency**
(§2.2 Table 1, §4.4), built after the GNINA confound below was found, precisely to test
whether the ML regressor's apparent skill was itself an artifact: scaffold-excluded
cross-fit on this set gives ρ = 0.736 (95% CI [0.623, 0.817]), confirming the earlier number
was not an overfitting mirage. The same classifier scores known FKBP5 ligands at mean
P(binder) ≈ 0.79 (vs. 0.99 for FKBP12 actives and 0.02 for random molecules) and an
independent FKBP5 potency regressor is itself accurate (scaffold-CV ρ = 0.78) — yet the
*difference* between the two paralogs' predicted potency is unlearnable (ρ ≈ −0.01 for
FKBP12-vs-FKBP5 selectivity, ρ ≈ 0 for FKBP12-vs-FKBP12.6 in §2.9). Two individually good
regressors whose difference carries no signal is the operational definition of "not
ligand-ML-solvable" used throughout this paper. (A weaker, low-n FKBP4 regressor, ρ = 0.30
on 101 ligands, was also built as a secondary off-target check and is not load-bearing.)

**Why our first GNINA validation was wrong, and what replaced it.** GNINA CNNaffinity was
initially validated on the 60-molecule (20 active/40 decoy) enrichment set and adopted,
separating actives (6.34 ± 0.36) from decoys (5.80 ± 0.53) with ROC-AUC 0.799, gated by an
applicability-domain Tanimoto threshold ≥ 0.30 — this was the number used to justify
candidate generation through two full design cycles (§2.3–2.5). A later project-deep audit,
run as routine due diligence rather than in response to any specific failure, discovered a
confound: on the **same 60 controls**, a trivial molecular-weight-only classifier reaches
ROC-AUC 0.829, *higher* than GNINA — active/decoy median MW is 431.8 vs. 358.8 Da, i.e. the
original decoy set was not property-matched to the actives — a confound long documented in
the virtual-screening literature under "artificial enrichment" [29] and the reason property
matching is now standard decoy-set practice [30], which we had not initially followed. This
does not prove GNINA uses only MW, but it removes any license to read 0.799 as evidence of
affinity discrimination. We rebuilt the benchmark with 40 property-matched presumed decoys
following established matching practice [30] (all five descriptor balance gates passing:
MW-only AUC 0.505, max standardized mean difference 0.201) and reran GNINA: **AUC = 0.554
(95% CI [0.406, 0.699]), below the predeclared 0.70 gate — FAIL.** The
best oriented-descriptor baseline on the matched set is 0.544; GNINA's advantage over
descriptors (+0.010, paired-bootstrap 95% CI [−0.159, +0.149]) is not distinguishable from
zero. Active and decoy score ranges fully overlap (top decoy 7.42 > top active 7.27). We
treat this as removing, not merely weakening, the enrichment-based affinity-ranking claim;
it does not retroactively invalidate the MD or retrosynthesis results below (neither depends
on GNINA), but it means the GNINA-based ranking used to prioritize candidates in §2.3–2.5
rested, at the time, on a confounded number.

Rather than discard GNINA, we asked a different, more direct question: can it rank
**measured potency**, independent of any active/decoy split? We assembled a fresh,
pre-frozen benchmark of 140 molecules (20 reused verified actives + 120 new ChEMBL entries
stratified across five pChEMBL bins, Ki/Kd/IC50 assays only) and predeclared the gate
(Spearman ρ ≥ 0.30, lower 95% bootstrap CI > 0) before running it. Result: **ρ = 0.512
(n = 140, p = 1.0×10⁻¹⁰), 95% CI [0.373, 0.629] — PASS**, and GNINA beats every property
descriptor on this same set (MW 0.427, HBA 0.373, logP 0.361, HBD 0.353, rotatable-bond
count 0.109), which is the confound check the original benchmark lacked. On an identical
140-molecule comparison, however, the RF/ECFP4 regressor is **significantly stronger**
(ρ = 0.736 vs. 0.512; paired-bootstrap difference +0.224, 95% CI [0.100, 0.357]). We
therefore use GNINA from §2.5 onward as a weaker but orthogonal, structure-based
cross-check — it sees 3D pose and protein context the ligand-only RF model does not — never
as the primary ranker, and we flag every GNINA score computed under the earlier,
now-retracted enrichment framing accordingly. Unlike Vina/smina's hand-crafted contact
terms, GNINA's convolutional scoring function was trained end-to-end on 3D structural data,
which is presumably why it retains a real (if modest) potency-ranking signal even though its
active/decoy discrimination claim did not survive matched controls; selectivity, in any
case, was always addressed structurally and prospectively-experimentally, never by any
learned reward (§2.9).

### 2.3 Generation and goal-directed optimization: the first design cycle (L1–L3)

A BRICS baseline produced drug-like but low-diversity molecules (scaffold diversity 11%).
An early head-to-head pilot (N ≈ 50 per route, before the full gated batches) made the
exploitation-vs-exploration tension between the two routes concrete: BRICS candidates had
higher median logP (5.3 vs. 1.7) and larger median MW (450 vs. 296 Da) than DiffSBDD
candidates, and — most tellingly — 346 of the BRICS molecules fell inside the ligand-ML
scorer's applicability domain with binder\_prob ≥ 0.5, versus **zero** of the DiffSBDD
molecules. This is not evidence the DiffSBDD molecules do not bind; it is evidence that a
ligand-based scorer trained on known chemotypes is structurally blind to genuinely novel
ones, which is exactly why §2.2 restricts that scorer to in-domain candidates and why
structure-based tools (docking pose, then GNINA, then MD) carry the validation burden for
novel scaffolds. Structure-based screening of this pilot batch (41/49 successfully docked)
placed 16/41 at or better than known drug-like binders' typical range (≤ −7.0 kcal/mol) and
2/41 better than any known drug-like binder in our set (≤ −8.0), while explicitly *not*
treating this as validation, given docking score's known lack of ranking power (§2.2) —
only as a prioritization hint later confirmed or rejected by GNINA. As a rigor check on
that hint, we re-docked the four resulting TIER-1 candidates (novel, developable, and
dock ≤ −7 kcal/mol) at three additional random seeds: scores were stable (SD 0.02–0.48
kcal/mol across seeds) for three of four, but one candidate's initial best-seed score
(−8.54) proved seed-optimistic (true, seed-averaged ≈ −7.5) — establishing the practice,
used from then on, of reporting seed-averaged rather than best-single-seed docking scores.

Pocket-conditioned diffusion (DiffSBDD) at full scale produced diverse, novel scaffolds (scaffold
diversity 89%, novelty 0.18, PAINS 0%) but a best GNINA CNNaffinity of only 6.56. A second,
independent DiffSBDD batch (271 molecules, salvaged from a session that paused mid-run)
passed the same gate (diversity 91%, novelty 0.17, 24 developable, PAINS 3%) yet reached
only 6.35, with none ≥ 7.0 — confirming, rather than a single unlucky run, that brute-force
sampling plateaus at ≈ 6.5 regardless of batch and motivating directed optimization. (GNINA
values throughout §2.3–§2.5 predate the §2.2 correction; their *relative* orderings, which is
what directed the optimization, remain informative — see §2.2 for how to read the absolute
numbers.)

**A documented failure mode: seed dominance.** Our first optimization attempt seeded the
genetic-algorithm population with the drug-like ChEMBL anchors themselves (as a source of
"good" starting material) and maximized the potency regressor. The reported best score
(pred\_pchembl 8.39) never moved across 8 generations, and the top "optimized" molecules
had applicability-domain Tanimoto = 1.0 — i.e., they were verbatim training-set binders,
such as
`COC[C@H]1CN(Cc2ccccn2)C(=O)[C@@H]2CCC[C@H]1N2S(=O)(=O)c1cc(Cl)cc(Cl)c1`. The regressor was
simply recognizing molecules it had memorized during training; the GA had optimized
nothing. We record this as a general caution for ligand-based optimization loops: seeding
a population with training-set molecules under a training-set-derived reward is a latent
reward-hacking mode that a flat/high score alone will not reveal — only an
applicability-domain audit of the winners does. The fix used from then on: anchors serve
only as fragment **donors** during breeding, never as population seeds, and a hard novelty
box (0.30 ≤ AD Tanimoto ≤ 0.65) forbids near-duplicates of known binders from winning.

With that fix, round 1 of the genetic algorithm (8 generations, §4.5) raised the potency
proxy from 5.16 to 7.34 among genuinely novel molecules (AD Tanimoto 0.44–0.52), and GNINA
validation of the top 15 confirmed a real gain (best 7.06 vs. the 6.56 baseline; 7/15 above
6.56; 1 developable/novel candidate ≥ 7.0) — directed optimization beating brute-force
scaling, on the (then-trusted) validated ranker.

**A second, equally instructive failure: over-optimizing the proxy.** Because round 1's
gain (+0.5 GNINA) was well clear of our pre-registered safety-stop threshold (< 0.1 gain
over two rounds), we ran a round 2, reseeded from the round-1 winners. On the fast ML proxy
alone, round 2 looked like unambiguous further progress: the potency proxy rose again
(7.34 → 7.78), and — more suggestively — the binder-classifier and potency-regressor
**began to agree** (binder probability rose from ≈ 0.37 in round 1, itself flagged as a
yellow flag for over-optimistic extrapolation, to 0.50–0.65 in round 2, on molecules
sharing a recurring nitrile-diketopiperazine-sulfonamide motif). Every proxy-space signal
pointed toward a genuine improvement. GNINA validation of the round-2 top 15 said
otherwise: best CNNaffinity **6.64 — lower than round 1's 7.06**, not higher. The GA had
overfit to the fast regressor, drifting into a region the proxy rewards but the validated
tool does not — textbook reward-hacking, and a second concrete demonstration (after the
seed-dominance failure) that rising proxy-space metrics, even ones that look
mutually corroborating, are not evidence of real improvement without the validated check.
Our pre-registered safety-stop rule (stop if GNINA does not improve ≥ 0.1 over two rounds
and the STOP criterion is still unmet) triggered exactly as designed, and this round of
optimization halted with round 1's 7.06 candidate as the best validated result; round 2's
molecules were not carried forward.

Independently of round 2, we then applied a **higher-quality re-scoring pass**
(exhaustiveness 8 instead of 4, five poses instead of one — a resampling change, not a
threshold adjustment) to the existing round-1-era shortlist (the 7.06 candidate plus the
broader ≥ 6.56 group). More thorough conformational sampling alone raised the confirmed
best from 7.06 to 7.21 and moved the STOP-criterion count from 1/3 to 2/3 candidates ≥ 7.0.
Three developable, novel leads emerged (Table 2), all traceable to round-1-era
optimization plus this resampling step — none to round 2.

**Table 2. The three leads of the first design cycle (structures and properties).**

| Lead | SMILES | GNINA CNNaff.* | QED | MW | SA | AD Tanimoto | novel |
|------|--------|--------------|-----|----|----|-------------|-------|
| L1 | `C=C[C@H]1CN(c2cccc(NCC)c2)C(=O)[C@@H]2CCC[C@H]1N2S(=O)(=O)c1ccc(C)cc1` | 7.21 | 0.67 | 454 | 4.34 | 0.46 | yes |
| L2 | `CC(C)(C)C(=O)C(=O)N1CCCCC1N1CCCC1N1CCC[C@H]1CC(N)=O` | 7.04 | 0.72 | 392 | 4.05 | 0.38 | yes |
| L3 | `C=C[C@H]1CN(c2cccc(NCC)c2)C(=O)[C@@H]2CCC[C@H]1N2S(=O)(=O)c1cccc(C)c1` | 6.95 | 0.67 | 454 | 4.39 | 0.45 | yes |

\*Computed under the original enrichment-era GNINA regime (§2.2); treat as an orthogonal
structural ranking signal, not calibrated affinity. These three values also serve as the
historical reference points for the anchor-drift check in §2.9.

### 2.4 A parallel, synthesizability-first route: the Markush genus around R2

In parallel with the optimization above, we changed strategy: instead of maximizing
predicted potency and hoping for a synthesizable winner, we put real catalog-route
solvability (AiZynthFinder) directly in the selection loop. A retrosynthesis-in-the-loop
genetic algorithm was tried first and judged inconclusive (sampling bias spent the retro
budget on the highest-predicted, least-routable region); we replaced it with a direct batch
screen of 519 prior candidates → 179 developable/in-domain → parallel AiZynthFinder search.
**7/179 were catalog-routable**, with the best model-agreed hit (`R2`,
`O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](OCc2ccc(F)c(F)c2)C1`; predicted pChEMBL 6.38,
binder\_prob 0.41, QED 0.69, SA 2.75, novel Tanimoto 0.33) reachable in a **2-step** route —
the trade-off bends, though it does not vanish (the ML-predicted potency ceiling for any
routable hit stays well below the unroutable L1–L3 chemotype). Substructure search of the
179-molecule pool around R2 found a coherent 9-member series —
**N-(arylsulfonyl)-3-[(3,4-difluorobenzyl)oxy]-azacycle** — of which the 2 confirmed-routable,
chemically stable members (the apparent higher-binder-probability members turned out to be
labile N,O-acetals that deep retrosynthesis correctly rejected as unroutable, a case where
retrosynthesis and chemical-stability reasoning agreed and both overruled the ML model) were
drafted toward a provisional filing and prior-art-checked (§3) in mid-2026, but this series
was ultimately **not** the one filed; the patent-filed composition-of-matter asset is the D06
chemotype of §2.5.

GNINA rescoring (then under the enrichment-era regime) placed **R2 at CNNaffinity 6.70** —
about 1 SD above the known-active mean (6.34) and above its own ML proxy (6.38), but below
every strict ≥7.0 STOP-criterion hit, all of which remained unroutable. A subsequent
lead-optimization pass on R2 (rigidified sulfonamide analogs) produced a small Pareto front
rather than a single winner: **aryl\_CC** (GNINA 6.85, MD mean/max 2.66/3.72 Å — better than
R2 on both affinity and pose) and **R2-v2** (GNINA 6.28, QED 0.83, ligand-lipophilicity
efficiency 2.74 — the most drug-like member, but pose and affinity both slightly weaker),
confirming an affinity↔developability trade-off even within this single, already-routable
family. None of these routable candidates reaches the GNINA level of L1–L3; none needed
custom core synthesis. We return to this genus's MD behavior in §2.7.

### 2.5 An independent, larger-scale campaign narrows but does not close the trade-off (D06)

Wanting to know whether the trade-off above was specific to one generation/optimization run
or a property of the target, we ran an independent, GPU-scale campaign (two rounds, referred
to as cycle-3 and cycle-4) on a structurally distinct chemotype: an
α-ketoamide-functionalized pipecolamide series, retrosynthesis-screened for catalog
routability **from the outset** rather than as an afterthought. Cycle-3 scored 19 candidates
plus 10 historical references against a matched-control docking/GNINA gate (AUC 0.76875,
PASS *under the benchmark later shown in §2.2 to be confounded*); only one candidate cleared
the strict ≥7.0 threshold (`D90b`, CNNaffinity 7.10) but its route search returned
`not_found`. The four route-solved candidates all fell below 7.0, clustered around 6.6–6.8;
the best of these, **D06** (CNNaffinity 6.77, 4-step confirmed catalog route), became the
program's working lead for this chemotype and, subsequently, **the chemotype taken forward
for patent filing** (§3) — a Korean provisional covering a genus built around D06's core was
filed 2026-09-29. Cycle-4 (17 further candidates on the same
control gate, same 60 controls) reproduced the pattern exactly: 0/17 reached ≥7.0 (span
6.30–6.86), and the full 136-member enumerated design space was retrosynthesis-routable
with the affinity ceiling essentially unchanged — a third independent confirmation (after
L1–L3 and the Markush genus) that, within the compute and chemotype space explored, the
affinity↔synthesizability trade-off is a property of the target, not of any one run. A
further 102-member di-substituted library (cycle-5, varying the benzylamine cap) tested
whether a second substituent could raise potency further: it did not (predicted potency
capped at 5.53, no gain over the mono-substituted series' 5.68), and — relevant to §2.9 — it
also did not improve the Ile90 selectivity geometry, confirming both negative hypotheses in
one bounded, GPU-free cycle rather than motivating a new generation run.

Because benchmark-v2 (§2.2) later showed the cycle-3/4 control gate itself to be
property-confounded, we do not read D06's GNINA value (6.77) as calibrated affinity; its
practical standing rests instead on two things that do not depend on that gate: it is the
**tightest** (lowest-drift) candidate under the independent, replicated molecular-dynamics
check (§2.7), and it carries a **confirmed catalog route**, checked before, not after,
selection.

### 2.6 Replicated molecular dynamics orders the chemotypes consistently (Fig. 2)

For each lead we built the FKBP12–ligand complex (Amber ff14SB + GAFF-2.11 + TIP3P, 0.15 M
NaCl, ≈ 20,500 atoms) and ran explicit-solvent MD (OpenMM), tracking ligand heavy-atom RMSD
from the docked pose after Cα alignment. The first-cycle leads L1–L3 were each run once (1
ns): all three remained bound (mean/max RMSD: L1 1.15/1.70; L2 1.70/2.91; L3 1.05/1.60 Å),
separating genuine binding from lucky docking poses and motivating a stricter follow-up.

A later campaign replicated the protocol across **3 independent seeds** on a wider panel —
L1 (as a stability anchor), the Markush-genus candidate R2, the full D06-chemotype makeable
series (D06, De3, C4\_py\_5F\_3, C4\_py\_6Cl\_3, D04), and a deliberately weak
synthesizable-but-poorly-scoring control (S1, the best catalog-routable candidate from the
pool-wide synthesis screen in §2.8) — 24/24 planned runs eventually verified (one run was
recovered after an earlier audit found it missing; §4.6). This replicated protocol is a
substantially stronger check than a single 1-ns draw, and it recovers a sensible ordering
across the anchored controls (**Table 3**) — though, as we note below and revisit as a
limitation in §3, the STABLE/MARGINAL/FAIL thresholds themselves are set from two of these
same controls (L1, S1), so "recovers the expected ordering" is evidence of internal
consistency, not of validation fully independent of the data it is validating.

**Table 3. Replicated-MD pose stability (3-seed median max ligand RMSD) across chemotypes.**

| Chemotype | Role | Median max RMSD (Å) | Verdict |
|---|---|---:|---|
| L1 | first-cycle lead, unroutable core | 2.51 | **STABLE** |
| R2 (Markush genus) | routable, not the series filed | 3.29 | MARGINAL |
| D06 | routable, best of the pipecolamide series, patent-filed | 3.54 | MARGINAL (tightest of the series) |
| De3 | pipecolamide series | 3.88 | MARGINAL |
| C4\_py\_5F\_3 | pipecolamide series | 4.02 | MARGINAL |
| C4\_py\_6Cl\_3 | pipecolamide series | 4.05 | MARGINAL |
| D04 | pipecolamide series | 4.59 | **FAIL/DRIFT** (just past the 4.5 Å MARGINAL cutoff) |
| S1 (synthesizable-weak control) | deliberately weak anchor | 6.13 | **FAIL/DRIFT** |

No candidate from any routable chemotype reaches the STABLE tier that only the
unroutable-core L1 reaches; four of the five pipecolamide-series members cluster in the
MARGINAL band (D06 tightest), while D04 crosses into FAIL/DRIFT by a narrow margin (4.59 Å
vs. the 4.5 Å cutoff) and S1 fails outright (6.13 Å). Within the limits of the
threshold-circularity just noted, the protocol still separates three qualitatively different
outcomes (one stable anchor, a cluster of marginal routable candidates, two clear failures)
rather than collapsing everything into one tier, which is more structure than an
under-powered or arbitrarily-thresholded check would be expected to produce — we read the
MARGINAL verdict on D06 as a reasonable, not a merely optimistic, call on that basis, while
still flagging in §3 that an externally anchored RMSD convention would make this firmer.

### 2.7 Synthesizability and the affinity↔synthesizability↔stability trade-off, now shown target-class-general (Fig. 1)

Retrosynthetic analysis (AiZynthFinder; USPTO models, ZINC purchasable stock of 17.4 M
compounds) found **no complete purchasable route** for L1–L3, even under deep search: the
peripheral chemistry is routine (sulfonylation, amide coupling, reductive amination,
Suzuki; 4/5–5/6 precursors catalog), but the irreducible precursor is in every case the
**novel core scaffold** (a fused proline-derived diaza-bicyclic sulfonamide for L1/L3; an
oligo-pyrrolidine for L2). Screening all 37 GNINA-ranked candidates from that cycle, only
7/37 were fully solvable, and these cap at GNINA ≈ 6.34 (known-active level); the best
synthesizable candidate from that pool (`O=C(O)CCCCN(CCO)c1cccc(F)c1F`; GNINA 6.34, SA 2.28,
1-step) **failed replicated MD** (this is the S1 control in Table 3; median max RMSD 6.13
Å). No single molecule from the first design cycle was simultaneously high-affinity,
MD-stable, and synthesizable.

Stated quantitatively rather than only as a visual read of Fig. 1: across the pooled 37
screened candidates plus the three leads, R2, and D90b (n = 42), the Spearman correlation
between SA score and GNINA CNNaffinity is weak and not statistically significant (ρ = 0.235,
p = 0.13; within the 37-candidate pool alone, ρ = 0.118, p = 0.49). We report this plainly
rather than as a stronger result than it is: the trade-off is not a smooth, pool-wide inverse
correlation between affinity and synthesizability. It is instead a separation at the
extremes — the highest-GNINA molecules cluster at high SA (novel, unroutable cores) while the
routable members cap well below the ≥7.0 STOP threshold — which Fig. 1's empty desirable
region, and the routability-by-affinity pattern reported throughout §2.3–§2.5 (synthesizable
hits capping at GNINA ≈ 6.34–6.77 in every cycle), capture more accurately than a single
pooled correlation coefficient would.

The two subsequent, independently generated chemotypes (§2.4, §2.5) were explicitly built
to attack this trade-off by selecting for routability from the start, and both *did* produce
catalog-routable, MD-non-failing (MARGINAL) candidates — a genuine, partial success relative
to the first cycle's all-or-nothing split. But neither reaches the STABLE tier that only the
unroutable L1 reaches, and neither clears a confidently-calibrated affinity bar (D06's 6.77
and R2's 6.70 both predate, or are not re-validated by, the corrected GNINA benchmark of
§2.2). The honest summary, now resting on three independent chemotype families rather than
one: **synthesizability, replicated-MD stability, and a validated affinity signal have never
simultaneously co-occurred in this project**, which is consistent with — though does not
prove — a target-class-level property (the same shallow, low-druggability pocket that defeats
docking-score ranking in §2.2 may simply not support a chemotype that is both catalog-simple
and tightly bound). A genetic algorithm constrained to synthesizable-easy chemistry (SA ≤
3.5) reached predicted potency 7.09, yet retrosynthesis solved only 1/10 of its top
candidates and the one solvable molecule had disagreeing potency/binder models — SA score
remains, as found throughout, a weak surrogate for a real catalog route.

### 2.8 Selectivity feasibility: from Trp59-only to a stereospecific Ile90 handle (Fig. 3, Fig. 4)

Aligning FKBP12 (UniProt P62942) and FKBP12.6 (P68106; both 108 aa) shows 83.3% identity
(18 differences). Only **two of ~13 pocket-lining residues differ, both conservatively:
Trp59→Phe and Ile90→Val** (FKBP12.6 is smaller and less aromatic at each). This explains
the ligand-ML selectivity failure (§2.2) — there is almost no chemical difference to learn
— and simultaneously localizes the selectivity handle.

**Trp59 is reached by every chemotype we tested; Ile90 was not, for a long time.** Atomic-
resolution contact mapping (4.5 Å cutoff) on L1–L3 showed all three contact Trp59's unique
indole ring (3.4–3.9 Å, 3 contacts each) but **none** contact Ile90-CD1 (4.6–5.8 Å, 0
contacts) — correcting an earlier, coarser residue-level pass that had over-claimed
"L2/L3 contact both handles." The Markush-genus candidates and the full D06-chemotype
series reproduced the same pattern (Trp59 contacted, Ile90-CD1 at 4.5–5.0 Å, 0 contacts),
and the cycle-5 di-cap library (§2.5) was explicitly built to test whether a second
substituent on the benzylamine cap could close the Ile90 gap — it could not (all six docked
di-cap analogs stayed at 4.5–5.0 Å from Ile90-CD1), because every substituent tried so far
varied the aryl cap, the part of the molecule structurally furthest from Ile90, not the part
closest to it.

**A newly identified vector reaches Ile90, stereospecifically.** Mapping D06's own docked-
pose atoms (rather than only its cap) against the Ile90-CD1 position found that the
pipecolamide ring's **C4 carbon** — two bonds from both the ring nitrogen and the C2
stereocenter, and never substituted by any prior design cycle — sits only 4.57–4.58 Å from
Ile90-CD1, just outside the 4.5 Å contact cutoff. Of six C4-substituted analogs screened by
local docking, only a C4-methyl closed this gap (3.77 Å, 1 contact); re-docking with
explicit stereochemistry at three seeds resolved this into a clean, stereospecific signal
(Fig. 4): **the (S)-C4-methyl epimer contacts Ile90-CD1 in 3/3 seeds (3.73–3.80 Å)**, while
the (R)-epimer does not in any (5.25–5.30 Å, 0/3) — the control (unsubstituted D06)
reproduces to within 0.01 Å across seeds, confirming the local docking protocol is
deterministic enough for this comparison, so the R/S divergence is a real stereochemical
effect, not seed noise. A wider scan of C4 substituents (Et, iPr, CH2F, CF3, vinyl, cPr, all
explicit S-configured) found methyl was not even optimal: ethyl, isopropyl, fluoromethyl,
vinyl and cyclopropyl all reach Ile90-CD1 with *more* contacts (2–3 vs. methyl's 1) and
better smina scores; only CF3 lost the contact (too electron-poor/differently shaped).
Cyclopropyl gives the best geometry (3 contacts) but AiZynthFinder returns `not_found` for
it; ethyl retains D06's own 4-step route with no added synthetic cost while improving the
contact count to 2, making it the most balanced single candidate on routability-plus-geometry
grounds — though, as detailed below, not on the orthogonal-affinity check.

This is the first candidate structure in the project's history to geometrically address
both FKBP12-vs-FKBP12.6 handles simultaneously, and we report the full, layered evidence
honestly rather than stopping at the encouraging docking result. **AiZynthFinder confirms
the C4-methyl analog (D06\_4MeS) is still catalog-routable (5 steps, one more than D06's 4)
and D06\_4EtS remains at D06's own 4 steps.** GNINA rescoring (3 seeds; still under the
orthogonal-cross-check interpretation of §2.2, not calibrated affinity) gives D06\_4MeS a
**consistent uplift over D06\_ctrl in all 3 seeds** (median 7.20 vs. 6.77, +0.43) and over
the non-contacting (R)-epimer in all 3 seeds (median 7.10, +0.10 to +0.34, narrowing with
seed) — an orthogonal signal, blind to the docking-based Ile90 geometry, agreeing with the
stereospecific hypothesis. A follow-up GNINA run on D06\_4EtS initially looked stronger on a
single seed (7.29 vs. methyl's 7.07) but, once replicated to 3 seeds, resolved the other way
(**D06\_4MeS median 7.20 > D06\_4EtS median 6.93**): the two candidates present a genuine,
unresolved trade-off rather than a clear winner — D06\_4MeS has the stronger, more
consistent GNINA signal; D06\_4EtS has the better local-docking Ile90 geometry (2 contacts
vs. 1) and the shorter route (4 steps vs. 5). A shared reference anchor
(`CC(C)(C)C(=O)C(=O)N1CCCCC1N1CCCC1N1CCC[C@H]1CC(N)=O`, i.e. **L2**, historical CNNaffinity
7.04 — see §2.3 Table 2) was included in both runs to check cross-environment comparability
and consistently scored 6.54–6.92 (median ≈ 6.7–6.7), a reproducible ≈0.3-unit drift from
its historical value, attributable to an unpinned RDKit version on the ad-hoc virtual
machine rather than a one-off error; absolute scores from this sub-analysis are therefore
not comparable to the historical ≥7.0 currency (already an uncalibrated number per §2.2),
though the within-run orderings reported above are self-consistent and interpretable.

**MD pose-stability for these two analogs is incomplete, and we report that incompleteness
rather than filling it in.** D06\_4MeS reached the MARGINAL tier in 2 of 3 planned seeds
(4.42, 3.84 Å max RMSD — the same tier as D06 itself, no regression); the third replicate
was not obtained after two repeated cloud-session connection failures, an infrastructure
limitation, not a scientific result. D06\_4EtS's MD run was attempted on the same cloud
session used for its GNINA scoring but stalled for roughly an hour with no recoverable
result; **D06\_4EtS's pose stability is presently unknown.** Contact ≠ a favorable ΔΔG —
that requires relative free-energy perturbation (FEP) or experiment — and even the
docking-level contact finding, while stereospecific and GNINA-corroborated, has not cleared
the same replicated-MD bar that the rest of the makeable series has. We flag D06\_4MeS as the
better-evidenced of the two Ile90-reaching analogs (stronger, more consistent GNINA signal,
2/3 MD replicates obtained) while noting D06\_4EtS remains of interest on geometry and route
grounds pending its own MD data. Neither changes the program's LIMITED/plateau status or
the decisive need for wet-lab FKBP12 binding, calcineurin, and FKBP12.6 counter-screen data.

### 2.9 End-to-end validation: no single candidate wins on every axis (Table 4)

Table 4 makes explicit that, across the whole project, affinity signal, replicated-MD
stability, catalog synthesizability, and dual-selectivity-handle engagement have never
co-occurred in one molecule — each chemotype wins on some axes and not others.

**Table 4. Per-axis validation summary, best candidate per chemotype.**

| Chemotype | Orthogonal affinity signal* | Replicated-MD verdict | Catalog route | Trp59 | Ile90 |
|---|---|---|---|---|---|
| L1 (first cycle) | 7.21 | STABLE (2.51 Å) | not solved (novel core) | yes | no |
| L2 (first cycle) | 7.04 | not replicated (1 ns only: 2.91 Å) | not solved (novel core) | yes | yes (coarse pass only; not reproduced at atomic resolution) |
| L3 (first cycle) | 6.95 | not replicated (1 ns only: 1.60 Å) | not solved (novel core) | yes | no |
| R2 (Markush genus, not filed) | 6.70 | MARGINAL (3.29 Å) | **solved, 2 steps** | yes | no |
| D06 (pipecolamide series, patent-filed) | 6.77 | MARGINAL (3.54 Å, tightest) | **solved, 4 steps** | yes | no |
| D06\_4MeS (new, this revision) | 7.20 (uplift over D06) | MARGINAL, 2/3 seeds (3.84–4.42 Å) | **solved, 5 steps** | yes | **yes (stereospecific, 3/3 seeds)** |
| D06\_4EtS (new, this revision) | 6.93 (uplift over D06) | **not obtained** (infra failure) | **solved, 4 steps** | yes | **yes (2 contacts, 1/1 seed)** |

\*GNINA CNNaffinity; read as an orthogonal structure-based ranking signal (§2.2), not
calibrated affinity, for every row.

### 2.10 Pipeline scale: three cycles, one recurring trade-off (Table 5)

Table 5 gives the scale of every stage across all three generation cycles, to make explicit
how much winnowing, and how much independent re-derivation of the same trade-off, underlies
the honest shortlist above.

**Table 5. Generation-to-lead funnel, all cycles.**

| Stage | Input → output | Key metric |
|---|---|---|
| ChEMBL curation | 821 activities → 725 unique ligands → 68 drug-like anchors | pChEMBL median 6.71 |
| **Cycle 1 — BRICS + DiffSBDD + GA** | | |
| Route A (BRICS, CPU) | 400 novel drug-like candidates | scaffold diversity 11% |
| Route B batch 1 (DiffSBDD) | 272 generated → 37 GNINA-scored | diversity 89%, best 6.56 |
| Route B batch 2 (scale-up) | 271 generated (salvaged mid-run) → 24 scored | diversity 91%, best 6.35 |
| GA round 1 (post seed-dominance fix) | 8 generations → top 15 validated | best 7.06 (1/3 ≥ 7.0) |
| GA round 2 (reseeded; proxy rose but validated score fell) | 8 generations → top 15 validated | best 6.64 → safety-stop, discarded |
| HQ rescore (deeper sampling, round-1-era shortlist) | top 10 re-ranked | best 7.21 (2/3 ≥ 7.0) → **L1–L3** |
| **Cycle 1 — validation** | | |
| Original MD (1 ns, single seed) | 3 leads | 3/3 bound, none yet replicated |
| Retrosynthesis (leads + 37-candidate pool) | 0/3 leads solved; 7/37 pool solved (capped 6.34) | affinity↔synth trade-off, first evidence |
| **Cycle 2 — synthesizability-first (Markush genus)** | | |
| Retro-in-loop GA | inconclusive (sampling bias) | 0 routable found this way |
| Batch retro screen | 519 pooled → 179 developable → AiZynthFinder | 7/179 routable |
| Genus substructure search | 9-member series around R2 | 2/9 confirmed-routable, stable ethers |
| Lead optimization (aryl\_CC, R2-v2) | 2 analogs | Pareto front, best 6.85 |
| **Cycle 3/4 — GPU-scale pipecolamide/α-ketoamide** | | |
| Cycle-3 GNINA + retro | 19 candidates + 10 historical refs | 1/19 ≥7.0 (unroutable); best routed 6.77 (**D06**) |
| Cycle-4 GNINA + retro | 17 further candidates | 0/17 ≥7.0; 17/17 routable; ceiling unchanged |
| Cycle-5 (di-cap library) | 102 enumerated, 6 docked | no potency gain (5.53 vs 5.68); Ile90 still 0 contacts |
| **Replicated validation (all cycles)** | | |
| Replicated MD (3 seeds) | L1, R2, D06-series (5), S1 control | correct STABLE<MARGINAL<FAIL ordering recovered |
| Benchmark-v2 (property-matched controls) | 60 molecules | GNINA enrichment AUC 0.554, retracts the 0.799 claim |
| Benchmark-v3 (measured-potency ranking) | 140 molecules | GNINA ρ 0.512 PASS (weaker than RF 0.736) |
| **Ile90 selectivity extension (D06 only)** | | |
| C4-substituent scan | 6 initial + 6 wider-scan analogs | D06\_4MeS, D06\_4EtS reach Ile90 stereospecifically |
| **Final honest shortlist** | **D06, D06\_4MeS, D06\_4EtS (synthesizable, MARGINAL); L1 (stable, unroutable)** | none simultaneously affinity-ranked, stable, routable, and dual-handle |

## 3. Discussion

On a shallow hydrophobic pocket with a near-identical paralog, two workhorse methods fail
in instructive ways — docking-*score* ranking (ROC 0.455) and ligand-based selectivity
prediction (ρ ≈ 0) — and a third method we trusted on first validation (GNINA active/decoy
enrichment, ROC 0.799) turned out to be measuring a property confound rather than affinity,
a failure we only caught by deliberately rebuilding our own benchmark with matched controls.
What remains effective is a layered strategy — a redesigned, confound-checked potency-ranking
signal, explicit-solvent MD replicated across seeds for pose reality, and structural analysis
for selectivity — which together still yield a defensible, testable shortlist, though not a
simultaneously-winning one. We argue that publishing this capability map, including both the
target-class failures and the correction of our own validation, is more useful to the field
than another success-only generative case study, because the failures (and the confound) are
properties of the method/benchmark combination, not accidents specific to this project.

**Why this generalizes beyond FKBP12.** The docking and ligand-ML failures are not
idiosyncrasies of this protein; they are predictable consequences of two structural
properties that recur across many drug targets. A shallow, near-apolar pocket (druggability
0.517, polar SASA ≈ 0) will defeat any scoring function whose terms are dominated by
hydrophobic contact area, independent of the specific protein — the same failure mode is
expected on other shallow immunophilin-, chaperone-, or protein–protein-interaction pockets.
Likewise, a near-identical paralog (83% sequence identity, differing at only 2 of ~13 pocket
residues) will defeat any ligand-based classifier or regressor trained on whole-molecule
fingerprints, because the training signal simply does not encode a 2-residue structural
difference — this generalizes to any target with a close paralog family (kinases, other
immunophilins, ion channel subtypes). The GNINA confound is a known failure mode, not a new
one — it is the same property-bias/"artificial enrichment" problem documented since Verdonk et
al. [29] and the reason DUD-E-style property-matched decoy construction [30] exists — but it
generalizes beyond its textbook statement: **any active/decoy enrichment benchmark assembled
by convenience (reused actives, randomly drawn decoys), including ones built well after that
practice became standard, risks the same confound if the matching step is skipped**, as ours
initially was. The fix — explicitly matching decoys on MW/logP/HBA/HBD/rotatable bonds before
computing enrichment, and separately validating against directly measured potency rather than
only an active/decoy label — is a generic prescription, not specific to GNINA or to this
pocket; what this case study adds to the known problem is a concrete before/after demonstration
of its practical cost (two design cycles run on a confounded signal) and of the fix's
subsequent limits (the corrected signal is real but weaker than the ligand-based ranker). The
actionable
takeaway for practitioners on structurally similar targets is therefore threefold:
benchmark docking-score ranking and ligand-ML selectivity before trusting either; property-match
any active/decoy benchmark before reporting enrichment; and prefer a measured-potency ranking
test over an active/decoy discrimination test when both are available, since the latter is
more easily confounded by generic molecular properties that correlate loosely with being a
"drug-like" active in the first place.

Three trade-offs structure the medicinal-chemistry outlook, and we now have evidence that
the first is a target-class property rather than a first-cycle accident. **Affinity ↔
synthesizability ↔ MD stability** (Fig. 1): across three independently generated chemotype
families, the single chemotype that is replicated-MD-stable (L1) is not catalog-synthesizable
and its core collides with prior patents (below); every chemotype selected for routability
from the outset (the Markush genus, the D06 pipecolamide series) reaches only the MARGINAL MD
tier, never STABLE. Directed optimization and a synthesizability-first redesign both narrowed
this tension but did not eliminate it in either direction, and a methodological point
recurs across all three cycles: SA score is not a reliable proxy for retrosynthetic
solvability — retrosynthesis must be the in-loop objective, as it was from cycle 2 onward.
Second, **potency ↔ selectivity feasibility**: the same near-identical pocket that defeats
ligand-ML selectivity also implies a narrow selectivity window, yet it is a *specific* one —
the Trp59 indole and the Ile90 methyl, present in FKBP12 but not FKBP12.6. Every chemotype we
tested reaches Trp59; only the newly identified pipecolamide-C4 vector on D06 reaches Ile90,
and only stereospecifically, in one of two epimers. Selectivity thus remains a falsifiable
design objective, now with a concrete, GNINA-corroborated lever, rather than an assumption.
Third, and new to this revision, a **validation-completeness ↔ discovery-recency** trade-off:
the most mechanistically interesting candidates (D06\_4MeS, D06\_4EtS) are also the least
fully validated (2/3 and 0/3 replicated MD seeds obtained respectively) simply because they
were found most recently — we report them with that asymmetry stated plainly rather than
waiting for complete data to mention them at all, which we judge to be the more useful and
more honest choice for a methodology paper whose purpose is to show the real, in-progress
state of the pipeline.

**Limitations.** GNINA CNNaffinity, even after correction, is a validated-but-modest proxy
(ρ = 0.512, weaker than the ligand-based RF ranker, not measured binding); the RF ranker
itself, while the stronger of the two, cannot see 3D structure and is blind to genuinely
novel scaffolds outside its applicability domain (§2.3); MD is a 1-ns, replicated-but-still-
short stability screen, not a free-energy calculation, and the two most recent candidates
have incomplete replicate counts; the on-target interface is modeled by an ALK5 proxy; and
neither relative FEP for the FKBP12/FKBP12.6 window nor any wet-lab binding, immunosuppression,
or efficacy assay has been performed on any compound in this program. Two further limitations
are specific to our own validation choices rather than to the pipeline's targets. First, the
STABLE/MARGINAL/FAIL MD tiers (§4.6) are bounded by the same two anchor molecules (L1, S1)
used to confirm the tiering recovers a sensible ordering — the thresholds are not independent
of the data used to validate them, and an external RMSD convention from the literature would
strengthen this. Second, benchmark-v3 (§2.2, §4.4) pools Ki, Kd, and IC50 values via ChEMBL's
pChEMBL normalization without correcting for the known lack of direct comparability across
assay types, which likely adds noise (and so, if anything, understates) the reported ρ = 0.512
rather than inflating it, but was not separately quantified. Every candidate is a hypothesis
for experimental testing, not a validated finding.

**Experimental validation roadmap.** We propose a staged, go/no-go cascade rather than a
single confirmatory assay, because the value of the program hinges on more than potency
alone. *Tier 1* (FK506-competition fluorescence polarization and/or PPIase/rotamase
inhibition, SPR or ITC for K_d) asks the minimal question — does the molecule bind FKBP12
at all — and is the gate for everything downstream. *Tier 2*, the decisive tier, runs two
counter-screens in parallel: a calcineurin-phosphatase/NFAT-luciferase (or IL-2) assay
testing the central design hypothesis that avoiding the 40s loop avoids calcineurin
recruitment, and an FKBP12.6 binding counter-screen testing the Trp59/Ile90 selectivity
hypothesis directly. *Tier 3* (BMP/SMAD1/5 phosphorylation or a BRE-luciferase reporter in
pulmonary-artery smooth-muscle or C2C12 cells) asks whether the mechanism is functional, not
merely structural. *Tier 4* (ADMET/PK, then rodent PAH models) is downstream of a positive
Tier 1–3 result. Given §2.4–2.9, we now prioritize **D06** for first synthesis — it is the
tightest candidate under replicated MD among every routable chemotype tested, has a
confirmed 4-step route, and is the parent of the Ile90-reaching analogs — followed by
**D06\_4MeS** as the selectivity-hypothesis test case (one extra synthetic step, stereospecific
Ile90 contact, 2/3 replicated MD seeds obtained), keeping the independently routable **R2**
genus as an unpatented comparator, and **L1** as the affinity/stability ceiling
reference despite its synthesis and prior-art problems. This ordering deliberately weights
synthesizability and selectivity evidence over the (now-understood-to-be-modest) affinity
signal, since selectivity, not raw potency, is this program's differentiator from FK506
itself. Order-of-magnitude estimates for synthesis and the Tier 1–2 cascade on two to three
leads remain in the low tens of thousands of USD over several months — modest relative to
the decisiveness of the resulting data, which either supports or falsifies the core
non-immunosuppressive-selectivity hypothesis before any further computational or synthetic
investment.

**Risks and open uncertainties, stated plainly.** Beyond the proxy-vs-measurement caveats
above, five risks are specific to this program and are not resolved by more computation. (i)
The magnitude of the FKBP12/FKBP12.6 selectivity window is unknown — only two conservative
pocket residues differ, so the achievable window could be narrow even if the sign is
favorable; relative FEP could narrow this uncertainty computationally but is itself
resource-gated, and the assay (Tier 2) is the more decisive test. (ii) No compound in this
program has yet been synthesized or measured; every number reported here is a validated
*proxy* — and this program has now twice found that a proxy's own validation can itself be
confounded, which argues for humility about proxies we have not yet re-examined, not only
the ones we have. (iii) The leads' novel cores (L1–L3) are not solved by automated
retrosynthesis, which is a cost-and-schedule risk for a synthesis campaign on those specific
candidates, not evidence the cores are unmakeable; this risk does not apply to D06 or the
Markush genus, both of which have confirmed catalog routes, which is precisely why they are
now the prioritized candidates. (iv) The pocket's low druggability score (0.517) caps how
much potency this chemotype class can plausibly deliver; if Tier 1 shows only weak binding
for any candidate, the honest conclusion is a pocket-class limitation, not a failure of the
design method. (v) The two newest candidates (D06\_4MeS, D06\_4EtS) carry materially less
replicated evidence than the rest of the shortlist (§2.9) purely because of their recency and
repeated cloud-infrastructure failures during this evaluation; we would not promote either
past Tier 1 without first completing their outstanding MD replicates.

**A note on intellectual property.** All candidates are novel relative to the curated ChEMBL
FKBP12 ligand set used for training and generation (Tanimoto < 0.4), which is the narrow sense
in which "novel" is used throughout — necessary but not sufficient for patentability.
Preliminary keyword-level patent searches (Google Patents/USPTO, not structure-based
professional freedom-to-operate searches; full documentation in
`docs/patent/prior_art_preliminary.md` and `..._D06.md`) found two concerns. First, **L1 and
L3** (§2.3) share a core matching a chemotype Guilford Pharmaceuticals patented in the 1990s
(US 5,721,256; CA 2,446,795A1) and a related FKBP51/52 family as recently as 2016–2017 (EP
3,097,103 B1); L2 returned no comparable hit, which is an absence of evidence, not evidence of
absence. Second, and more consequentially: the composition-of-matter series actually taken
forward for filing was the **D06** pipecolamide/α-ketoamide chemotype of §2.5, not the R2
genus of §2.4 (R2 was prior-art-checked and drafted toward filing in mid-2026 but ultimately
not submitted). The D06 provisional (Korean filing, 2026-09-29) was itself filed *without* a
prior-art search of its own core. Run after the fact for this manuscript, that search found
the pipecolamide/α-ketoamide pharmacophore to be one of the field's oldest, most thoroughly
patented FKBP-ligand motifs — GPI-1046 itself (§1) is a close relative — with two 1996–1997
patent families (Guilford's "Heterocyclic esters and amides," WO1998013355; a "rotamase
enzyme activity inhibitors" family, US 5,786,378 and siblings) claiming essentially the same
ring/acyl chemistry under both ester and amide linkers, differing mainly in the specific
substituents exemplified. These families are very likely expired (filed 1996–1997), which
bears on freedom-to-operate but not on novelty — expired patents remain valid prior art
indefinitely. No exact match for D06's specific substituents turned up, so species-level
novelty is not ruled out, but the *broad genus* claimed in the provisional looks likely to
fail on conversion.

**The decision this led to.** The newly reported Ile90 analogs (D06\_4MeS, D06\_4EtS, §2.8)
fell outside the provisional's claim language as drafted. Given that, and the prior-art finding
above, the author decided — informed by this evidence, not in spite of it — not to pursue
patent protection on any compound in this program: not to convert the D06 provisional, and not
to file separately on the Ile90 analogs. This manuscript and the full project repository are
published accordingly, without redaction. No compound here has been synthesized or assayed,
which would have been a separate prerequisite for any filing regardless.

## 4. Methods

**4.1 Target definition.** The original BMPR2-pocket premise was rejected after a
literature check (BMPR2 haploinsufficiency; sotatercept approval) and the target redefined
to FKBP12 (recorded as ADR-001). Structures 1FKF, 1B6C, 1TCO, 2PPN, 1F40 were retrieved
from the RCSB and identities verified from headers.

**4.2 Pocket and interfaces.** fpocket [7] on 1FKF (FK506 removed) quantified the pocket;
interfaces were mapped with BioPython at a 5 Å cutoff.

**4.3 Ligand data.** FKBP12 activities were collected from ChEMBL (CHEMBL1902) [8];
drug-like anchors were filtered at MW ≤ 500, QED ≥ 0.5, pChEMBL ≥ 6.

**4.4 Scoring, including the two benchmark corrections.** Docking used smina [9] (AutoDock
Vina scoring [10], exhaustiveness 8, seed 42); redock RMSD and a 20-active/40-decoy
enrichment set assessed pose and ranking. Binder triage (RandomForestClassifier, 400 trees,
balanced class weight), a pChEMBL regressor (RandomForestRegressor, 400 trees), and an
analogous FKBP5 selectivity probe were trained on 2048-bit ECFP4 fingerprints [27] (fixed
random\_state 42) and evaluated by 5-fold scaffold-grouped cross-validation (GroupKFold).
Developability used QED [22], Lipinski [23] and Veber [24] rule compliance, synthetic
accessibility (SA) score [18], and PAINS structural alerts [26] (SA ≤ 4, QED ≥ 0.6, 1 ≤ logP ≤
4). GNINA CNNaffinity [11] rescoring
was first validated on the 60-molecule enrichment set (20 active/40 decoy, reused actives +
convenience-sampled decoys) and adopted with a Tanimoto ≥ 0.30 applicability-domain gate.
**Benchmark-v2** rebuilt the decoy set to be property-matched (40 decoys drawn from 10,130
eligible candidates so that MW-only AUC ≤ 0.55 and max standardized mean difference across
five descriptors ≤ 0.20) and reran GNINA with an identical protocol; the predeclared gate was
AUC ≥ 0.70. **Benchmark-v3** abandoned the active/decoy framing entirely and instead assembled
140 molecules with directly measured potency (20 reused actives + 120 new ChEMBL entries,
Ki/Kd/IC50 assays only, stratified across five pChEMBL bins, fixed seed 20260916); the
predeclared gate was Spearman ρ ≥ 0.30 with a lower 95% bootstrap CI > 0. The RF regressor's
scaffold-split number (§2.2, ρ = 0.748) was independently re-checked on this same 140-molecule
set using scaffold-excluded cross-fitting (no training-identity overlap with the evaluation
set, five folds), yielding ρ = 0.736.

**4.5 Generation and optimization.** BRICS recombination [25] provided a CPU baseline;
DiffSBDD [12] performed pocket-conditioned diffusion generation on a GPU. Screening-stage
GNINA rescoring used exhaustiveness 4 / 1 pose for throughput; higher-confidence rescoring
passes (the HQ rescore; all later cycle-3/4/Ile90 campaigns) used exhaustiveness 8 / 5 poses
(both seed 42) — a resampling change, not a threshold adjustment. The genetic algorithm ran
for 8 generations per round, maximizing the potency regressor (pred\_pchembl) subject to hard
constraints (0.30 ≤ AD Tanimoto ≤ 0.65, QED ≥ 0.55, 250 ≤ MW ≤ 500 Da, RDKit-valid), using
BRICS recombination of a fragment-donor pool (developable generated candidates + drug-like
ChEMBL anchors); anchors were never placed in the seed population itself (§2.3). A later,
synthesizability-first cycle (§2.4) first tried retrosynthesis-in-the-loop optimization
(AiZynthFinder as an in-GA oracle via a persistent worker process), found it inconclusive
due to sampling bias, and replaced it with a direct batch screen: all candidates from the
accumulated pool (519 molecules) were filtered to developable/in-domain (179) and screened
in parallel against AiZynthFinder (30 s cap per molecule); the resulting routable series was
further expanded by substructure search within the same pool. An independent, GPU-scale
generation campaign (§2.5, cycle-3/4) enumerated an α-ketoamide-functionalized pipecolamide
chemotype directly, screening retrosynthesis alongside GNINA from the first batch rather
than after optimization; a further 102-member di-substituted (cap + ring) library (cycle-5)
was enumerated to test two specific negative hypotheses (no further potency gain; no Ile90
contact gain) and was screened by the RF regressor and local docking only (no GPU use). The
Ile90 C4-substituent analogs (§2.8) were built by direct SMILES/RDKit editing of D06 at a
single ring position, generated with explicit (R)/(S) stereochemistry at the new
stereocenter to avoid solver-arbitrary assignment, and screened by the same local
docking/contact-distance protocol as the lead panel (§4.8) before any GPU step.

**4.6 Molecular dynamics.** Complexes were prepared with PDBFixer (missing hydrogens added
at pH 7.0); ligands were docked into the pocket (autobox on FK506). Systems (Amber ff14SB
[13] + GAFF-2.11 [14] + TIP3P [15], 1.0 nm solvent padding, 0.15 M NaCl) were built with
OpenMM/openmmforcefields [16] SystemGenerator, energy-minimized, and run with
LangevinMiddleIntegrator (300 K, 1 ps⁻¹ friction, 4 fs timestep enabled by hydrogen-mass
repartitioning to 3 amu, HBonds + rigid-water constraints, Monte Carlo barostat at 1 bar/300
K) using OpenCL (a CUDA/driver PTX incompatibility on the cloud GPU forced the OpenCL
platform; a CUDA→OpenCL→CPU fallback is implemented for reproducibility on heterogeneous
hardware). The first-cycle leads (L1–L3) were each run once for 1 ns. A later campaign
replicated the identical 1-ns protocol (100 ps NVT + 500 ps NPT equilibration before the
production segment) across **3 independent seeds** on L1 (as a stability anchor), the
Markush-genus candidate R2, the D06-chemotype makeable series (D06, De3, C4\_py\_5F\_3,
C4\_py\_6Cl\_3, D04), and the deliberately weak synthesizable control S1; a missing run
flagged by a later audit was recovered in a dedicated resume-only session. The two Ile90
C4-analogs (D06\_4MeS, D06\_4EtS) used the same protocol; D06\_4MeS obtained 2 of 3 planned
replicates (the third blocked by repeated cloud-session connection failures) and D06\_4EtS
obtained none (a single attempt stalled irrecoverably; §2.8). Ligand heavy-atom RMSD versus
the initial pose was computed with MDTraj after protein-Cα alignment; STABLE/MARGINAL/FAIL
tiers are defined by median-across-seeds max RMSD at ≤ 2.9 / ≤ 4.5 / > 4.5 Å respectively,
set from the L1 (stable) and S1 (fail) anchor behavior.

**4.7 Retrosynthesis.** AiZynthFinder 4.4.1 [17] with public USPTO expansion/ring-breaker/
filter models and the ZINC purchasable stock (17.4 M) was run per molecule (default and a
deep 500-iteration search); a molecule was "solved" only if a complete route to catalog
building blocks was found. A stale absolute path in the local AiZynthFinder fast-config file,
left over from a pre-repository-move directory layout, was found and fixed during the Ile90
C4-analog work (§2.8); it had been silently causing route searches that referenced it to fail
before this point, and the fix did not change any previously reported route-solved result
(those used the unaffected default config).

**4.8 Selectivity analysis.** UniProt sequences P62942 and P68106 were aligned positionally
(no indels); differences were intersected with the pocket residue set. Leads were re-docked
into FKBP12 (smina, exhaustiveness 8) and per-residue minimum lead–protein distances were
computed at atomic resolution (not residue-centroid resolution, which had previously
over-stated Ile90 engagement for L2/L3); contact was defined at ≤ 4.5 Å. The same unmodified
contact-distance script was applied to the Ile90 C4-substituent analogs (§2.8), using docked
poses generated with the stereocenter explicitly specified in the input SMILES.

**4.9 Reproducibility.** All scripts, per-step research logs, the master numeric record,
and result tables are in the project repository; large model/stock files are excluded from
version control with provenance documented. GPU steps run as self-contained scripts on
transient cloud GPUs.

## Supplementary Methods

**S1. Key resources table.** Software and data resources, with the pinned versions used.

| Resource | Version / identifier | Role |
|---|---|---|
| Python (local) | 3.11 (conda-forge) | main `lumen` environment |
| RDKit | ≥ 2024.03 (version-pinned for scored campaigns; see S3 for an ad-hoc-environment exception) | cheminformatics (BRICS, ECFP4, QED, PAINS, SA score) |
| Biopython | ≥ 1.83 | interface mapping, sequence alignment |
| fpocket | conda-forge build | pocket detection/druggability |
| scikit-learn | conda-forge build | RandomForest classifier/regressor |
| smina / OpenBabel | conda-forge build (`lumen-dock` env, isolated to avoid an ICU dependency conflict) | docking, format conversion |
| GNINA | v1.0–v1.3 binary (self-installed per Colab session; see S3 for a CUDA-runtime fix) | CNN affinity rescoring |
| DiffSBDD | GitHub, full-atom conditional checkpoint `crossdocked_fullatom_cond` (Zenodo record 8183747) | pocket-conditioned generation |
| AiZynthFinder | 4.4.1, public USPTO expansion/ring-breaker/filter models, ZINC stock (17.4 M) | retrosynthesis |
| OpenMM + openmmforcefields | Colab-session install (Python 3.12, CUDA 12 build) | MD system building and integration |
| PDBFixer, MDTraj | Colab-session install | structure repair; trajectory analysis |
| Structures | RCSB PDB: 1FKF, 1B6C, 1TCO, 2PPN, 1F40 | see §4.1 |
| Ligand data | ChEMBL, target CHEMBL1902 | see §4.3 |

**S2. GPU execution model.** All GPU-dependent steps (DiffSBDD generation, GNINA rescoring,
OpenMM MD) were written as self-contained scripts (`colab_*.py` in `src/generation/`,
`src/scoring/`, `src/md/`) executed on transient Google Colab T4 GPU instances via a
CLI wrapper (`colab run --gpu T4/L4 --timeout <s> script.py`); each script installs its own
dependencies, downloads its own structures/checkpoints, and prints delimited marker lines
(e.g., `===LUMEN_SMILES_BEGIN/END===`, `STEP ...`) that are parsed back into `results/`
logs after the transient VM is torn down. This was a deliberate frugal-compute design (no
persistent GPU infrastructure), not an artifact of the local macOS development environment
lacking a GPU. Frugality came with a real cost in this revision's later work: repeated
transient websocket/connection failures between the local client and several Colab sessions
blocked completion of one MD replicate (D06\_4MeS seed 3) and all MD data for D06\_4EtS
(§2.8); we report both as missing rather than retried-until-successful or silently omitted.

**S3. Notable reproducibility fixes.** For transparency and to save future implementers the
same debugging cycles, the nontrivial cross-platform issues encountered and fixed were: (i)
macOS-side SSL certificate verification failures against the Colab kernel WebSocket,
resolved by pointing `SSL_CERT_FILE` at the `certifi` bundle; (ii) silent loss of
Colab-side subprocess stdout/stderr under `ipykernel`, resolved by explicit capture-and-print
wrapping; (iii) a `torch.load(weights_only=True)` default (PyTorch ≥ 2.6) rejecting the
DiffSBDD checkpoint's `argparse.Namespace` payload, resolved via a `sitecustomize.py`
override (justified because the checkpoint originates from a trusted, pinned Zenodo record);
(iv) `Bio.SeqUtils.three_to_one` removed in Biopython ≥ 1.80, replaced with
`protein_letters_3to1`; (v) an Amber/OpenMM CUDA-driver PTX incompatibility on the cloud
GPU for the MD step, resolved with an explicit CUDA→OpenCL→CPU platform fallback (§4.6); (vi)
a scaffold-grouping bug in the potency regressor's cross-validation (Python `set()`
iteration order is not guaranteed stable), which silently made the reported Spearman ρ
non-deterministic across runs until fixed to `sorted(set(...))` — after the fix, ρ = 0.748
(R² = 0.562) reproduces exactly across independent runs; (vii) a project-wide `gnina`
binary/CUDA-runtime mismatch (gnina v1.3 links CUDA-12 shared libraries; newer Colab VM
images default to CUDA 13, producing `libcudart.so.12: cannot open shared object file`),
fixed by building an explicit `LD_LIBRARY_PATH` from the pip-installed CUDA-12 `nvidia-*`
wheels plus a symlinked `libnvToolsExt.so.1`, applied to every GNINA subprocess call; and
(viii) **an unpinned RDKit version on an ad-hoc analysis VM** (2026.09.3, versus the
version-pinned environment used for the historical, scored GNINA campaigns) produced a
reproducible ≈0.3-unit downward drift on a flexible multi-ring reference anchor (a known
compound — labeled L2, historical CNNaffinity 7.04 — used as a drift sentinel in two
GNINA campaigns; see also the dated correction note in `docs/PROJECT_LOG.md`, 2026-12-14,
for a prior mislabeling of this same anchor as "L1" in the underlying config file, now
fixed) while a more rigid reference compound and a small-molecule negative control
(aspirin) reproduced their historical values closely — a caution that absolute scores from
any unpinned-environment GNINA run should be treated as informative only for *within-run*
relative comparisons, not as comparable to the historical, pinned-environment ≥7.0 currency.

**S4. Docking-score reproducibility check.** Because docking score is known to have weak
ranking power (§2.2), an early TIER-1 candidate set (4 molecules meeting dock ≤ −7 kcal/mol,
developable, and novel) was re-docked at three additional random seeds beyond the default
(seed 42): score standard deviation across seeds ranged 0.02–0.48 kcal/mol, and one
candidate's default-seed score (−8.54) was found to be seed-optimistic relative to its
seed-averaged value (≈ −7.5). This motivated reporting seed-averaged rather than
best-single-seed docking scores throughout the rest of the pipeline (§2.3), and the same
discipline (explicit multi-seed replication before trusting a single draw) was later applied
to GNINA rescoring and to MD (§2.6, §2.8).

## Declarations

### Ethics approval and consent to participate
Not applicable. This work involved no human participants, human data, or animal subjects —
only computational modeling of a protein target and candidate small molecules.

### Consent for publication
Not applicable.

### Availability of data and materials
All code (`src/`), gate logs (`docs/research-log/`), the master record
(`docs/PROJECT_LOG.md`), result tables (`results/`), and figures (`docs/paper/figures/`) are
available in the project repository[^repo]. Structures are from the RCSB Protein Data Bank
(PDB IDs 1FKF, 1B6C, 1TCO, 2PPN, 1F40, all freely accessible); ligand activity data from
ChEMBL (target CHEMBL1902, freely accessible); retrosynthesis expansion/filter models and
purchasable-stock data from the AiZynthFinder public data release (freely accessible, no
registration required). All software used (RDKit, smina, GNINA, DiffSBDD, AiZynthFinder,
OpenMM, scikit-learn, BioPython, fpocket) is open source. **Supplementary Information**
(Tables S1–S8: the full ranked candidate pools across all three cycles, per-seed MD raw data
for every replicated run, atomic-resolution selectivity-contact geometry including the full
Ile90 C4-substituent scan, structural/synthesizability triage, the developability panel,
extended reproducibility notes, and per-seed GNINA raw scores for the Markush genus,
cycle-3/4, and the Ile90 extension) is provided in `docs/paper/manuscript_SI_EN.md` and
will accompany the submission as a supplementary file.

[^repo]: https://github.com/d1pengh4/LUMEN (public).

### Competing interests
A provisional patent application covering a composition-of-matter genus built around the D06
chemotype described in §2.5 was filed by the author on 2026-09-29 (Korean Intellectual
Property Office). A preliminary prior-art review conducted while preparing this manuscript
(§3; `docs/patent/prior_art_preliminary_D06.md`) raised substantial doubt about that filing's
broad genus claim. The author has since decided not to pursue conversion to a full
specification and not to seek patent protection on any compound reported in this manuscript,
including the newly disclosed Ile90 analogs of §2.8; this manuscript and its underlying
repository are published in full accordingly. The provisional filing is disclosed here as a
matter of record, not as an active or intended competing interest. The author declares no
other competing financial or non-financial interests.

### Funding
No external funding was received for this work. Compute costs were limited to free/low-cost
cloud GPU sessions (Google Colab), consistent with the frugal-compute design documented in
§4.9 and the Supplementary Methods.

### Authors' contributions
Y.C. is the sole author: conceptualization, methodology, software, formal analysis,
investigation, data curation, writing — original draft, writing — review & editing.
AI-assisted tooling (Claude Code, Anthropic) was used throughout for pipeline scripting,
literature/reference verification, and manuscript drafting under the author's direction; the
author verified all reported numbers against the underlying result files and is responsible
for all scientific claims and conclusions.

### Acknowledgements
Not applicable beyond the funding statement above.

### Authors' information
Yulho Choi is a student at Hwasan Middle School, Jeonbuk, South Korea, conducting this work
as an independent research project.

## References
*(Verification pass: every reference below was independently checked via live literature
search — author list, journal, volume/pages, and DOI — against the primary source or its
indexing record (PubMed/DOI registry). All 30 references carry a DOI and matched on
author/journal/pages. Reference 28 (RDKit) is software without a fixed paper DOI; a specific
release/Zenodo DOI should still be pinned at copy-editing to match the exact version used.
This revision added two external citations, [29]–[30], grounding the §2.2 benchmark-confound
finding in prior virtual-screening literature; all other additions are internal methodology.)*

1. Morrell NW, Adnot S, Archer SL, et al. Cellular and molecular basis of pulmonary
   arterial hypertension. *J Am Coll Cardiol* 2009;54(1 Suppl):S20–S31.
   doi:10.1016/j.jacc.2009.04.018.
2. Lane KB, Machado RD, Pauciulo MW, et al. Heterozygous germline mutations in BMPR2,
   encoding a TGF-β receptor, cause familial primary pulmonary hypertension. *Nat Genet*
   2000;26:81–84. doi:10.1038/79226.
3. Machado RD, Eickelberg O, Elliott CG, et al. Genetics and genomics of pulmonary arterial
   hypertension. *J Am Coll Cardiol* 2009;54(1 Suppl):S32–S42. doi:10.1016/j.jacc.2009.04.015
   (NMD/haploinsufficiency mechanism for truncating BMPR2 variants).
4. Hoeper MM, Badesch DB, Ghofrani HA, et al. Phase 3 trial of sotatercept for treatment
   of pulmonary arterial hypertension (STELLAR). *N Engl J Med* 2023;388(16):1478–1490.
   doi:10.1056/NEJMoa2213558.
5. Spiekerkoetter E, et al. FK506 activates BMPR2, rescues endothelial dysfunction, and
   reverses pulmonary hypertension. *J Clin Invest* 2013;123(8):3600–3613. doi:10.1172/JCI65592.
6. Gold BG, Zeleny-Pooley M, Wang M-S, Chaturvedi P, Armistead DM. A nonimmunosuppressant
   FKBP-12 ligand increases nerve regeneration. *Exp Neurol* 1997;147(2):269–278.
   doi:10.1006/exnr.1997.6630 (the GPI-1046 neuroimmunophilin precedent for
   pocket-occupancy without calcineurin recruitment).
7. Le Guilloux V, Schmidtke P, Tuffery P. Fpocket: an open source platform for ligand
   pocket detection. *BMC Bioinformatics* 2009;10:168. doi:10.1186/1471-2105-10-168.
8. Mendez D, Gaulton A, Bento AP, et al. ChEMBL: towards direct deposition of bioassay
   data. *Nucleic Acids Res* 2019;47(D1):D930–D940. doi:10.1093/nar/gky1075.
9. Koes DR, Baumgartner MP, Camacho CJ. Lessons learned in empirical scoring with smina
   from the CSAR 2011 benchmarking exercise. *J Chem Inf Model* 2013;53(8):1893–1904.
   doi:10.1021/ci300604z.
10. Trott O, Olson AJ. AutoDock Vina: improving the speed and accuracy of docking with a
    new scoring function, efficient optimization, and multithreading. *J Comput Chem*
    2010;31(2):455–461. doi:10.1002/jcc.21334.
11. McNutt AT, Francoeur P, Aggarwal R, et al. GNINA 1.0: molecular docking with deep
    learning. *J Cheminform* 2021;13:43. doi:10.1186/s13321-021-00522-2.
12. Schneuing A, Harris C, Du Y, et al. Structure-based drug design with equivariant
    diffusion models (DiffSBDD). *Nat Comput Sci* 2024;4(12):899–909.
    doi:10.1038/s43588-024-00737-x (preprint arXiv:2210.13695).
13. Maier JA, Martinez C, Kasavajhala K, Wickstrom L, Hauser KE, Simmerling C. ff14SB:
    improving the accuracy of protein side chain and backbone parameters from ff99SB.
    *J Chem Theory Comput* 2015;11(8):3696–3713. doi:10.1021/acs.jctc.5b00255.
14. Wang J, Wolf RM, Caldwell JW, Kollman PA, Case DA. Development and testing of a
    general Amber force field (GAFF). *J Comput Chem* 2004;25(9):1157–1174.
    doi:10.1002/jcc.20035.
15. Jorgensen WL, Chandrasekhar J, Madura JD, Impey RW, Klein ML. Comparison of simple
    potential functions for simulating liquid water (TIP3P). *J Chem Phys*
    1983;79(2):926–935. doi:10.1063/1.445869.
16. Eastman P, Galvelis R, Peláez RP, et al. OpenMM 8: molecular dynamics simulation with
    machine-learning potentials. *J Phys Chem B* 2024;128(1):109–116.
    doi:10.1021/acs.jpcb.3c06662.
17. Genheden S, Thakkar A, Chadimová V, et al. AiZynthFinder: a fast, robust and flexible
    open-source software for retrosynthetic planning. *J Cheminform* 2020;12:70.
    doi:10.1186/s13321-020-00472-1.
18. Ertl P, Schuffenhauer A. Estimation of synthetic accessibility score of drug-like
    molecules based on molecular complexity and fragment contributions. *J Cheminform*
    2009;1:8. doi:10.1186/1758-2946-1-8.
19. Van Duyne GD, Standaert RF, Karplus PA, Schreiber SL, Clardy J. Atomic structure of
    FKBP–FK506, an immunophilin–immunosuppressant complex. *Science* 1991;252:839–842.
    doi:10.1126/science.1709302.
20. Olivecrona M, Blaschke T, Engkvist O, Chen H. Molecular de-novo design through deep
    reinforcement learning. *J Cheminform* 2017;9:48. doi:10.1186/s13321-017-0235-x.
21. Jensen JH. A graph-based genetic algorithm and generative model/Monte Carlo tree search
    for the exploration of chemical space. *Chem Sci* 2019;10(12):3567–3572.
    doi:10.1039/C8SC05372C.
22. Bickerton GR, Paolini GV, Besnard J, Muresan S, Hopkins AL. Quantifying the chemical
    beauty of drugs. *Nat Chem* 2012;4(2):90–98. doi:10.1038/nchem.1243.
23. Lipinski CA, Lombardo F, Dominy BW, Feeney PJ. Experimental and computational
    approaches to estimate solubility and permeability in drug discovery and development
    settings. *Adv Drug Deliv Rev* 1997;23(1–3):3–25. doi:10.1016/S0169-409X(96)00423-1.
24. Veber DF, Johnson SR, Cheng HY, Smith BR, Ward KW, Kopple KD. Molecular properties that
    influence the oral bioavailability of drug candidates. *J Med Chem* 2002;45(12):2615–
    2623. doi:10.1021/jm020017n.
25. Degen J, Wegscheid-Gerlach C, Zaliani A, Rarey M. On the art of compiling and using
    'drug-like' chemical fragment spaces. *ChemMedChem* 2008;3(10):1503–1507.
    doi:10.1002/cmdc.200800178.
26. Baell JB, Holloway GA. New substructure filters for removal of pan assay interference
    compounds (PAINS) from screening libraries and for their exclusion in bioassays.
    *J Med Chem* 2010;53(7):2719–2740. doi:10.1021/jm901137j.
27. Rogers D, Hahn M. Extended-connectivity fingerprints. *J Chem Inf Model*
    2010;50(5):742–754. doi:10.1021/ci100050t.
28. Landrum G, et al. RDKit: open-source cheminformatics software (version used throughout
    this work; exact release and Zenodo DOI to be pinned at copy-editing).
29. Verdonk ML, Berdini V, Hartshorn MJ, Mooij WTM, Murray CW, Taylor RD, Watson P. Virtual
    screening using protein-ligand docking: avoiding artificial enrichment. *J Chem Inf
    Comput Sci* 2004;44(3):793–806. doi:10.1021/ci034289q (the classic demonstration that
    property-biased active/decoy sets produce spurious enrichment; grounds the confound
    documented in §2.2).
30. Mysinger MM, Carchia M, Irwin JJ, Shoichet BK. Directory of Useful Decoys, Enhanced
    (DUD-E): better ligands and decoys for better benchmarking. *J Med Chem*
    2012;55(14):6582–6594. doi:10.1021/jm300687e (establishes property-matched decoy
    construction as the field standard; benchmark-v2, §2.2 and §4.4, follows this practice).

*Citation numbers reflect order of addition, not order of first appearance in text; a
copy-editing pass should resequence [20]–[30] into the main numbering by first citation.*

---

## Figures

**Figure 1.** The affinity↔synthesizability trade-off, now shown across three independent
chemotypes. GNINA CNNaffinity (read as an orthogonal ranking signal, §2.2) vs. SA score for
the cycle-1 candidate pool (37 molecules; routable member in green), with the cycle-1 leads
(L1–L3), the MD-failing synthesizable control (S1), the cycle-2 Markush-genus flagship (R2),
and the cycle-3 affinity ceiling (D90b, unroutable) overlaid; the desirable
high-affinity/low-SA/routable region (shaded) is empty in every cycle.
(`docs/paper/figures/fig1_affinity_synth_tradeoff.png`; regenerated 2026-12-14 from
`scripts/make_paper_figures.py`, sourced from SI Table S2 and §2.4–§2.5.)

**Figure 2.** Replicated-MD pose stability, every seed. Max ligand heavy-atom RMSD per seed
(3 seeds where replicated) for L1 (stable anchor), the Markush-genus R2, the full D06-series,
D06\_4MeS (2/3 seeds), and the D04/S1 fail-controls; horizontal ticks mark the per-candidate
median used for the STABLE/MARGINAL/FAIL calls in Table 3. (`docs/paper/figures/
fig2_md_stability.png`; regenerated 2026-12-14, sourced from SI Table S3b–c.)

**Figure 3.** Selectivity-handle engagement, atomic resolution. Minimum distance to Trp59
(x-axis; all chemotypes contact, <4.5 Å) vs. Ile90-CD1 (y-axis; only the (S)-configured C4
pipecolamide analogs contact) for the first-cycle leads (L1–L3, corrected to atomic
resolution — none contact Ile90) and the full D06 C4-substituent scan (green = contacts
Ile90). (`docs/paper/figures/fig3_selectivity_contacts.png`; regenerated 2026-12-14, sourced
from SI Table S4a–b.)

**Figure 4.** The pipecolamide-C4 stereocenter controls Ile90 engagement. (a) 2D structures
of D06, D06\_4Me (R), and D06\_4Me (S) with the new C4 stereocenter and its substituent
explicit; (b) minimum docked distance to Ile90-CD1 across 3 seeds for each, showing the
clean R/S separation around the 4.5 Å contact cutoff.
(`docs/paper/figures/fig4a_structures.png`, `fig4b_distances.png`; generated 2026-12-14 from
`scripts/make_paper_figures.py`, sourced from SI Table S4b. This is a 2D/distance
illustration of the docking geometry, not a rendered 3D pocket view.)
