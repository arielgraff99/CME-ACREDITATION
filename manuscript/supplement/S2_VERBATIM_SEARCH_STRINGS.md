# Supplement S2: Verbatim Database Search Strings, Endpoints, Execution Dates, and Yields

All searches were executed strictly after protocol lock (`v0.1.0-protocol-locked`, SHA-256 7/7 OK) and timestamped OSF registration (`4ec8h`, `2026-12-21T11:05:09Z`).

**Important methodological disclosures:**
1. **Outcome-block filtering in `pubmed_1a`:** The primary PubMed query (`pubmed_1a`, 4,558 hits) and `eric` (35 hits) combined three Boolean blocks (`CME/CPD/MOC` AND `Accreditation/Licensure/Certification` AND a broad 4-domain clinical, economic, administrative, COI, fee, and revenue block). Companion queries `pubmed_1b` (59 hits), `openalex_econ_finance_mgmt` (850 hits), `europepmc_oa` (187 hits), `inahta_hta` (11 hits), and `ctgov_t1`/`t2` (9 hits) did **not** apply a clinical-outcome filter.
2. **English-language search identification vs multilingual screening:** Query strings used English MeSH and text terms; however, no language filter was applied during database retrieval, capturing non-English records with English titles/abstracts/MeSH indexing across >12 languages (German `n=31`, Spanish `n=31`, French `n=28`, Russian `n=17`, Chinese `n=13`, Indonesian `n=12`, Thai `n=11`, Portuguese `n=9`, Italian `n=8`, Ukrainian `n=7`, Korean `n=6`, and others). Three non-English primary studies (French `Beydon 2010`, Chinese `Liu 2024` [English publication], Russian `Sarana 2026` abstract) were evaluated.
3. **RePEc/IDEAS access blocks:** `repec_5a` and `repec_5b` returned `0` programmatically retrievable records due to server-side TCP timeouts / client-side JS gating; economics coverage was mitigated via OpenAlex Economics/Finance/Management (`fields 20|14`, `n=850`), OpenAlex Query 4B (`n=1,701`), and NBER (`n=1`).

## Summary Yield Table

