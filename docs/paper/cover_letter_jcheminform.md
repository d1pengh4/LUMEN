<!--
DRAFT COVER LETTER — target: Journal of Cheminformatics (Springer/BMC), article
type "Research article". The earlier IP-disclosure-timing hold is resolved: the
author decided (2026-12-14, informed by the prior-art finding in manuscript_EN.md
§3) not to pursue patent protection on any compound in this program, so the
repository and manuscript are now published in full. One placeholder remains
(suggested reviewers, intentionally left blank). A near-identical letter for J.
Chem. Inf. Model. (ACS) would need the salutation/journal name changed and the
"Declarations" terminology swapped for ACS's own author-form language, but the
substance below transfers directly.
-->

Dear Editor-in-Chief,

Please consider our manuscript, "What de novo design can and cannot deliver on a hard
target: an honest, reproducible pipeline for non-immunosuppressive FKBP12 ligands against
pulmonary arterial hypertension," for publication as a Research article in the *Journal of
Cheminformatics*.

**Why this paper fits the journal.** The manuscript reports a complete, reproducible de novo
design pipeline — docking, a ligand-based ML ranker, CNN rescoring, pocket-conditioned
generative design, genetic-algorithm optimization, retrosynthesis-aware candidate selection,
replicated molecular dynamics, and structural selectivity analysis — applied end to end to
a real, pharmacologically motivated target (FKBP12, for pulmonary arterial hypertension).
Rather than reporting only the successful parts of this stack, we report an explicit
capability map of what worked and what did not, including a benchmarking failure we found in
our own methodology and corrected before using the results downstream.

**What is novel here.** Three things, stated directly because we understand this is required
of the abstract's Contribution section and worth restating to an editor: (i) we document a
property-imbalance confound in our own GNINA affinity-ranking benchmark — an active/decoy
enrichment test that looked validated (ROC-AUC 0.799) turned out to be substantially
detecting a molecular-weight imbalance between actives and decoys, not affinity; rebuilding
the benchmark with property-matched controls and, separately, against directly measured
potency, gave an honest (lower, but real) ranking signal. We believe this specific
confound-and-correction case study, with full before/after numbers, is useful to other
groups building similar active/decoy benchmarks, independent of our specific target. (ii) We
show that a trade-off between affinity, catalog-synthesizability, and replicated molecular-
dynamics stability recurs identically across three independently generated chemical series
(not one optimization run), which we believe is stronger evidence that this is a property of
the target class (a shallow, near-apolar, low-druggability pocket) than a single case study
could offer. (iii) We report a newly identified, stereospecific substituent position that is
the first in this multi-year program to reach a second structural selectivity handle
distinguishing FKBP12 from its arrhythmia-relevant paralog FKBP12.6 — reported together with
its real, stated validation gaps (partial replicated-MD data, an unresolved trade-off against
a close analog) rather than presented as more complete than it is.

**On the computational-only scope.** No compound in this program has been synthesized or
biologically assayed; every quantitative claim is a computational proxy, and we say so
throughout rather than only in a limitations paragraph. We believe this is an appropriate and
useful contribution on its own terms — a methodology and capability-map paper, not a
lead-discovery claim — and we have framed the manuscript accordingly throughout, including an
explicit experimental validation roadmap (§3) for any reader who wishes to carry the two
best-supported candidates (D06 and D06_4MeS) into synthesis and assay.

**Reproducibility.** All code, dated research logs, the master numeric record, and full
result tables are maintained in a version-controlled repository, public at
https://github.com/d1pengh4/LUMEN. All software used is open source (RDKit, smina, GNINA,
DiffSBDD, AiZynthFinder, OpenMM, scikit-learn, BioPython, fpocket), and all structural/ligand
data sources (RCSB PDB, ChEMBL) are freely accessible.

**Administrative statements.**
- This manuscript is not under consideration elsewhere and has not been previously
  published, in whole or in part, apart from being maintained as an internal project record.
- [If posting a preprint first: "A preprint of an earlier/this version is available at
  <ChemRxiv DOI>."]
- The author (Y.C.) is the sole author and takes full responsibility for the content.
- A provisional patent application (filed 2026-09-29) covers a genus built around the D06
  chemotype discussed in the manuscript (§2.5, §3); this is disclosed in the Declarations as
  a matter of record. A preliminary prior-art review run while preparing this manuscript
  (§3) raised real doubt about that filing's broad genus claim; in light of this, the author
  has decided not to convert the provisional or pursue patent protection on any compound in
  this program, including the newly reported Ile90 analogs, and has published the manuscript
  and repository in full on that basis.
- [Optional] The author is 16 years old and conducted this work as an independent research
  project alongside middle-school studies in Jeonbuk, South Korea; AI-assisted tooling
  (Claude Code, Anthropic) was used throughout under the author's direction for pipeline
  scripting, literature verification, and drafting, as disclosed in the Authors'
  contributions declaration. We mention this for the editor's context, not as a request for
  different evaluation standards — we ask that the manuscript be judged on its scientific
  merits like any other submission.
- [Optional, if the author wishes to suggest reviewers: list 2-4 researchers whose published
  work is directly engaged with in this manuscript (e.g., in the areas of structure-based
  generative design, GNINA/CNN scoring, or computer-aided retrosynthesis) and who have no
  conflict of interest with the author. We have left this blank rather than name specific
  individuals without the author's explicit confirmation of each name.]

Thank you for your consideration. We look forward to the opportunity to address reviewer
feedback.

Sincerely,
Yulho Choi (최율호)
Independent Researcher
Hwasan Middle School, Jeonbuk, South Korea
eurochoic@gmail.com
