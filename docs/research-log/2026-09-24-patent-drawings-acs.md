# 2026-09-24 — Patent drawings: ACS 1996 / IUPAC workflow

User priority: finish accurate drawings first and follow academic/industry practice.
Official ACS structure guidelines, IUPAC drawing/stereochemistry recommendations,
RDKit ACS mode documentation and WIPO PCT Rule 11 were checked. Links are in
`docs/patent/도면_ACS1996_20260924/README.md`.

Produced `docs/patent/도면_ACS1996_20260924/LUMEN_특허도면_ACS.pdf` (3 vector-only pages),
individual SVG/MOL, per-sheet SVG/PNG and structure/style verification JSON.
Mirrored to `출원자료_D06/02_도면/ACS1996_20260924/`.
ChemDraw is not installed; official RDKit DrawMoleculeACS1996 + Arial was used.
Configured 14.4 pt bonds / 0.6 pt lines / 10 pt text; actual flexi-canvas bond
lengths are about 13.96–14.13 pt and explicitly recorded. Patent sheets use a
common 1.5× magnification. This is not a claim of byte-identical ChemDraw output.

Checks: source CSV hash; 5/5 molecular-graph and (S) stereo roundtrips through
wedged MOL; independent cap-connectivity queries; full-size visual review of
all 3 pages; 2/3-scale visual proof of series page; pypdf confirms 0 raster
images in each PDF page. De3 is 5-cyanopyridin-2-yl, not the historical name.
Sources/scripts are preserved in the artifact directory and its reproduction/.

No GPU jobs started or changed; existing job state was not re-polled in this
local drawing task. No filing, purchase, public disclosure or third-party
message was performed. Earlier specification review remains separate; the
user prioritized drawings. Next: align final chosen drawing IDs/general-formula
definition with the current filing document before embedding.

During work, another session committed 32389e1 adopting the earlier R1 package.
That commit was preserved. Only a new drawing directory and a README pointer
were added to the filing package; no overwrite of that adopted specification.
