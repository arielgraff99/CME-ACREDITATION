# Prospective Two-Stage Screening Criteria & Decision Rubric

**Status:** `PROSPECTIVELY LOCKED — PRIOR TO SEARCH EXECUTION`

---

## 1. Stage 1 — Title & Abstract Screening (High-Sensitivity Rule)

Advance a record to Stage 2 (Full-Text Review) if **ALL** of the following are true (or **UNCLEAR** from title/abstract):
1. **Population:** Involves practicing/licensed healthcare professionals (any discipline, any country) and/or their patients, health systems, accreditors, or payers.
2. **Intervention / Exposure:** Addresses accredited CME, CPD, CE, MOC, MOL, recertification, revalidation, or mandatory continuing education regulation/accreditation.
3. **Relevant Outcome Domain (at least one):**
   - Domain 1: Patient clinical outcomes (Moore's Levels 6–7)
   - Domain 2: Healthcare resource utilization, low-value care, prescribing/diagnostic efficiency, or economic evaluation (costs, ICER, QALY, ROI)
   - Domain 3: Administrative, governance, COI firewall, quality-assurance, or regulatory/compliance benefits or burdens
   - Domain 4: Monetary flows, accreditation fees, revenues, commercial/industry funding, or commercial bias
   - *Or* directly compares accredited vs. non-accredited education or mandatory CME policy (Tier 1)
4. **Language:** Written in English or any language supported by Google Translate.

**Stage 1 Fast-Exclusion Codes:**
- `E1_NOT_CME_CPD_MOC`: Undergraduate/pre-licensure medical education (UME), residency/fellowship (GME) only, patient education, or non-healthcare education.
- `E2_NO_ACCREDITATION_LINK`: Educational intervention with zero mention or link to accreditation, mandatory CME/CPD credits, MOC/MOL, recertification, or revalidation.
- `E3_OPINION_NO_DATA`: Editorial, commentary, letter, book review, or news piece without original empirical, economic, or regulatory/financial data.
- `E4_UNSUPPORTED_LANGUAGE`: Language not supported by Google Translate (log language explicitly).

---

## 2. Stage 2 — Full-Text Eligibility & Tier Assignment

For each full-text article retrieved, verify inclusion and assign **Tier(s)** (`Tier 1`, `Tier 2`, `Tier 3`, or `Prior SR / Contextual Umbrella`) and **Outcome Domain(s)** (`Domain 1–4`):

### Inclusion Requirements
- Empirical primary study (RCT, cluster-RCT, DiD, ITS, CBA, cohort, cross-sectional empirical analysis, health-economic evaluation, mixed-methods empirical evaluation, or official empirical financial/regulatory report) **OR** prior systematic review/meta-analysis (cataloged separately for umbrella triangulation & citation chasing; primary studies deduplicated).
- Evaluates accredited CME/CPD/CE/MOC/revalidation and reports extractable data in at least one of **Domains 1–4** (or any Tier 1 accredited vs. non-accredited comparison).

### Stage 2 Exclusion Codes (Mutually Exclusive Hierarchy — Record First Applicable Code)
1. `FT1_UNAVAILABLE`: Full text irretrievable after database, OpenAlex/PMC, institutional, and author-request attempts.
2. `FT2_DUPLICATE_OR_ABSTRACT`: Duplicate publication, secondary report without unique data, or conference abstract lacking extractable outcomes.
3. `FT3_WRONG_POPULATION`: Exclusively students/residents (UME/GME) or non-healthcare professionals.
4. `FT4_NOT_ACCREDITED_EXPOSURE`: Education program neither accredited nor evaluating accreditation/mandatory CME/MOC/revalidation policy.
5. `FT5_SURROGATE_ONLY_L1_L4`: Reports *only* Moore's Levels 1–4 (attendance, satisfaction, self-reported confidence, or knowledge/test scores) **without** a Tier 1 accredited-vs.-non-accredited comparison and **without** any Domain 1 (patient care), Domain 2 (resource use/cost), Domain 3 (administrative/governance), or Domain 4 (monetary/commercial) data. *(Count logged explicitly to quantify the surrogate-outcome gap!)*
6. `FT6_NO_EMPIRICAL_DATA`: Purely conceptual/commentary paper without extractable empirical or financial metrics.
7. `FT7_UNSUPPORTED_LANGUAGE`: Full text in a language unsupported by Google Translate.

---

## 3. Non-English / Google Translate Verification Protocol
- For any record in a non-English language supported by Google Translate:
  1. Preserve original title, citation, and raw PDF/text.
  2. Translate abstract (Stage 1) and full text (Stage 2) via Google Translate.
  3. Cross-check all numeric values, tables, denominators, currency units, and statistical results directly against the original source document (numbers/tables are language-invariant).
  4. Tag record with `translation_used: true` and `source_language` in `DATA_EXTRACTION_SCHEMA.json` for pre-specified sensitivity analysis.
