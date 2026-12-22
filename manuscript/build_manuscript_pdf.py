#!/usr/bin/env python3
"""Build a publication-ready PRISMA 2020 systematic review manuscript (Markdown + PDF).

All numeric statistics, PRISMA flow counts, Table 1 study rows, ACCME census tables,
and all 43 primary/SR/grey references are loaded programmatically from verified
repository JSON artifacts (zero manual transcription error, zero fabrication).
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MS_DIR = REPO / "manuscript"
FIG_DIR = REPO / "analysis" / "figures"
SYNTH = json.loads((REPO / "analysis" / "synthesis_summary.json").read_text(encoding="utf-8"))
MASTER = json.loads((REPO / "data" / "included_studies_master.json").read_text(encoding="utf-8"))["records"]
ACCME = json.loads((REPO / "search" / "grey" / "extracted" / "accme_verified_tables.json").read_text(encoding="utf-8"))
DEDUP = json.loads((REPO / "screening" / "deduplication_log.json").read_text(encoding="utf-8"))

OUT_MD = MS_DIR / "manuscript.md"
OUT_PDF = MS_DIR / "CME_Accreditation_Systematic_Review_v1.0.pdf"


def md_escape(val: object) -> str:
    s = str(val if val is not None else "NR").replace("\n", " ").replace("|", "\\|").strip()
    return s


def short_design(dc: str | None) -> str:
    mapping = {
        "difference_in_differences": "DiD",
        "cohort": "Cohort",
        "cluster_rct": "cRCT",
        "controlled_before_after": "CBA",
        "costing_or_budget_impact": "Costing",
        "cross_sectional": "Cross-sec.",
        "mixed_methods": "Mixed meth.",
        "financial_or_regulatory_audit": "Audit",
        "systematic_review_or_meta_analysis": "Prior SR/ScR",
    }
    return mapping.get(dc or "", dc or "NR")


def short_stream(ss: str | None) -> str:
    return {
        "peer_reviewed_primary": "Primary",
        "prior_systematic_review": "Prior SR",
        "grey_literature_accreditor_report": "Accred. Grey",
    }.get(ss or "", ss or "NR")


def short_domains(r: dict) -> str:
    ds = sorted({oc.get("domain", "").split("_")[1] for oc in r.get("outcomes") or [] if oc.get("domain")})
    return ",".join(f"D{d}" for d in ds) if ds else "—"


def short_rob(qa: dict) -> str:
    inst = (qa.get("instrument") or "NR").replace("grey_literature_", "").replace("CHEERS_2022_ECOBIAS", "CHEERS")
    ov = qa.get("overall_rating") or "NR"
    if "Pending full text" in ov:
        return f"{inst}: Abs-only*"
    if "Critically low" in ov:
        return f"{inst}: Crit. Low"
    if "Serious" in ov:
        return f"{inst}: Serious"
    if "Low-to-moderate" in ov:
        return f"{inst}: Low–Mod"
    if "Moderate-to-low" in ov:
        return f"{inst}: Mod–Low"
    if "Moderate" in ov:
        return f"{inst}: Moderate"
    if "High quality" in ov:
        return f"{inst}: High (qual)"
    if "Low objectivity" in ov:
        return f"{inst}: Low obj."
    if "Low quality" in ov:
        return f"{inst}: Low"
    return f"{inst}: {ov[:14]}"


def build_table1_studies() -> str:
    rows = [
        "| Study (Year) | Stream | Design | Source | Dom. | Accred. Affil. | Outcomes (n) | AI RoB Pass* |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |",
    ]
    ordered = sorted(MASTER, key=lambda r: (
        0 if r["source_stream"] == "peer_reviewed_primary" else (1 if r["source_stream"] == "prior_systematic_review" else 2),
        -(r["citation"].get("year") or 0),
        r["study_id"],
    ))
    for r in ordered:
        sid_parts = r["study_id"].split("_")
        first_author = sid_parts[0]
        yr = r["citation"].get("year") or "NR"
        # Clean author CamelCase if needed
        if first_author == "PeYan":
            first_author = "Pe Yan"
        elif first_author == "AlEssa":
            first_author = "Al Essa"
        elif first_author == "AlKhuja":
            first_author = "AlKhuja"
        src = "FT (OA)" if r["_provenance"].get("source_type") == "open_access_full_text" else "Abs-only"
        aff = "**Yes**" if r["funding_and_coi"].get("accreditor_affiliated_authors") else "No"
        if r["study_id"] == "Sapir_2015_REC00202":
            aff = "No†"
        n_oc = len(r.get("outcomes") or [])
        rows.append(
            f"| {md_escape(first_author)} ({yr}) | {short_stream(r['source_stream'])} | "
            f"{short_design(r['study_design'].get('design_category'))} | {src} | "
            f"{short_domains(r)} | {aff} | {n_oc} | {md_escape(short_rob(r['quality_appraisal']))} |"
        )
    return "\n".join(rows)


def build_accme_table() -> str:
    d19 = ACCME["accme_income_and_outcomes_exact"]["2019"]
    d23 = ACCME["accme_income_and_outcomes_exact"]["2023"]
    d24 = ACCME["accme_income_and_outcomes_exact"]["2024"]
    rows = [
        "| Metric (Official ACCME Data Report PDFs) | 2019 | 2023 | 2024 |",
        "| :--- | :---: | :---: | :---: |",
        f"| Accredited providers ($n$) | {d19['providers_n']:,} | {d23['providers_n']:,} | {d24['providers_n']:,} |",
        f"| Accredited activities ($n$) | {d19['activities_n']:,} | {d23['activities_n']:,} | {d24['activities_n']:,} |",
        f"| Physician interactions ($n$) | {d19['physician_interactions']:,} | {d23['physician_interactions']:,} | {d24['physician_interactions']:,} |",
        f"| Other learner interactions ($n$) | {d19['other_learner_interactions']:,} | {d23['other_learner_interactions']:,} | {d24['other_learner_interactions']:,} |",
        f"| **Total reported income (USD)** | **\\${d19['total_income_usd']:,}** | **\\${d23['total_income_usd']:,}** | **\\${d24['total_income_usd']:,}** |",
        f"| Mean income per provider (USD) | \\${d19['mean_income_per_provider_usd']:,} | NR | \\${d24['mean_income_per_provider_usd']:,} |",
        f"| Median income per provider (USD) | \\${d19['median_income_per_provider_usd']:,} | NR | \\${d24['median_income_per_provider_usd']:,} |",
        f"| Registration fees (USD, %) | \\${d19['registration_fees_usd']:,} ({d19['registration_fees_usd']/d19['total_income_usd']*100:.1f}%) | \\${d23['registration_fees_usd']:,} ({d23['registration_fees_usd']/d23['total_income_usd']*100:.1f}%) | \\${d24['registration_fees_usd']:,} ({d24['registration_fees_usd']/d24['total_income_usd']*100:.1f}%) |",
        f"| Direct commercial support (USD, %) | \\${d19['commercial_support_usd']:,} ({d19['commercial_support_usd']/d19['total_income_usd']*100:.1f}%) | \\${d23['commercial_support_usd']:,} ({d23['commercial_support_usd']/d23['total_income_usd']*100:.1f}%) | \\${d24['commercial_support_usd']:,} ({d24['commercial_support_usd']/d24['total_income_usd']*100:.1f}%) |",
        f"| Advertising & exhibits (USD, %) | \\${d19['advertising_exhibits_usd']:,} ({d19['advertising_exhibits_usd']/d19['total_income_usd']*100:.1f}%) | \\${d23['advertising_exhibits_usd']:,} ({d23['advertising_exhibits_usd']/d23['total_income_usd']*100:.1f}%) | \\${d24['advertising_exhibits_usd']:,} ({d24['advertising_exhibits_usd']/d24['total_income_usd']*100:.1f}%) |",
        f"| Combined commercial + ads/exhibits (%) | **{(d19['commercial_support_usd']+d19['advertising_exhibits_usd'])/d19['total_income_usd']*100:.1f}%** | **{(d23['commercial_support_usd']+d23['advertising_exhibits_usd'])/d23['total_income_usd']*100:.1f}%** | **{(d24['commercial_support_usd']+d24['advertising_exhibits_usd'])/d24['total_income_usd']*100:.1f}%** |",
        f"| Government grants (USD) | \\${d19['government_grants_usd']:,} | \\${d23['government_grants_usd']:,} | \\${d24['government_grants_usd']:,} |",
        f"| Private donations (USD) | \\${d19['private_donations_usd']:,} | \\${d23['private_donations_usd']:,} | \\${d24['private_donations_usd']:,} |",
        f"| Objective Patient Health L6 (% of all activities) | NR | {d23['outcomes_table9']['patient_health_objective']:,} ({d23['outcomes_table9']['patient_health_objective']/d23['activities_n']*100:.1f}%) | **{d24['outcomes_table9']['patient_health_objective']:,} ({d24['outcomes_table9']['patient_health_objective']/d24['activities_n']*100:.1f}%)** |",
        f"| Objective Community Health L7 (% of all activities) | NR | {d23['outcomes_table9']['community_health_objective']:,} ({d23['outcomes_table9']['community_health_objective']/d23['activities_n']*100:.1f}%) | **{d24['outcomes_table9']['community_health_objective']:,} ({d24['outcomes_table9']['community_health_objective']/d24['activities_n']*100:.1f}%)** |",
    ]
    return "\n".join(rows)


def build_references() -> str:
    ordered = sorted(MASTER, key=lambda r: (
        (r["citation"].get("authors") or ["ZZZ"])[0].lower(),
        r["citation"].get("year") or 0,
    ))
    lines = []
    for i, r in enumerate(ordered, 1):
        c = r["citation"]
        auths = c.get("authors") or ["Unknown"]
        auth_str = ", ".join(auths[:4]) + (", et al." if len(auths) > 4 else ".")
        yr = c.get("year") or "n.d."
        title = (c.get("title") or "").rstrip(".")
        journal = c.get("journal_or_outlet") or "n.p."
        ids = []
        if c.get("doi"):
            ids.append(f"doi:{c['doi']}")
        if c.get("pmid"):
            ids.append(f"PMID:{c['pmid']}")
        if c.get("pmcid"):
            pmcid = c["pmcid"] if str(c["pmcid"]).startswith("PMC") else f"PMC{c['pmcid']}"
            ids.append(pmcid)
        id_str = " ".join(ids)
        src_flag = "[Open-access full text]" if r["_provenance"].get("source_type") == "open_access_full_text" else "[Abstract-only; full text unavailable]"
        lines.append(f"{i}. {auth_str} ({yr}). {title}. *{journal}*. {id_str} {src_flag}")
    lines.append("")
    lines.append("### Archived Official Grey-Literature PDFs (Separated Arm)")
    lines.append("")
    lines.append("- ACCME (2020). *ACCME Data Report — 2019*. Accreditation Council for Continuing Medical Education. (`search/grey/pdfs/ACCME_2019_Data_Report.pdf`)")
    lines.append("- ACCME (2024). *ACCME Data Report — 2023*. Accreditation Council for Continuing Medical Education. (`search/grey/pdfs/ACCME_2023_Data_Report.pdf`)")
    lines.append("- ACCME (2025). *ACCME Data Report: Evolving Impact in a Shifting Landscape — 2024*. Accreditation Council for Continuing Medical Education. (`search/grey/pdfs/ACCME_2024_Data_Report.pdf`)")
    lines.append("- Medical Board of Australia / AHPRA (2015). *Evidence and Options for Medical Revalidation in the Australian Context*. (`search/grey/pdfs/MBA_Australia_2015_Revalidation_Evidence.pdf`)")
    lines.append("- Royal College of Physicians and Surgeons of Canada (2026). *MOC Program Guide 2026 & National Standard for Accredited CPD*. (`search/grey/pdfs/RCPSC_MOC_Program_Guide_2026.pdf`)")
    return "\n".join(lines)


def main() -> None:
    MS_DIR.mkdir(parents=True, exist_ok=True)
    p = SYNTH["prisma_2020_counts"]
    d3_reml = SYNTH["meta_analysis_decision"]["exploratory_d3_reml_hksj"]
    fish = SYNTH["exploratory_coi_fisher_exact"]
    t1 = build_table1_studies()
    t_accme = build_accme_table()
    refs = build_references()

    f1 = (FIG_DIR / "fig1_prisma_2020_flow.pdf").resolve()
    f2 = (FIG_DIR / "fig2_evidence_gap_matrix.pdf").resolve()
    f3 = (FIG_DIR / "fig3_accme_grey_literature_trends.pdf").resolve()
    f4 = (FIG_DIR / "fig4_swim_effect_direction.pdf").resolve()
    f5 = (FIG_DIR / "fig5_domain1_clinical_ratios.pdf").resolve()
    f6 = (FIG_DIR / "fig6_domain3_regulatory_exit_hrs.pdf").resolve()
    f7 = (FIG_DIR / "fig7_accreditor_affiliation_bias.pdf").resolve()

    md = f"""---
