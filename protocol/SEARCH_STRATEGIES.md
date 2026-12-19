# Prospective Database Search Strategies (LOCKED — NOT YET EXECUTED)

**Status:** `PROSPECTIVELY LOCKED — 0 QUERIES EXECUTED`  
**Scope Rules Applied:**
- **Geography:** No restriction
- **Population:** No restriction (all healthcare professionals & patients/health systems)
- **Intervention:** Accredited CME, CPD, CE, MOC, MOL, recertification, revalidation (no restriction)
- **Timeframe:** Database inception through execution date (no restriction)
- **Language:** No restriction (any language supported by Google Translate eligible at screening)

---

## Core Conceptual Search Blocks

- **Block A — CME / CPD / MOC / Recertification:**
  `"continuing medical education"` OR `"continuing professional development"` OR `"continuing education"` OR `"maintenance of certification"` OR `"maintenance of licensure"` OR `revalidation` OR `recertification` OR `"continuing health education"` OR `"continuing nursing education"` OR `"continuing pharmacy education"`
- **Block B — Accreditation / Mandatory Regulation:**
  `accredit*` OR `ACCME` OR `EACCME` OR `"Royal College"` OR `Mainpro*` OR `MOC` OR `"mandatory continuing"` OR `"continuing education requirement*"` OR `"licensure requirement*"` OR `"credit hour*"` OR `"credit system*"` OR `credential*`
- **Block C1 — Patient Clinical Outcomes & Quality of Care:**
  `"patient outcome*"` OR `"clinical outcome*"` OR `"health outcome*"` OR `mortality` OR `morbidity` OR `"patient safety"` OR `"adverse event*"` OR `"quality of care"` OR `"quality of health care"` OR `"guideline adherence"` OR `"clinical performance"` OR `"physician performance"` OR `"practice pattern*"`
- **Block C2 — Healthcare Resource Utilization & Economic / Monetary Outcomes:**
  `"resource utilization"` OR `"resource use"` OR `"health care costs"` OR `"healthcare costs"` OR `"cost-effectiveness"` OR `"cost effectiveness"` OR `"cost-benefit"` OR `"cost-utility"` OR `QALY` OR `ICER` OR `"return on investment"` OR `"low-value care"` OR `"inappropriate prescribing"` OR `"unnecessary testing"` OR `hospitalization*` OR `readmission*` OR `"length of stay"` OR `"emergency department"` OR `expenditure*` OR `fee*` OR `revenue*` OR `"commercial support"` OR `"pharmaceutical industry"` OR `"conflict of interest"` OR `"administrative burden"` OR `"compliance cost*"` OR `"occupational licensing"`

---

## 1. PubMed / MEDLINE (NCBI E-utilities — Direct Programmatic Execution)

### Query 1A (Clinical, Resource Utilization, Economic & Administrative Impact of Accredited CME/CPD/MOC)
```text
(
  "Education, Medical, Continuing"[MeSH] OR "Education, Continuing"[MeSH] OR "Education, Nursing, Continuing"[MeSH] OR "Education, Pharmacy, Continuing"[MeSH] OR "Education, Dental, Continuing"[MeSH] OR "Specialty Boards"[MeSH] OR
  "continuing medical education"[tiab] OR "continuing professional development"[tiab] OR "continuing health education"[tiab] OR "maintenance of certification"[tiab] OR "maintenance of licensure"[tiab] OR "physician revalidation"[tiab] OR "medical recertification"[tiab]
)
AND
(
  "Accreditation"[MeSH] OR "Certification"[MeSH] OR "Licensure"[MeSH] OR
  accredit*[tiab] OR ACCME[tiab] OR EACCME[tiab] OR Mainpro*[tiab] OR "mandatory continuing"[tiab] OR "licensure requirement*"[tiab] OR "credit requirement*"[tiab] OR "continuing education credit*"[tiab]
)
AND
(
  "Outcome Assessment, Health Care"[MeSH] OR "Treatment Outcome"[MeSH] OR "Patient Safety"[MeSH] OR "Quality of Health Care"[MeSH] OR "Health Resources"[MeSH] OR "Health Care Costs"[MeSH] OR "Cost-Benefit Analysis"[MeSH] OR "Economics, Medical"[MeSH] OR "Conflict of Interest"[MeSH] OR "Administrative Personnel"[MeSH] OR
  "patient outcome*"[tiab] OR "clinical outcome*"[tiab] OR "health outcome*"[tiab] OR mortality[tiab] OR morbidity[tiab] OR "patient safety"[tiab] OR "quality of care"[tiab] OR "guideline adherence"[tiab] OR "resource utilization"[tiab] OR "resource use"[tiab] OR "low-value care"[tiab] OR "inappropriate prescribing"[tiab] OR hospitalization*[tiab] OR readmission*[tiab] OR "cost-effectiveness"[tiab] OR "cost benefit"[tiab] OR "cost utility"[tiab] OR "return on investment"[tiab] OR "health care cost*"[tiab] OR "healthcare cost*"[tiab] OR expenditure*[tiab] OR "commercial support"[tiab] OR "commercial bias"[tiab] OR "industry funding"[tiab] OR "conflict of interest"[tiab] OR "administrative burden"[tiab] OR "administrative benefit*"[tiab] OR "compliance cost*"[tiab] OR fee[tiab] OR fees[tiab] OR revenue*[tiab]
)
```

