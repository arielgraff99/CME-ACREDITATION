# Prospective Systematic Review and Meta-Analysis / Evidence Synthesis Protocol (PRISMA-P 2015)

**Protocol Version:** `1.0.0` (Prospective Lock — Prior to Search Execution)  
**Date Locked (UTC):** `2026-12-19`  
**Repository:** `https://github.com/arielgraff99/CME-ACREDITATION`  
**Git Tag:** `v0.1.0-protocol-locked`  
**Search Execution Status:** `NOT STARTED (0 queries executed)`

---

## 1. Title
**Continuing Medical Education (CME) Accreditation: Real Patient Benefit, Resource Efficiency, Administrative Value, or Primarily Monetary Benefit? A Prospective Systematic Review and Meta-Analysis (or Structured Evidence Synthesis)**

---

## 2. Administrative Information & Prospective Governance
- **Principal Investigator / Lead Reviewer:** Dr. Ariel Graff (`arielgraff99`, `dr.ariel.graff@gmail.com`)
- **Methodology & Reproducible Synthesis Support:** Antigravity Research Environment (Python 3.12, Quarto, Pandoc/LaTeX, automated reproducible logging)
- **Registration Plan:**
  1. **PROSPERO (NIHR):** Field-by-field submission packet in `protocol/PROSPERO_REGISTRATION_FORM.md`.
  2. **OSF Registries:** Generalized Systematic Review Registration (PRISMA-P template) in `protocol/OSF_REGISTRATION_FORM.md` to mint an immediate, immutable timestamped DOI.
  3. **Cryptographic & VCS Proof:** SHA-256 checksums (`protocol/PROTOCOL_SHA256.txt`) committed and tagged as `v0.1.0-protocol-locked` on GitHub *prior* to any database query.
- **Amendment Policy:** Locked files under `protocol/` will never be silently edited post-lock. Any necessary post-lock modification will be logged with date, rationale, and methodological impact in `protocol/AMENDMENTS.md`.
- **Funding / Conflicts of Interest:** No external or commercial funding; no financial conflicts of interest with any CME accrediting body, commercial education provider, or pharmaceutical/device manufacturer.

---

## 3. Rationale & *A Priori* Conceptual Hypothesis

### 3.1 Background
Continuing Medical Education (CME), Continuing Professional Development (CPD), and Maintenance of Certification (MOC) / revalidation accreditation systems require substantial recurring investments of clinician time, provider administrative infrastructure, institutional fees, and—in many jurisdictions—commercial sponsorship. Accreditation is broadly justified to regulators, payers, and the public on the premise that formal accreditation safeguards educational independence and improves clinical quality and patient health outcomes.