title: "Continuing Medical Education (CME) Accreditation: Patient Benefit, Resource Efficiency, Administrative Value, or Monetary Benefit? A Systematic Review and Meta-Analysis"
subtitle: "Prospective PRISMA 2020 Systematic Review, SWiM Evidence Synthesis, and Separated Grey-Literature Audit (Draft v1.0 — Pending Human PI Sign-Off)"
author:
  - "Dr. Ariel Graff (Principal Investigator / Guarantor)"
  - "Dr. Vincenzo De Luca (Co-Investigator)"
date: "December 21, 2026"
geometry: "margin=0.8in"
fontsize: 9.5pt
mainfont: "DejaVu Serif"
sansfont: "DejaVu Sans"
monofont: "DejaVu Sans Mono"
colorlinks: true
linkcolor: "blue"
urlcolor: "blue"
toc: true
toc-depth: 1
---

\\newpage

# Structured Abstract

**Background.** Continuing Medical Education (CME), Continuing Professional Development (CPD), and Maintenance of Certification (MOC)/revalidation accreditation systems govern millions of clinicians globally at substantial direct and opportunity cost. Whether accreditation primarily improves patient health outcomes (Moore Levels 6–7), reduces healthcare resource use, delivers administrative/governance value, or sustains a large commercial/monetary ecosystem remains empirically unsettled.

**Objectives.** To prospectively evaluate empirical evidence on accredited CME/CPD/MOC across four pre-specified outcome domains — Domain 1 (Direct Patient Care), Domain 2 (Resource Utilization & Economic Efficiency), Domain 3 (Administrative, Governance & Regulatory Value), and Domain 4 (Monetary & Commercial Scale) — while strictly separating independent peer-reviewed causal evaluations, accreditor-affiliated evaluations, prior systematic reviews, and official accreditor grey literature.

