# Human Principal Investigator Verification & Sign-Off Guide (v2.0 *CMAJ* Package)

**Reviewers:**
- **Dr. Ariel Graff** (Principal Investigator / Guarantor)
- **Dr. Vincenzo De Luca** (Co-Investigator)

**Prospective Lock & Audit Trail:**
- **GitHub Lock Tag:** `v0.1.0-protocol-locked` (`sha256sum -c protocol/PROTOCOL_SHA256.txt` → 7/7 `OK`)
- **OSF Registration:** `4ec8h` (`2026-12-21T11:05:09Z`) — https://osf.io/4ec8h/ *(currently embargoed until `2027-06-01`; public-safe metadata snapshot in [`protocol/osf_4ec8h_snapshot.json`](../protocol/osf_4ec8h_snapshot.json))*
- **Amendments #1–#4:** [`protocol/AMENDMENTS.md`](../protocol/AMENDMENTS.md) (`2026-12-21`, `2026-12-22`, `2026-12-24`, `2026-12-28`)
- **PROSPERO Registration PDF:** [`protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf`](../protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf)

---

## Completed Technical, Extraction & Editorial Gates

- [x] **Stage 1 Blinded Human Calibration (`n = 100`, seed `20261221`):** Completed (`2026-12-22`; [`stage1_calibration_report.json`](stage1_calibration_report.json)). `v1` achieved `75.0%` binary agreement, $\kappa = 0.500$, sensitivity `82.1%` (`7` FN); **Amendment #2 (`stage1_screen.py` v2)** rescued `296` records (`42` non-English), raising internal calibration sensitivity to **`97.4%`** ($\kappa = 0.630$; [`stage1_v2_rescue_audit.json`](stage1_v2_rescue_audit.json)).
- [x] **Full-Text Retrieval & Audit (Waves 1–5):** **`45/48` (`93.8%`)** included studies verified from full text (`26` OA full texts + `19` institutional full texts [18 PDFs + 1 Ovid HTML]); copyrighted PDFs are withheld from the public repo with SHA-256 checksums archived in [`data/fulltexts/institutional_ft_manifest_20261224.json`](../data/fulltexts/institutional_ft_manifest_20261224.json).
- [x] **Exposure Disaggregation (`E1/E2/E3`) & Deferred Queue Audit (Amendment #4):** Coded all 48 included studies in [`data/exposure_taxonomy_coding_48.csv`](../data/exposure_taxonomy_coding_48.csv) (`E1` Education = `7`, `E2` Credit = `21`, `E3` Credential/Privilege = `20`) and enumerated all `1,462` deferred Stage 2A-eligible records in [`data/deferred_queue_1462.csv`](../data/deferred_queue_1462.csv) (Supplement S3).
- [x] **Statistical & COI Verification Suite (Amendments #3–#4):** Verified exact REML+HKSJ, prediction intervals, Bayesian NNHM across 4 proper priors, and single pre-specified primary COI test (`p = 0.035`) in [`manuscript/supplement/S6_SENSITIVITY_AND_HKSJ_VERIFICATION.md`](../manuscript/supplement/S6_SENSITIVITY_AND_HKSJ_VERIFICATION.md).
- [x] **v2.0 *CMAJ* Manuscript, Figure 1 & Supplements S1–S7:** Built [`manuscript/CME_Accreditation_Systematic_Review_v2.0_CMAJ.pdf`](../manuscript/CME_Accreditation_Systematic_Review_v2.0_CMAJ.pdf), `.docx`, `manuscript.md`, 300-DPI shared-scale Figure 1, Supplements S1–S7, updated PRISMA 2020 / SWiM checklists, and [`manuscript/COVER_LETTER_CMAJ.md`](../manuscript/COVER_LETTER_CMAJ.md), with provisional AI RoB/GRADE quarantined out of main text into Supplement S5.

---

## Remaining Mandatory Human Sign-Off Gates Before *CMAJ* Submission

The v2.0 manuscript is **PENDING HUMAN SIGN-OFF** and **NOT YET SUBMISSION-READY** until these 4 human-only gates are completed:

1. **Two-Reviewer Risk of Bias, Exposure Coding & GRADE Sign-Off (`0/48` signed off — Per Amendments #1 & #4):**
   - Complete the empty human review columns in [`data/rob_two_reviewer_signoff.csv`](../data/rob_two_reviewer_signoff.csv) (`45` `READY_FULLTEXT_AVAILABLE`, `3` `UNAVAILABLE_ABSTRACT_ONLY`) and perform independent second-reviewer verification (VDL) of the E1/E2/E3 exposure codes in [`data/exposure_taxonomy_coding_48.csv`](../data/exposure_taxonomy_coding_48.csv) (computing inter-rater $\kappa$):
     - **Reviewer 1 (Dr. Ariel Graff):** Populate `rev1_ariel_graff_rating`, `rev1_decision_vs_ai`, and `rev1_notes`.
     - **Reviewer 2 (Dr. Vincenzo De Luca):** Independently verify and populate `rev2_vincenzo_deluca_rating`, `rev2_agreement_with_rev1`, and `rev2_notes`.
     - **Consensus:** Resolve discrepancies, populate `final_consensus_rob_rating` and `signoff_date_utc`, log any rating changes in [`data/extraction_reconciliation_log.csv`](../data/extraction_reconciliation_log.csv), and update Supplement S5 (`manuscript/supplement/S5_RISK_OF_BIAS_AND_AI_DISCLOSURE.md`).
2. **Lift OSF `4ec8h` Registration Embargo (Irreversible Public Release — PI Action Only):**
   - Log into https://osf.io/4ec8h/ (currently embargoed until `2027-06-01`, returning HTTP 401 on public API) and lift the embargo so *CMAJ* editors and peer reviewers can verify the timestamped `2026-12-21T11:05:09Z` prospective registration directly. Update `protocol/osf_4ec8h_snapshot.json` and remove the `"embargoed pending release"` notes in [`manuscript/build_cmaj_manuscript.py`](../manuscript/build_cmaj_manuscript.py).
3. **PROSPERO Registration Upload & ID (`CRD42026...`):**
   - Upload [`protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf`](../protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf) to PROSPERO and insert the assigned `CRD42026...` ID into [`README.md`](../README.md), [`manuscript/build_cmaj_manuscript.py`](../manuscript/build_cmaj_manuscript.py), [`manuscript/COVER_LETTER_CMAJ.md`](../manuscript/COVER_LETTER_CMAJ.md), and Supplement S1.
4. **Author Institutional Affiliations, Mailing Address & ORCIDs (Plus Investigator Outreach Disposition):**
   - Replace the `[INSERT ...]` author affiliation and ORCID placeholders in [`manuscript/build_cmaj_manuscript.py`](../manuscript/build_cmaj_manuscript.py) and [`manuscript/COVER_LETTER_CMAJ.md`](../manuscript/COVER_LETTER_CMAJ.md).
   - Either send outreach emails using [`data/INVESTIGATOR_OUTREACH_TEMPLATES.md`](../data/INVESTIGATOR_OUTREACH_TEMPLATES.md) (logging outcomes in [`data/investigator_contact_log.csv`](../data/investigator_contact_log.csv)) or log a dated waiver in [`protocol/AMENDMENTS.md`](../protocol/AMENDMENTS.md).
5. **Final Clean v2.0 Rebuild:**
   - Once Gates #1–#4 close, re-run `python3 manuscript/build_cmaj_manuscript.py` to generate the final submission-ready PDF and DOCX.