### Query 1B (High-Specificity Direct Accreditation Comparisons — Tier 1 Safety Net)
```text
("continuing medical education"[tiab] OR "continuing professional development"[tiab] OR "maintenance of certification"[tiab])
AND
("accredited versus non-accredited"[tiab] OR "accredited vs"[tiab] OR "non-accredited"[tiab] OR "unaccredited"[tiab] OR "mandatory CME"[tiab] OR "mandatory continuing medical education"[tiab] OR "accreditation impact"[tiab] OR "impact of accreditation"[tiab] OR "value of accreditation"[tiab])
```

---

## 2. Europe PMC (REST API — Direct Programmatic Execution)

```text
("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "maintenance of licensure" OR "physician revalidation")
AND
(accredit* OR ACCME OR EACCME OR Mainpro* OR "mandatory continuing" OR "recertification" OR "licensure requirement")
AND
("patient outcome" OR "clinical outcome" OR "quality of care" OR "resource utilization" OR "resource use" OR "low-value care" OR "cost-effectiveness" OR "cost-benefit" OR "healthcare cost" OR "health care cost" OR "return on investment" OR "commercial support" OR "commercial bias" OR "conflict of interest" OR "administrative burden" OR "administrative" OR "governance" OR "fee" OR "revenue" OR "readmission" OR "hospitalization" OR "prescribing")
```

---

## 3. ClinicalTrials.gov (API v2 — Direct Programmatic Execution)

- **Query Term 1:** `"continuing medical education" AND (accreditation OR accredited OR "maintenance of certification")`
- **Query Term 2:** `"continuing professional development" AND (accreditation OR accredited OR "patient outcome" OR cost)`
- **Filters:** None (all statuses, all study types, all phases, all years, global)

---

## 4. OpenAlex (Cross-Disciplinary Biomedical, Health Economics, Labor Economics & Policy API — Direct Programmatic Execution)

### Query 4A (Accredited CME/CPD/MOC × Clinical & Resource Outcomes)
- **Search string:** `("continuing medical education" OR "continuing professional development" OR "maintenance of certification") AND (accreditation OR accredited OR mandatory OR recertification OR revalidation) AND ("patient outcomes" OR "clinical outcomes" OR "resource utilization" OR "health care costs" OR "cost-effectiveness" OR "low-value care" OR prescribing OR hospitalization)`
- **Filters:** None (all years, all countries, all languages, all domains including Economics, Medicine, Health Professions, Social Sciences)

### Query 4B (Economics, Licensing, Administrative & Commercial/Monetary Focus)
- **Search string:** `("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "occupational licensing") AND (accreditation OR mandatory OR recertification OR ACCME OR EACCME) AND (economic OR cost OR fee OR revenue OR "commercial support" OR "pharmaceutical industry" OR "conflict of interest" OR administrative OR governance OR efficiency OR expenditure)`
- **Domain/Topic cross-check:** Explicitly include `Economics, Econometrics and Finance` and `Business, Management and Accounting` alongside `Medicine` and `Health Professions`.

---

## 5. RePEc / IDEAS & NBER Working Papers (Economics & Health Economics — Direct Programmatic / Web Execution)

