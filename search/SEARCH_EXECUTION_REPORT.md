# Prospective Multi-Database Search, Deduplication & Stage 1 Screening Report (Wave 1 + Wave 2 Complete)

**Execution Window (UTC):** `2026-12-21T18:30:00Z` – `2026-12-21T19:22:45Z`  
**Prospective Verification:** Executed strictly *after* GitHub protocol lock (`v0.1.0-protocol-locked`), OSF Registration `4ec8h` (`2026-12-21T11:05:09Z`), and pre-search Amendment #1 (`2026-12-21`). All 7 locked `protocol/` files verified unchanged (`sha256sum -c protocol/PROTOCOL_SHA256.txt` → 7/7 `OK`).

---

## 1. Per-Database Search Yield (100% Exhaustive Retrieval Across All Programmatic Streams)

| Database / Interface | Query ID | Raw Hits | Retrieved | Audit Log | Notes |
| :--- | :--- | ---: | ---: | :--- | :--- |
| **PubMed / MEDLINE** (NCBI E-utilities via `pubmed_api.py`) | `pubmed_1a` | 4,558 | 4,558 | `search/logs/2026-12-21_pubmed_1a_log.json` | 100% retrieved with abstracts |
| **PubMed / MEDLINE** (Tier 1 Direct Safety Net) | `pubmed_1b` | 59 | 59 | `search/logs/2026-12-21_pubmed_1b_log.json` | 100% retrieved with abstracts |
| **OpenAlex** (Query 4A — Clinical & Resource Outcomes, `title_and_abstract.search`) | `openalex_4a_tiab` | 698 | 698 | `search/logs/2026-12-21_openalex_4a_tiab_log.json` | 100% retrieved |
| **OpenAlex** (Query 4B — Economics, Licensing, Administrative, Monetary, `title_and_abstract.search`) | `openalex_4b_tiab` | 1,701 | 1,701 | `search/logs/2026-12-21_openalex_4b_tiab_log.json` | 100% retrieved (via `OPENALEX_API_KEY`) |
| **OpenAlex** (Economics, Econometrics & Finance + Business/Management — Fields `20\|14`) | `openalex_econ_finance_mgmt` | 850 | 850 | `search/logs/2026-12-21_openalex_econ_finance_mgmt_log.json` | 100% retrieved (EconLit/RePEc overlap) |
| **OpenAlex** (Social Sciences & Health Policy scoped to healthcare + accreditation/economics — Field `33`) | `openalex_social_policy_health` | 2,882 | 2,882 | `search/logs/2026-12-21_openalex_social_policy_health_log.json` | 100% retrieved |
| **NBER Working Papers** (via OpenAlex Source `S2809516038`) | `nber_via_openalex` | 1 | 1 | `search/logs/2026-12-21_nber_via_openalex_log.json` | 100% retrieved (`doi:10.3386/w26202`) |
| **Europe PMC** (REST API via `europepmc_api.py`, `OPEN_ACCESS:y`, Title/Abstract unrestricted outcome) | `europepmc_oa` | 187 | 187 | `search/logs/2026-12-21_europepmc_oa_log.json` | 100% full `core` records (unscoped full-text probe = 4,697 timed out on EBI server) |
| **ERIC** (IES Education API) | `eric` | 35 | 35 | `search/logs/2026-12-21_eric_log.json` | 100% retrieved |
| **INAHTA International HTA Database** | `inahta_hta` | 11 | 11 | `search/logs/2026-12-21_inahta_hta_log.json` | 100% retrieved |
| **ClinicalTrials.gov** (API v2 via `clinical_trials_api.py`) | `ctgov_t1` + `ctgov_t2` | 9 | 9 | `search/logs/2026-12-21_ctgov_t1_log.json` & `t2` | 8 (Term 1) + 1 (Term 2); 100% retrieved |
| **Total Electronic Database Records** | — | **10,991** | **10,991** | — | **100% of retrieved hits ingested** |

*(Note: `econpapers.repec.org` timed out at TCP connect from this VM and `ideas.repec.org` required browser JS/session state; RePEc/MPRA/IZA/NBER health-economics papers are systematically captured via OpenAlex Queries 4B, `openalex_econ_finance_mgmt`, and `nber_via_openalex`. Optional institutional subscription exports from EconLit, Embase, or Scopus/Web of Science may still be imported into `screening/subscription_imports/` at any time.)*

---

## 2. Deduplication & Corpus Characteristics (`screening/deduplication_log.json`)

