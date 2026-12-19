# PROSPERO Registration Submission Packet (Copy-Paste Ready)

**Registry URL:** https://www.crd.york.ac.uk/prospero/  
**Status:** Ready for Principal Investigator submission *prior to running any database searches*.  
**Companion Locked GitHub Protocol:** `https://github.com/arielgraff99/CME-ACREDITATION` (tag `v0.1.0-protocol-locked`)

---

### 1. Review Title
Continuing Medical Education (CME) Accreditation: Real Patient Benefit, Healthcare Resource Efficiency, Administrative Value, or Primarily Monetary Benefit? A Systematic Review and Meta-Analysis (or Evidence Synthesis)

### 2. Original Language Title
English (same as above)

### 3. Anticipated or Actual Start Date
2026-12-19 *(protocol locked prior to search; database searches begin only after registration submission)*

### 4. Anticipated Completion Date
2027-06-30

### 5. Stage of Review at Time of This Submission
- Preliminary searches: **Not started**
- Piloting of the study selection process: **Not started**
- Formal screening of search results against eligibility criteria: **Not started**
- Data extraction: **Not started**
- Risk of bias (quality) assessment: **Not started**
- Data analysis: **Not started**

### 6. Named Contact
Dr. Ariel Graff

### 7. Named Contact Email
`dr.ariel.graff@gmail.com`

### 8. Named Contact Address / Country
Canada

### 9. Review Team Members & Organizational Affiliations
- Dr. Ariel Graff (Principal Investigator / Guarantor)

### 10. Funding Sources / Sponsors
None (unfunded independent academic review).

### 11. Conflicts of Interest
None declared. The investigators have no financial relationships with CME accrediting bodies, commercial medical education providers, or pharmaceutical/medical device companies.

