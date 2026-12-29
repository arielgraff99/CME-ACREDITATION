# Supplement S5: Provisional AI Risk-of-Bias Appraisals, Affiliation Audit, and AI-Use Disclosure

## 1. AI-Use Disclosure (Transparent Methodological Reporting)

- **Systems & Dates:** Automated deterministic Python screening scripts (`screening/stage1_screen.py` v1/v2, `screening/stage2_triage.py`, executed 21–22 December 2026) and LLM-assisted structured extraction and provisional risk-of-bias appraisal workflows (Google Antigravity / Gemini agentic sessions, 21–28 December 2026) were used to accelerate multi-database retrieval, blinded screening, JSON-schema extraction, OpenAlex/full-text COI auditing, and preliminary risk-of-bias scoring.
- **Human Oversight & Override Status:**
  - **Stage 1 Screening Calibration:** Principal Investigator (AG) independently scored a blinded random sample (`n = 100`, seed `20261221`), identifying `7` false negatives (`82.1%` sensitivity, $\kappa = 0.500$) and driving **Amendment #2** (`v2` regex rescue of `296` records; internal post-hoc calibration recall `97.4%`).
  - **Full-Text Verification:** `45/48` (`93.8%`) included studies were audited against retrieved open-access or institutional full texts (`19` institutional PDFs/Ovid HTML provided directly by the PI), identifying and logging published-abstract-vs-full-text discrepancies across 7 studies in `data/extraction_reconciliation_log.csv`.
  - **Risk of Bias & GRADE Sign-Off Status:** **0 of 48** studies have completed independent two-reviewer human sign-off (`rev1_ariel_graff_rating` and `rev2_vincenzo_deluca_rating` remain blank in `data/rob_two_reviewer_signoff.csv`; human override rate to date = `not yet applicable / 0 completed`). Accordingly, per **Amendment #4**, provisional AI risk-of-bias and GRADE labels have been **removed from the main manuscript Abstract, running heads, and Table 1** and archived here strictly as provisional working appraisals pending completion of two-reviewer human verification (with adjudication by consensus and inter-rater $\kappa$ to be reported upon completion).

## 2. Explicit Operational Definition of Accreditor Affiliation

A study was coded **`accreditor_affiliated = Yes`** if **any** author held current or recent employment, executive leadership, board/committee membership, paid consultancy/stipend, or direct grant funding from a CME/CPD accreditor, specialty certifying board (e.g., ABIM, ABMS, ABO, ABA, ABR, ABPS, RCPSC, CFAR), or statutory medical regulator evaluating its own programme, verified via either OpenAlex `raw_affiliation_strings` (queried 21 December 2026 via OpenAlex REST API) or full-text author disclosure/funding statements. Studies with no identified accreditor tie were separated into **independent** (explicit non-accreditor public/academic/commercial funding disclosed; e.g., `Sapir 2015` commercial CME/pharma tie coded non-accreditor and flagged separately) versus **unspecified** (no disclosure printed in source).

## 3. Study-Level Provisional AI Risk-of-Bias & Affiliation Table (`n = 48`)

