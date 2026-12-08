# Outreach batch 2: 46 new contacts researched, 14/15 sent (2026-12-08)

## What was done
User asked to research 50 additional outreach candidates via subagent, then have
Claude send the first batch directly via Chrome (logged into eurochoic@gmail.com),
after an explicit identity-disclosure instruction change (see below) and a
sample-email approval step.

- Subagent research: found 46 new verifiable contacts (34 `verified` emails sourced
  from official faculty pages / corresponding-author blocks / lab sites, 12 `todo`
  with no guessed emails) across 2 new categories not in the original 25-person
  seed list: **D_calcineurin_NFAT_RyR2** (calcineurin/NFAT and FKBP12.6-RyR2 cardiac
  safety experts — directly relevant to the project's Tier-2 counter-screen) and
  **E_PASMC_iPSC_vascular** (patient-derived pulmonary vascular cell biology,
  relevant to future Tier-3 mechanism work). No duplicates against the existing list.
  Appended to `docs/outreach/mailmerge/targets_seed.csv`.

## Identity disclosure change (user instruction, mid-session)
Earlier in this session the user asked for anonymized outreach ("just say student,
no personal info"); partway through drafting, the user reversed this and asked for
full disclosure: real name (Yulho Choi / 최율호), school (Hwasan Middle School,
Jeonbuk), and age (16, corrected from an initial 15). All batch-2 templates and
sends use this final signature. The sending Gmail account (eurochoic@gmail.com) was
kept as the original account per the user's choice.

## Recovered missing asset
The English one-page summary PDF (`LUMEN_D06_English.pdf`) used in the first
outreach batch (2026-10-03) was not present in the repo (only the Korean
`LUMEN_D06_요약.pdf` was). Recovered by downloading the attachment from the
already-sent Gmail thread to Prof. Morrell and saving it into
`docs/outreach/LUMEN_D06_English.pdf`.

## Reply check on batch 1 (the original 8, sent 2026-10-03)
Checked Gmail before drafting batch 2. **2/8 replied:**
- **Nicholas Morrell** (Cambridge, now retired, no lab) — recommends contacting
  Edda Spiekerkoetter (Stanford), who was already sent batch 1.
- **Injune Kim** (KAIST) — polite non-opinion (not a pharmacology specialist),
  suggests asking pharmacy-school/molecular-design researchers.
- Remaining 6 (Paul Yu, Felix Hausch, Jun Liu, Sungwoo Hong, Jun-Bean Park, Edda
  Spiekerkoetter) are silent after ~2 months.
Both replies logged into `targets_seed.csv` status field.

## Batch 2 send (15 of the 34 verified contacts; paced, not all 34 at once)
Prioritized the two highest-relevance groups: all 7 verified D-group contacts
(Andrew Marks, Xander Wehrens, Björn Knollmann, Jeffery Molkentin, S.R. Wayne Chen,
Susan Hamilton, Martha Cyert), all 4 K-group (Seung Bum Park, Wook-Jin Chung, Young
Jae Lee, Hyun-Woo Rhee — Korean-language template, Korean PDF), and 4 B-group
chemists (Joseph Heitman, Jack Taunton, Jason Gestwicki, Jeffrey Peng — English
template, English PDF). Each email was individually composed (no BCC/mail-merge
blast), content and attachment verified via screenshot before every send.

**14/15 delivered. 1 bounced:** `heitman@duke.edu` (sourced from Duke's official
faculty directory) returned a hard bounce — `550 5.1.1 User unknown in virtual
alias table`. Marked `bounced` in the tracker per the mail-merge guide's rule
(remove/flag bounced addresses immediately); the email itself was not resent to a
guessed address.

## Remaining from this batch (not yet sent)
19 verified contacts (10 A-group, 4 C-group, 5 E-group) remain unsent, to be paced
over subsequent days per the project's existing convention
(`docs/outreach/mailmerge/메일머지_가이드.md`: 15-25/day, not a single blast).
12 contacts remain `todo` (no sourced email).

## What this does and does not change
This is outreach/business-development activity, not a computational result. It
does not change the program's LIMITED/plateau status, D06's validation state, or
any pending gate. Files: `docs/outreach/mailmerge/targets_seed.csv`,
`docs/outreach/LUMEN_D06_English.pdf`.