| Query ID | Database | Interface / Platform | UTC Run Window | Raw Hits | Retrieved | Outcome Filter? | Raw File SHA-256 (first 12) |
| :--- | :--- | :--- | :--- | ---: | ---: | :---: | :--- |
| `ctgov_t1` | ClinicalTrials.gov | ClinicalTrials.gov API v2 (via clinical_trials_api.py wrapper) | `2026-12-21T18:40:41Z` – `18:40:41Z` | 8 | 8 | No | `2cd8fcaed50b` |
| `ctgov_t2` | ClinicalTrials.gov | ClinicalTrials.gov API v2 (via clinical_trials_api.py wrapper) | `2026-12-21T18:40:41Z` – `18:40:42Z` | 1 | 1 | No | `af1a28d6742e` |
| `eric` | ERIC (Education Resources Information Center) | IES ERIC REST API (https://api.ies.ed.gov/eric/) | `2026-12-21T19:17:40Z` – `19:17:40Z` | 35 | 35 | Yes (4-domain block) | `44f6a29663c0` |
| `europepmc_oa` | Europe PMC (Open Access subset via wrapper) | Europe PMC REST API (via europepmc_api.py wrapper; OPEN_ACCESS:y enforced) | `2026-12-21T18:44:23Z` – `18:44:50Z` | 187 | 187 | No | `bd00cd4b5b4b` |
| `inahta_hta` | INAHTA International HTA Database | INAHTA web search (https://database.inahta.org/search) | `2026-12-21T18:35:07Z` – `18:35:08Z` | 11 | 11 | No | `027cce703b76` |
| `nber_via_openalex` | OpenAlex | OpenAlex REST API (via openalex_cli.py wrapper) | `2026-12-21T19:18:20Z` – `19:18:21Z` | 1 | 1 | No | `1b8f2685f928` |
| `openalex_4a_tiab` | OpenAlex | OpenAlex REST API (via openalex_cli.py wrapper) | `2026-12-21T18:34:11Z` – `18:34:27Z` | 698 | 698 | Yes (4-domain block) | `6c6cdb9bbf0a` |
| `openalex_4b_tiab` | OpenAlex | OpenAlex REST API (via openalex_cli.py wrapper) | `2026-12-21T19:17:40Z` – `19:18:20Z` | 1,701 | 1,701 | Yes (4-domain block) | `582b2916e1f0` |
| `openalex_econ_finance_mgmt` | OpenAlex | OpenAlex REST API (via openalex_cli.py wrapper) | `2026-12-21T19:21:18Z` – `19:21:32Z` | 850 | 850 | No | `e681263c13d8` |
| `openalex_social_policy_health` | OpenAlex | OpenAlex REST API (via openalex_cli.py wrapper) | `2026-12-21T19:21:32Z` – `19:22:17Z` | 2,882 | 2,882 | Yes (4-domain block) | `03d7b7254aff` |
| `pubmed_1a` | PubMed / MEDLINE | NCBI E-utilities REST API (via pubmed_api.py wrapper) | `2026-12-21T18:32:42Z` – `18:33:12Z` | 4,558 | 4,558 | Yes (4-domain block) | `bd4e45748d39` |
| `pubmed_1b` | PubMed / MEDLINE | NCBI E-utilities REST API (via pubmed_api.py wrapper) | `2026-12-21T18:32:40Z` – `18:32:42Z` | 59 | 59 | No | `0c2511464be3` |
| `repec_5a` | RePEc / IDEAS | IDEAS web search (https://ideas.repec.org/cgi-bin/htsearch2) | `2026-12-21T18:34:46Z` – `18:34:57Z` | 0 | 0 | No | `8cd7b5090a3b` |
| `repec_5b` | RePEc / IDEAS | IDEAS web search (https://ideas.repec.org/cgi-bin/htsearch2) | `2026-12-21T18:34:57Z` – `18:35:07Z` | 0 | 0 | No | `51d2ce33df71` |
| **TOTAL** | **All electronic streams** | — | `2026-12-21` | **10,991** | **10,991** | — | Deduplicated: **8,924** unique |

## Verbatim Executed Query Strings

### `ctgov_t1` — ClinicalTrials.gov
- **Platform/Interface:** ClinicalTrials.gov API v2 (via clinical_trials_api.py wrapper)
- **UTC Timestamp:** `2026-12-21T18:40:41Z` to `2026-12-21T18:40:41Z`
- **Hits / Retrieved:** `8` / `8`
```text
"continuing medical education" AND (accreditation OR accredited OR "maintenance of certification")
```

### `ctgov_t2` — ClinicalTrials.gov
- **Platform/Interface:** ClinicalTrials.gov API v2 (via clinical_trials_api.py wrapper)
- **UTC Timestamp:** `2026-12-21T18:40:41Z` to `2026-12-21T18:40:42Z`
- **Hits / Retrieved:** `1` / `1`
```text
"continuing professional development" AND (accreditation OR accredited OR "patient outcome" OR cost)
```

### `eric` — ERIC (Education Resources Information Center)
- **Platform/Interface:** IES ERIC REST API (https://api.ies.ed.gov/eric/)
- **UTC Timestamp:** `2026-12-21T19:17:40Z` to `2026-12-21T19:17:40Z`
- **Hits / Retrieved:** `35` / `35`
```text
("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "continuing health education") AND (accreditation OR accredited OR "mandatory continuing" OR recertification OR revalidation) AND (outcome OR patient OR cost OR economic OR resource OR utilization OR administrative OR governance OR commercial OR funding OR fee)
```

### `europepmc_oa` — Europe PMC (Open Access subset via wrapper)
- **Platform/Interface:** Europe PMC REST API (via europepmc_api.py wrapper; OPEN_ACCESS:y enforced)
- **UTC Timestamp:** `2026-12-21T18:44:23Z` to `2026-12-21T18:44:50Z`
- **Hits / Retrieved:** `187` / `187`
```text
(TITLE:"continuing medical education" OR ABSTRACT:"continuing medical education" OR TITLE:"continuing professional development" OR ABSTRACT:"continuing professional development" OR TITLE:"maintenance of certification" OR ABSTRACT:"maintenance of certification" OR TITLE:"maintenance of licensure" OR ABSTRACT:"maintenance of licensure" OR TITLE:"physician revalidation" OR ABSTRACT:"physician revalidation") AND (TITLE:accredit* OR ABSTRACT:accredit* OR TITLE:ACCME OR ABSTRACT:ACCME OR TITLE:EACCME OR ABSTRACT:EACCME OR TITLE:Mainpro* OR ABSTRACT:Mainpro* OR TITLE:"mandatory continuing" OR ABSTRACT:"mandatory continuing" OR TITLE:recertification OR ABSTRACT:recertification)
```

### `inahta_hta` — INAHTA International HTA Database
- **Platform/Interface:** INAHTA web search (https://database.inahta.org/search)
- **UTC Timestamp:** `2026-12-21T18:35:07Z` to `2026-12-21T18:35:08Z`
- **Hits / Retrieved:** `11` / `11`
```text
("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "CME") AND (accredit* OR cost* OR economic* OR utilization OR outcome*)
```

### `nber_via_openalex` — OpenAlex
- **Platform/Interface:** OpenAlex REST API (via openalex_cli.py wrapper)
- **UTC Timestamp:** `2026-12-21T19:18:20Z` to `2026-12-21T19:18:21Z`
- **Hits / Retrieved:** `1` / `1`
- **API Filter Expression:** `primary_location.source.id:S2809516038,title_and_abstract.search:("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR ("continuing education" AND (physician OR doctor OR medical)))`
```text
("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR ("continuing education" AND (physician OR doctor OR medical)))
```

### `openalex_4a_tiab` — OpenAlex
- **Platform/Interface:** OpenAlex REST API (via openalex_cli.py wrapper)
- **UTC Timestamp:** `2026-12-21T18:34:11Z` to `2026-12-21T18:34:27Z`
- **Hits / Retrieved:** `698` / `698`
- **API Filter Expression:** `title_and_abstract.search:("continuing medical education" OR "continuing professional development" OR "maintenance of certification") AND (accreditation OR accredited OR mandatory OR recertification OR revalidation) AND ("patient outcomes" OR "clinical outcomes" OR "resource utilization" OR "health care costs" OR "cost-effectiveness" OR "low-value care" OR prescribing OR hospitalization)`
```text
("continuing medical education" OR "continuing professional development" OR "maintenance of certification") AND (accreditation OR accredited OR mandatory OR recertification OR revalidation) AND ("patient outcomes" OR "clinical outcomes" OR "resource utilization" OR "health care costs" OR "cost-effectiveness" OR "low-value care" OR prescribing OR hospitalization)
```

### `openalex_4b_tiab` — OpenAlex
- **Platform/Interface:** OpenAlex REST API (via openalex_cli.py wrapper)
- **UTC Timestamp:** `2026-12-21T19:17:40Z` to `2026-12-21T19:18:20Z`
- **Hits / Retrieved:** `1,701` / `1,701`
- **API Filter Expression:** `title_and_abstract.search:("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "occupational licensing") AND (accreditation OR mandatory OR recertification OR ACCME OR EACCME) AND (economic OR cost OR fee OR revenue OR "commercial support" OR "pharmaceutical industry" OR "conflict of interest" OR administrative OR governance OR efficiency OR expenditure)`
```text
("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "occupational licensing") AND (accreditation OR mandatory OR recertification OR ACCME OR EACCME) AND (economic OR cost OR fee OR revenue OR "commercial support" OR "pharmaceutical industry" OR "conflict of interest" OR administrative OR governance OR efficiency OR expenditure)
```

### `openalex_econ_finance_mgmt` — OpenAlex
- **Platform/Interface:** OpenAlex REST API (via openalex_cli.py wrapper)
- **UTC Timestamp:** `2026-12-21T19:21:18Z` to `2026-12-21T19:21:32Z`
- **Hits / Retrieved:** `850` / `850`
- **API Filter Expression:** `primary_topic.field.id:20|14,title_and_abstract.search:("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "physician recertification" OR "medical revalidation" OR ("continuing education" AND (physician OR doctor OR medical OR healthcare)))`
```text
("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "physician recertification" OR "medical revalidation" OR ("continuing education" AND (physician OR doctor OR medical OR healthcare)))
```

### `openalex_social_policy_health` — OpenAlex
- **Platform/Interface:** OpenAlex REST API (via openalex_cli.py wrapper)
- **UTC Timestamp:** `2026-12-21T19:21:32Z` to `2026-12-21T19:22:17Z`
- **Hits / Retrieved:** `2,882` / `2,882`
- **API Filter Expression:** `primary_topic.field.id:33,title_and_abstract.search:("continuing medical education" OR "maintenance of certification" OR "physician revalidation" OR "medical recertification" OR ("continuing professional development" AND (physician OR medical OR clinical OR nurse OR pharmacist OR healthcare))) AND (accreditation OR accredited OR mandatory OR recertification OR revalidation OR licensing OR regulatory OR cost OR economic OR commercial)`
```text
("continuing medical education" OR "maintenance of certification" OR "physician revalidation" OR "medical recertification" OR ("continuing professional development" AND (physician OR medical OR clinical OR nurse OR pharmacist OR healthcare))) AND (accreditation OR accredited OR mandatory OR recertification OR revalidation OR licensing OR regulatory OR cost OR economic OR commercial)
```

### `pubmed_1a` — PubMed / MEDLINE
- **Platform/Interface:** NCBI E-utilities REST API (via pubmed_api.py wrapper)
- **UTC Timestamp:** `2026-12-21T18:32:42Z` to `2026-12-21T18:33:12Z`
- **Hits / Retrieved:** `4,558` / `4,558`
```text
("Education, Medical, Continuing"[MeSH] OR "Education, Continuing"[MeSH] OR "Education, Nursing, Continuing"[MeSH] OR "Education, Pharmacy, Continuing"[MeSH] OR "Education, Dental, Continuing"[MeSH] OR "Specialty Boards"[MeSH] OR "continuing medical education"[tiab] OR "continuing professional development"[tiab] OR "continuing health education"[tiab] OR "maintenance of certification"[tiab] OR "maintenance of licensure"[tiab] OR "physician revalidation"[tiab] OR "medical recertification"[tiab]) AND ("Accreditation"[MeSH] OR "Certification"[MeSH] OR "Licensure"[MeSH] OR accredit*[tiab] OR ACCME[tiab] OR EACCME[tiab] OR Mainpro*[tiab] OR "mandatory continuing"[tiab] OR "licensure requirement*"[tiab] OR "credit requirement*"[tiab] OR "continuing education credit*"[tiab]) AND ("Outcome Assessment, Health Care"[MeSH] OR "Treatment Outcome"[MeSH] OR "Patient Safety"[MeSH] OR "Quality of Health Care"[MeSH] OR "Health Resources"[MeSH] OR "Health Care Costs"[MeSH] OR "Cost-Benefit Analysis"[MeSH] OR "Economics, Medical"[MeSH] OR "Conflict of Interest"[MeSH] OR "Administrative Personnel"[MeSH] OR "patient outcome*"[tiab] OR "clinical outcome*"[tiab] OR "health outcome*"[tiab] OR mortality[tiab] OR morbidity[tiab] OR "patient safety"[tiab] OR "quality of care"[tiab] OR "guideline adherence"[tiab] OR "resource utilization"[tiab] OR "resource use"[tiab] OR "low-value care"[tiab] OR "inappropriate prescribing"[tiab] OR hospitalization*[tiab] OR readmission*[tiab] OR "cost-effectiveness"[tiab] OR "cost benefit"[tiab] OR "cost utility"[tiab] OR "return on investment"[tiab] OR "health care cost*"[tiab] OR "healthcare cost*"[tiab] OR expenditure*[tiab] OR "commercial support"[tiab] OR "commercial bias"[tiab] OR "industry funding"[tiab] OR "conflict of interest"[tiab] OR "administrative burden"[tiab] OR "administrative benefit*"[tiab] OR "compliance cost*"[tiab] OR fee[tiab] OR fees[tiab] OR revenue*[tiab])
```

### `pubmed_1b` — PubMed / MEDLINE
- **Platform/Interface:** NCBI E-utilities REST API (via pubmed_api.py wrapper)
- **UTC Timestamp:** `2026-12-21T18:32:40Z` to `2026-12-21T18:32:42Z`
- **Hits / Retrieved:** `59` / `59`
```text
("continuing medical education"[tiab] OR "continuing professional development"[tiab] OR "maintenance of certification"[tiab]) AND ("accredited versus non-accredited"[tiab] OR "accredited vs"[tiab] OR "non-accredited"[tiab] OR "unaccredited"[tiab] OR "mandatory CME"[tiab] OR "mandatory continuing medical education"[tiab] OR "accreditation impact"[tiab] OR "impact of accreditation"[tiab] OR "value of accreditation"[tiab])
```

### `repec_5a` — RePEc / IDEAS
- **Platform/Interface:** IDEAS web search (https://ideas.repec.org/cgi-bin/htsearch2)
- **UTC Timestamp:** `2026-12-21T18:34:46Z` to `2026-12-21T18:34:57Z`
- **Hits / Retrieved:** `0` / `0`
```text
("continuing medical education" | "continuing professional development" | "maintenance of certification") + (accreditation | mandatory | recertification | revalidation | licensing)
```

### `repec_5b` — RePEc / IDEAS
- **Platform/Interface:** IDEAS web search (https://ideas.repec.org/cgi-bin/htsearch2)
- **UTC Timestamp:** `2026-12-21T18:34:57Z` to `2026-12-21T18:35:07Z`
- **Hits / Retrieved:** `0` / `0`
```text
("continuing education" + (physician | doctor | nurse | healthcare | medical)) + (cost | utilization | efficiency | quality | licensing | fee | pharmaceutical)
```