However, much of the published CME literature evaluates **surrogate outcomes**—such as clinician participation (Moore's Level 1), satisfaction (Level 2), or short-term knowledge/competence gains (Levels 3–4)—rather than **direct patient health outcomes (Levels 6–7)** or **healthcare system resource utilization** (e.g., reductions in low-value care, inappropriate prescribing, unnecessary diagnostic imaging/testing, emergency department visits, hospitalizations, or total costs). Furthermore, most trials evaluate whether *a specific educational intervention* outperforms no education, without isolating the **incremental causal value of formal accreditation itself** (accredited vs. non-accredited education, or mandatory accreditation policy changes).

### 3.2 Neutral Primary Research Questions
To evaluate all evidence objectively without confirmation bias, this review addresses four neutrally framed questions:
1. **Direct Patient Care:** Does accredited CME/CPD/MOC improve direct patient clinical outcomes (Moore's Levels 6–7) compared with non-accredited education, no intervention, or pre-accreditation baseline?
2. **Healthcare Resource Utilization & Economic Efficiency:** Does accredited CME/CPD/MOC reduce low-value care, optimize clinical resource utilization, or demonstrate favorable cost-effectiveness / return on investment from payer or societal perspectives?
3. **Administrative, Governance & Quality-Assurance Effects:** What measurable administrative, regulatory, conflict-of-interest (COI) mitigation, credentialing, or institutional governance benefits—and administrative burdens—are attributable to accreditation?
4. **Monetary & Commercial Incentives:** What are the direct/indirect costs, financial flows, accreditor/provider revenues, and commercial-sponsorship bias risks associated with CME accreditation?

### 3.3 Explicit *A Priori* Working Hypothesis (Falsifiable)
Prior to searching or inspecting the evidence base, the lead reviewer states the following testable *a priori* working hypothesis:
> *Because empirical evidence linking accreditation directly to clinical endpoints appears sparse and heavily reliant on unverified surrogate assumptions, measurable benefits of CME accreditation may cluster primarily in **administrative, governance, and regulatory domains** (or institutional/monetary incentives), with limited, indirect, or low-certainty evidence of **direct benefit in patient care**—though potential system-level gains in **lower healthcare resource utilization** must be rigorously tested across both clinical and economic literature.*

**Pre-Specified Falsifiability & Decision Rules:**
- **Hypothesis Refuted (Strong Patient/System Benefit):** Moderate-to-high GRADE certainty evidence (especially in Tier 1 direct accreditation comparisons or controlled Tier 2 trials) showing statistically and clinically meaningful improvements in Moore's Levels 6–7 patient outcomes and/or validated net reductions in healthcare resource utilization/costs after accounting for accreditation costs.
- **Hypothesis Partially Supported (Indirect/Resource Benefit Only):** Low-certainty or null direct patient clinical benefit, paired with consistent evidence of improved resource utilization efficiency (e.g., reduced inappropriate prescribing/testing) or verified COI/administrative quality gains.
- **Hypothesis Supported (Administrative/Monetary Dominance):** Absent, null, or very-low-certainty evidence for direct patient outcomes and net resource savings, contrasted with documented administrative/compliance functions, substantial direct/opportunity costs, or commercial/revenue incentives.

---

## 4. Analytical Architecture: 3-Tier Causal Separation

To prevent conflating *education effectiveness* with *accreditation effectiveness*, every included study will be prospectively assigned to one or more explicit analytical tiers:

| Tier | Analytical Focus | Typical Study Designs | Core Question Answered |
| :--- | :--- | :--- | :--- |
| **Tier 1** | **Direct Causal Impact of Accreditation** | Accredited vs. non-accredited CME trials/cohorts; mandatory CME/MOC/revalidation policy natural experiments (DiD, ITS, regression discontinuity, state/province staggered adoption) | Does *accreditation itself* (or mandatory accredited CME policy) change patient care, resource use, or costs? |
| **Tier 2** | **Downstream Clinical & Resource-Use Impact of Accredited CME/CPD/MOC** | RCTs, cluster-RCTs, controlled before-after, ITS, cohort studies, economic evaluations (CEA/CUA/CBA/ROI) of *accredited* educational activities | Do accredited CME/CPD/MOC interventions measurably improve patient outcomes (Levels 6–7) or reduce healthcare resource utilization? |
| **Tier 3** | **Administrative, Governance & Monetary/Market Structure** | Accreditor/regulator financial analyses, COI/commercial-bias studies, compliance cost & administrative burden studies, institutional governance evaluations, qualitative/mixed-methods policy studies | What are the administrative benefits/burdens, financial costs, revenues, and commercial bias dynamics of accreditation? |

---

## 5. Eligibility Criteria (PICO / PECO & Scope Boundaries)

### 5.1 Explicit Scope Boundaries (No Arbitrary Restrictions)
- **Geography:** **No restriction** (global; all countries and accreditation systems eligible; planned subgroup analyses by region and system, e.g., US ACCME, Canada RCPSC/CFPC, Europe EACCME, LMICs vs. HICs).
- **Population (P):** **No restriction** (all licensed or practicing healthcare professionals—physicians, surgeons, nurses/nurse practitioners, pharmacists, dentists, psychologists, allied health professionals—as well as the patients, clinical practices, payers, and health systems affected by them; planned subgroup analysis by profession).
- **Intervention / Exposure (I):** **No restriction across accreditation/recertification types**—includes formally accredited CME, CPD, CE, Maintenance of Certification (MOC), Maintenance of Licensure (MOL), revalidation, recertification, and regulatory mandatory continuing education programs (planned subgroup analysis separating standalone accredited CME credit activities from MOC/revalidation/recertification).
- **Comparator (C):** Non-accredited educational activities, no formal CME/CPD/MOC intervention, pre-intervention or pre-policy baseline, alternative accreditation standards, or differing funding models (e.g., commercially/industry-funded vs. independently funded accredited CME). Single-arm economic/financial/administrative studies of accredited systems are eligible in Tier 3 (and flagged in Tier 2 if reporting pre-post resource use).
- **Timeframe:** **No restriction** (from database inception through the exact UTC date of search execution; planned era subgrouping: pre-2000, 2000–2014, 2015–present).
- **Language:** **No restriction for all languages supported by Google Translate.** Studies published in any language supported by Google Translate are eligible; machine-translated extractions will be explicitly flagged (`translation_used = true`), verified against original numeric tables/figures, and evaluated in a pre-specified sensitivity analysis. Only texts in languages unsupported by Google Translate (if any) will be logged and listed as excluded for translation infeasibility.

### 5.2 Four Outcome Domains & Dual Evaluation Matrix
Every included study will be mapped onto **Moore's Expanded Outcomes Framework (Levels 1–7)** crossed with **Stakeholder / Economic Perspective** (*Patient*, *Payer / Health System*, *Clinician / Provider*, *Accreditor / Administrator / Industry*) across four outcome domains:

1. **Domain 1 — Direct Patient Clinical Outcomes (Primary Clinical Endpoint; Moore's Levels 6–7):**
   - Mortality, morbidity, clinical disease control/biomarkers (e.g., HbA1c, BP, LDL, infection/complication rates), patient safety/adverse drug events, diagnostic/treatment accuracy directly affecting patient health, hospital readmissions/admissions attributable to clinical deterioration, and validated patient-reported outcome measures (PROMs / quality of life).
2. **Domain 2 — Healthcare Resource Utilization & Economic Efficiency (Primary Economic Endpoint):**
   - Changes in utilization of healthcare resources (diagnostic imaging, laboratory testing, low-value procedures, inappropriate or high-cost prescribing, antibiotic stewardship, ED visits, inpatient length of stay, preventable hospitalizations), direct medical cost savings, net cost per patient, ICER, QALY/DALY, budget impact, and societal/payer ROI.
3. **Domain 3 — Administrative, Governance & Quality-Assurance Effects:**
   - Conflict-of-interest (COI) firewall adherence, needs-assessment/learning-objective rigor, regulatory/licensure auditability, institutional credentialing standardization, quality-improvement documentation, organizational readiness—*and* administrative compliance burden, paperwork overhead, and clinician opportunity costs.
4. **Domain 4 — Monetary & Commercial Incentives:**
   - Accreditation application/annual fees, provider/accreditor revenues and surplus/profit margins, registration/tuition costs, commercial/pharmaceutical/device sponsorship volume and share, and evidence of commercial/prescribing bias in accredited vs. non-accredited activities.

*(Note: Studies reporting exclusively Moore's Levels 1–2 [participation/satisfaction] or Levels 3–4 [knowledge/competence] WITHOUT any Tier 1 accreditation comparison or any Domain 1–4 clinical, resource-use, administrative, or economic outcome will be excluded at full text, except that prior systematic reviews/umbrella reviews summarizing the Level 1–7 evidence distribution will be cataloged separately for contextual triangulation.)*

### 5.3 Eligible Study Designs
- **Included:** Randomized controlled trials (individual & cluster-RCTs), quasi-experimental studies (difference-in-differences, interrupted time series, regression discontinuity, controlled before-after, instrumental variables), observational cohort and cross-sectional empirical studies, health-economic evaluations (CEA, CUA, CBA, BIA, ROI, costing studies), empirical financial/governance analyses, mixed-methods empirical studies, and prior systematic reviews/meta-analyses (for umbrella comparison and citation chasing; primary studies deduplicated to avoid double counting).
- **Excluded:** Pure opinion pieces, editorials, letters without original empirical/financial data, conference abstracts lacking extractable data (after checking for full publication), undergraduate/pre-licensure medical education (UME) or residency/graduate medical education (GME) without licensed-practitioner CME/CPD/MOC data, and simulated/hypothetical models without empirical input parameters.

---

## 6. Information Sources & Multi-Disciplinary Search Strategy

To capture clinical, healthcare resource-utilization, labor/health-economics, educational, and administrative evidence, searches will span **four complementary streams** (exact verbatim queries locked in `protocol/SEARCH_STRATEGIES.md`):

1. **Biomedical & Clinical Databases (Direct Programmatic Execution):**
   - **PubMed / MEDLINE** (NCBI E-utilities API)
   - **Europe PMC** (REST API — full-text biomedical & health-policy indexing)
   - **ClinicalTrials.gov** (API v2 — completed/unpublished CME accreditation trials to detect publication bias)
2. **Economic & Health-Economic Databases:**
   - **OpenAlex** (API — broad cross-disciplinary coverage of health economics, labor economics, occupational licensing, health services research, and policy journals)
   - **RePEc / IDEAS** (economics journals & working papers)
   - **NBER Working Papers** (health & labor economics quasi-experiments)
   - **INAHTA International HTA Database** & **Tufts CEA Registry** (health technology assessments, resource use, and cost-effectiveness analyses)
   - *Subscription-database companion strings (locked in `SEARCH_STRATEGIES.md` for optional institutional export/import into `screening/`):* **EconLit**, **Embase**, **Web of Science / Scopus**
3. **Education Database:**
   - **ERIC** (Institute of Education Sciences API — medical education & accreditation research)
4. **Separated Grey Literature Stream (Analyzed Distinctly from Peer-Reviewed Evidence):**
   - Official annual data and financial reports from major accrediting/regulatory bodies (**ACCME**, **RCPSC**, **CFPC**, **EACCME**, national medical councils/licensing authorities) to quantify empirical accreditation fee structures, commercial support trends, and activity volumes.
5. **Citation Chasing:** Backward (reference lists) and forward (OpenAlex citing-works) snow-balling of all included Tier 1 studies and key systematic reviews.

---

## 7. Study Records, Deduplication, Screening & Data Extraction

1. **Search Logging:** Every programmatic query saves raw JSON/CSV/RIS results plus a UTC-timestamped audit log (`search/logs/<date>_<db>.json`) recording exact query string, endpoint, total hits, and SHA-256 hash.
2. **Deduplication:** Deterministic deduplication by normalized DOI, PMID/PMCID, and fuzzy title+author+year matching (`screening/deduplication_log.json`).
3. **Two-Stage Screening (`protocol/SCREENING_CRITERIA.md`):**
   - *Stage 1 (Title/Abstract):* Structured screening against PICO & Tier 1–3 eligibility criteria; uncertain records advance to Stage 2 (high-sensitivity rule).
   - *Stage 2 (Full Text):* Full-text retrieval and eligibility coding with explicit primary exclusion reason codes (PRISMA 2020 flow diagram counts automatically generated).
   - *Independent Audit / Dual Verification:* Automated screening passes audited against a human-reviewed calibration sample and full verification of all included Tier 1 & quantitative meta-analysis studies by the Principal Investigator (Dr. Ariel Graff).
4. **Structured Data Extraction (`protocol/DATA_EXTRACTION_SCHEMA.json`):**
   - Strict JSON Schema capturing bibliographic metadata, translation flag, Tier (1/2/3), profession, geography/accreditor, CME vs. MOC subtype, study design, sample sizes (clinicians & patients), Moore's Level (1–7), economic perspective, outcome domain (1–4), quantitative effect sizes (OR/RR/HR/RD, SMD/MD, % resource utilization change, cost/ICER/QALY, currency & price year), funding/COI disclosures, and risk-of-bias scores.

---

## 8. Risk of Bias, Reporting Quality & Certainty of Evidence

Each included study will be appraised using design-matched validated instruments:
- **RCTs / Cluster-RCTs:** Cochrane **RoB 2** (with cluster-RCT extension where applicable).
- **Non-Randomized / Quasi-Experimental / Economic DiD & ITS Studies:** **ROBINS-I**.
- **Health-Economic Evaluations (CEA/CUA/CBA/Costing):** **CHEERS 2022** reporting checklist + **ECOBIAS** bias checklist.
- **Mixed-Methods / Administrative / Policy Studies:** **MMAT (2018)**.
- **Funding & Sponsorship Bias Check:** Explicit extraction of whether the study was funded or authored by an accrediting organization, commercial CME provider, or pharmaceutical/device sponsor (tested via subgroup/sensitivity analysis!).
- **Overall Certainty of Evidence:** **GRADE** (High, Moderate, Low, Very Low) assessed separately for each of the four outcome domains (Direct Patient Care, Resource Utilization/Efficiency, Administrative/Governance, Monetary/Commercial).

---

## 9. Data Synthesis & Statistical Analysis Plan

### 9.1 Quantitative Meta-Analysis (When Clinical & Methodological Homogeneity Permits)
- **Trigger Criterion:** At least `k >= 3` independent studies within the same Tier and Outcome Domain measuring a comparable construct (e.g., patient clinical endpoints, inappropriate prescribing rate, diagnostic utilization rate, or standardized cost reduction).
- **Effect Size Standardization:**
  - Dichotomous clinical/resource outcomes: Risk Ratios (RR) or Odds Ratios (OR) pooled on the log scale (converted to absolute risk differences where baseline risk is reported).
  - Continuous outcomes: Mean Difference (MD) for identical scales or Hedges' `g` (SMD) for varied scales.
  - Economic cost outcomes: Inflated to constant **2026 USD (PPP-adjusted)** using World Bank/OECD CPI & PPP deflators before any pooling or cross-study comparison.
- **Model Specification:** Random-effects meta-analysis using **Restricted Maximum Likelihood (REML)** for between-study variance ($\tau^2$) with **Hartung-Knapp-Sidik-Jonkman (HKSJ)** confidence interval adjustment.
- **Heterogeneity & Reporting Bias:** Quantified via $I^2$, $\tau^2$, Cochran's $Q$, and 95% **prediction intervals**; publication bias assessed via contour-enhanced funnel plots and Egger's / Peters' regression tests when `k >= 10`.

### 9.2 Structured Synthesis Without Meta-Analysis (SWiM)
Where heterogeneity in designs, accreditation systems, or outcome metrics precludes statistical pooling (expected especially for Tier 1 policy studies and Tier 3 administrative/monetary analyses), we will adhere to **SWiM (Synthesis Without Meta-analysis)** guidelines:
- Effect-direction plots (vote counting based on direction of effect paired with sample size and RoB, never solely on p-values),
- Harvest plots across **Moore's Levels 1–7 × 4 Outcome Domains**,
- Summary tables of effect-size medians and interquartile ranges (IQRs), and
- Explicit separation of peer-reviewed empirical evidence vs. accreditor grey-literature financial reports.

### 9.3 Pre-Specified Subgroup & Sensitivity Analyses
- **Subgroups:**
  1. Analytical Tier (Tier 1 direct accreditation vs. Tier 2 accredited CME vs. Tier 3 administrative/financial)
  2. Program type (standalone accredited CME credits vs. MOC/MOL/revalidation/recertification)
  3. Profession (physicians vs. nurses/pharmacists/dentists/interprofessional)
  4. Geography & accreditation model (US ACCME, Canada RCPSC/CFPC, Europe EACCME, other HICs, LMICs)
  5. Funding / sponsorship source (independently funded vs. commercially/industry-funded CME; independent authors vs. accreditor-affiliated authors)
  6. Publication era (pre-2000 vs. 2000–2014 vs. 2015–present)
- **Sensitivity Analyses:**
  1. Excluding high/critical risk-of-bias studies (RoB 2 High / ROBINS-I Critical)
  2. Excluding machine-translated (Google Translate) studies
  3. Excluding accreditor-authored or industry-sponsored evaluations
  4. Comparing REML vs. DerSimonian-Laird / Paule-Mandel estimators (when meta-analyzed)
