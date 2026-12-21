# Protocol Amendments Log

This file records all post-lock administrative and methodological updates made after tag `v0.1.0-protocol-locked` (`protocol/PROTOCOL_SHA256.txt`). Original locked protocol files remain cryptographically untouched (`sha256sum -c protocol/PROTOCOL_SHA256.txt`).

## Summary Table

| Amendment # | Date (UTC) | Stage at Amendment | Affected Sections | Description of Change | Rationale | Potential Impact on Bias / Results |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | `2026-12-21` | **Pre-search** (`0` queries executed; prior to PROSPERO PDF upload) | `PRISMA_P_PROTOCOL.md` §1, §2, §7, §8; `PROSPERO_REGISTRATION_FORM.md` #1, #4, #9, #11, #23–#24 | (a) Listed shortened PROSPERO registration title for PDF-to-record matching; (b) updated anticipated completion date to **April 19, 2027**; (c) added **Dr. Vincenzo De Luca** as Co-Investigator; (d) added explicit practicing-physician **CME disclosures**; (e) specified **two-reviewer Risk of Bias workflow** (one reviewer assesses, second reviewer independently checks, consensus resolution); (f) confirmed **contacting study investigators** for missing information (up to 2 email attempts, 14-day follow-up). | Align uploaded protocol PDF with the PROSPERO registration record, reflect expanded two-investigator oversight, and formalize transparent non-financial CME disclosures prior to executing any literature searches. | **Risk-reducing / None adverse:** Made strictly *prior* to executing any search or viewing any study data. Adding a second human reviewer (Dr. Vincenzo De Luca) and explicit investigator contact strengthens methodological rigor and lowers appraisal and missing-data bias. |

---

## Amendment #1 — Full Pre-Search Specification (`2026-12-21 UTC`)

**Prospective Status at Time of Amendment:** `PRE-SEARCH` (`0` database queries executed; OSF Registration `4ec8h` archived `2026-12-21T11:05:09Z` at https://osf.io/4ec8h/; GitHub tag `v0.1.0-protocol-locked` intact).

### 1.1 Title Crosswalk (Shortened PROSPERO Title ↔ Full Locked Protocol Title)
To allow PROSPERO reviewers and readers to match this protocol PDF unambiguously to both the PROSPERO and OSF registrations:

- **Shortened PROSPERO Title:** *Continuing Medical Education (CME) Accreditation: Patient Benefit, Resource Efficiency, Administrative Value, or Monetary Benefit? A Systematic Review and Meta-Analysis*
- **Full Locked Protocol Title (`v0.1.0-protocol-locked` / OSF `4ec8h`):** *Continuing Medical Education (CME) Accreditation: Real Patient Benefit, Healthcare Resource Efficiency, Administrative Value, or Primarily Monetary Benefit? A Prospective Systematic Review and Meta-Analysis (or Evidence Synthesis)*

### 1.2 Updated Anticipated Completion Date
- **Revised Anticipated Completion Date:** **April 19, 2027** (updated from the initial `June 30, 2027` placeholder in `PROSPERO_REGISTRATION_FORM.md` #4 to match the active 4-month project timeline starting December 2026).

### 1.3 Review Team Update
- **Dr. Ariel Graff** — Principal Investigator / Guarantor (`dr.ariel.graff@gmail.com`)
- **Dr. Vincenzo De Luca** — Co-Investigator (newly joined prior to search execution; participates in methodological oversight, Risk of Bias verification, consensus reconciliation, and synthesis review)

### 1.4 Explicit CME Disclosures (Conflicts of Interest)
- **Non-Financial Professional Disclosure:** Both review investigators (**Dr. Ariel Graff** and **Dr. Vincenzo De Luca**) are practicing physicians who are required to complete accredited Continuing Medical Education (CME) / Maintenance of Certification (MOC) activities to maintain professional licensure and specialty accreditation.
- **Financial Disclosures:** Neither investigator receives funding from, holds leadership/governance roles in, or has financial conflicts of interest with any CME accrediting body, commercial medical education provider, or pharmaceutical/medical device manufacturer. The review remains completely unfunded.

### 1.5 Two-Reviewer Risk of Bias Assessment Workflow
- For every included study, Risk of Bias and methodological quality will be appraised using design-matched validated instruments (**RoB 2** for RCTs/cluster-RCTs, **ROBINS-I** for non-randomized/quasi-experimental/DiD/ITS studies, **CHEERS 2022 + ECOBIAS** for health-economic evaluations, **MMAT 2018** for mixed-methods/administrative studies, **AMSTAR 2** for prior systematic reviews, and **AACODS** for accreditor grey literature):
  - **Primary Assessment:** One reviewer conducts the primary domain-level and overall Risk of Bias assessment.
  - **Independent Verification:** The second reviewer independently checks and verifies all domain-level and overall Risk of Bias judgments against the original source manuscript.
  - **Disagreement Resolution:** Any discrepancies between the two reviewers are resolved through structured consensus discussion between **Dr. Ariel Graff** and **Dr. Vincenzo De Luca**, with all reconciled judgments logged transparently in the repository audit trail.

### 1.6 Contacting Study Investigators for Missing Information
- Whenever an eligible study or completed trial registration lacks essential quantitative or methodological information (e.g., sample denominators, standard deviations/standard errors/confidence intervals, currency price year, accreditation status details, or unlinked full-text results), the review team will proactively **contact the original study investigators / corresponding authors by email**.
- Outreach will consist of up to **two attempts** (an initial structured data request followed by one reminder after **14 days**). All contact dates, requests, and author responses will be logged transparently under `data/investigator_contact_log.csv`. If missing data cannot be obtained, no single-value outcome imputation will be performed, and the study will be retained in the SWiM synthesis with missingness noted in Risk of Bias.