### 12. Review Question
Does formal accreditation of Continuing Medical Education (CME), Continuing Professional Development (CPD), or Maintenance of Certification (MOC)/revalidation programs improve direct patient clinical outcomes (Moore's Levels 6–7) or reduce healthcare resource utilization and costs—or are the empirically demonstrated effects of accreditation predominantly administrative/governance-related or monetary/commercial?

*Explicit a priori hypothesis (falsifiable):* Given widespread reliance on lower-level surrogate outcomes (attendance, satisfaction, knowledge), measurable benefits of CME accreditation may cluster primarily in administrative, regulatory, or governance domains (and institutional/monetary flows) rather than direct patient-care outcomes, while potential health-system gains through lower healthcare resource utilization require systematic evaluation across both clinical and economic literature.

### 13. Searches
Comprehensive, multi-disciplinary searches will be conducted from **database inception through search execution date** (no date restriction, no geographic restriction, no language restriction for all languages supported by Google Translate):
- **Biomedical:** PubMed/MEDLINE, Europe PMC, ClinicalTrials.gov
- **Economic & Health Economics:** OpenAlex (health & labor economics, policy), RePEc/IDEAS, NBER Working Papers, INAHTA International HTA Database, Tufts CEA Registry (plus optional institutional subscription exports from EconLit, Embase, Scopus/Web of Science using locked verbatim strings)
- **Education:** ERIC
- **Separated Grey Literature:** Official accreditor/regulator annual data and financial reports (ACCME, RCPSC, CFPC, EACCME, national medical regulators)
- **Citation Chasing:** Backward and forward citation tracking of all included Tier 1 studies and prior systematic reviews.

Full verbatim search strings are pre-locked in `protocol/SEARCH_STRATEGIES.md` on GitHub (`v0.1.0-protocol-locked`).

### 14. URL to Search Strategy
`https://github.com/arielgraff99/CME-ACREDITATION/blob/v0.1.0-protocol-locked/protocol/SEARCH_STRATEGIES.md`

### 15. Condition or Domain Being Studied
Healthcare quality, patient clinical outcomes, healthcare resource utilization, health economics, and governance/accreditation of Continuing Medical Education (CME), Continuing Professional Development (CPD), and Maintenance of Certification (MOC)/revalidation across all clinical disciplines.

### 16. Participants / Population
**No restriction:** All licensed or practicing healthcare professionals globally (physicians, surgeons, nurses/nurse practitioners, pharmacists, dentists, allied health professionals), the patients under their care, and the health systems, payers, providers, and accrediting organizations involved.

### 17. Intervention(s), Exposure(s)
**No restriction across accreditation types:** Formally accredited CME, CPD, CE, Maintenance of Certification (MOC), Maintenance of Licensure (MOL), recertification, revalidation, and mandatory accredited continuing education policies.

### 18. Comparator(s) / Control
Non-accredited educational activities, no formal CME/CPD/MOC intervention, pre-accreditation or pre-policy baseline, alternative accreditation standards, or differing funding models (e.g., commercially/industry-funded vs. independently funded CME). Single-arm empirical economic/financial/administrative evaluations are eligible in Tier 3.

### 19. Types of Study to Be Included
RCTs, cluster-RCTs, quasi-experimental studies (difference-in-differences, interrupted time series, regression discontinuity, controlled before-after, instrumental variables), observational cohort/cross-sectional empirical studies, health-economic evaluations (CEA, CUA, CBA, BIA, ROI, costing studies), empirical financial/governance analyses, mixed-methods empirical studies, and prior systematic reviews (cataloged separately for umbrella triangulation without double-counting primary studies).

Exclusions: Opinion/commentary articles without empirical data; pre-licensure (UME) or residency (GME) education only; studies reporting exclusively Moore's Levels 1–4 (attendance/satisfaction/knowledge/competence) with no Tier 1 accreditation comparison and no Domain 1–4 outcome; languages unsupported by Google Translate.

### 20. Context
Global, all clinical care settings (primary, secondary, tertiary, community, regulatory/accreditation systems), no geographic or timeframe restrictions.

### 21. Main Outcome(s)
1. **Direct Patient Clinical Outcomes (Moore's Levels 6–7):** Mortality, morbidity, disease control/clinical biomarkers, adverse events/patient safety, preventable clinical hospitalizations/readmissions, and validated patient-reported outcomes (PROMs).
2. **Healthcare Resource Utilization & Health-System Efficiency:** Changes in diagnostic/laboratory/imaging utilization, inappropriate prescribing, low-value care, ED visits, length of stay, direct medical costs, ICER, QALY/DALY, and payer/societal ROI (standardized to 2026 USD PPP where applicable).

### 22. Additional Outcome(s)
3. **Administrative, Governance & Quality-Assurance Effects:** COI firewall adherence, needs-assessment quality, regulatory/licensure auditability, institutional quality assurance, administrative burden, and clinician opportunity cost.
4. **Monetary & Commercial Incentives:** Accreditation fees, provider/accreditor revenues, commercial/industry sponsorship volumes and share, and prescribing/content bias.

### 23. Data Extraction (Selection and Coding)
Two-stage screening (Title/Abstract then Full Text) following `protocol/SCREENING_CRITERIA.md` with explicit PRISMA 2020 exclusion codes. Structured data will be extracted into a strict JSON schema (`protocol/DATA_EXTRACTION_SCHEMA.json`) covering bibliographic info, Google Translate flag, 3-Tier causal classification (Tier 1: direct accreditation causal impact; Tier 2: downstream clinical/resource impact of accredited CME; Tier 3: administrative/monetary structure), Moore's Level (1–7), economic perspective, effect sizes, costs (standardized to 2026 USD PPP), funding/accreditor affiliation, and risk of bias. All Tier 1 and meta-analyzed extractions will be independently verified by the Principal Investigator.

### 24. Risk of Bias (Quality) Assessment
- RCTs / Cluster-RCTs: Cochrane **RoB 2**
- Non-randomized / Quasi-experimental / DiD / ITS: **ROBINS-I**
- Health-economic evaluations: **CHEERS 2022** + **ECOBIAS**
- Mixed-methods / Administrative studies: **MMAT (2018)**
- Grey literature financial/regulatory reports: **AACODS**
- Overall certainty per outcome domain: **GRADE**
- Funding and accreditor-authorship bias will be explicitly tracked and tested in sensitivity analyses.

### 25. Strategy for Data Synthesis
- **Quantitative Meta-Analysis:** Conducted when `k >= 3` clinically and methodologically comparable studies exist within the same Tier and Outcome Domain, using random-effects **REML** with **Hartung-Knapp-Sidik-Jonkman (HKSJ)** confidence intervals, $I^2$, $\tau^2$, 95% prediction intervals, and contour-enhanced funnel plots / Egger's test (`k >= 10`).
- **Structured Synthesis Without Meta-Analysis (SWiM):** Used where heterogeneity precludes pooling, via effect-direction plots, Harvest plots mapping Moore's Levels 1–7 × 4 Outcome Domains, and median/IQR summaries, strictly separating peer-reviewed evidence from accreditor grey literature.

### 26. Analysis of Subgroups or Subsets
Pre-specified subgroups:
1. Analytical Tier (Tier 1 direct accreditation vs. Tier 2 accredited CME vs. Tier 3 administrative/monetary)
2. Program type (standalone accredited CME credits vs. MOC/MOL/revalidation/recertification)
3. Profession (physicians vs. nurses/pharmacists/dentists/interprofessional)
4. Geography & accreditation system (North America ACCME/RCPSC/CFPC vs. Europe EACCME vs. other HICs vs. LMICs)
5. Funding/sponsorship & author affiliation (independent vs. commercially funded vs. accreditor-authored)
6. Publication era (pre-2000 vs. 2000–2014 vs. 2015–present)

Sensitivity analyses: excluding high/critical RoB studies; excluding Google Translate machine-translated studies; excluding accreditor-authored/industry-funded studies.

### 27. Type and Method of Review
Systematic review; Meta-analysis; Cost-effectiveness / Health economic synthesis; Health services & policy synthesis.

### 28. Language
All languages supported by Google Translate (English primary reporting language).

### 29. Country
Canada (global review scope).

### 30. Keywords
Continuing Medical Education; Continuing Professional Development; Maintenance of Certification; Accreditation; Patient Outcomes; Healthcare Resource Utilization; Health Economics; Cost-Effectiveness; Administrative Burden; Commercial Bias; Systematic Review; Meta-Analysis.