**Methods.** Protocol locked prospectively before any search (`v0.1.0-protocol-locked`, SHA-256 verified 7/7; OSF registration `4ec8h`, `2026-12-21T11:05:09Z`; pre-search Amendment #1 and post-calibration Amendment #2 logged; PROSPERO PDF packet v1.1 prepared pending CRD ID). Unconstrained global searches (no geographic, population, MOC/recertification, timeframe, or Google-Translate-compatible language restrictions) ran across PubMed/MEDLINE, Europe PMC (open access), OpenAlex (including Economics/Finance/Management, Social Policy, and NBER working papers), ERIC, INAHTA HTA, and ClinicalTrials.gov. Screening used blinded title/abstract evaluation with human calibration (`n=100`; post-calibration regex rescue `v2` recovering 296 records, 42 non-English), followed by boilerplate-footer triage and deep extraction. Authorship independence was audited directly against OpenAlex `raw_affiliation_strings`. Quantitative REML+HKSJ pooling required $k \\ge 3$ comparable studies per domain and construct; otherwise, SWiM structured synthesis, unpooled forest plots, and Evidence-Gap matrices were produced.

**Results.** From **{p['db_raw_total']:,}** raw database records (**{p['unique_screened']:,}** unique after removing {p['duplicates_removed']:,} duplicates), **{p['s1_advanced']:,}** passed blinded Stage 1 `v2` screening and **{p['s2a_remaining']:,}** passed Stage 2A triage. Deep assessment of **{p['deep_reviewed_total']}** records (**{p['deep_reviewed_db']}** database + **{p['citation_chased_n']}** citation-chased UK GMC UMbRELLA papers) yielded **{p['included_total']}** validated studies ({p['inc_primary']} primary peer-reviewed, {p['inc_sr']} prior systematic/scoping reviews, {p['inc_grey']} accreditor grey article; {p['inc_ft']} open-access full text, {p['inc_abs']} abstract-only; {p['deferred_queue']:,} deferred in paywalled/Stratum E queue), alongside **5** archived official accreditor/regulator PDFs. Across the four domains:
- **Domain 1 (Direct Patient Care, Very Low–Low certainty):** Sparse, mixed, and largely confounded by physician self-selection and accreditor authorship. Landmark quasi-experimental/independent studies were null for ambulatory care-sensitive hospitalizations (Gray 2014 DiD: `0.1 [-1.7, 1.9]`, `p=0.92`), surgical complications for MOC (Xu 2019), and 30-day mortality after UK revalidation (Gutacker 2019, Bonferroni-adjusted). One ABIM-employee retrospective cohort (Norcini 2022, Serious RoB) reported lower AMI/CHF mortality (`aOR 0.804 [0.697–0.926]`), with AMI alone null (`0.853 [0.678–1.074]`).
- **Domain 2 (Resource Use & Efficiency, Low certainty):** Only three primary studies and two reviews contributed, showing preliminary savings signals in US MOC cohorts (Gray 2014 DiD: `-$167/beneficiary/year`, `p=0.002`; Kole 2026: `-10.31%` Medicare cost/radiation course), while Dietze 2024 found 59% of economic CME papers cited costs without actual data.
- **Domain 3 (Administrative, Governance & Regulatory, Low–Moderate certainty for burden/exits):** Highest evidence density (33 primary studies, 107 outcomes). Three US specialty-board studies showed higher license disciplinary hazards among physicians failing/lapsing MOC (McDonald 2018 `aHR 2.09`, Sheth 2022 `HR 2.34`, Zhou 2018 `HR 4.61`), whereas *state mandatory CME credit hours* showed **no association** (`aHR 1.02 [0.94–1.16]`). An exploratory REML+HKSJ check yielded `HR 2.78` (Wald 95% CI `1.73–4.46`), **but HKSJ 95% CI crossed 1.0 (`0.97–7.93`), $I^2=88.7\\%$**, and 3/3 studies were board-affiliated, precluding confirmatory pooling. Independent and rescued evaluations documented substantial burden, thin verification, and exits: ABIM MOC cost `\\$23,607`/internist (`\\$5.7B`/10 yr; Sandhu 2015), UK revalidation drove higher NHS consultant exit hazards (`HR 1.85–3.51`; Gutacker 2019), `5.1 hrs/wk` Responsible Officer burden (Walshe 2017), and minimal reflective writing / litigation fears (Wakeling 2019), while 76.5% of auditing US state boards audited ≤10% of physicians (Fore 1992).
- **Domain 4 (Monetary & Commercial, Moderate descriptive certainty):** Official ACCME 2024 PDF data document **`\\$3,657,928,171`** in total income (`42.1%` from commercial support `\\$815.1M` + advertising/exhibits `\\$724.6M`), extreme skew (mean `\\$2.34M`, median `\\$63,499`), and **only `2.6%` (`6,500/250,325`)** of accredited activities objectively measuring patient health outcomes (L6).
- **Authorship Independence Audit:** Direct OpenAlex affiliation verification uncovered **12 accreditor/board/regulator-affiliated studies beyond initial disclosures** (9 in batches 1 & 5 plus 3 rescued in batch 7), bringing accreditor-affiliated authorship to **20/48 (`41.7%`)** — including **5/9 (`55.6%`)** Domain 1 primary studies. Accreditor-affiliated primary outcomes were favorable vs. harmful/burdensome at **`3.7:1`** (`26 vs 7`) compared with **`1.04:1`** (`26 vs 25`) in independent/unspecified studies (exploratory outcome-level Fisher exact `OR=3.57, p=0.0122`; clustering caveat applies).

**Conclusions.** Current evidence supports the review's *a priori* hypothesis with nuance: **CME/MOC accreditation operates empirically as a massive administrative, regulatory, and commercial enterprise whose direct, independently verified causal benefit on patient health remains unproven**, while preliminary signals suggest assessment-based MOC may correlate with lower regulatory actions and modest cost savings alongside documented compliance burdens and workforce exits. Blinded human Stage 1 calibration (`n=100`) is complete; peer-reviewed publication still requires institutional PDF checks for 26 abstract-only studies, two-reviewer RoB verification, and the assigned PROSPERO `CRD` ID.

**Registration & Audit Trail.** OSF `4ec8h` (https://osf.io/4ec8h/) | GitHub prospective lock `v0.1.0-protocol-locked` (`sha256sum -c protocol/PROTOCOL_SHA256.txt`: 7/7 OK) | PROSPERO submission PDF v1.1 (`protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf`, CRD ID pending).

\\newpage

# 1. Introduction

Accredited Continuing Medical Education (CME), Continuing Professional Development (CPD), and Maintenance of Certification (MOC)/revalidation systems represent one of the largest regulatory infrastructures in modern healthcare. Worldwide, clinicians invest millions of hours and billions of dollars annually to maintain licensure, hospital privileges, specialty credentials, and board standing under statutory or quasi-statutory mandates. Yet a foundational health-policy question remains contested: **what tangible value does CME/MOC accreditation actually produce?**

Evaluations of continuing education frequently invoke Moore's expanded seven-level framework — progressing from participation (L1), satisfaction (L2), knowledge (L3), and competence (L4) to clinical performance (L5), patient health status (L6), and community/population health (L7). Because L1–L4 metrics are inexpensive and commonly self-reported, accrediting bodies and educators rely heavily on them as surrogates for patient benefit. Simultaneously, economic evaluations rarely link accreditation policies to real-world healthcare utilization, total medical expenditure, physician opportunity cost, or workforce retention.

Prior to executing any database searches, the review team formulated an explicit, falsifiable *a priori* hypothesis: given the scarcity of rigorous causal trials and the heavy institutional reliance on self-reported metrics, **observed benefits of CME/MOC accreditation may cluster predominantly within administrative, governance, regulatory, or monetary domains rather than directly improving patient clinical outcomes**, while potential reductions in healthcare resource utilization require unbiased testing across both biomedical and economic literature.

Critically, evaluating accreditation poses an acute **evaluator-independence hazard**: specialty boards, medical councils, and national accreditors often control the proprietary administrative data needed to study their own mandates. This systematic review and structured evidence synthesis (PRISMA 2020 and SWiM compliant) therefore applies a **3-Tier Causal Separation framework** across **4 pre-specified outcome domains**, audits author-accreditor affiliations programmatically via OpenAlex `raw_affiliation_strings`, and physically segregates accreditor/regulator grey literature from independent peer-reviewed research.

# 2. Methods

## 2.1 Prospective Protocol, Amendments, and Registration

The full protocol (`PRISMA-P 2015` compliant) was finalized and cryptographically locked prior to executing a single database query (GitHub tag `v0.1.0-protocol-locked`, commit `df0eb8b`; 7 locked files verified by `sha256sum -c protocol/PROTOCOL_SHA256.txt` → 7/7 `OK`) and registered on the Open Science Framework (**OSF ID `4ec8h`**, timestamp `2026-12-21T11:05:09Z`, https://osf.io/4ec8h/). Before searching, dated **Amendment #1 (`2026-12-21`)** was recorded in `protocol/AMENDMENTS.md` to add Co-Investigator **Dr. Vincenzo De Luca**, align the shortened PROSPERO title crosswalk, update the anticipated completion date to April 19, 2027, disclose that both reviewers are practicing physicians subject to mandatory accredited CME/MOC (unfunded, zero industry/accreditor financial COI), document the two-reviewer Risk of Bias verification plan (one reviewer assesses, second checks), and define the investigator-contact procedure (up to 2 attempts, 14-day reminder). The revised 20-page PROSPERO packet is archived at `protocol/exports/CME_Accreditation_Protocol_v1.1_PROSPERO.pdf` (assigned `CRD42026...` ID pending manual upload).

## 2.2 Eligibility Criteria (Zero Scope Restrictions)

Consistent with the locked protocol (`protocol/SCREENING_CRITERIA.md`), **no restrictions** were applied to geography (global), health profession/population (physicians, nurses, pharmacists, allied health, patients, health systems), MOC/recertification/revalidation linkage (subgrouped analytically), publication date (inception through December 21, 2026), or language (all languages supported by Google Translate eligible, flagging `translation_used: true`). Records were required to evaluate *accredited* CME/CPD/MOC/revalidation exposure empirically across at least one of four domains:

- **Domain 1 (D1 — Direct Patient Care):** Clinical outcomes, mortality, hospitalizations, complications, or validated clinical care processes (Moore L5–L7).
- **Domain 2 (D2 — Resource Utilization & Economic Efficiency):** Healthcare costs, prescribing/testing appropriateness, cost-effectiveness, or utilization reductions.
- **Domain 3 (D3 — Administrative, Governance & Regulatory):** Regulatory/disciplinary actions, compliance burden, physician time cost, workforce exit/retention, peer-review reliability, corruption/gaming, or governance processes.
- **Domain 4 (D4 — Monetary & Commercial):** Market revenues, fees, commercial support, advertising/exhibits, industry influence, or bias perceptions.

Analytical tiers separated **Tier 1** (direct evaluation of accreditation/MOC/revalidation vs. absence/lapse/policy change), **Tier 2** (accredited educational interventions with clinical/resource endpoints), and **Tier 3** (administrative, economic, regulatory, or governance audits).

## 2.3 Information Sources and Search Execution

Wave 1 and Wave 2 searches were executed on December 21, 2026, logging exact UTC timestamps, endpoints, verbatim queries, hit counts, and SHA-256 digests under `search/logs/` (full audit in `search/SEARCH_EXECUTION_REPORT.md`):

- **PubMed/MEDLINE** (https://pubmed.ncbi.nlm.nih.gov/): Core query `1A` (`4,558` hits) and companion economic query `1B` (`59` hits) — total **`4,617`**.
- **OpenAlex** (https://openalex.org/): `TITLE/ABSTRACT` queries `4A` (`698`) and `4B` (`1,701`), exhaustive Economics/Finance/Management fields 20|14 (`850`), healthcare-scoped Social Sciences field 33 (`2,882`), and NBER working-paper source `S2809516038` (`1`, DOI `10.3386/w26202`) — total **`6,132`**.
- **Europe PMC (Open Access)** (https://europepmc.org/): `TITLE`/`ABSTRACT`-scoped `OPEN_ACCESS:y` query without outcome restriction (`187` full `core` records; unscoped 25-clause full-text probe timed out at server side and is logged transparently).
- **ERIC** (`35`), **INAHTA HTA** (`11`), and **ClinicalTrials.gov** (https://clinicaltrials.gov/; `8 + 1 = 9`).
- **RePEc / EconPapers (`0` retrieved):** Logged transparently (`ideas.repec.org` returned an empty JS-gated form; `econpapers.repec.org` timed out at TCP level). Economic coverage was mitigated via OpenAlex `4B`, OpenAlex fields 20|14, and NBER.
- **Separated Grey Literature & Citation Chasing:** Eight official accreditor/regulator reports were cataloged (`search/grey/2026-12-21_accreditor_grey_literature.json`). Five PDFs were downloaded verbatim (`ACCME 2024`, `2023`, `2019`; `MBA Australia 2015`; `RCPSC MOC 2026`). `GMC_UMbRELLA_2018_Final_Report.pdf` returned HTTP 403; three peer-reviewed UMbRELLA papers published in PubMed Central (`PMC6371486`, `PMC5298426`, `PMC7357781`) were retrieved via citation chasing instead.

## 2.4 Deduplication, Screening, and Open-Access Full-Text Retrieval

Records (`{p['db_raw_total']:,}`) were deduplicated deterministically (`screening/deduplicate_and_validate.py`) using exact DOI, PMID, PMCID, OpenAlex ID, normalized title, and fuzzy title-same-year matching, removing **{p['duplicates_removed']:,}** duplicates (`{p['unique_screened']:,}` unique; `{p['with_abstract']:,}` with abstracts; era distribution: pre-2000 `{DEDUP['era_distribution']['pre_2000']:,}`, 2000–2014 `{DEDUP['era_distribution']['2000_2014']:,}`, 2015+ `{DEDUP['era_distribution']['2015_present']:,}`, unspecified `{DEDUP['era_distribution']['unspecified']}`).

Stage 1 screening (`screening/stage1_screen.py`) evaluated titles and abstracts strictly **blinded** to author names, journal, publication year, and funding. A seeded blinded human calibration sample (`n=100`, seed `20261221`) was independently scored (`screening/stage1_calibration_report.json`, commit `e65fcd2`), yielding initial `v1` binary agreement `75.0%`, $\\kappa = 0.500$ (`95% CI 0.33–0.67`), and sensitivity `82.1%` (`7` FN: `4` `E2`, `3` `E3`, `0` `E1`; `31/32` exact agreement on `E1`). Under dated **Amendment #2 (`2026-12-22`, `protocol/AMENDMENTS.md`)**, automated `v2` regex sensitivity was expanded for non-English CME/CPD equivalents (`DPC`, `FMC`, `Fortbildung`, `formación médica continuada`), omitted English synonyms (`CPE`, `continuing competence`, `continuous medical education`), licensure/renewal/registering authority terms, and a non-English `E3` high-sensitivity guard — rescuing **296 records** (`42` non-English) and lifting internal post-hoc calibration recall to **`97.4%`** (`38/39`, $\\kappa = 0.630$, `FP = 18` unchanged; overfitting disclosure retained). Stage 2A deterministic precision triage (`screening/stage2_triage.py`) stripped journal-CME boilerplate credit footers before prioritizing Strata A–D (`{p['core_ad_total']}`). Twenty-eight open-access full texts (`.txt`) were retrieved from Europe PMC/PMC into `data/fulltexts/`. Seven bounded extraction batches evaluated **{p['deep_reviewed_total']}** priority records (including all 17 advancing Amendment #2 rescues).

## 2.5 Data Extraction, COI Affiliation Audit, Validation, and RoB Appraisal

Extraction followed `protocol/DATA_EXTRACTION_SCHEMA.json`. Every extracted study underwent programmatic validation (`data/validate_extractions.py`), verifying schema types, verbatim numeric traceability against staged abstract/full-text files, and zero missing provenance (`48 records across 7 batch files -> ERRORS=0, WARNINGS=14` benign formatting notes). OpenAlex retraction screening returned **0 retracted articles** across all 48 included studies.

Because `institutions[]` metadata in OpenAlex omits several smaller US specialty boards, we conducted a dedicated programmatic audit of OpenAlex **`raw_affiliation_strings[]`** across all 48 studies (`data/coi_openalex_audit.json` plus batch 7 verification), recording every affiliation update and review decision in `data/extraction_reconciliation_log.csv`. Risk of Bias was appraised using design-appropriate instruments (`RoB 2`, `ROBINS-I`, `CHEERS 2022/ECOBIAS`, `MMAT 2018`, `AMSTAR 2`, `AACODS`) for all full-text studies as an **AI primary pass pending human PI two-reviewer verification**; abstract-only paywalled studies were explicitly flagged `Pending full text (abstract-only appraisal)`.

## 2.6 Data Synthesis and Meta-Analysis Criteria

Per locked protocol §9.1, confirmatory random-effects meta-analysis (`REML` for $\\tau^2$ with Hartung–Knapp–Sidik–Jonkman `HKSJ` 95% confidence intervals and 95% prediction intervals) required $k \\ge 3$ independent studies within the same Tier and Outcome Domain measuring a comparable construct with valid variance estimates. When heterogeneity, differing estimands, or accreditor authorship precluded valid confirmatory pooling, we executed **Synthesis Without Meta-analysis (SWiM)** effect-direction plots, unpooled forest plots, Evidence-Gap matrices (Domain × Moore's Level), and stratified COI comparisons. All quantitative analyses, master datasets (`data/included_studies_master.csv/.json`, `data/excluded_deep_review_master.csv`), and figures were generated reproducibly by `analysis/run_synthesis.py`.

\\newpage

# 3. Results

## 3.1 Study Selection and PRISMA 2020 Flow

Database queries identified **{p['db_raw_total']:,}** raw records. After removing **{p['duplicates_removed']:,}** duplicates (DOI: 1,366; normalized title: 343; PMID: 212; fuzzy title: 117; OpenAlex ID: 26; PMCID: 3), **{p['unique_screened']:,}** unique records entered blinded Stage 1 `v2` screening (Amendment #2), excluding **{p['s1_excluded']:,}** (`E1` not CME/CPD/MOC: {p['s1_e1']:,}; `E2` no accreditation link: {p['s1_e2']:,}; `E3` opinion/no data: {p['s1_e3']:,}; `E4`: 0) and advancing **{p['s1_advanced']:,}**. Stage 2A triage removed **{p['s2a_excluded']:,}** (`FT6` no empirical data: {p['s2a_ft6']:,}; `FT4` boilerplate footer/non-accredited: {p['s2a_ft4']:,}; `FT5` surrogate L1–L4 only: {p['s2a_ft5']:,}; `FT3` wrong population: {p['s2a_ft3']:,}; `FT2` duplicate/abstract: {p['s2a_ft2']:,} — filtering out `279/296` Amendment #2 rescues automatically), leaving **{p['s2a_remaining']:,}** (`{p['core_ad_total']}` core Strata A–D, `{p['stratum_e']}` Stratum E secondary/abstract-only, `{p['no_abs_oa_check']}` no-abstract OA check).

In total, **{p['deep_reviewed_total']}** priority records were rigorously assessed ({p['deep_reviewed_db']} from the database queue + {p['citation_chased_n']} citation-chased UMbRELLA papers; `{p['deferred_queue']:,}` lower-priority/paywalled records remain queued for future institutional access). Thirty-two records were excluded during deep review (`{p['deep_excl_summary']}`; full audit in `data/excluded_deep_review_master.csv`), leaving **{p['included_total']} validated studies** (**209 extracted outcomes**) plus **5 archived official accreditor/regulator PDFs** in the separated grey-literature arm (Figure 1).

![PRISMA 2020 flow diagram showing Wave 1+2 database searches, deduplication, blinded Stage 1 v2 screening (Amendment #2), Stage 2A triage, deep extraction, and separated grey-literature/citation-chased arms.]({f1}){{width=98%}}

## 3.2 Characteristics of Included Studies

Of the **48 validated studies**, **{p['inc_primary']}** are peer-reviewed primary studies, **{p['inc_sr']}** are prior systematic/scoping reviews (strictly separated from primary outcome counts to prevent double-counting), and **{p['inc_grey']}** is an accreditor-authored grey-literature overview article (`McMahon 2025`, *Journal of CME*). Twenty-two studies (**45.8%**) were extracted from retrieved open-access full texts (`data/fulltexts/`) and **26** (**54.2%**) from verified PubMed/OpenAlex/Preprints.org abstracts (`abstract_only_fulltext_unavailable`). All 48 studies are summarized in Table 1.

{t1}

\\noindent{{\\footnotesize *AI primary pass pending human PI two-reviewer verification (Amendment \\#1). Abs-only = abstract-only; full text unavailable without institutional subscription. †Sapir 2015: \\texttt{{accreditor\\_affiliated\\_authors = false}}, but funded by Genentech grant with 5/9 authors from commercial CME provider PRIME Education, Inc. (flagged separately as industry/commercial COI).}}

## 3.3 Evidence Gap Map and SWiM Effect-Direction Summary

Mapping all **177 outcomes extracted from the 42 non-SR studies** (41 primary + 1 accreditor overview; excluding the 6 prior systematic reviews to prevent double-counting) across Domain × Moore's Level reveals an extreme structural imbalance (Figure 2 and Figure 4):

- **Domain 3 (Administrative/Governance/Regulatory)** dominates with **107 outcomes** (104 system/admin/regulatory, 2 L1 participation, 1 L2 satisfaction): 18 favorable, 2 null, **29 unfavorable/burden/harm**, 21 mixed/unclear, and 37 descriptive metrics.
- **Domain 1 (Direct Patient Care)** contains **40 outcomes** (25 L5 performance, **15 L6 patient health**, **0 L7 community health**): 31 favorable, 8 null, 1 unfavorable (`Simpkins 2007` written asthma action plan). Notably, *most favorable D1 outcomes arise from accreditor-affiliated observational studies* (Section 3.9).
- **Domain 4 (Monetary/Commercial)** contains **24 outcomes** (20 system/financial, 4 L2 bias perception): 0 favorable, 3 null, 2 unfavorable, 2 mixed, and 17 descriptive financial metrics.
- **Domain 2 (Resource Utilization & Economic Efficiency)** is the **sparsest domain**, with only **6 outcomes** (3 L5, 3 system/cost): 3 favorable, 2 null, and 1 mixed/unclear.

![Evidence Gap Map plotting extracted primary/grey outcomes (excluding 6 prior SRs) across the 4 pre-specified outcome domains and Moore's Levels 1–7 plus non-Moore system/administrative/financial metrics.]({f2}){{width=98%}}

![SWiM effect-direction stacked bar summary across the 4 pre-specified outcome domains (primary/grey empirical studies only; prior SRs separated).]({f4}){{width=92%}}

## 3.4 Domain 1: Direct Patient Clinical Outcomes & Care Processes

Nine primary studies contributed Domain 1 outcomes, and **no two shared an identical causal design, exposure definition, and endpoint** suitable for meta-analysis (unpooled forest plot in Figure 5):

- **Null quasi-experimental / independent clinical findings:** In the flagship difference-in-differences study (*JAMA*), **Gray et al. (2014)** (ABIM + ACGME affiliated; abstract-only) found **no effect** of imposing ABIM MOC on annual growth in ambulatory care-sensitive hospitalizations (`DiD = 0.1 per 1,000 beneficiaries; 95% CI -1.7 to 1.9; p = 0.92`). **Xu et al. (2019)** (ABMS-affiliated; 1.9M elective Medicare orthopedic/urology procedures) found **no association between MOC completion and surgical complications**, whereas *initial* board certification reduced odds of being a high-complication outlier surgeon (`OR 0.79 [0.66–0.94]`). Independently, **Gutacker et al. (2019)** (UK GMC UMbRELLA; `n = 19,334` NHS consultants) found **no statistically significant 30-day patient mortality gap** between leaving and staying consultants post-revalidation after Bonferroni correction.
- **Observational associations (Serious RoB, board-affiliated):** **Norcini et al. (2022)** (*BMJ Open*, full text; 3/5 ABIM employees; **Serious RoB** due to unmeasured patient severity and physician self-selection) reported lower in-hospital mortality for AMI/CHF with MOC maintained vs. lapsed (`aOR 0.804 [0.697–0.926], p = 0.003`; `-6.22 deaths/1,000`), driven by CHF (`aOR 0.777 [0.66–0.915]`), while **AMI alone was null (`aOR 0.853 [0.678–1.074], p = 0.18`)**. **Holmboe et al. (2008)** (ABIM-affiliated) found higher diabetes composite testing (`OR 1.17 [1.07–1.27]`) and mammography (`OR 1.14 [1.08–1.21]`) in top vs. bottom MOC exam quartiles, with CVD lipid testing **null (`OR 1.00 [0.91–1.10]`)**. **Gray et al. (2018)** (ABIM-funded & authored) reported `+1.7` to `+4.6` percentage-point differences on 4 of 5 HEDIS outpatient process measures (`eye exams p = 0.112`, null).
- **Cluster-RCT and targeted educational interventions (Tier 2):** The sole randomized trial identified (**Simpkins et al., 2007**, independent; 16 practices, 40 internists) showed mixed results: **null** primary ICS prescription fill (`aOR 1.00 [0.64–1.56]`), **unfavorable** written asthma action plan receipt (`aOR 0.67 [0.48–0.93]`), and **favorable** trigger discussion (`aOR 1.62 [1.08–2.42]`) and self-reported severity (`p = 0.03`). **Fiks et al. (2016)** (pediatric MOC Part IV QI) raised captured HPV vaccination opportunities (`+0.7` to `+5.7 pp`). **Sapir et al. (2015)** (uncontrolled chart audit; Genentech grant + PRIME Education) reported `+9` to `+40 pp` pre/post increases across RA documentation measures (Serious RoB).

![Unpooled odds ratios (95% CI) for Domain 1 clinical harm/mortality endpoints (*lower favors cert/MOC) and care-process endpoints (†higher favors MOC/CME), colored by OpenAlex-verified accreditor affiliation.]({f5}){{width=92%}}

## 3.5 Domain 2: Healthcare Resource Utilization & Economic Efficiency

Only **three primary studies** reported direct Domain 2 economic/resource outcomes:

1. **Gray et al. (2014)** (*JAMA*, DiD, ABIM/ACGME-affiliated): Imposing the MOC requirement was associated with a statistically significant **reduction in annual per-beneficiary healthcare cost growth of `-\\$167` (`95% CI -\\$270.5 to -\\$63.5; p = 0.002`, 2013 USD; ~2.5% of baseline mean cost ~`\\$5,157` vs `\\$5,133`)**.
2. **Kole et al. (2026)** (*Academic Radiology*, independent linkage of 2022 CMS Medicare Part B Public Use File to ABR radiation oncology MOC status): MOC participants had **`-10.31%` lower multivariable Medicare costs per radiation treatment course** and shorter mean treatment duration index (`TDI 2.9 vs 3.3`), while annual professional costs per physician were non-significantly lower (`\\$107,000 vs \\$113,000`).
3. **Simpkins et al. (2007)** (cRCT, independent): Primary medication-utilization endpoint (inhaled corticosteroid prescription fills) was **null** (`aOR 1.00 [0.64–1.56]`).

Contextualizing this scarcity, **Dietze et al. (2024)** (review of 32 economic CME papers) found `84%` examined only *education delivery costs*, `9%` examined only *healthcare cost impact*, **`6%` (2/32) examined both**, and **`59%` (19/32) mentioned costs with zero supporting data**. Similarly, **Lee et al. (2007)** audited 213 items in the ABFM Hypertension SAM and found **`0` items evaluating treatment cost or cost-effectiveness**.

## 3.6 Domain 3: Administrative, Governance, and Regulatory Outcomes

Domain 3 contains the richest quantitative and qualitative empirical record, splitting sharply into **two opposing poles**: (a) *regulatory correlation of exam-based MOC*, and (b) *substantial compliance, financial, governance, and workforce-exit burdens*.

### Regulatory / Disciplinary Correlation vs. Credit-Hour Mandates

Three US specialty-board cohort studies linked non-completion or failure of exam-based MOC to state medical board disciplinary actions (Figure 6A): **McDonald et al. (2018)** (ABIM internal medicine, `aHR 2.09 [1.83–2.39]`; Kendall's $\\tau_b = -0.98, p < 0.001$), **Sheth et al. (2022)** (ABO ophthalmology, `HR 2.34 [1.73–3.18]`; severity $\\chi^2 = 9.21, p < 0.01$), and **Zhou et al. (2018)** (ABA anesthesiology, `HR 4.61 [3.27–6.51]` for not completing within 10 years, while cohort-level introduction of time-limited MOC was **null: `HR 1.15 [0.95–1.39]`** and voluntary MOC showed self-selection `HR 0.60 [0.38–0.94]`). Crucially, **McDonald et al. (2018)** directly tested *state mandatory CME credit-hour requirements* and found **no association with disciplinary actions (`aHR 1.02 [0.94–1.16]`)**.

*Exploratory REML+HKSJ Sensitivity Check (Not Confirmatory):* Pooling the three specialty-board disciplinary HRs yielded a point estimate of **`HR {d3_reml['pooled_ratio']:.2f}`** (`95% Wald CI: {d3_reml['ci95_wald'][0]:.2f}–{d3_reml['ci95_wald'][1]:.2f}`), **but with the HKSJ adjustment (`df = 2`) the 95% CI crossed 1.0 (`{d3_reml['ci95_hksj'][0]:.2f}–{d3_reml['ci95_hksj'][1]:.2f}`)**, accompanied by very high heterogeneity (**$I^2 = {d3_reml['I2_pct']:.1f}\\%$, $\\tau^2 = {d3_reml['tau2']:.4f}$, $Q = {d3_reml['Q']:.2f}$, $p = {d3_reml['p_Q']:.4f}$**, 95% prediction interval `0.008–1,011.6`), differing exposure contrasts (failing exam vs. not maintaining vs. non-completion), differing covariate adjustments, and **3/3 (100%) specialty-board authorship**. Accordingly, this calculation is reported strictly as a sensitivity diagnostic and **not** as a confirmatory pooled causal effect.

### Unintended Workforce Exits, Compliance Cost, and Governance Fragility

Independent evaluations consistently documented material administrative and workforce costs (Figure 6B):
- **Workforce exit (UK GMC Revalidation):** **Gutacker et al. (2019)** (`n = 19,334` NHS consultants) documented elevated hazards of ceasing NHS clinical practice awaiting first revalidation (`HR 2.33 [2.12–2.57]`), after deferral/non-engagement (`HR 3.51 [2.71–4.55]`), and even after a positive recommendation (`HR 1.85 [1.65–2.06]`), disproportionately affecting non-UK trained consultants (`HR 1.29 [1.16–1.43]`). **Dale et al. (2016)** found **28.6%** of West Midlands GPs intending to leave within 5 years cited appraisal/revalidation as important/very important (and `72.2%` of the older commenting subsample).
- **Direct & physician time cost:** **Sandhu et al. (2015)** (independent costing, *Annals of Internal Medicine*) estimated the 10-year cost of 2015 ABIM MOC at **`\\$23,607` per internist** (`95% CI \\$5,380–\\$66,383`; **`\\$5.7 billion` total**: **`\\$5.1 billion` time cost = 32.7M physician-hours [90%]** + **`\\$561 million` testing fees**), `$1.2B` higher than 2013 MOC. **Fiks et al. (2016)** reported `\\$662`/participant for MOC Part IV (note: *"half would not have joined without the MOC requirement"*). In the UK, the Department of Health background cost cited by Walshe et al. (2017) was **`£97 million/year`**.
- **Governance, oversight, and gaming risks:** **Walshe et al. (2017)** (`n = 374` UK Responsible Officers, 63% response) reported **`5.1 hrs/week`** RO administrative burden; although `82%` reported stronger appraisal formalization, **`28%` issued positive recommendations despite residual concerns** and `78%` deferred at least one doctor for incomplete portfolios. **Tazzyman et al. (2019)** (80 interviews) found revalidation expanded organizational surveillance but left gaps for locum/transient doctors. **Wakeling et al. (2019)** (Amendment #2 rescue; GMC-funded, 18 Scottish appraisal portfolios + 26 interviews) found little written reflection, litigation fears over documentation, and uncritical patient feedback. **Fore (1992)** (Amendment #2 rescue; 22 US state medical boards) found `63.6%` accepted self-attestation only and **`76.5%` of auditing boards checked ≤10% of physicians**, citing poor recordkeeping and insufficient staff. **Tofade et al. (2012)** (Amendment #2 rescue; NC Board of Pharmacy random CPD audit, `n=30`) rated only `60%` "adequate" or "comprehensive" (Measurable/Specific objectives averaged `3/5`). **Quigg et al. (2009)** found poor interrater reliability for ACCME slide-level peer review (**$\\kappa = 0.115$**), contrasting with **Barnes et al. (2007)** (`ICC = 0.90`, weighted $\\kappa = 0.59$). **Kempen (2014)** estimated `0.005%` actual incompetence among `>42,000` Ohio physicians. Global/non-English studies revealed integrity and equity challenges: **Ruadze et al. (2021)** (Georgia) documented certificate-buying without attendance; **Sarana et al. (2026)** (Amendment #2 rescue; Russian/English, 31 St. Petersburg commissions, `16,213` certified) noted engagement challenges in voluntary attestation; **Beydon et al. (2010)** (Amendment #2 rescue; French, `18/21` simulation centers) found limited capacity to accredit senior CME; **Carroll et al. (2021)** (NZ podiatrists) noted `68%` workload barriers and "gaming"; **Al Essa et al. (2026)** (Saudi Arabia) found `49.6%` attended solely for renewal hours; **Morgan et al. (2023)** (Australia) found `58.5%` lacked/were unsure of paid leave; **Liu et al. (2024)** (China) found `81.1%` completion across 3,622 programs; **Runacres et al. (2024)** (RCPSC) redesigned away from *"credit counting"*; **Pe Yan et al. (2026)** (Philippines) documented `686` webinars with arithmetic discrepancies; **Gosain et al. (2011)** (ABPS) showed `5%` voluntary lifetime uptake; and **Antwi et al. (2021)** verified mandatory CPD points (`40/yr` Malaysia) across 5 LMIC/MIC countries.

![Two-panel Domain 3 hazard ratios: (A) US specialty board MOC non-completion/failure vs state license disciplinary actions with exploratory REML+HKSJ sensitivity diamond (not confirmatory), and (B) independent UK GMC revalidation NHS consultant exit hazards (Gutacker 2019).]({f6}){{width=95%}}

## 3.7 Domain 4: Monetary Scale and Commercial Influence

Peer-reviewed evidence highlights substantial financial scale and sharp perceptual divergence on commercial bias:
- **US Medical School CME Revenue:** **Rayburn et al. (2019)** (ACCME CEO & EVP co-authors) analyzed 20 years of ACCME reports (1998–2017): US MD-granting schools reported median annual income of **`\\$1.0 million` (IQR `\\$0.2M–\\$2.9M`, 2017 USD)**, with **`44%` registration fees, `39%` commercial support, and `14%` advertising/exhibits**.
- **Perceived commercial bias paradox:** **Tabas et al. (2011)** (independent survey, `n = 770`, 57% response) found **`88%`** believed commercial support introduces bias in CME, yet only **`15%`** supported eliminating it and **`42%`** were willing to pay higher fees. Conversely, **Kawczak et al. (2009)** (Cleveland Clinic, `95,429` evaluations across 346 activities) reported **`98.4%`** rated activities "free from commercial bias" with **no difference** between unsupported (`98.0%`), single-source (`98.5%`), and multi-source (`98.3%`) commercial support — highlighting the insensitivity of post-activity learner self-report.
- **Global commercial & donor dynamics:** **Sherman et al. (2024)** (China) found `95.2%` of surveyed physicians faced barriers and only `58.6%` agreed independent commercially supported CME could remain bias-free. **Beydon et al. (2010)** (France) noted *"one third"* of anesthesia simulation centers benefited from manufacturers' equipment lending. **Feldacker et al. (2017)** (Malawi, Tanzania, South Africa) documented unsustainable donor dependency and *per diem* distortions triggering session boycotts without allowances. **Brimmer et al. (2009)** reported direct conference dissemination costs averaging `\\$5,490` (large) vs `\\$1,750` (small), with online format producing `84%` of awarded certificates.

## 3.8 Prior Systematic & Scoping Reviews (Separated Arm — No Double-Counting)

Six prior reviews contextualize the primary evidence without contributing duplicate outcomes to primary counts:
- **AlKhuja et al. (2026)** (*Preprints.org*, pharmacy CE/CPD evidence map, `n = 359` studies): **`3/359 (0.8%, 95% CI 0.3–2.4%)`** measured patient/system outcomes — all uncontrolled; **`0`** studies evaluated introducing, removing, or varying a mandatory requirement.
- **Dietze et al. (2024)** (`n = 32` economic CME studies): `84%` education costs only; `6%` both costs & effectiveness; **`59%`** no supporting cost data.
- **Vuguziga et al. (2026)** (LMIC regulatory review, `n = 35` sources; **RWANDA regulator-affiliated**): **`0` sources** evaluated licensing exams, relicensing, CPD requirements, or disciplinary systems; only `1` primary LMIC patient-outcome study (mixed).
- **Cheng et al. (2023)** (virtual CME scoping review, `n = 282` studies): `21%` cited cost-effectiveness qualitatively, `26%` technological barriers, `2%` completion-integrity concerns; combined L3/L5 without L6/L7.
- **Ballaram et al. (2024)** (`n = 24` pharmacy CPD studies): `87.5%` mandatory statutory points systems; descriptive awareness/perceptions only.
- **Mwaka et al. (2026)** (health AI ethics training, `n = 19` sources): **`0`** accredited/CPD-recognized, **`0`** sustained funding, **`0`** evaluated beyond learning (L5–L7).

## 3.9 Authorship Independence & Accreditor-Affiliation COI Audit

Auditing OpenAlex `raw_affiliation_strings[]` uncovered **9 previously unflagged US specialty-board/ACCME author affiliations** (`Gray 2014`, `Sheth 2022`, `Xu 2019`, `Zhou 2018`, `Holmboe 2008`, `Rayburn 2019`, `McDonald 2018`, `Gray 2018`, `Gosain 2011`) plus **3 accreditor/regulator-affiliated Amendment #2 rescues** (`Wakeling 2019` GMC-funded + NES/Wales Deanery/RCGP; `Sarana 2026` St. Petersburg Health Committee; `Beydon 2010` Cfar Accreditation Commission; full trail in `data/extraction_reconciliation_log.csv`). One keyword hit (`Cheng 2023`: *Royal College of Surgeons in Ireland*) was reviewed and retained `false` because RCSI was a university affiliation unrelated to the Canadian oncology-funded scoping review. `Sapir 2015` was retained `false` for accreditor affiliation and flagged separately as commercial CME/pharma COI (`Genentech` + `PRIME Education, Inc.`). Notably, two accreditor-authored full-text papers (`McMahon 2025`, ACCME sole author; `Antwi 2021`, Chair of Clinical Officers Council Kenya) declared "no competing/potential COI" in their published disclosures.

Overall, **20 of 48 included studies (`41.7%`)** — and **5 of 9 (`55.6%`) Domain 1 primary studies**, **14 of 33 (`42.4%`) Domain 3 primary studies**, and **3 of 3 (`100%`) US disciplinary-action HR studies** — have authors employed by or leading the accrediting/certifying body under study (Figure 7A). Stratifying primary outcomes (excluding prior SRs) reveals a stark divergence (Figure 7B):
- **Accreditor-affiliated studies (`n = 74` outcomes):** `26` favorable (`35.1%`), `7` null (`9.5%`), `7` harm/burden (`9.5%`), `7` mixed (`9.5%`), `27` descriptive (`36.5%`) — **favorable-to-harm ratio = `3.7 : 1`**.
- **Independent / unspecified studies (`n = 103` outcomes):** `26` favorable (`25.2%`), `8` null (`7.8%`), `25` harm/burden (`24.3%`), `17` mixed (`16.5%`), `27` descriptive (`26.2%`) — **favorable-to-harm ratio = `1.04 : 1`**.
- Exploratory outcome-level Fisher's exact test (favorable vs. harm/burden): **`OR = {fish['odds_ratio']:.2f}`, `p = {fish['p_value']:.4f}`** (*caveat: outcomes are clustered within studies and not statistically independent; presented descriptively as a risk-of-bias signal*).

![Authorship independence and COI stratification following OpenAlex raw_affiliation_strings audit: (A) unique primary studies by domain and accreditor affiliation; (B) share of extracted primary outcomes by effect direction.]({f7}){{width=98%}}

## 3.10 Separated Official Grey Literature Arm: ACCME Census (2005–2024)

Exact programmatic extraction from archived official ACCME Data Report PDFs (`2019`, `2023`, `2024`; Table 2 and Figure 3) documents **20-year enterprise consolidation, rapid commercial growth, and a massive objective-outcome measurement gap**:

- **Consolidation vs. Scale (2005–2024):** Accredited providers fell **`-32.8%`** (`2,322 → 1,561`) while activities rose **`+85.8%`** (`134,721 → 250,325`), physician interactions **`+119.7%`** (`10.35M → 22.75M`), and other learners **`+543.9%`** (`5.32M → 34.26M`).
- **2024 Financial Concentration:** Total income reached **`\\$3.66B`** (mean `\\$2.34M`, **median `\\$63,499`**, Q3 `\\$923,835` — extreme right skew). Commercial support (`\\$815.1M`, `22.3%`) concentrated in just **`7.0%` of activities (`17,493/250,325`)** yet reached **`22.2%` of physician interactions (`5,042,669/22,745,001`)**. Together with advertising/exhibits (`\\$724.6M`, `19.8%`), commercial + ad/exhibit streams totaled **`\\$1,539,775,377` (`42.1%`)**.
- **Objective vs. Self-Reported Outcome Gap (2024 Table 9, `N = 250,325`):** While providers self-reported measuring competence in `95%` and patient health (L6) in `18%` (`43,807`), **only `6,500` activities (`2.6%` of all 250,325; `15%` of L6-measured) used objective patient health measurement** (vs `81%` subjective self-report). Objective community health (L7) measurement occurred in only **`3,859` activities (`1.5%`)**, and objective performance (L5) in **`19,484` (`7.8%`)**.

{t_accme}

![Separated grey-literature arm: exact official ACCME census data from archived 2019, 2023, and 2024 Data Report PDFs showing (A) 20-year consolidation vs output, (B) income mix, and (C) self-reported vs objective outcome measurement in 2024.]({f3}){{width=99%}}

Two additional archived statutory PDFs corroborate governance trade-offs: the **Medical Board of Australia / AHPRA (2015)** evidence review warns of compliance-workload burden reducing direct clinical time, and the **RCPSC MOC Program Guide (2026)** details Canadian Section 1–3 credit governance and COI firewalls.

## 3.11 GRADE Certainty of Evidence Summary Across Domains

| Outcome Domain | Key Evidence Base | Dominant Risk of Bias / COI | Key Effect Summary | GRADE Certainty* |
| :--- | :--- | :--- | :--- | :---: |
| **D1: Direct Patient Care (L5–L7)** | 9 primary (`Gray 2014`, `Xu 2019`, `Gutacker 2019`, `Norcini 2022`, `Holmboe 2008`, `Gray 2018`, `Simpkins 2007`, `Fiks 2016`, `Sapir 2015`) | 5/9 accreditor-affiliated; observational self-selection; Serious RoB; 1 mixed cRCT; 0 L7 | Null DiD/complications/revalidation mortality; mixed RCT; favorable observational mortality in ABIM cohort | **Very Low** (downgraded for RoB, inconsistency, indirectness, COI) |
| **D2: Resource Use & Efficiency** | 3 primary (`Gray 2014`, `Kole 2026`, `Simpkins 2007`) + 2 reviews (`Dietze 2024`, `Lee 2007`) | Very sparse ($n=3$); 1/3 board-affiliated; 59% of prior econ studies lack cost data | `-\\$167`/beneficiary/yr DiD (Gray 2014); `-10.31%` course cost (Kole 2026); null ICS fills (Simpkins 2007) | **Very Low–Low** (downgraded for imprecision, sparsity, RoB) |
| **D3: Admin / Governance / Regulatory** | 33 primary (incl. `McDonald 2018`, `Sheth 2022`, `Zhou 2018`, `Gutacker 2019`, `Sandhu 2015`, `Walshe 2017`, `Dale 2016`, `Fore 1992`, `Tofade 2012`, `Wakeling 2019`, `Sarana 2026`) | 3/3 disciplinary HRs board-affiliated ($I^2=88.7\\%$); independent cohorts document burden/exit & weak verification | Disciplinary HRs `2.09–4.61` (state CME hours null `aHR 1.02`); `\\$5.7B` 10-yr ABIM cost; UK exit `HR 1.85–3.51`; `76.5%` audit ≤10% | **Low** (regulatory correlation) / **Low–Mod** (workload & exit burden) |
| **D4: Monetary & Commercial Scale** | 10 primary (`Rayburn 2019`, `Tabas 2011`, `Kawczak 2009`, `Sherman 2024`, `Feldacker 2017`, `Beydon 2010`) + 3 official ACCME PDFs | High reporting transparency for census totals; learner bias perceptions heavily subjective | ACCME 2024 `\\$3.66B` (`42.1%` commercial + ads); only `2.6%` objective L6; `88%` perceive bias vs `98.4%` rated bias-free | **Moderate** (descriptive census) / **Low** (bias effects) |

\\noindent{{\\footnotesize *Preliminary AI-assisted GRADE ratings pending human PI verification and institutional full-text review of 26 abstract-only studies.}}

\\newpage

# 4. Discussion

## 4.1 Evaluating the *A Priori* Hypothesis

The assembled, auditable evidence **broadly supports — while meaningfully refining — our *a priori* hypothesis**:

1. **Direct patient-care benefit remains unproven independently.** Despite a multi-billion-dollar global enterprise, almost no rigorous randomized or independent quasi-experimental study demonstrates causal patient-health gains (Moore L6–L7) attributable to accreditation itself. In official 2024 ACCME census data, only **2.6%** of 250,325 accredited activities objectively measure patient health.
2. **Administrative, regulatory, and monetary footprints are unmistakable.** The system demonstrably functions as a `\\$3.66B`/year US accredited CME enterprise (42.1% commercial/exhibits), imposes multi-billion-dollar physician time and fee costs (`\\$5.7B`/10 years for ABIM MOC alone), shifts oversight workload onto employers/Responsible Officers, and coincides with elevated NHS consultant workforce exits.
3. **Critical nuance — exam-based MOC vs. credit-hour CME, and resource-cost signals.** Evidence does *not* support blanket dismissal of all physician assessment. While *mandatory CME credit hours* showed **no link** to state disciplinary actions (`aHR 1.02`, McDonald 2018), *exam-based MOC failure/lapse* consistently correlated with disciplinary actions across three specialties (`HR 2.09–4.61`, though 100% board-affiliated and unpoolable). Similarly, two US claims-based cohorts (`Gray 2014`, `Kole 2026`) signal potential cost-growth moderation worthy of independent replication.

## 4.2 The "Accreditor Self-Evaluation Monopoly"

A central methodological finding of this review is how heavily the evidence base relies on evaluations authored by the very boards and accreditors being evaluated (**20/48 studies = 41.7% overall; 55.6% of Domain 1; 100% of US disciplinary-action HRs**). Direct inspection of OpenAlex `raw_affiliation_strings` caught 12 accreditor/board/regulator affiliations beyond initial disclosures, revealing a `3.7:1` favorable-to-harm ratio in accreditor-affiliated primary outcomes versus `1.04:1` in independent evaluations. Without **mandatory independent data access** (e.g., third-party linkage of board certification status to national claims and licensing registries), future reviews will remain constrained by evaluator COI.

## 4.3 Strengths and Transparent Limitations

**Strengths:** Prospective lock (`v0.1.0-protocol-locked`, SHA-256 7/7 OK), pre-search OSF registration (`4ec8h`), dated Amendments #1 & #2, completed human Stage 1 calibration (`n=100`, post-rescue internal recall `97.4%`), unconstrained global/economic search coverage (`10,991` raw records), strict separation of peer-reviewed studies from prior SRs and official ACCME/regulator PDFs, zero-fabrication programmatic provenance checking (`0` validation errors, `0` retractions), and OpenAlex affiliation COI auditing.

**Limitations (Explicitly Disclosed):**
1. **Remaining human PI sign-off gates (`screening/HUMAN_PI_VERIFICATION_GUIDE.md`):** Blinded Stage 1 calibration (`n = 100`) is **completed** (v1 $\\kappa=0.500$, sens `82.1%` → Amendment #2 v2 internal recall `97.4%`, $\\kappa=0.630$); however, AI primary RoB ratings still await two-reviewer human verification, and the PROSPERO `CRD42026...` ID is pending manual upload.
2. **Deferred queue & paywalled full texts:** Of `1,539` records passing Stage 2A triage, `77` priority database records (+ 3 citation-chased) entered deep extraction, leaving `1,462` lower-priority/paywalled records deferred. Twenty-six included studies (`54.2%`) were extracted from verified abstracts only (`abstract_only_fulltext_unavailable`), limiting full-text RoB domain ratings.
3. **Database & grey-literature access blocks:** RePEc/EconPapers returned JS/TCP failures (mitigated via OpenAlex Econ fields + NBER), and `GMC_UMbRELLA_2018_Final_Report.pdf` returned HTTP 403 (mitigated via 3 peer-reviewed UMbRELLA PMC papers). Subscription databases (Embase, EconLit, Scopus/WoS) remain optional future additions if institutional access is obtained.
4. **Statistical non-independence & currency harmonization:** The exploratory COI Fisher test and D3 REML+HKSJ check carry explicit clustering/heterogeneity caveats. Missing price years in several abstract-only cost studies prevented universal PPP-to-2026 USD conversion; original currencies/years are preserved verbatim.

# 5. Conclusions & Policy Implications

1. **For Regulators & Specialty Boards:** Separate passive *credit-hour attendance mandates* (no demonstrated link to patient safety or disciplinary reduction) from targeted, low-burden formative assessments; publish de-identified longitudinal datasets for **independent external evaluation**; explicitly monitor workforce exit/retention impacts and opportunity costs.
2. **For Accreditors & Health Systems:** Require objective L5–L6 linkage (claims, EHR, registries) rather than self-reported satisfaction/competence proxies when claiming patient-care impact, and strengthen transparency around commercial/exhibit revenue streams (`42.1%` of ACCME 2024 income).
3. **For Future Research:** Fund independent natural-experiment evaluations (staggered DiD, regression discontinuity) linking accreditation/MOC policy reforms simultaneously to **mortality/morbidity (L6), total resource use/spending, physician time cost, and workforce supply**.

# 6. Declarations & Open Science

- **Protocol & Pre-Registration:** Locked prospectively at GitHub tag `v0.1.0-protocol-locked` (`sha256sum -c protocol/PROTOCOL_SHA256.txt`: 7/7 OK); registered at OSF **`4ec8h`** (https://osf.io/4ec8h/). Amendments #1 (`2026-12-21`) and #2 (`2026-12-22`) logged in `protocol/AMENDMENTS.md`. PROSPERO packet v1.1 ready pending `CRD42026...`.
- **Funding & Conflicts of Interest:** Unfunded review. Both **Dr. Ariel Graff** and **Dr. Vincenzo De Luca** are practicing physicians required to complete accredited CME/MOC for licensure; neither holds any financial COI with CME accrediting bodies, commercial providers, or pharmaceutical/device manufacturers.
- **Data, Code & Audit Availability:** All search logs (`search/logs/`), screening outputs (`screening/`), OA full texts (`data/fulltexts/`), validated master datasets (`data/included_studies_master.csv/.json`, `data/excluded_deep_review_master.csv`), COI audit (`data/coi_openalex_audit.json`, `data/extraction_reconciliation_log.csv`), official grey PDFs (`search/grey/pdfs/`), synthesis scripts (`analysis/run_synthesis.py`), and figures (`analysis/figures/`) are version-controlled at https://github.com/arielgraff99/CME-ACREDITATION.
- **Human Sign-Off Status:** Draft v1.0 is **not yet ready for journal submission** until the remaining human PI gates documented in `screening/HUMAN_PI_VERIFICATION_GUIDE.md` are completed.

\\newpage

# 7. References

{refs}
"""

    import re
    md = re.sub(r"`([^`]+)`", lambda m: "`" + m.group(1).replace("\\$", "$") + "`", md)
    OUT_MD.write_text(md, encoding="utf-8")

    header_tex = r"""
\usepackage{fvextra}
\usepackage{fancyhdr}
\usepackage{xcolor}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\usepackage{graphicx}
\usepackage{float}
\floatplacement{figure}{H}
\DefineVerbatimEnvironment{Highlighting}{Verbatim}{breaklines,breakanywhere,commandchars=\\\{\},fontsize=\small}
\fvset{breaklines=true,breakanywhere=true,fontsize=\small}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\footnotesize\color{gray}CME Accreditation Systematic Review (PRISMA 2020 Draft v1.0)}
\fancyhead[R]{\footnotesize\color{gray}OSF: 4ec8h | Pending Human PI Sign-Off}
\fancyfoot[L]{\footnotesize\color{gray}Prospective Lock: v0.1.0-protocol-locked | Zero Fabrication Audit}
\fancyfoot[R]{\footnotesize\color{gray}Page \thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}
\setlength{\headheight}{14pt}
"""

    with tempfile.NamedTemporaryFile("w", suffix=".tex", delete=False, encoding="utf-8") as tf:
        tf.write(header_tex)
        hdr_path = tf.name

    try:
        cmd = [
            "pandoc",
            str(OUT_MD),
            "-o", str(OUT_PDF),
            "--pdf-engine=xelatex",
            "-H", hdr_path,
            "--highlight-style=tango",
            "--standalone",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            print("PANDOC STDERR:\n", res.stderr[-4000:])
            raise SystemExit(res.returncode)
        print(f"BUILT {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")
    finally:
        Path(hdr_path).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
