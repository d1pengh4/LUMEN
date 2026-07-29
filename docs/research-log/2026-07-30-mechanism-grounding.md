# ON-target mechanism grounding — leads occupy the receptor-inhibitory surface (2026-07-30)

Roadmap: impact upgrade for the product thesis. Local CPU.
Scripts: `src/scoring/ontarget_engagement.py` (+ scratch `impact_levers`).
Data: `results/selectivity/ontarget_engagement.csv`.

## Motivation
The product thesis was "binds FKBP12 and (hopefully) activates BMP." Weak linkage to
disease mechanism. Two impact levers were tested structurally:

- **Covalent potency lever — REJECTED.** FKBP12's only cysteine (Cys22) is **10.7 A** from
  the FK506 pocket — too far for a warhead on a pocket ligand. Covalent is not an easy
  potency route here; the shallow-pocket µM ceiling is not cheaply broken this way.

- **Mechanism-grounding lever — STRONG.** Using 1B6C (FKBP12 + TGF-b type-I receptor
  cytoplasmic domain, the ON-target complex), the FK506-pocket residues overlap the
  receptor-binding surface by **88% (15/17 pocket residues also contact the receptor:
  26,36,37,42,46,53,54,55,56,59,82,87,90,91,99)**. FKBP12 caps/represses the type-I
  receptor; pocket occupancy is therefore positioned to DISRUPT the inhibitory
  FKBP12-receptor complex and de-repress signaling (the FK506 mechanism, JCI 2013).

## Result — every lead sits on the receptor-inhibitory surface
Superposing each lead's FKBP12 into the 1B6C frame and measuring the lead's reach toward
the receptor (chain B):
| lead | min dist to receptor (A) | atoms within 6 A of receptor |
|------|------|------|
| L1 | 0.35 | 32 |
| L2 | 0.46 | 28 |
| L3 | 0.62 | 32 |
| R1 | 0.49 | 26 |
| R2 | 0.67 | 27 |
| R3 | 0.46 | 25 |

All six leads directly occupy the FKBP12 surface that binds and inhibits the BMP/TGF
type-I receptor (25-32 atoms within 6 A; sub-angstrom closest approach). They are
structurally positioned to relieve FKBP12's repression of the receptor — FK506-like
activation of the axis — while (per the immunosuppression geometry) NOT reaching into the
calcineurin arm. This upgrades the thesis from "an FKBP12 binder" to "a designed
competitive disruptor of the FKBP12-mediated brake on the BMP/TGF type-I receptor,
calcineurin-sparing."

## Impact implications (honest)
- **Differentiation ↑:** mechanism is now structurally grounded and quantified, not hoped.
- **Platform angle:** 1B6C is a TGF-b (not only BMP) type-I receptor; FKBP12 is a general
  brake on TGF-b-superfamily type-I receptors. The same chemotype could tune multiple
  TGF-b/BMP-brake diseases (PAH via BMP; fibrosis via TGF-b; heterotopic ossification),
  i.e. a platform, not a single-indication asset.
- **Unchanged limiters (honest):** predicted potency still µM (shallow pocket; covalent
  rejected); all data computational. Mechanism grounding raises credibility/breadth, not
  affinity. The decisive unlock remains wet-lab (binding + calcineurin + FKBP12.6), plus
  optionally a potency campaign or a potent×makeable hybrid design cycle.
