# Human Principal Investigator Verification & Sign-Off Guide

**Reviewers:**
- **Dr. Ariel Graff** (Principal Investigator / Guarantor)
- **Dr. Vincenzo De Luca** (Co-Investigator)

**Prospective Lock & Audit Trail:**
- **GitHub Lock Tag:** `v0.1.0-protocol-locked` (`sha256sum -c protocol/PROTOCOL_SHA256.txt` → 7/7 `OK`)
- **OSF Registration:** `4ec8h` (`2026-12-21T11:05:09Z`) — https://osf.io/4ec8h/
- **Amendments #1–#3:** [`protocol/AMENDMENTS.md`](../protocol/AMENDMENTS.md) (`2026-12-21`, `2026-12-22`, `2026-12-24`)
- **PROSPERO Registration PDF:** [`protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf`](../protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf)

---

## Completed Human & Audit Gates

- [x] **Stage 1 Blinded Human Calibration (`n = 100`, seed `20261221`):** Completed (`2026-12-22`; [`stage1_calibration_report.json`](stage1_calibration_report.json)). `v1` achieved `75.0%` binary agreement, $\kappa = 0.500$, sensitivity `82.1%` (`7` FN); **Amendment #2 (`stage1_screen.py` v2)** rescued `296` records (`42` non-English), raising internal calibration sensitivity to **`97.4%`** ($\kappa = 0.630$; [`stage1_v2_rescue_audit.json`](stage1_v2_rescue_audit.json)).
- [x] **Full-Text Retrieval & Audit (Waves 1–5):** **`45/48` (`93.8%`)** included studies verified from full text (`26` OA full texts + `19` institutional full texts [18 PDFs + 1 Ovid HTML]); all 3 US disciplinary-action HR cohorts (`McDonald 2018`, `Sheth 2023`, `Zhou 2018`) and all key Domain 1–4 studies verified. Copyrighted PDFs are withheld from the public repo with SHA-256 checksums archived in [`data/fulltexts/institutional_ft_manifest_20261224.json`](../data/fulltexts/institutional_ft_manifest_20261224.json).
- [x] **Post-Synthesis Cluster-Adjusted COI & Bayesian Small-*k* Sensitivity Analyses (Amendment #3):** Executed in [`analysis/run_sensitivity_alternatives.py`](../analysis/run_sensitivity_alternatives.py) and archived in [`analysis/sensitivity_alternatives_20261224.json`](../analysis/sensitivity_alternatives_20261224.json).
- [x] **Reporting Checklists & Submission Kit:** Drafted [`manuscript/PRISMA_2020_CHECKLIST.md`](../manuscript/PRISMA_2020_CHECKLIST.md), [`manuscript/SWIM_CHECKLIST.md`](../manuscript/SWIM_CHECKLIST.md), [`manuscript/COVER_LETTER_BMJ_OPEN.md`](../manuscript/COVER_LETTER_BMJ_OPEN.md), and [`data/INVESTIGATOR_OUTREACH_TEMPLATES.md`](../data/INVESTIGATOR_OUTREACH_TEMPLATES.md).

---

## Remaining Mandatory Human Sign-Off Gates Before Peer-Reviewed Journal Submission

1. **Two-Reviewer Risk of Bias & GRADE Sign-Off (`0/48` signed off — Per Amendment #1):**
   - Complete the empty human review columns in [`data/rob_two_reviewer_signoff.csv`](../data/rob_two_reviewer_signoff.csv) (`45` `READY_FULLTEXT_AVAILABLE`, `3` `UNAVAILABLE_ABSTRACT_ONLY`):
     - **Reviewer 1 (Dr. Ariel Graff):** Populate `rev1_ariel_graff_rating`, `rev1_decision_vs_ai`, and `rev1_notes`.
     - **Reviewer 2 (Dr. Vincenzo De Luca):** Independently verify and populate `rev2_vincenzo_deluca_rating`, `rev2_agreement_with_rev1`, and `rev2_notes`.
     - **Consensus:** Resolve discrepancies, populate `final_consensus_rob_rating` and `signoff_date_utc`, log any rating changes in [`data/extraction_reconciliation_log.csv`](../data/extraction_reconciliation_log.csv), and confirm final domain-level GRADE ratings in Table 3 of [`manuscript/manuscript.md`](../manuscript/manuscript.md).
2. **PROSPERO Registration Upload & ID (`CRD42026...`):**
   - Upload [`protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf`](../protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf) to PROSPERO and record the assigned `CRD42026...` ID in [`README.md`](../README.md), [`manuscript/build_manuscript_pdf.py`](../manuscript/build_manuscript_pdf.py), [`manuscript/manuscript.md`](../manuscript/manuscript.md), and [`manuscript/COVER_LETTER_BMJ_OPEN.md`](../manuscript/COVER_LETTER_BMJ_OPEN.md).
3. **Investigator Outreach Execution (Per Amendment #1 §1.6):**
   - Use [`data/INVESTIGATOR_OUTREACH_TEMPLATES.md`](../data/INVESTIGATOR_OUTREACH_TEMPLATES.md) and log outreach dates/responses in [`data/investigator_contact_log.csv`](../data/investigator_contact_log.csv) (up to 2 email attempts, 14-day follow-up) for the 3 unavailable full-text studies (`Lee 2007`, `Fore 1992`, `Sarana 2026`) and 2 full-text studies missing explicit currency price years (`Walshe 2017`, `Brimmer 2009`) — or document a dated decision in [`protocol/AMENDMENTS.md`](../protocol/AMENDMENTS.md) if outreach is waived.
4. **Author Institutional Affiliations, Corresponding Address & ORCIDs:**
   - Replace the `[INSERT ...]` author affiliation, mailing address, and ORCID placeholders in [`manuscript/build_manuscript_pdf.py`](../manuscript/build_manuscript_pdf.py) and [`manuscript/COVER_LETTER_BMJ_OPEN.md`](../manuscript/COVER_LETTER_BMJ_OPEN.md).
5. **Final Clean Manuscript Rebuild:**
   - Once Gates #1–#4 close, remove the `"provisional / verification pending"` and `"PROSPERO pending"` notices in [`manuscript/build_manuscript_pdf.py`](../manuscript/build_manuscript_pdf.py) and re-run `python3 manuscript/build_manuscript_pdf.py` to generate final clean PDF and DOCX files.

---

## Optional Enhancements (Non-Blocking)

- **Last 3 Abstract-Only Studies (`3/48`, `6.2%`):** Interlibrary loan or author copy for `Sarana_2026_REC04556` (`10.56871/mhco.2026.48.48.003`), `Lee_2007_REC03621` (`PMID 17401773`), and `Fore_1992_REC02995` (`10.1002/chp.4750120311`).
- **Optional Subscription Database Exports:** If institutional exports for **EconLit**, **Embase**, **Scopus**, or **Web of Science** are desired, run the locked companion strings in [`protocol/SEARCH_STRATEGIES.md`](../protocol/SEARCH_STRATEGIES.md) §8 and place RIS/CSV exports in `screening/subscription_imports/`.

