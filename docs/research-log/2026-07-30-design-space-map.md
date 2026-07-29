# Technical completion — mapping the novelty × potency × synthesizability design space (2026-07-30)

Roadmap: technical-completeness pass on the lead chemistry. Local CPU.
Scripts: `src/generation/design_ketoamide.py`, `src/scoring/genus_enumerate.py`.

## Motivation
"Impact feels weak" → the main technical weakness is modest predicted potency (genus caps
~pred 6.4). Attacked it via the canonical FKBP12 pharmacophore. The known highest-potency
FKBP12 ligands (pchembl 8.2–9.3) fall in two classes: (1) bicyclic lactam sulfonamides
(= our L1–L3, potent but UNmakeable) and (2) proline/pipecolate **alpha-ketoamides** (the
SLF / GPI-1046 chemotype — potent AND makeable; GPI-1046 is our non-immuno template). Our
routable genus is neither, so it was tried against class (2).

## Result — a robust 3-way tension (the technical map)
Enumerated a focused alpha-ketoamide library (70 members: acyl caps × proline/pipecolate ×
novel amide arms), scored requiring BOTH models to agree (binder_prob ≥ 0.50):
- **Model agreement jumps** (binder_prob median 0.82, up to 0.94) — the classifier trusts
  the canonical pharmacophore.
- **But novelty collapses**: potent members sit at Tanimoto 0.47–0.65 to known binders
  (they resemble SLF/pipecolates). Only 4/60 are novel (<0.40) — and those drop to pred
  4.97–5.42 (below the genus and below known-active mean 6.34).

Consolidated map of the three lead classes:

| class | novelty (Tanimoto) | ML pred / affinity | model agreement | synthesizable |
|---|---|---|---|---|
| **R-genus** (arylsulfonyl-arylmethoxy-piperidine) | **novel 0.33** | pred 6.4 | weak 0.41 | **yes, 1–2 step** |
| **alpha-ketoamide** (canonical) | low 0.5–0.65 (potent) / 0.35 (weak) | pred ≤6.1 / ≤5.4 | **strong 0.8–0.94** | pharmacophore is makeable |
| **L1–L3** (bicyclic lactam sulfonamide) | novel | **GNINA 7.2, MD-stable** | — | **no (custom core)** |

**No single class is simultaneously novel + potent + model-agreed + makeable.** Novelty
trades against the validated (well-patented) potent pharmacophore; makeability trades
against the potent bicyclic core. This 3-way tension — a superset of the earlier
affinity↔synthesizability finding, now including novelty/IP-space — is the honest technical
ceiling of the current approach and the core scientific result of the LUMEN methodology.

## Practical reading
- **R2 (genus)** remains the best all-round makeable + novel lead (pred 6.38, 2-step,
  Tanimoto 0.33), now also mechanism-grounded (occupies the receptor-inhibitory surface).
- The alpha-ketoamide route buys model confidence but not novel IP space — a fast-follower/
  backup chemotype, not a composition-of-matter lead.
- Breaking the ceiling requires what the keyboard cannot give: either (a) real GNINA/MD/
  assay data to re-rank (the models disagree and are only proxies), or (b) a genuinely
  potent scaffold that is also novel and makeable — a harder generative problem, likely
  needing a 3D pocket-conditioned generator retrained with a retro+novelty reward, i.e. a
  GPU program. Documented as the next design frontier.
Files: `results/phase2b/ketoamide_library.csv`, `results/phase2b/genus_library.csv`.