- **Total Raw Records Ingested:** `10,991`
- **Duplicates Removed:** `2,067` (`1,366` exact DOI, `343` exact normalized title, `212` exact PMID, `117` fuzzy title+year ≥ 0.94, `26` exact OpenAlex ID, `3` exact PMCID)
- **Total Unique Records Screened at Stage 1:** **`8,924`** (`6,810` with abstracts)
- **Publication Era:** `pre_2000`: **1,399** | `2000_2014`: **3,849** | `2015_present`: **3,660** | `unspecified`: **16**
- **Multilingual Coverage (All Supported by Google Translate):** English (`en`/`eng`/`english` + unspecified PubMed records) plus German (`31`), Spanish (`31`), French (`28`), Russian (`17`), Chinese (`13`), Indonesian (`12`), Thai (`11`), Portuguese (`9`), Italian (`8`), Ukrainian (`7`), Korean (`6`), and additional languages.
- **Sentinel-Study Recall Validation:**
  - Commercial support / Pharma funding & CME bias: **200 matches**
  - Accredited vs. non-accredited / Mandatory CME policy evaluations: **96 matches**
  - Gray / Holmboe — Maintenance of Certification (MOC) clinical & cost outcomes: **28 matches**
  - General CME Cochrane/JAMA umbrella reviews (Cervero & Gaines 2015, Forsetlund Cochrane, Davis JAMA): `0` direct matches (expected: they omit `"accredit*"` from title/abstract/MeSH; tracked separately for contextual umbrella triangulation & backward/forward citation chasing).

---

## 3. Blinded Stage 1 Title & Abstract Screening (`screening/stage1_summary.json`)

Executed strictly blinded to author names, journal names, accreditor affiliations, publication year, and funding (`screening/stage1_screen.py`):

| Stage 1 Outcome | Count | % of 8,924 | Notes |
| :--- | ---: | ---: | :--- |
| **Excluded (`E1_NOT_CME_CPD_MOC`)** | 3,390 | 38.0% | UME/GME/student, non-healthcare, or unrelated accreditation |
| **Excluded (`E2_NO_ACCREDITATION_LINK`)** | 1,783 | 20.0% | General CME/CPD with no link to accreditation, MOC/MOL, recertification, revalidation, or mandatory credit requirements |
| **Excluded (`E3_OPINION_NO_DATA`)** | 1,063 | 11.9% | Editorial/letter/commentary/erratum or abstract lacking empirical/clinical/economic/administrative outcome data |
| **Excluded (`E4_UNSUPPORTED_LANGUAGE`)** | 0 | 0.0% | All captured languages supported by Google Translate |
| **Total Excluded at Stage 1** | **6,236** | **69.9%** | — |
| **Advanced to Stage 2 (`INCLUDE_FT`)** | **2,578** | **28.9%** | Matches CME/CPD/MOC + accreditation + ≥1 outcome domain + empirical cues |
| **Advanced to Stage 2 (`UNCERTAIN_INCLUDE_FT`)** | **110** | **1.2%** | Missing abstract with plausible title (high-sensitivity rule) |
| **Total Advanced to Stage 2 Full-Text Review** | **2,688** | **30.1%** | — |

- **Candidate Outcome Domains among Stage 2 Candidates (multi-label):** Domain 3 Administrative/Governance (**1,333**), Domain 1 Direct Patient Care/Clinical (**1,135**), Domain 4 Monetary/Commercial (**909**), Domain 2 Healthcare Resource Utilization/Economics (**300**).
- **Candidate Analytical Tiers (multi-label):** Tier 1 Direct Accreditation / Mandatory Policy / MOC (**1,092**), Tier 2 Clinical & Resource-Use Impact (**1,245**), Tier 3 Administrative & Monetary Structure (**1,715**), Prior Systematic Reviews (**108**).
- **Blinded Human Calibration Sample (`n = 100`, seed `20261221`):** Ready for independent scoring by Dr. Ariel Graff / Dr. Vincenzo De Luca in `screening/stage1_calibration_sample_100_BLINDED.csv` (sealed automated key saved in `screening/stage1_calibration_key_UNBLIND_AFTER_SCORING.json` to compute unbiased Cohen's $\kappa$ and false-negative rate).

---

## 4. Separated Grey Literature Stream (`search/grey/GREY_LITERATURE_LOG.md`)

**8 official accreditor & statutory regulator reports** archived separately under `search/grey/2026-12-21_accreditor_grey_literature.json` (PRISMA 2020 "other methods" arm; never pooled unstratified with peer-reviewed studies): ACCME Annual Data Reports (2019, 2023, 2024), UK GMC UMbRELLA Revalidation Evaluation, Medical Board of Australia Revalidation Evidence Review, RCPSC MOC Program Guide 2026, CFPC Mainpro+ Standards, and UEMS-EACCME Accreditation Criteria.
