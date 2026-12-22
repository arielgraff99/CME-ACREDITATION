# CME Accreditation: Real Patient Benefit, Resource Efficiency, Administrative Value, or Primarily Monetary Benefit?

A **prospective systematic literature review and meta-analysis (or structured evidence synthesis)** evaluating the empirical impact of **Continuing Medical Education (CME) / Continuing Professional Development (CPD) / Maintenance of Certification (MOC) accreditation** across clinical, health-economic, administrative/governance, and financial domains.

## Prospective Registration & Execution Status

- **Protocol Status:** `LOCKED PROSPECTIVELY` (tag `v0.1.0-protocol-locked`, SHA-256 `7/7 OK`; post-lock Amendments #1 & #2 in [`protocol/AMENDMENTS.md`](protocol/AMENDMENTS.md))
- **OSF Registries (Timestamped Registration):** Registered (`4ec8h`, `2026-12-21T11:05:09Z`) — https://osf.io/4ec8h/
- **PROSPERO Registration Packet:** Ready for manual upload at [`protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf`](protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf) (`CRD42026...` ID pending)
- **Human Stage 1 Calibration (`n = 100`, seed `20261221`):** Completed ([report](screening/stage1_calibration_report.json), [audit](screening/stage1_calibration_audit_20261222.json)): `v1` binary agreement `75.0%`, $\kappa = 0.500$, sensitivity `82.1%` (`7` FN: `4` `E2`, `3` `E3`, `0` `E1`) → **Amendment #2 (`stage1_screen.py` v2)** rescued `296` records (`42` non-English); post-hoc internal check reached sensitivity **`97.4%`**, $\kappa = 0.630$, `FP = 18` unchanged ([rescue audit](screening/stage1_v2_rescue_audit.json))
- **Wave 1+2 Search & Screening (`v2`):** `10,991` raw → `8,924` unique (`6,810` with abstracts) → `2,984` passed Stage 1 `v2` → `1,539` passed Stage 2A triage (`430` core Strata A–D, `933` Stratum E, `176` no-abstract OA check)
- **Deep Extraction & Validation:** `80` evaluated (`77` DB + `3` citation-chased UMbRELLA; `32` excluded) → **`48` validated studies (`209` outcomes)** (`41` primary peer-reviewed, `6` prior SRs, `1` accreditor overview; `22` OA full text, `26` abstract-only); `0` validation errors, `0` retractions; OpenAlex `raw_affiliation_strings` COI audit identified **`20/48` (`41.7%`)** accreditor-affiliated studies
- **Separated Official Grey Literature:** `8` cataloged, **`5` official PDFs archived & extracted** (ACCME `2019`/`2023`/`2024`, MBA Australia `2015`, RCPSC `2026`)
- **Synthesis, Figures & Manuscript Draft v1.0:**
  - **PRISMA 2020 Draft PDF (updated to 48 studies):** [`manuscript/CME_Accreditation_Systematic_Review_v1.0.pdf`](manuscript/CME_Accreditation_Systematic_Review_v1.0.pdf) ([build script](manuscript/build_manuscript_pdf.py))
  - **Master Datasets:** [`data/included_studies_master.csv`](data/included_studies_master.csv), [`data/included_studies_master.json`](data/included_studies_master.json), [`data/excluded_deep_review_master.csv`](data/excluded_deep_review_master.csv)
  - **COI Audit & Reconciliation Log:** [`data/coi_openalex_audit.json`](data/coi_openalex_audit.json), [`data/extraction_reconciliation_log.csv`](data/extraction_reconciliation_log.csv)
  - **Synthesis Summary & 7 Figures (PNG/PDF):** [`analysis/synthesis_summary.json`](analysis/synthesis_summary.json), [`analysis/figures/`](analysis/figures/)
- **Remaining Human PI Sign-Off Gates:** See [`screening/HUMAN_PI_VERIFICATION_GUIDE.md`](screening/HUMAN_PI_VERIFICATION_GUIDE.md) (institutional full-text PDFs for `26` abstract-only studies, two-reviewer RoB verification, PROSPERO `CRD` ID, optional EconLit/Embase/Scopus exports).

> **Prospective Proof Rule:** All searches ran *after* `v0.1.0-protocol-locked` and OSF `4ec8h`. Every search run logs exact UTC timestamps, endpoints, verbatim queries, and raw hit counts under `search/logs/`. Locked files under `protocol/` remain cryptographically untouched (`sha256sum -c protocol/PROTOCOL_SHA256.txt` → 7/7 `OK`).

## Repository Structure

```text
CME-ACREDITATION/
├── AGENTS.md                           # Workspace rules (Git sync & prospective integrity)
├── .agents/                            # SessionStart (git pull) & Stop (git commit/push) hooks
├── protocol/                           # LOCKED prospective protocol, Amendment #1 & PROSPERO PDF
├── search/                             # Wave 1+2 logs, raw JSONs, wrappers & separated grey PDFs
├── screening/                          # Dedup, Stage 1 blinded, Stage 2A triage, calibration & PI guide
├── data/                               # OA full texts, 6 batches, master CSV/JSON, COI & reconciliation logs
├── analysis/                           # Reproducible synthesis script, JSON summary & 7 PNG/PDF figures
└── manuscript/                         # PRISMA 2020 Draft v1.0 Markdown, build script & 24-page PDF
```

## Research Scope Summary

- **Geography:** No restriction (global; subgrouped by region & accreditation system)
- **Population:** No restriction (all licensed/practicing health professionals and their patients/health systems; subgrouped by profession)
- **Intervention Scope:** Accredited CME, CPD, CE, MOC, MOL, recertification, and revalidation (subgrouped by standalone CME credits vs. MOC/revalidation)
- **Timeframe:** No restriction (database inception to search date; subgrouped by era)
- **Languages:** No restriction for all languages supported by Google Translate (machine-translated extractions flagged and tested via sensitivity analysis)
- **Analytical Architecture:** 3-Tier Causal Separation × 4 Outcome Domains (Direct Patient Care, Healthcare Resource Utilization/Efficiency, Administrative/Governance Effects, Monetary/Commercial Incentives) × Moore's Levels 1–7
