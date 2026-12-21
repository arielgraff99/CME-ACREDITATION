# Prospective Multi-Database Search Execution & Deduplication Report (Wave 1)

**Execution Window (UTC):** `2026-12-21T18:30:00Z` – `2026-12-21T18:45:00Z`  
**Prospective Verification:** Executed strictly *after* GitHub protocol lock (`v0.1.0-protocol-locked`), OSF Registration `4ec8h` (`2026-12-21T11:05:09Z`), and pre-search Amendment #1 (`2026-12-21`). All 7 locked `protocol/` files verified unchanged (`sha256sum -c protocol/PROTOCOL_SHA256.txt` → 7/7 `OK`).

---

## 1. Per-Database Search Yield (Wave 1)

| Database / Interface | Query ID | Raw Hits | Retrieved | Log File | Notes |
| :--- | :--- | ---: | ---: | :--- | :--- |
| **PubMed / MEDLINE** (NCBI E-utilities via `pubmed_api.py`) | `pubmed_1a` | 4,558 | 4,558 | `search/logs/2026-12-21_pubmed_1a_log.json` | 100% retrieved with abstracts |
| **PubMed / MEDLINE** (Tier 1 Direct Accreditation Safety Net) | `pubmed_1b` | 59 | 59 | `search/logs/2026-12-21_pubmed_1b_log.json` | 100% retrieved with abstracts |
| **OpenAlex** (`openalex_cli.py`, strict `title_and_abstract.search`) | `openalex_4a_tiab` | 698 | 698 | `search/logs/2026-12-21_openalex_4a_tiab_log.json` | 100% retrieved (unscoped BM25 probe = 23,907) |
| **Europe PMC** (REST API via `europepmc_api.py`, `OPEN_ACCESS:y`) | `europepmc_oa` | 187 | 187 | `search/logs/2026-12-21_europepmc_oa_log.json` | Title/Abstract-scoped OA `core` records with no outcome restriction (unscoped full-text probe = 4,697 timed out on EBI server) |
| **ERIC** (IES API) | `eric` | 35 | 35 | `search/logs/2026-12-21_eric_log.json` | 100% retrieved |
| **INAHTA International HTA Database** | `inahta_hta` | 11 | 11 | `search/logs/2026-12-21_inahta_hta_log.json` | 100% retrieved |
| **ClinicalTrials.gov** (API v2 via `clinical_trials_api.py`) | `ctgov_t1` / `ctgov_t2` | 9 | 9 | `search/logs/2026-12-21_ctgov_t1_log.json` & `t2` | 8 (Term 1) + 1 (Term 2); 100% retrieved |
| **Wave 1 Subtotal** | — | **5,557** | **5,557** | — | **100% of retrieved hits ingested** |

### Pending / Wave 2 Economic Completions
- **OpenAlex Query 4B (`1,701` strict `title_and_abstract.search` hits — economics, licensing, administrative, commercial/monetary)** + **NBER Working Papers (`S2809516038`)** + **OpenAlex Economics/Business/Policy sweep:** Paused after exhausting OpenAlex's shared keyless per-IP `$0.10/day` budget immediately following Query 4A. Ready to resume instantaneously once a free `OPENALEX_API_KEY` (`$1/day` dedicated budget) is configured.
- **RePEc / IDEAS & EconPapers:** `ideas.repec.org` returned empty HTML forms without JS/session cookies and `econpapers.repec.org` timed out at TCP connect from this cloud VM; RePEc/MPRA/IZA/NBER economics literature will be captured via OpenAlex Query 4B + Economics-field sweep (and optional manual RePEc/EconLit RIS export).
- **Separated Grey Literature Stream:** ACCME, RCPSC, CFPC, EACCME, and statutory medical regulator financial/evaluation reports will be retrieved and logged in a distinct grey-literature stream (`search/grey/`).

---

## 2. Deduplication Summary (`screening/deduplication_log.json`)

- **Total Raw Records Ingested (Wave 1):** `5,557`
- **Total Duplicates Removed:** `263` (`154` exact DOI, `66` exact normalized title, `29` exact PMID, `14` fuzzy title+year ≥ 0.94)
- **Total Unique Records for Stage 1 Screening:** **`5,294`** (`3,678` with abstracts)
- **Publication Era Distribution:** `pre_2000`: 1,097 | `2000_2014`: 2,359 | `2015_present`: 1,827 | `unspecified`: 11
- **Languages Identified:** English (`en`/`eng`/`english` + unspecified PubMed records) plus non-English records (`fr`/`fre`: 3, `de`: 2, `it`: 1, `ko`: 1, `no`: 1, `da`: 1 — all supported by Google Translate).

---

## 3. Sentinel-Study Recall Validation

| Sentinel Category | Matches in Corpus | Validation Interpretation |
| :--- | ---: | :--- |
| Accredited vs. non-accredited / Mandatory CME policy evaluations | **67** | Strong Tier 1 recall |
| Commercial support / Pharma funding & CME bias | **66** | Strong Tier 3 monetary/COI recall |
| Gray / Holmboe — Maintenance of Certification (MOC) clinical/cost outcomes | **26** | Strong MOC/recertification recall |
| General CME umbrella/Cochrane reviews (Cervero & Gaines 2015, Forsetlund Cochrane, Davis JAMA) | **0** | Expected: these general CME reviews omit `"accredit*"` from title/abstract/MeSH; will be added via planned contextual umbrella stream & backward/forward citation chasing (never conflated with primary Tier 1 accreditation studies) |
