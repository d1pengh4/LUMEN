# LUMEN — Technical Roadmap to a Platform-Grade Startup

> **Subordinate to `docs/ROADMAP.md` (the single master roadmap, v3).** This is the
> long-horizon **business/platform layer** (molecule → platform company, capital &
> wet-lab phasing) — not the day-to-day plan. For current status and critical path,
> see the master.

Honest plan for turning LUMEN from "a validated lead" into "a technically advanced drug-
discovery **platform** company." The reframe that matters: the durable asset is not the
molecule R2 — it is the **validated design engine** that produced it, plus the FKBP12/BMP
biology. Compiled 2026-08-01. Grounded in `docs/PROJECT_LOG.md`; honest about what needs
capital / wet-lab / GPU vs what is keyboard-doable now.

> Reality check: "enormously technically advanced" is earned over years through execution
> (capital + wet-lab + team), not produced at a keyboard. This roadmap sequences that
> execution and marks what is doable now vs what needs resources.

---

## 1. The thesis shift — molecule → platform
- **Lead (asset #1):** R2 and the N-(arylsulfonyl)-3-(arylmethoxy)piperidine genus —
  novel, makeable (1–2 step), GNINA-validated (6.70), drug-like (0 tox alerts), MD-marginal.
- **Engine (asset #2, the moat):** an honest, gated, reproducible de novo pipeline that,
  on a *hard* shallow-pocket target with no obvious chemistry, produced a makeable +
  validated + developable + novel lead. Components that already work (the technical moat):
  - a **validated scorer map** (which tools to trust: docking fails at affinity 0.455;
    GNINA works 0.799; ML selectivity not learnable) — most groups never characterize this;
  - **retrosynthesis-in-the-loop / as a reality-check** on ML scores (caught the N,O-acetal
    mirage) — a genuine methodological edge;
  - **multi-objective gated design** (potency × novelty × synthesizability × developability
    × structural selectivity/safety), with pre-registered stop rules and honest negatives.
- A platform company sells the **engine applied repeatedly**, with the FKBP12 program as
  the first proof-point.

## 2. The core technical build — a real DMTA engine
State-of-the-art AI drug discovery = a tight **Design → Make → Test → Analyze** loop with
learning between cycles. Today LUMEN is Design-only (in-silico). The central technical
advancement is to close the loop:

| stage | today | to build |
|---|---|---|
| **Design** | BRICS-GA + DiffSBDD + gates | pocket-conditioned generative model retrained with a **multi-objective reward** (potency + retro + novelty + logP + rigidity); active-learning acquisition |
| **Make** | AiZynthFinder route check | CRO/automated synthesis integration; route cost/'makeability' as a live objective |
| **Test** | none (computational only) | **assay data** (binding/selectivity) fed back — the loop's missing half |
| **Analyze** | manual logs | automated model retraining on each assay batch (active learning) → the engine gets smarter per cycle |

The moat is not any single model; it is **the closed loop + the honest validation
discipline** that makes each cycle trustworthy.

## 3. Capability roadmap (ranked by impact × honesty of feasibility)

### Phase 0 — finish the in-silico package (now; keyboard + free GPU; ~$0)
- [ ] Rigidified / logP-optimized R2 analogs → GNINA + MD (fix the marginal pose + high logP).
- [ ] FEP (relative binding) on top analogs — more rigorous than GNINA (free-tier GPU permitting).
- [ ] **Package the pipeline as a target-agnostic engine** (config-driven: point at any
      UniProt/PDB) — this is what demonstrates "platform, not one-off." Keyboard refactor.
- [ ] Cryptic/ensemble-pocket scan of FKBP12 (MD → pocket detection): can the potency
      ceiling lift? Speculative but the one real shot at the shallow-pocket limit.

### Phase 1 — the decisive de-risking (seed-stage; CRO; ~$50–150k, ~4–8 mo)
- [ ] File the provisional (before disclosure).
- [ ] **Synthesize R2 (+R3/4-CN) and run the make-or-break assays:** FKBP12 binding →
      calcineurin/NFAT counter-screen (non-immunosuppression) → FKBP12.6 counter-screen.
      **This single data set converts the whole computational program into a real asset** and
      is the gate to seed investment. Prefer lung-local/inhaled framing (see mechanism-risk log).
- [ ] Feed the assay data back → first real DMTA turn (Analyze/retrain).

### Phase 2 — build the platform (seed+; ~$1–3M; small team)
- [ ] Stand up the active-learning DMTA loop with a CRO assay partner.
- [ ] Retrain the generative model with the multi-objective reward; automate the gates.
- [ ] **Prove generality: run the engine on a 2nd target** (ideally another shallow/PPI
      target) — this is what makes it a platform, not a single-asset company.
- [ ] Cell-based BMP/SMAD1/5 efficacy (PASMC) for the PAH program.

### Phase 3 — development candidate (Series A)
- [ ] Lead-optimize to a development candidate (potency/ADMET/PK/tox), IND-enabling studies,
      in-vivo PAH models (monocrotaline / SuHx).

## 4. Honest competitive & differentiation picture
- Big AI-drug-discovery players (Recursion, Isomorphic, Insilico, Iambic…) have far more
  compute, data, and wet-lab. A solo/early team will **not** out-scale them.
- The credible differentiators are: (a) the **honest-validation methodology** (trustworthy
  small-data results on hard targets — the opposite of black-box hype), (b) the specific
  **FKBP12/BMP-axis biology + safety-by-design** know-how, (c) capital-efficiency (leads
  from frugal compute). Lead with a **program** (PAH asset) that de-risks the platform,
  not "we have an AI platform" in the abstract — investors fund de-risked programs.

## 5. What it honestly takes (resourcing)
| phase | needs | rough cost | who |
|---|---|---|---|
| 0 in-silico finish | keyboard + free GPU | ~$0 | you (+ this assistant) |
| 1 first wet-lab | CRO + patent attorney | $50–150k | you + CRO + accelerator/angel |
| 2 platform | small team, CRO loop | $1–3M | seed round |
| 3 dev candidate | full team, GLP | $10M+ | Series A |

**Bottleneck is not more computation — it is Phase-1 capital + wet-lab.** The fastest path:
provisional → a few $10k of assays (grant/accelerator/angel: e.g. TIPS, university collab) →
seed on the data.

## 6. What is keyboard-doable next (this assistant, now / free GPU)
1. Package the pipeline into a target-agnostic engine (platform demonstrator).
2. GNINA + MD on the rigidified / logP-optimized analogs (when Colab GPU frees).
3. Cryptic-pocket ensemble scan (potency-ceiling probe).
4. A next-gen multi-objective design round (potency + logP + rigidity + retro).

Everything past that is capital + wet-lab + team — the real work of the company.