### RePEc / IDEAS Queries
- **Query 5A:** `("continuing medical education" | "continuing professional development" | "maintenance of certification") + (accreditation | mandatory | recertification | revalidation | licensing)`
- **Query 5B:** `("continuing education" + (physician | doctor | nurse | healthcare | medical)) + (cost | utilization | efficiency | quality | licensing | fee | pharmaceutical)`

### NBER Working Papers Queries
- **Query 5C:** `"continuing medical education"` OR `"maintenance of certification"` OR (`"continuing education"` AND `physician`)

---

## 6. Health Technology Assessment & Cost-Effectiveness Databases (INAHTA & Tufts CEA Registry)

- **INAHTA HTA Database:** `("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "CME") AND (accredit* OR cost* OR economic* OR utilization OR outcome*)`
- **Tufts CEA Registry:** Search keywords `"continuing medical education"`, `"CME"`, `"continuing professional development"`, `"maintenance of certification"`, `"accreditation"` (extracting all published ICER/QALY ratios).

---

## 7. Education Database — ERIC (Institute of Education Sciences API — Direct Programmatic Execution)

```text
("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "continuing health education")
AND
(accreditation OR accredited OR "mandatory continuing" OR recertification OR revalidation)
AND
(outcome OR patient OR cost OR economic OR resource OR utilization OR administrative OR governance OR commercial OR funding OR fee)
```

---

## 8. Companion Subscription-Database Search Strings (For Optional Institutional Export/Import)

*(If the investigator exports RIS/CSV files from institutional subscriptions, they will be imported into `screening/subscription_imports/` and merged transparently into the PRISMA flow diagram.)*

### 8A. EconLit (EBSCOhost / ProQuest)
```text
("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "physician recertification" OR "medical revalidation" OR ("continuing education" AND (physician* OR doctor* OR clinician* OR nurse* OR pharmacist* OR healthcare OR "health care")))
AND
(accredit* OR mandatory OR licens* OR certif* OR regulat* OR credential* OR ACCME)
```

### 8B. Embase (Ovid / Elsevier)
```text
('medical education'/exp OR 'continuing education'/exp OR 'continuing medical education':ti,ab,kw OR 'continuing professional development':ti,ab,kw OR 'maintenance of certification':ti,ab,kw OR 'revalidation':ti,ab,kw)
AND
('accreditation'/exp OR 'certification'/exp OR 'licensure'/exp OR accredit*:ti,ab,kw OR accme:ti,ab,kw OR eaccme:ti,ab,kw OR 'mandatory continuing':ti,ab,kw)
AND
('treatment outcome'/exp OR 'patient safety'/exp OR 'health care quality'/exp OR 'health care utilization'/exp OR 'health care cost'/exp OR 'cost effectiveness analysis'/exp OR 'economic evaluation'/exp OR 'conflict of interest'/exp OR 'resource utilization':ti,ab,kw OR 'low-value care':ti,ab,kw OR 'commercial support':ti,ab,kw OR 'administrative burden':ti,ab,kw OR fee*:ti,ab,kw OR revenue*:ti,ab,kw)
```

### 8C. Scopus / Web of Science
```text
TITLE-ABS-KEY(("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "maintenance of licensure" OR "physician revalidation") AND (accredit* OR ACCME OR EACCME OR Mainpro* OR "mandatory continuing" OR recertification) AND ("patient outcome*" OR "clinical outcome*" OR "quality of care" OR "resource utilization" OR "resource use" OR "low-value care" OR "cost-effectiveness" OR "healthcare cost*" OR "health care cost*" OR "return on investment" OR "commercial support" OR "conflict of interest" OR "administrative" OR governance OR fee* OR revenue*))
```

---

## 9. Separated Grey Literature Sources (Accreditor & Regulator Data Reports)

Analyzed in a **distinct grey-literature stream** (never pooled into clinical meta-analyses without explicit separation):
- **ACCME (US):** Annual Data Reports (activity counts, learner interactions, total income, commercial support %, registration fees, provider counts)
- **RCPSC (Canada):** Maintenance of Certification (MOC) Program reports & annual financial/accreditation data
- **CFPC (Canada):** Mainpro+ accreditation reports & financial/fee schedules
- **EACCME (Europe / UEMS):** Annual activity and accreditation reports
- **National/Regional Regulatory Bodies:** Publicly available statutory/college evaluations of mandatory CME/revalidation (e.g., UK GMC revalidation evaluations, Medical Board of Australia CPD evaluations, US state medical board mandatory CME evaluations)
