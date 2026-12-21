# Human Principal Investigator Verification & Sign-Off Guide

**Reviewers:**
- **Dr. Ariel Graff** (Principal Investigator / Guarantor)
- **Dr. Vincenzo De Luca** (Co-Investigator)

**Prospective Lock & Audit Trail:**
- **GitHub Lock Tag:** `v0.1.0-protocol-locked` (`sha256sum -c protocol/PROTOCOL_SHA256.txt` → 7/7 `OK`)
- **OSF Registration:** `4ec8h` (`2026-12-21T11:05:09Z`) — https://osf.io/4ec8h/
- **Pre-Search Amendment #1:** [`protocol/AMENDMENTS.md`](../protocol/AMENDMENTS.md) (`2026-12-21`)
- **PROSPERO Registration PDF:** [`protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf`](../protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf)

---

## Mandatory Human Sign-Off Gates Before Peer-Reviewed Journal Submission

1. **PROSPERO Registration ID (`CRD42026...`):**
   - Upload `CME_Accreditation_Protocol_v1.1_PROSPERO.pdf` to PROSPERO and record the assigned `CRD42026...` ID in `README.md` and the manuscript Methods section.
2. **Stage 1 Blinded Human Calibration (`n = 100`, seed `20261221`):**
   - Independently score `screening/stage1_calibration_sample_100_BLINDED.csv` **before** opening `screening/stage1_calibration_key_UNBLIND_AFTER_SCORING.json`.
   - Run the kappa/sensitivity check script to document inter-rater agreement (target Cohen's $\kappa \ge 0.80$, Stage 1 sensitivity $\ge 95\%$).
3. **Optional Subscription Database Exports:**
   - If institutional access is available for **EconLit**, **Embase**, or **Scopus / Web of Science**, run the locked verbatim companion strings in `protocol/SEARCH_STRATEGIES.md` §8 and place RIS/CSV exports in `screening/subscription_imports/`.
4. **Full-Text Retrieval for Paywalled Landmark Studies (`abstract_only_fulltext_unavailable`):**
   - Studies extracted strictly from retrieved PubMed/OpenAlex abstracts are flagged explicitly with `source_type: "abstract_only_fulltext_unavailable"` in `data/extracted/` and `data/validation_report.json`. Retrieve institutional PDFs where needed to confirm full-text tables and RoB domain ratings.
5. **Two-Reviewer Risk of Bias Sign-Off (Per Amendment #1):**
   - One investigator verifies the AI primary Risk of Bias rating (`RoB_2`, `ROBINS_I`, `CHEERS_2022_ECOBIAS`, `MMAT_2018`, `AMSTAR_2`, `AACODS`), and the second investigator independently checks all ratings, resolving discrepancies by consensus in `data/extraction_reconciliation_log.csv`.
6. **Investigator Contact Log (`data/investigator_contact_log.csv`):**
   - Send up to 2 email requests (14-day follow-up) to corresponding authors of studies missing essential numeric variances, denominators, or currency price years.
