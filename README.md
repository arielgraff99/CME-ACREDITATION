# CME Accreditation: Real Patient Benefit, Resource Efficiency, Administrative Value, or Primarily Monetary Benefit?

A **prospective systematic literature review and meta-analysis (or structured evidence synthesis)** evaluating the empirical impact of **Continuing Medical Education (CME) / Continuing Professional Development (CPD) / Maintenance of Certification (MOC) accreditation** across clinical, health-economic, administrative/governance, and financial domains.

## Prospective Registration & Audit Status

- **Protocol Status:** `LOCKED PROSPECTIVELY — ZERO SEARCHES EXECUTED`
- **GitHub Prospective Lock Tag:** `v0.1.0-protocol-locked`
- **Cryptographic Integrity Manifest:** [`protocol/PROTOCOL_SHA256.txt`](protocol/PROTOCOL_SHA256.txt)
- **PROSPERO Registration:** Pending user submission via [`protocol/PROSPERO_REGISTRATION_FORM.md`](protocol/PROSPERO_REGISTRATION_FORM.md)
- **OSF Registries (Timestamped Registration):** Registered (`4ec8h`, `2026-12-21T11:05:09Z`) — https://osf.io/4ec8h/ (archived snapshot & DOI `10.17605/OSF.IO/4EC8H`)

> **Prospective Proof Rule:** No database searches may be executed until the protocol commit and `v0.1.0-protocol-locked` release tag exist on GitHub (and external PROSPERO/OSF registration is completed as desired). All subsequent search runs will log exact UTC timestamps and raw queries under `search/logs/`, proving every search occurred *after* the locked protocol.

## Repository Structure

```text
CME-ACREDITATION/
├── AGENTS.md                           # Workspace rules (Git sync & prospective integrity)
├── .agents/
│   ├── hooks.json                      # SessionStart (git pull) & Stop (git commit/push) hooks
│   └── hooks/
│       ├── git_session_start.sh
│       └── git_session_end.sh
├── protocol/                           # LOCKED prospective protocol & registry packets
│   ├── PRISMA_P_PROTOCOL.md            # Full PRISMA-P 2015 systematic review protocol
│   ├── PRISMA_P_CHECKLIST.md           # Complete 17-item PRISMA-P 2015 checklist
│   ├── SEARCH_STRATEGIES.md            # Verbatim biomedical, economic, education & grey queries
│   ├── SCREENING_CRITERIA.md           # Operational Title/Abstract & Full-Text screening rules
│   ├── DATA_EXTRACTION_SCHEMA.json     # Strict JSON Schema for reproducible extraction
│   ├── PROSPERO_REGISTRATION_FORM.md   # Copy-paste ready PROSPERO submission packet
│   ├── OSF_REGISTRATION_FORM.md        # Copy-paste ready OSF Generalized SR Registration packet
│   ├── AMENDMENTS.md                   # Post-lock amendment audit log
│   └── PROTOCOL_SHA256.txt             # SHA-256 cryptographic checksums of all locked files
├── search/logs/                        # Timestamped database search logs (empty at lock)
├── screening/                          # Deduplicated records & screening decisions (empty at lock)
├── data/                               # Structured extracted study datasets (empty at lock)
├── analysis/                           # Python/Quarto meta-analysis & SWiM scripts (empty at lock)
└── manuscript/                         # PRISMA 2020 manuscript & figures (empty at lock)
```

## Research Scope Summary

- **Geography:** No restriction (global; subgrouped by region & accreditation system)
- **Population:** No restriction (all licensed/practicing health professionals and their patients/health systems; subgrouped by profession)
- **Intervention Scope:** Accredited CME, CPD, CE, MOC, MOL, recertification, and revalidation (subgrouped by standalone CME credits vs. MOC/revalidation)
- **Timeframe:** No restriction (database inception to search date; subgrouped by era)
- **Languages:** No restriction for all languages supported by Google Translate (machine-translated extractions flagged and tested via sensitivity analysis)
- **Analytical Architecture:** 3-Tier Causal Separation × 4 Outcome Domains (Direct Patient Care, Healthcare Resource Utilization/Efficiency, Administrative/Governance Effects, Monetary/Commercial Incentives) × Moore's Levels 1–7
