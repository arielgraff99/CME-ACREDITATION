# CME Accreditation: Real Patient Benefit, Resource Efficiency, Administrative Value, or Primarily Monetary Benefit?

A **prospective systematic literature review and meta-analysis (or structured evidence synthesis)** evaluating the empirical impact of **Continuing Medical Education (CME) / Continuing Professional Development (CPD) / Maintenance of Certification (MOC) accreditation** across clinical, health-economic, administrative/governance, and financial domains.

## Prospective Registration & Execution Status

- **Protocol Status:** `LOCKED PROSPECTIVELY` (tag `v0.1.0-protocol-locked`, SHA-256 `7/7 OK`; post-lock Amendments #1, #2 & #3 in [`protocol/AMENDMENTS.md`](protocol/AMENDMENTS.md))
- **OSF Registries (Timestamped Registration):** Registered (`4ec8h`, `2026-12-21T11:05:09Z`) — https://osf.io/4ec8h/
- **PROSPERO Registration Packet:** Ready for manual upload at [`protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf`](protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf) (`CRD42026...` ID pending)
- **Human Stage 1 Calibration (`n = 100`, seed `20261221`):** Completed ([report](screening/stage1_calibration_report.json), [audit](screening/stage1_calibration_audit_20261222.json)): `v1` binary agreement `75.0%`, $\kappa = 0.500$, sensitivity `82.1%` (`7` FN: `4` `E2`, `3` `E3`, `0` `E1`) → **Amendment #2 (`stage1_screen.py` v2)** rescued `296` records (`42` non-English); post-hoc internal check reached sensitivity **`97.4%`**, $\kappa = 0.630$, `FP = 18` unchanged ([rescue audit](screening/stage1_v2_rescue_audit.json))
- **Wave 1+2 Search & Screening (`v2`):** `10,991` raw → `8,924` unique (`6,810` with abstracts) → `2,984` passed Stage 1 `v2` → `1,539` passed Stage 2A triage (`430` core Strata A–D, `933` Stratum E, `176` no-abstract OA check)
- **Deep Extraction, Full-Text Audit (Waves 1–5) & Validation:** `80` evaluated (`77` DB + `3` citation-chased UMbRELLA; `32` excluded; `1,462` deferred) → **`48` validated studies (`214` outcomes)** (`41` primary peer-reviewed, `6` prior SRs, `1` accreditor overview); **`45/48` (`93.8%`) full-text audited** (`26` OA full texts, `19` institutional full texts [18 PDFs + 1 Ovid HTML]) and **`3/48` (`6.2%`) abstract-only** (`Lee 2007`, `Fore 1992`, `Sarana 2026`); `0` validation errors, `0` retractions; OpenAlex + full-text COI audit identified **`22/48` (`45.8%`)** accreditor-affiliated studies
- **Cluster-Adjusted COI & Bayesian Small-*k* Sensitivity (Amendment #3):** [`analysis/run_sensitivity_alternatives.py`](analysis/run_sensitivity_alternatives.py) & [`analysis/sensitivity_alternatives_20261224.json`](analysis/sensitivity_alternatives_20261224.json) — outcome-level Fisher `OR = 3.95` (`p = 0.0063`), exchangeable GEE `OR = 4.68` (`p = 0.036`), cluster-permutation `p = 0.125`; Bayesian NNHM (`k = 3` US disciplinary HRs, Half-Normal(0.5)) `HR = 2.73` (`95% CrI 1.48–5.20`, `95% PI 0.80–9.55`; all 4 proper priors have 95% PIs crossing `1.0`)
- **Separated Official Grey Literature:** `8` cataloged, **`5` official PDFs archived & extracted** (ACCME `2019`/`2023`/`2024`, MBA Australia `2015`, RCPSC `2026`)
- **Synthesis, Figures, Checklists & Manuscript Package v1.0:**
  - **PRISMA 2020 Draft Manuscript (BMJ Open format, 48 studies):** [`manuscript/CME_Accreditation_Systematic_Review_v1.0.pdf`](manuscript/CME_Accreditation_Systematic_Review_v1.0.pdf) | [`manuscript/CME_Accreditation_Systematic_Review_v1.0.docx`](manuscript/CME_Accreditation_Systematic_Review_v1.0.docx) | [`manuscript/manuscript.md`](manuscript/manuscript.md) ([build script](manuscript/build_manuscript_pdf.py))
  - **Reporting Checklists & Submission Kit:** [`manuscript/PRISMA_2020_CHECKLIST.md`](manuscript/PRISMA_2020_CHECKLIST.md), [`manuscript/SWIM_CHECKLIST.md`](manuscript/SWIM_CHECKLIST.md), [`manuscript/COVER_LETTER_BMJ_OPEN.md`](manuscript/COVER_LETTER_BMJ_OPEN.md)
  - **Master Datasets:** [`data/included_studies_master.csv`](data/included_studies_master.csv), [`data/included_studies_master.json`](data/included_studies_master.json), [`data/excluded_deep_review_master.csv`](data/excluded_deep_review_master.csv)
  - **COI, RoB Sign-Off, Outreach & Reconciliation Logs:** [`data/coi_openalex_audit.json`](data/coi_openalex_audit.json), [`data/rob_two_reviewer_signoff.csv`](data/rob_two_reviewer_signoff.csv), [`data/investigator_contact_log.csv`](data/investigator_contact_log.csv), [`data/extraction_reconciliation_log.csv`](data/extraction_reconciliation_log.csv)
  - **Synthesis Summary & 7 Figures (PNG/PDF):** [`analysis/synthesis_summary.json`](analysis/synthesis_summary.json), [`analysis/sensitivity_alternatives_20261224.json`](analysis/sensitivity_alternatives_20261224.json), [`analysis/figures/`](analysis/figures/)
- **Remaining Human PI Sign-Off Gates:** See [`screening/HUMAN_PI_VERIFICATION_GUIDE.md`](screening/HUMAN_PI_VERIFICATION_GUIDE.md) (two-reviewer RoB & GRADE verification in `data/rob_two_reviewer_signoff.csv`, PROSPERO `CRD` ID upload, author outreach log execution/decision, optional ILL for final 3 abstract-only studies, and author institutional affiliations/ORCIDs).

> **Prospective Proof Rule:** All searches ran *after* `v0.1.0-protocol-locked` and OSF `4ec8h`. Every search run logs exact UTC timestamps, endpoints, verbatim queries, and raw hit counts under `search/logs/`. Locked files under `protocol/` remain cryptographically untouched (`sha256sum -c protocol/PROTOCOL_SHA256.txt` → 7/7 `OK`).

## Repository Structure

```text
CME-ACREDITATION/
├── AGENTS.md                           # Workspace rules (Git sync & prospective integrity)
├── .agents/                            # SessionStart (git pull) & Stop (git commit/push) hooks
├── protocol/                           # LOCKED prospective protocol, Amendments #1–#3 & PROSPERO PDF
├── search/                             # Wave 1+2 logs, raw JSONs, wrappers & separated grey PDFs
├── screening/                          # Dedup, Stage 1 v1/v2 blinded, Stage 2A triage, calibration & PI guide
├── data/                               # OA/institutional FT manifests, 7 batches, master CSV/JSON, RoB sign-off, COI & outreach logs
├── analysis/                           # Reproducible synthesis & Amendment #3 sensitivity scripts, JSON summaries & 7 PNG/PDF figures
└── manuscript/                         # BMJ Open draft (MD/PDF/DOCX), build script, PRISMA 2020 & SWiM checklists & cover letter
```

## Research Scope Summary

- **Geography:** No restriction (global; subgrouped by region & accreditation system)
- **Population:** No restriction (all licensed/practicing health professionals and their patients/health systems; subgrouped by profession)
- **Intervention Scope:** Accredited CME, CPD, CE, MOC, MOL, recertification, and revalidation (subgrouped by standalone CME credits vs. MOC/revalidation)
- **Timeframe:** No restriction (database inception to search date; subgrouped by era)
- **Languages:** No restriction for all languages supported by Google Translate (machine-translated extractions flagged and tested via sensitivity analysis)
- **Analytical Architecture:** 3-Tier Causal Separation × 4 Outcome Domains (Direct Patient Care, Healthcare Resource Utilization/Efficiency, Administrative/Governance Effects, Monetary/Commercial Incentives) × Moore's Levels 1–7