| Study ID | Year | Exposure | Source | Accreditor Affiliated | Funder Category | Instrument | Provisional AI Overall Rating (Human Sign-Off Pending) |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| `AlEssa_2026_REC00047` | 2026 | `E2_credit` | FT (OA) | No | unfunded | MMAT_2018 | Low-to-moderate quality / High risk of selection and self-report bias (MMAT 2018) (AI primary pass; pending human PI verification) |
| `AlKhuja_2026_REC00325` | 2026 | `E2_credit` | FT (OA) | No | unfunded | AMSTAR_2 | Critically low (AI full-text pass 2026-12-24; pending human PI verification) |
| `Kole_2026_REC08203` | 2026 | `E3_credential_privilege` | FT (Inst) | Yes | unfunded | ROBINS_I | Critical (AI full-text pass 2026-12-24; pending human PI verification) |
| `Mwaka_2026_BMJOpen` | 2026 | `E1_education` | FT (OA) | No | not_reported | AMSTAR_2 | Moderate quality / Transparent PRISMA-ScR scoping review (formal RoB not applicable per JBI guidance; AMSTAR-2 adapted) (AI primary pass; pending human PI verification) |
| `PeYan_2026_ActaMedPhilipp` | 2026 | `E2_credit` | FT (OA) | No | not_reported | MMAT_2018 | Low quality / Serious arithmetic discrepancies and insider self-evaluation bias (MMAT 2018) (AI primary pass; pending human PI verification) |
| `Vuguziga_2026_DHPS` | 2026 | `E2_credit` | FT (OA) | Yes | unfunded | AMSTAR_2 | Critically low confidence (AMSTAR 2) (AI primary pass; pending human PI verification) |
| `Dietze_2024_REC00245` | 2025 | `E2_credit` | FT (Inst) | No | not_reported | AMSTAR_2 | Critically low (AI full-text pass 2026-12-24; pending human PI verification) |
| `McMahon_2025_JCME` | 2025 | `E2_credit` | FT (OA) | Yes | accrediting_body | grey_literature_AACODS | Low objectivity / High risk of accreditor self-promotion bias (AACODS) (AI primary pass; pending human PI verification) |
| `Ballaram_2024_BMCMedEduc` | 2024 | `E2_credit` | FT (OA) | No | unfunded | AMSTAR_2 | Critically low confidence (AMSTAR 2; scoping review with major methodological and reporting inconsistencies) (AI primary pass; pending human PI verification) |
| `Liu_2024_FrontMed` | 2024 | `E2_credit` | FT (OA) | No | unfunded | MMAT_2018 | Moderate-to-low quality / Serious limitations due to outdated 2015-2017 data and unvalidated manual coding (MMAT 2018) (AI primary pass; pending human PI verification) |
| `Runacres_2024_REC03422` | 2024 | `E3_credential_privilege` | FT (OA) | Yes | accrediting_body | MMAT_2018 | Low quality / High risk of accreditor self-evaluation and selection bias (MMAT 2018) (AI primary pass; pending human PI verification) |
| `Sherman_2024_REC02879` | 2024 | `E2_credit` | FT (OA) | No | not_reported | MMAT_2018 | Low-to-moderate quality / Severe snowball sampling and missing-table limitations (MMAT 2018) (AI primary pass; pending human PI verification) |
| `Cheng_2023_CMEJ` | 2023 | `E1_education` | FT (OA) | No | public_academic_independent | AMSTAR_2 | Critically low confidence (AMSTAR 2; scoping review without RoB appraisal or accreditation stratification) (AI primary pass; pending human PI verification) |
| `Morgan_2023_JMedRadiatSci` | 2023 | `E2_credit` | FT (OA) | Yes | accrediting_body | MMAT_2018 | Low-to-moderate quality / High risk of non-response bias and CPD-operator COI (MMAT 2018) (AI primary pass; pending human PI verification) |
| `Sheth_2022_REC03236` | 2023 | `E3_credential_privilege` | FT (Inst) | Yes | accrediting_body | ROBINS_I | Serious (AI full-text pass 2026-12-24; pending human PI verification) |
| `Norcini_2022_BMJOpen` | 2022 | `E3_credential_privilege` | FT (OA) | Yes | not_reported | ROBINS_I | Serious risk of bias (ROBINS-I) (AI primary pass; pending human PI verification) |
| `Antwi_2021_HRH` | 2021 | `E2_credit` | FT (OA) | Yes | public_academic_independent | MMAT_2018 | Low-to-moderate quality / High risk of self-report and selection bias (MMAT 2018) (AI primary pass; pending human PI verification) |
| `Carroll_2021_REC00071` | 2021 | `E2_credit` | FT (OA) | Yes | unfunded | MMAT_2018 | Low-to-moderate quality / High risk of regulator COI and reporting inconsistencies (MMAT 2018) (AI primary pass; pending human PI verification) |
| `Ruadze_2021_BMJOpen` | 2021 | `E2_credit` | FT (OA) | Yes | not_reported | MMAT_2018 | Moderate quality / Serious reflexivity & COI concerns (MMAT 2018 qualitative) (AI primary pass; pending human PI verification) |
| `Rayburn_2019_REC00942` | 2020 | `E2_credit` | FT (Inst) | Yes | not_reported | MMAT_2018 | Moderate-to-high risk of bias (Moderate descriptive quality) (AI full-text pass 2026-12-24; pending human PI verification) |
| `Gutacker_2019_BMCMed` | 2019 | `E3_credential_privilege` | FT (OA) | No | public_academic_independent | ROBINS_I | Moderate risk of bias (ROBINS-I) (AI primary pass; pending human PI verification) |
| `Tazzyman_2019_RegulGov` | 2019 | `E3_credential_privilege` | FT (OA) | No | public_academic_independent | MMAT_2018 | High quality qualitative study (MMAT 2018) with minor reflexivity/sampling caveats (AI primary pass; pending human PI verification) |
| `Wakeling_2019_REC03998` | 2019 | `E3_credential_privilege` | FT (OA) | Yes | accrediting_body | MMAT_2018 | Moderate-to-high risk of bias (2/5 MMAT Yes) (AI full-text pass 2026-12-24; pending human PI verification) |
| `Xu_2019_REC08623` | 2019 | `E3_credential_privilege` | FT (Inst) | Yes | accrediting_body | ROBINS_I | Serious (AI full-text pass 2026-12-24; pending human PI verification) |
| `Gray_2018_REC08674` | 2018 | `E3_credential_privilege` | FT (Inst) | Yes | accrediting_body | ROBINS_I | Serious (AI full-text pass 2026-12-24; pending human PI verification) |
| `McDonald_2018_REC03574` | 2018 | `E3_credential_privilege` | FT (OA) | Yes | not_reported | ROBINS_I | Serious (AI full-text pass 2026-12-24; pending human PI verification) |
| `Feldacker_2017_REC00159` | 2017 | `E2_credit` | FT (OA) | No | public_academic_independent | MMAT_2018 | Moderate quality / Selection and transferability limitations (MMAT 2018) (AI primary pass; pending human PI verification) |
| `Walshe_2017_JRSM` | 2017 | `E3_credential_privilege` | FT (OA) | No | public_academic_independent | MMAT_2018 | Moderate quality / Serious risk of self-report and non-response bias (MMAT 2018 quantitative descriptive) (AI primary pass; pending human PI verification) |
| `Dale_2016_BMCFamPract` | 2016 | `E3_credential_privilege` | FT (OA) | No | mixed | MMAT_2018 | Low-to-moderate quality / High risk of selection bias (MMAT 2018) (AI primary pass; pending human PI verification) |
| `Fiks_2016_REC08689` | 2016 | `E1_education` | FT (Inst) | No | public_academic_independent | ROBINS_I | Serious (AI full-text pass 2026-12-24; pending human PI verification) |
| `Sandhu_2015_REC03076` | 2015 | `E3_credential_privilege` | FT (Inst) | No | public_academic_independent | CHEERS_2022_ECOBIAS | Low risk of bias (cost-only model) (AI full-text pass 2026-12-24; pending human PI verification) |
| `Sapir_2015_REC00202` | 2015 | `E1_education` | FT (OA) | No | mixed | ROBINS_I | Serious risk of bias (ROBINS-I) (AI primary pass; pending human PI verification) |
| `Gray_2014_REC05352` | 2014 | `E3_credential_privilege` | FT (Inst) | Yes | accrediting_body | ROBINS_I | Moderate (AI full-text pass 2026-12-24; pending human PI verification) |
| `Tofade_2012_REC02925` | 2012 | `E2_credit` | FT (Inst) | No | unfunded | MMAT_2018 | High risk of bias (1/5 MMAT Yes) (AI full-text pass 2026-12-24; pending human PI verification) |
| `Gosain_2011_REC01028` | 2011 | `E3_credential_privilege` | FT (Inst) | Yes | unfunded | grey_literature_AACODS | Low (editorial advocacy with embedded ABPS uptake counts; AACODS) (AI full-text pass 2026-12-24; pending human PI verification) |
| `Tabas_2011_REC00921` | 2011 | `E2_credit` | FT (Inst) | No | not_reported | MMAT_2018 | High risk of bias (1/5 MMAT Yes) (AI full-text pass 2026-12-24; pending human PI verification) |
| `Brimmer_2009_REC00216` | 2009 | `E1_education` | FT (OA) | No | public_academic_independent | MMAT_2018 | Low-to-moderate quality / Descriptive evaluation with sparse multivariable cells and minor reporting typos (MMAT 2018) (AI primary pass; pending human PI verification) |
| `Quigg_2009_REC00024` | 2009 | `E2_credit` | FT (Inst) | No | not_reported | MMAT_2018 | Moderate-to-high risk of bias (2/5 MMAT Yes) (AI full-text pass 2026-12-24; pending human PI verification) |
| `Holmboe_2008_REC05894` | 2008 | `E3_credential_privilege` | FT (Inst) | Yes | accrediting_body | ROBINS_I | Serious (AI full-text pass 2026-12-24; pending human PI verification) |
| `Barnes_2007_REC00017` | 2007 | `E2_credit` | FT (OA) | No | public_academic_independent | MMAT_2018 | Moderate (AI full-text pass 2026-12-24; pending human PI verification) |
| `Simpkins_2007_REC06154` | 2007 | `E1_education` | FT (Inst) | Yes | mixed | RoB_2 | High risk of bias (secondary/survey; Some concerns for primary ICS) (AI full-text pass 2026-12-24; pending human PI verification) |
| `Sarana_2026_REC04556` | 2026 | `E3_credential_privilege` | Abs-only | Yes | not_reported | MMAT_2018 | Pending full text (abstract-only appraisal) |
| `Zhou_2018_REC03115` | 2018 | `E3_credential_privilege` | FT (Inst) | Yes | accrediting_body | ROBINS_I | Serious risk of bias (AI full-text pass 2026-12-24; pending human PI verification) |
| `Kempen_2014_REC00985` | 2014 | `E3_credential_privilege` | FT (Inst) | No | not_reported | grey_literature_AACODS | Low quality (The Open Mind essay; AI full-text pass 2026-12-27; pending human PI verification) |
| `Beydon_2010_REC04044` | 2010 | `E1_education` | FT (Inst) | Yes | public_academic_independent | MMAT_2018 | Moderate-to-high RoB (small n=18 volunteer survey; AI full-text pass) |
| `Kawczak_2009_REC00981` | 2010 | `E2_credit` | FT (Inst) | No | unfunded | ROBINS_I | Serious (AI full-text pass) |
| `Lee_2007_REC03621` | 2007 | `E3_credential_privilege` | Abs-only | No | not_reported | MMAT_2018 | Pending full text (abstract-only appraisal) |
| `Fore_1992_REC02995` | 1992 | `E2_credit` | Abs-only | No | not_reported | MMAT_2018 | Pending full text (abstract-only appraisal) |
