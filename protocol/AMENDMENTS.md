# Protocol Amendments Log

This file records all post-lock administrative and methodological updates made after tag `v0.1.0-protocol-locked` (`protocol/PROTOCOL_SHA256.txt`). Original locked protocol files remain cryptographically untouched (`sha256sum -c protocol/PROTOCOL_SHA256.txt`).

## Summary Table

| Amendment # | Date (UTC) | Stage at Amendment | Affected Sections | Description of Change | Rationale | Potential Impact on Bias / Results |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | `2026-12-21` | **Pre-search** (`0` queries executed; prior to PROSPERO PDF upload) | `PRISMA_P_PROTOCOL.md` §1, §2, §7, §8; `PROSPERO_REGISTRATION_FORM.md` #1, #4, #9, #11, #23–#24 | (a) Listed shortened PROSPERO registration title for PDF-to-record matching; (b) updated anticipated completion date to **April 19, 2027**; (c) added **Dr. Vincenzo De Luca** as Co-Investigator; (d) added explicit practicing-physician **CME disclosures**; (e) specified **two-reviewer Risk of Bias workflow** (one reviewer assesses, second reviewer independently checks, consensus resolution); (f) confirmed **contacting study investigators** for missing information (up to 2 email attempts, 14-day follow-up). | Align uploaded protocol PDF with the PROSPERO registration record, reflect expanded two-investigator oversight, and formalize transparent non-financial CME disclosures prior to executing any literature searches. | **Risk-reducing / None adverse:** Made strictly *prior* to executing any search or viewing any study data. Adding a second human reviewer (Dr. Vincenzo De Luca) and explicit investigator contact strengthens methodological rigor and lowers appraisal and missing-data bias. |
| **2** | `2026-12-22` | **Post-Stage 1 calibration** (`n = 100` blinded human scoring completed; commit `e65fcd2`) | `screening/stage1_screen.py` (operational rule implementation only; locked `protocol/SCREENING_CRITERIA.md` untouched) | Expanded automated Stage 1 regex sensitivity (`v1 → v2`) for `E1` (non-English `DPC`/`FMC`/`Fortbildung`/`EMC`/`ECM`/`nascholing` + English `CPE`/`continuing competence`/`continuous medical education`/`continuing board certification`/`CEU`/`AMA PRA`), `E2` (`license/licence renewal`, `registering/licensing/regulatory authority`, `medical license`, `license suspension/revocation`, `board/physician certification`, `accreditation statement`, `accredited by`, non-English equivalents), and `E3` (non-English records with CME+accreditation never auto-dropped by English outcome regex; expanded empirical/domain cues for qualitative research, program evaluation, policy, and COI disclosure statements). **Did not alter** `SCREENING_CRITERIA.md` inclusion/exclusion concepts or regenerate the original `n = 100` calibration sample. | Human calibration (`n = 100`, seed `20261221`) achieved binary agreement `75.0%`, $\kappa = 0.500$, and sensitivity `82.1%` (`7` FN: `4` `E2`, `3` `E3`, `0` `E1`) — below the pre-specified sensitivity target ($\ge 95\%$). A full-corpus `E1` keyword audit also caught `13` genuine French/German/Spanish CME/CPD records excluded by English-only terms. | **Risk-reducing (increases sensitivity; zero protocol loosening):** Strictly recovers potential false negatives excluded by overly narrow automated Stage 1 string matching, preserving the *"no language restriction"* rule. All newly rescued records undergo Stage 2A triage and eligibility review before any inclusion. Note: post-hoc calibration recall is measured on the original `n = 100` set strictly as an internal diagnostic (overfitting disclosure retained). |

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

---

## Amendment #2 — Post-Calibration Stage 1 Sensitivity Refinement (`2026-12-22 UTC`)

**Status at Time of Amendment:** `POST-STAGE-1-CALIBRATION` (human blinded scoring of `n = 100` sample completed in commit `e65fcd2`; all 7 locked files under `protocol/` remain cryptographically untouched).

### 2.1 Triggering Evidence
1. **Human Blinded Calibration (`screening/stage1_calibration_report.json`):** `TP = 32`, `FP = 18`, `FN = 7`, `TN = 43` → binary agreement `75.0%`, Cohen's $\kappa = 0.500$ (`95% CI 0.33–0.67`), sensitivity **`82.1%`** (`32/39`), specificity `70.5%` (`43/61`). All `7` false negatives were `E2` (`4`) or `E3` (`3`), with `0` `E1` false negatives (`31/32` dual-exclude agreement on `E1`).
2. **Full-Corpus `E1` Audit:** Scanning all `3,390` `E1`-excluded records identified `13` genuine French/German/Spanish CME/CPD records missed by English-only terms (`DPC`, `FMC`, `Fortbildung`, `formación médica continuada`), plus omitted English synonyms (`CPE`, `continuing competence`, `continuing board certification`, `continuous medical education`, `AMA PRA`, `CEU`).

### 2.2 Operational Rule Updates (`screening/stage1_screen.py` v2)
- **`E1` (`RE_CME_CPD`):** Added non-English CME/CPD equivalents (`fmc`, `dpc`, `formation médicale continue`, `développement professionnel continu`, `fortbildung`, `weiterbildung`, `educación médica continua`, `formación médica continuada`, `desarrollo profesional continuo`, `educação médica continuada`, `desenvolvimento profissional contínuo`, `educazione continua in medicina`, `nascholing`) and omitted English synonyms (`continuous medical education`, `continuing professional education`, `cpe`, `continuing competence`, `continuing competency`, `continuing board certification`, `ama pra`, `pra category`, `ceu`, `ce credit`, `ce activity`, `ce program`, `remedial medical education`).
- **`E2` (`RE_ACCRED`):** Added licensure/renewal and regulatory synonyms (`license/licence renewal`, `registering/licensing/regulatory authorit*`, `licensing board`, `physician licensure`, `medical license/licence`, `license suspension/revocation`, `board certification`, `physician certification`, `accreditation statement`, `accredited by`, `category 1`, `category i`, `cpd portfolio`, `state organization*`) and non-English equivalents (`akkreditier*`, `acreditación`, `accréditation`, `acreditação`, `décret`, `obligatoire`).
- **`E3` (High-Sensitivity Non-English & Qualitative/Policy Protection):** Added empirical/domain cues for qualitative research, program evaluation, policy, accreditation/COI disclosure statements, and implementation studies; preserved high sensitivity by advancing any record matching `CME/CPD/MOC` + `accreditation` in a non-English language (`lang` outside `en`/`eng`/`english`/`unspecified`) as `UNCERTAIN_INCLUDE_FT` rather than auto-dropping via English-only outcome regex.
- **Unchanged Locked Artifacts:** `screening/stage1_calibration_sample_100_BLINDED.csv`, `screening/stage1_calibration_key_UNBLIND_AFTER_SCORING.json`, `screening/stage1_calibration_sample_100_HUMAN_SCORED.csv`, and all 7 files in `protocol/PROTOCOL_SHA256.txt` remain preserved intact. The v1 → v2 record transition diff is logged to `screening/stage1_v2_rescue_audit.json`.

### 2.3 Bias & Methodological Disclosure
- Re-evaluating `v2` on the same `n = 100` calibration sample confirms elimination of the diagnosed regex blind spots; however, because `v2` was informed by the error modes observed in `n = 100`, **post-hoc calibration sensitivity is reported as an internal rule-verification metric** rather than an out-of-sample generalization estimate. To preserve independence, all newly rescued records pass through Stage 2A triage and eligibility review prior to any extraction or inclusion.

