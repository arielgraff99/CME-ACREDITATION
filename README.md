# Does Mandatory Continuing Medical Education Make Care Better?

A **prospective systematic review and exposure-disaggregated evidence synthesis** evaluating the empirical impact of **Continuing Medical Education (CME), Continuing Professional Development (CPD), Maintenance of Certification (MOC), and medical revalidation** across clinical, health-economic, administrative/governance, and financial domains (original locked protocol title preserved intact under `protocol/`).

## Prospective Registration & Execution Status

- **Protocol Status:** `LOCKED PROSPECTIVELY` (tag `v0.1.0-protocol-locked`, SHA-256 `7/7 OK`; post-lock Amendments #1–#4 in [`protocol/AMENDMENTS.md`](protocol/AMENDMENTS.md))
- **OSF Registries (Timestamped Registration):** Registered (`4ec8h`, `2026-12-21T11:05:09Z`) — https://osf.io/4ec8h/ *(currently embargoed until `2027-06-01`; public-safe metadata snapshot archived in [`protocol/osf_4ec8h_snapshot.json`](protocol/osf_4ec8h_snapshot.json) pending PI embargo lift before submission)*
- **PROSPERO Registration Packet:** Ready for manual upload at [`protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf`](protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf) (`CRD42026...` ID pending)
- **Human Stage 1 Calibration (`n = 100`, seed `20261221`):** Completed ([report](screening/stage1_calibration_report.json), [audit](screening/stage1_calibration_audit_20261222.json)): `v1` binary agreement `75.0%`, $\kappa = 0.500$, sensitivity `82.1%` (`7` FN) → **Amendment #2 (`stage1_screen.py` v2)** rescued `296` records (`42` non-English); internal post-hoc check reached sensitivity **`97.4%`**, $\kappa = 0.630$, `FP = 18` unchanged ([rescue audit](screening/stage1_v2_rescue_audit.json))
- **Wave 1+2 Search & Screening (`v2`):** `10,991` raw → `8,924` unique (`6,810` with abstracts) → `2,984` passed Stage 1 `v2` → `1,539` passed Stage 2A triage (`430` core Strata A–D, `933` Stratum E, `176` no-abstract queue)
- **Deep Extraction, Exposure Coding & Full-Text Audit:** `80` evaluated (`77` DB + `3` citation-chased UMbRELLA; `32` excluded; `1,462` deferred in [`data/deferred_queue_1462.csv`](data/deferred_queue_1462.csv)) → **`48` validated studies (`214` outcomes; `182` across `42` non-review empirical studies + `6` separated prior reviews)** coded into **E1 Education (`n = 7`)**, **E2 Credit (`n = 21`)**, and **E3 Credential/Privilege (`n = 20`)** ([`data/exposure_taxonomy_coding_48.csv`](data/exposure_taxonomy_coding_48.csv)); **`45/48` (`93.8%`) full-text audited** (`26` OA + `19` institutional) and **`3/48` (`6.2%`) abstract-only** (`Lee 2007`, `Fore 1992`, `Sarana 2026`); `0` schema errors, `0` retractions; dual OpenAlex + full-text COI audit confirmed **`22/48` (`45.8%`)** accreditor-affiliated studies (`13/20 [65.0%]` in E3: **`27:1`** vs **`3:14`** favourable:unfavourable outcomes)
- **Cluster-Adjusted COI & Small-*k* Sensitivity Suite (Amendments #3–#4):** [`analysis/run_sensitivity_alternatives.py`](analysis/run_sensitivity_alternatives.py) & [`manuscript/supplement/S6_SENSITIVITY_AND_HKSJ_VERIFICATION.md`](manuscript/supplement/S6_SENSITIVITY_AND_HKSJ_VERIFICATION.md) — single pre-specified primary test: study-level proportion-favourable permutation **`p = 0.035`** (`+37.4` percentage points, Mann–Whitney `p = 0.034`); secondary sensitivities: exchangeable GEE `OR = 4.68` (`p = 0.036`) and conservative outcome-weighted cluster permutation `p = 0.125`; exploratory `k = 3` US disciplinary HRs: REML+HKSJ `HR = 2.78` (`95% CI 0.97–7.93`, Higgins *df*=1 PI `0.008–1,011.6`, *df*=2 PI `0.38–20.3`), exact Bayesian NNHM Half-Normal(0.5) `HR = 2.73` (`95% CrI 1.48–5.20`, `95% PI 0.80–9.55`; all 4 proper priors have 95% PIs crossing `1.0`)
- **Separated Official Grey Literature:** `8` catalogued, **`5` official PDFs archived & extracted** (ACCME `2019`/`2023`/`2024`, MBA/AHPRA Australia `2015`, RCPSC MOC Guide `2026`)
- **Restructured v2.0 *CMAJ* Manuscript Package (Pending Human Sign-Off Gates):**
  - **Main Manuscript (*CMAJ* Review / Analysis, 48 studies, 79 Vancouver citations, 2 Boxes, 3 Tables, 1 300-DPI Figure):** [`manuscript/CME_Accreditation_Systematic_Review_v2.0_CMAJ.pdf`](manuscript/CME_Accreditation_Systematic_Review_v2.0_CMAJ.pdf) | [`manuscript/CME_Accreditation_Systematic_Review_v2.0_CMAJ.docx`](manuscript/CME_Accreditation_Systematic_Review_v2.0_CMAJ.docx) | [`manuscript/manuscript.md`](manuscript/manuscript.md) ([build script](manuscript/build_cmaj_manuscript.py))
  - **Online Supplements S1–S7:**
    - [`S1_PRISMA_SWIM_CHECKLISTS.md`](manuscript/supplement/S1_PRISMA_SWIM_CHECKLISTS.md) — PRISMA 2020 flow summary, 27-item PRISMA 2020 checklist, and 9-item SWiM checklist
    - [`S2_VERBATIM_SEARCH_STRINGS.md`](manuscript/supplement/S2_VERBATIM_SEARCH_STRINGS.md) — All 14 verbatim search strings, timestamps, hit counts, filter flags, and SHA-256 hashes
    - [`S3_DEFERRED_QUEUE_1462.csv`](manuscript/supplement/S3_DEFERRED_QUEUE_1462.csv) — Complete line-item inventory of all 1,462 deferred Stage 2A-eligible records
    - [`S4_EXTRACTION_EXPOSURE_CODING.csv`](manuscript/supplement/S4_EXTRACTION_EXPOSURE_CODING.csv) — Complete 48-study extraction and E1/E2/E3 exposure coding sheet
    - [`S5_RISK_OF_BIAS_AND_AI_DISCLOSURE.md`](manuscript/supplement/S5_RISK_OF_BIAS_AND_AI_DISCLOSURE.md) — Provisional AI risk-of-bias table (`0/48` human sign-offs; quarantined out of main text), affiliation audit (`22 Yes / 26 No`), and AI-use disclosure
    - [`S6_SENSITIVITY_AND_HKSJ_VERIFICATION.md`](manuscript/supplement/S6_SENSITIVITY_AND_HKSJ_VERIFICATION.md) — Exact HKSJ, prediction-interval, Bayesian NNHM, and single-primary COI hierarchy verification
    - [`S7_PROTOCOL_DEVIATIONS_TABLE.md`](manuscript/supplement/S7_PROTOCOL_DEVIATIONS_TABLE.md) — Complete locked-protocol deviation mapping table
  - **Checklists & Cover Letter:** [`manuscript/PRISMA_2020_CHECKLIST.md`](manuscript/PRISMA_2020_CHECKLIST.md), [`manuscript/SWIM_CHECKLIST.md`](manuscript/SWIM_CHECKLIST.md), [`manuscript/COVER_LETTER_CMAJ.md`](manuscript/COVER_LETTER_CMAJ.md)
  - **Master Datasets & Audit Logs:** [`data/included_studies_master.csv`](data/included_studies_master.csv), [`data/included_studies_master.json`](data/included_studies_master.json), [`data/exposure_taxonomy_coding_48.csv`](data/exposure_taxonomy_coding_48.csv), [`data/deferred_queue_1462.csv`](data/deferred_queue_1462.csv), [`data/excluded_deep_review_master.csv`](data/excluded_deep_review_master.csv), [`data/coi_openalex_audit.json`](data/coi_openalex_audit.json), [`data/rob_two_reviewer_signoff.csv`](data/rob_two_reviewer_signoff.csv), [`data/investigator_contact_log.csv`](data/investigator_contact_log.csv), [`data/extraction_reconciliation_log.csv`](data/extraction_reconciliation_log.csv)
  - **Main Figure & Supporting Plots:** [`analysis/figures/fig1_cmaj_measurement_gap.png`](analysis/figures/fig1_cmaj_measurement_gap.png) (300 DPI shared-scale CMAJ Figure 1) plus archival figures in [`analysis/figures/`](analysis/figures/)
- **Remaining Mandatory Human Sign-Off Gates:** See [`screening/HUMAN_PI_VERIFICATION_GUIDE.md`](screening/HUMAN_PI_VERIFICATION_GUIDE.md) — (1) two-reviewer RoB & exposure coding sign-off (`0/48` completed), (2) lifting OSF `4ec8h` embargo, (3) PROSPERO `CRD` upload, and (4) populating author institutional affiliations & ORCIDs.

> **Prospective Proof Rule:** All searches ran *after* `v0.1.0-protocol-locked` and OSF `4ec8h`. Every search run logs exact UTC timestamps, endpoints, verbatim queries, and raw hit counts under `search/logs/`. Locked files under `protocol/` remain cryptographically untouched (`sha256sum -c protocol/PROTOCOL_SHA256.txt` → 7/7 `OK`).

## Repository Structure

```text
CME-ACREDITATION/
├── AGENTS.md                           # Workspace rules (Git sync & prospective integrity)
├── .agents/                            # SessionStart (git pull) & Stop (git commit/push) hooks
├── protocol/                           # LOCKED prospective protocol, Amendments #1–#4, OSF snapshot & PROSPERO PDF
├── search/                             # Wave 1+2 logs, raw JSONs, wrappers & separated grey PDFs
├── screening/                          # Dedup, Stage 1 v1/v2 blinded, Stage 2A triage, calibration & PI guide
├── data/                               # Master CSV/JSON, exposure coding, 1,462 deferred queue, FT manifests, RoB/COI logs
├── analysis/                           # Reproducible synthesis, sensitivity scripts, JSON summaries & CMAJ Figure 1
└── manuscript/                         # v2.0 CMAJ manuscript (MD/PDF/DOCX), Supplements S1–S7, checklists & cover letter
```
