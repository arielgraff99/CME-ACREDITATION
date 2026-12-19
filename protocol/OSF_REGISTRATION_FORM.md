# OSF Registries Submission Packet (Generalized Systematic Review Registration — Instant Timestamped DOI)

**Registry URL:** https://osf.io/registries (select **"Generalized Systematic Review Registration"** template)  
**Purpose:** Provides an **immediate, immutable, publicly verifiable timestamped DOI** proving all research questions, hypotheses, search strategies, screening rules, and synthesis plans were locked **prior to executing any database search** (complementing PROSPERO).

---

## 1. Study Information
- **Title:** Continuing Medical Education (CME) Accreditation: Real Patient Benefit, Healthcare Resource Efficiency, Administrative Value, or Primarily Monetary Benefit? A Prospective Systematic Review and Meta-Analysis (or Evidence Synthesis)
- **Contributors:** Dr. Ariel Graff (`dr.ariel.graff@gmail.com`)
- **Review Status at Registration:** `Not yet started` (0 searches executed; protocol locked on GitHub tag `v0.1.0-protocol-locked` with SHA-256 checksums in `protocol/PROTOCOL_SHA256.txt`)

## 2. Research Questions & *A Priori* Hypothesis
- **Primary Research Question:** What is the empirical impact of accredited CME/CPD/MOC/revalidation programs across four domains: (1) direct patient clinical outcomes (Moore's Levels 6–7), (2) healthcare resource utilization and economic efficiency, (3) administrative, governance, and quality-assurance effects, and (4) monetary and commercial incentives?
- **Explicit *A Priori* Working Hypothesis:** Measurable empirical benefits of CME accreditation may cluster primarily in administrative, regulatory, or governance domains (or institutional/monetary flows) rather than direct patient-care improvements, while potential health-system value through reduced healthcare resource utilization must be rigorously evaluated across both clinical and economic databases. Pre-specified falsifiability criteria are locked in `protocol/PRISMA_P_PROTOCOL.md` §3.3.

## 3. Search Strategy (Prospective — Not Yet Executed)
- **Databases (Biomedical):** PubMed/MEDLINE, Europe PMC, ClinicalTrials.gov
- **Databases (Economic & Health Economics):** OpenAlex (including Economics, Finance, Health Policy), RePEc/IDEAS, NBER Working Papers, INAHTA International HTA Database, Tufts CEA Registry (plus locked optional institutional export strings for EconLit, Embase, Scopus/Web of Science)
- **Databases (Education):** ERIC
- **Separated Grey Literature:** Official accreditor/regulator financial & activity reports (ACCME, RCPSC, CFPC, EACCME, national regulators)
- **Citation Chasing:** Backward & forward snowballing of included Tier 1 studies and key prior systematic reviews.
- **Verbatim Strings:** Attached/linked at `protocol/SEARCH_STRATEGIES.md` (`v0.1.0-protocol-locked`).

## 4. Screening & Eligibility Criteria
- **Geography:** No restriction (global)
- **Population:** No restriction (all licensed/practicing health professionals, patients, health systems, payers, accreditors)
- **Intervention:** No restriction across accredited CME, CPD, CE, MOC, MOL, recertification, and revalidation
- **Timeframe:** No restriction (database inception through search execution date)
- **Languages:** No restriction for all languages supported by Google Translate (translated studies flagged and tested in sensitivity analysis)
- **3-Tier Causal Separation:**
  - *Tier 1:* Direct accredited vs. non-accredited comparisons & mandatory CME/MOC policy natural experiments (DiD, ITS, RD)
  - *Tier 2:* Downstream patient clinical outcomes (Moore's Levels 6–7) & healthcare resource utilization / cost-effectiveness of accredited CME/CPD/MOC
  - *Tier 3:* Administrative/governance benefits & burdens, accreditation fees/revenues, commercial support & bias
- **Two-Stage Screening & Exclusion Hierarchy:** Locked in `protocol/SCREENING_CRITERIA.md`.

## 5. Data Extraction & Quality Appraisal
- **Extraction Schema:** Strict JSON Schema locked in `protocol/DATA_EXTRACTION_SCHEMA.json`.
- **Dual Matrix:** Moore's Expanded Outcomes Framework (Levels 1–7) × Stakeholder/Economic Perspective (Patient, Payer/Health System, Clinician/Provider, Accreditor/Regulator, Industry, Societal).
- **Risk of Bias & Certainty:** RoB 2 (RCTs), ROBINS-I (non-randomized/quasi-experimental), CHEERS 2022 + ECOBIAS (economic evaluations), MMAT 2018 (mixed-methods/administrative), AACODS (grey literature), GRADE (overall certainty per outcome domain).

## 6. Synthesis & Statistical Plan
- **Meta-Analysis (`k >= 3` comparable studies in same Tier & Domain):** Random-effects REML with Hartung-Knapp-Sidik-Jonkman (HKSJ) CIs, $I^2$, $\tau^2$, 95% prediction intervals, contour-enhanced funnel plots & Egger's test (`k >= 10`); monetary metrics standardized to 2026 USD PPP.
- **SWiM Synthesis (when heterogeneous):** Effect-direction plots, Harvest plots across Moore's Levels 1–7 × 4 Domains, median/IQR summaries, and strict separation of peer-reviewed studies vs. accreditor grey literature.
- **Pre-Specified Subgroups & Sensitivity Analyses:** Tier, CME vs. MOC, profession, geography/accreditor, funding/accreditor-affiliation, publication era; sensitivity excluding high/critical RoB, Google-translated studies, and accreditor/industry-funded evaluations.

## 7. Files to Upload to OSF Registration Component
Upload the entire `protocol/` folder from GitHub tag `v0.1.0-protocol-locked`:
1. `PRISMA_P_PROTOCOL.md`
2. `PRISMA_P_CHECKLIST.md`
3. `SEARCH_STRATEGIES.md`
4. `SCREENING_CRITERIA.md`
5. `DATA_EXTRACTION_SCHEMA.json`
6. `PROTOCOL_SHA256.txt`
