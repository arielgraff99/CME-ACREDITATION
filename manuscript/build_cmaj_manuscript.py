#!/usr/bin/env python3
"""Build the restructured CMAJ-format systematic review manuscript (v2.0).

Target per CME_Build_Spec_2026-12-28.md:
- ~4,800 words main body, <=300-word structured abstract
- 2 boxes, 3 tables, 1 main figure (300 DPI)
- Exposure taxonomy skeleton: E1 (Education), E2 (Credit), E3 (Credential/Privilege)
- Companion Supplements S1-S7 under manuscript/supplement/
- Zero unverified AI RoB/GRADE labels in Abstract, running head, or Table 1
- Clean Vancouver bibliography generated programmatically from verified JSON artifacts
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MS_DIR = REPO / "manuscript"

MASTER = json.loads((REPO / "data" / "included_studies_master.json").read_text(encoding="utf-8"))["records"]
MASTER_BY_ID = {r["study_id"]: r for r in MASTER}
METHOD_REFS = json.loads((MS_DIR / "method_refs_verified.json").read_text(encoding="utf-8"))

OUT_MD = MS_DIR / "manuscript.md"
OUT_PDF = MS_DIR / "CME_Accreditation_Systematic_Review_v2.0_CMAJ.pdf"
OUT_DOCX = MS_DIR / "CME_Accreditation_Systematic_Review_v2.0_CMAJ.docx"

GREY_REFS = {
    "ACCME2024": "Accreditation Council for Continuing Medical Education. *ACCME Data Report: Evolving Impact in a Shifting Landscape, 2024*. Chicago, IL: ACCME; 2025.",
    "ACCME2023": "Accreditation Council for Continuing Medical Education. *ACCME Data Report, 2023*. Chicago, IL: ACCME; 2024.",
    "ACCME2019": "Accreditation Council for Continuing Medical Education. *ACCME Data Report, 2019*. Chicago, IL: ACCME; 2020.",
    "AHPRA2015": "Medical Board of Australia, Australian Health Practitioner Regulation Agency. *Evidence and Options for Medical Revalidation in the Australian Context*. Melbourne: AHPRA; 2015.",
    "RCPSC2026": "Royal College of Physicians and Surgeons of Canada. *MOC Program Guide 2026 and National Standard for Accredited CPD*. Ottawa: RCPSC; 2026.",
}


def norm_author_vancouver(name: str) -> str:
    s = re.sub(r"\s+", " ", name.strip()).rstrip(".,")
    if not s:
        return "Unknown"
    if re.search(r"(Collège|College|Council|Board|Commission|Committee|Association|Society|Group|Organization|Organisation|Agency|Government|Institute|Office|\(Cfar\)|Shipman)", s, flags=re.I):
        return s.replace("(Cfar)", "(CFAR)")
    s = re.sub(r",\s+(MD|PhD|MPH|MSc|MS|MA|MBA|MEd|PharmD|JD|RPh|RN|FRCPC|FACS|FRSH|MMSc|MSCE|MHSc|FACEhp|CHCP|BCPS|CPCC|Dr)\.?$", "", s, flags=re.I)
    suffix = ""
    suf_m = re.search(r",?\s+(Jr|Sr|II|III|IV)\.?$", s)
    if suf_m:
        suffix = f" {suf_m.group(1)}"
        s = s[:suf_m.start()].strip().rstrip(",")
    if "," in s:
        last, rest = [x.strip() for x in s.split(",", 1)]
        inits = "".join(tok[0].upper() for tok in re.findall(r"[A-Za-z]+", rest)[:2])
        return f"{last} {inits}{suffix}".strip()
    parts = s.split()
    if len(parts) == 1:
        return f"{parts[0]}{suffix}"
    if re.fullmatch(r"[A-Z]{1,3}", parts[-1]) and len(parts) >= 2:
        return f"{' '.join(parts[:-1])} {parts[-1]}{suffix}"
    last = parts[-1]
    inits = "".join(tok[0].upper() for tok in parts[:-1][:2] if re.match(r"[A-Za-z]", tok))
    return f"{last} {inits}{suffix}".strip()


def fmt_authors(authors: list[str]) -> str:
    if not authors:
        return "Unknown."
    normed = [norm_author_vancouver(a) for a in authors]
    if len(normed) > 6:
        return ", ".join(normed[:6]) + ", et al."
    return ", ".join(normed) + "."


def fmt_journal(j: str) -> str:
    j_fix = {
        "BMJ open": "BMJ Open",
        "BMC medical education": "BMC Med Educ",
        "BMC family practice": "BMC Fam Pract",
        "BMC medicine": "BMC Med",
        "PloS one": "PLoS One",
        "Annals of internal medicine": "Ann Intern Med",
        "Annals of Internal Medicine": "Ann Intern Med",
        "Archives of internal medicine": "Arch Intern Med",
        "Archives of Internal Medicine": "Arch Intern Med",
        "Journal of Continuing Education in the Health Professions": "J Contin Educ Health Prof",
        "Academic Medicine": "Acad Med",
        "Academic radiology": "Acad Radiol",
        "American Journal of Ophthalmology": "Am J Ophthalmol",
        "American journal of medical quality : the official journal of the American College of Medical Quality": "Am J Med Qual",
        "Journal of General Internal Medicine": "J Gen Intern Med",
        "Journal of Pharmacy Practice": "J Pharm Pract",
        "Plastic & Reconstructive Surgery": "Plast Reconstr Surg",
        "Anesthesia & Analgesia": "Anesth Analg",
        "Annales Françaises d'Anesthésie et de Réanimation": "Ann Fr Anesth Reanim",
        "Acta medica Philippina": "Acta Med Philipp",
        "Journal of the Royal Society of Medicine": "J R Soc Med",
        "Regulation & Governance": "Regul Gov",
        "Journal of foot and ankle research": "J Foot Ankle Res",
        "Journal of Medical Radiation Sciences": "J Med Radiat Sci",
        "Frontiers in medicine": "Front Med",
        "Journal of CME": "J CME",
        "Human resources for health": "Hum Resour Health",
        "Rheumatology and therapy": "Rheumatol Ther",
        "Canadian medical education journal": "Can Med Educ J",
        "Drug, healthcare and patient safety": "Drug Healthc Patient Saf",
        "Medicine and health care organization": "Med Health Care Organ",
        "PubMed": "Fam Med",
    }
    return j_fix.get(j or "", j or "n.p.")


def format_study_ref(sid: str) -> str:
    r = MASTER_BY_ID[sid]
    c = r["citation"]
    authors = fmt_authors(c.get("authors") or [])
    title = (c.get("title") or "").strip().rstrip(".").replace("--", ": ")
    title_end = "" if title.endswith(("?", "!")) else "."
    j = fmt_journal(c.get("journal_or_outlet") or "")
    yr = c.get("year") or ""
    bits = [f"{authors} {title}{title_end} *{j}* {yr}."]
    if c.get("doi"):
        doi = str(c["doi"]).replace("https://doi.org/", "")
        bits.append(f"doi:{doi}")
    if c.get("pmid"):
        bits.append(f"PMID:{c['pmid']}")
    if c.get("pmcid"):
        pmcid = str(c["pmcid"]).strip()
        if not pmcid.upper().startswith("PMC"):
            pmcid = f"PMC{pmcid}"
        bits.append(pmcid)
    return " ".join(bits)


def format_method_ref(key: str) -> str:
    if key in GREY_REFS:
        return GREY_REFS[key]
    m = METHOD_REFS[key]
    authors = fmt_authors(m.get("authors") or [])
    title = m["title"].strip().rstrip(".")
    title_end = "" if title.endswith(("?", "!")) else "."
    j = m["journal"].strip()
    yr = str(m["year"])
    vol = m.get("volume", "")
    iss = m.get("issue", "")
    pg = m.get("pages", "")
    loc = f"{yr}"
    if vol:
        loc += f";{vol}"
        if iss:
            loc += f"({iss})"
        if pg:
            loc += f":{pg}"
    elif pg:
        loc += f":{pg}"
    if "http" in j or ":" in j:
        j_clean = j if (yr and yr in j) else f"{j.rstrip('.')}; {yr}."
        out = f"{authors} {title}{title_end} {j_clean}"
    else:
        out = f"{authors} {title}{title_end} *{j}* {loc}."
    if m.get("doi"):
        out += f" doi:{m['doi']}"
    if m.get("pmid"):
        out += f" PMID:{m['pmid']}"
    if m.get("pmcid"):
        pmcid = str(m["pmcid"]).strip()
        if not pmcid.upper().startswith("PMC"):
            pmcid = f"PMC{pmcid}"
        out += f" {pmcid}"
    return out


class CiteManager:
    def __init__(self) -> None:
        self.order: list[str] = []
        self.num: dict[str, int] = {}

    def cite(self, *keys: str) -> str:
        nums = []
        for k in keys:
            if k not in self.num:
                self.order.append(k)
                self.num[k] = len(self.order)
            nums.append(self.num[k])
        nums_sorted = sorted(set(nums))
        ranges = []
        start = prev = nums_sorted[0]
        for n in nums_sorted[1:]:
            if n == prev + 1:
                prev = n
            else:
                ranges.append(f"{start}–{prev}" if prev - start >= 2 else (f"{start},{prev}" if prev == start + 1 else str(start)))
                start = prev = n
        ranges.append(f"{start}–{prev}" if prev - start >= 2 else (f"{start},{prev}" if prev == start + 1 else str(start)))
        return "^" + ",".join(ranges) + "^"

    def render_bib(self) -> str:
        lines = []
        for idx, k in enumerate(self.order, 1):
            txt = format_study_ref(k) if k in MASTER_BY_ID else format_method_ref(k)
            lines.append(f"{idx}. {txt}")
        return "\n".join(lines)


def main() -> None:
    cm = CiteManager()
    c = cm.cite

    intro = f"""# 1. Introduction

## 1.1 The compulsory purchase

Every licensed physician in Canada must accumulate accredited continuing professional development (CPD) credits to keep a licence to practise{c("OntarioOReg346_11", "RCPSC2026")}. Specialists certified by the Royal College of Physicians and Surgeons of Canada (RCPSC) must earn 400 Maintenance of Certification (MOC) credits every 5 years (minimum 40 credits annually), and family physicians must earn 250 Mainpro+ credits over 5 years (minimum 25 annually){c("RCPSC2026", "CPSORenewal2026")}. Across the United States, state medical boards impose 20 to 50 hours of mandatory continuing medical education (CME) per year, while specialty boards tie ongoing certification to periodic assessments and fees{c("Fore_1992_REC02995", "McDonald_2018_REC03574", "Sandhu_2015_REC03076")}. Physicians pay for this mandate in two currencies: direct fees paid to accreditors, boards, and course providers, and clinical hours drawn partly from publicly funded health care capacity. In the United States alone, accredited CME providers reported \\$3.66 billion in 2024 income{c("ACCME2024")}, and modelled 10-year compliance and physician time costs for one specialty board programme reached \\$5.68 billion{c("Sandhu_2015_REC03076")}.

## 1.2 A claim that has never been valued

Regulators and accrediting bodies justify mandatory accreditation as a public-protection guarantee that keeps clinicians current and improves patient care{c("McMahon_2025_JCME", "RCPSC2026")}. Yet the clinical payout of that guarantee has never been priced. A compulsory purchase operates at national scale without an empirical valuation of patient benefit. Two features of the literature explain why this gap endures. First, continuing education research overwhelmingly measures delivery rather than clinical effect: who attended, whether they liked the course, and how confident they felt afterwards{c("Moore2009", "ACCME2024")}. Second, prior syntheses have grouped voluntary learning, counted credit hours, and high-stakes specialty credentials into one umbrella exposure{c("Donen1998", "Sharp2002", "Price2018")}. Because these three exposures act through different legal and behavioural pathways, conflating them conceals the compulsion effect, which is the only lever a medical regulator can switch on or off.

## 1.3 Objectives

This systematic review evaluates the empirical evidence on accredited CME, CPD, MOC, and medical revalidation without conflating distinct regulatory exposures. Specifically, we aimed to:

- Map what the peer-reviewed literature and official accreditor censuses publish and measure, translating educational outcome frameworks into plain clinical language.
- Separate all included studies into three distinct causal exposures: voluntary or targeted education (E1), mandatory credit-hour accumulation (E2), and exam-based credentials or statutory revalidation gates (E3).
- Audit evaluator independence across the evidence base through dual affiliation verification, and weigh the known financial and time premium of accreditation against its measured clinical payout.
- Specify the feasible causal study designs and interim regulatory reforms needed to settle whether mandatory accreditation improves patient care.
"""

    methods = f"""# 2. Methods

## 2.1 Search strategy, eligibility, and screening

We followed Preferred Reporting Items for Systematic Reviews and Meta-Analyses (PRISMA) 2020{c("PRISMA2020")} and Synthesis Without Meta-analysis (SWiM){c("SWiM2020")} guidance. On 21 December 2026, after locking our protocol, we ran 14 timestamped queries across six databases: PubMed/MEDLINE (4,617 hits across `pubmed_1a` [4,558] and `pubmed_1b` [59]), OpenAlex (6,132 hits across clinical, economics, finance, management, health policy, and National Bureau of Economic Research [NBER] streams), Europe PubMed Central (Europe PMC) open access (187), Education Resources Information Center (ERIC; 35), the International Network of Agencies for Health Technology Assessment (INAHTA) database (11), and ClinicalTrials.gov (9), totalling 10,991 raw records. Two programmatic RePEc/IDEAS queries returned zero records owing to timeouts and scripting blocks; OpenAlex economics fields and NBER mitigated that gap.

All 14 verbatim search strings, platforms, UTC timestamps, hit counts, and SHA-256 hashes appear in Supplement S2. Two search boundaries require disclosure. First, `pubmed_1a` and `ERIC` combined CME/CPD and accreditation terms with a four-domain outcome, economic, administrative, and conflict-of-interest (COI) block, whereas `pubmed_1b`, OpenAlex economics, Europe PMC, INAHTA, and ClinicalTrials.gov applied no outcome filter. Second, query strings used English MeSH and text terms, meaning database identification was English-indexed even though screening imposed no language restriction and captured records across more than 12 languages.

In a separated grey-literature arm, we catalogued eight official accreditor and regulator reports and extracted five full PDFs: Accreditation Council for Continuing Medical Education (ACCME) Data Reports for 2019{c("ACCME2019")}, 2023{c("ACCME2023")}, and 2024{c("ACCME2024")}; the Medical Board of Australia revalidation review (2015){c("AHPRA2015")}; and the RCPSC MOC Program Guide (2026){c("RCPSC2026")}. Because the UK General Medical Council (GMC) UMbRELLA (UK Medical Revalidation Evaluation Collaboration) final report returned HTTP 403, we retrieved three peer-reviewed UMbRELLA articles from PubMed Central via citation chasing{c("Gutacker_2019_BMCMed", "Walshe_2017_JRSM", "Tazzyman_2019_RegulGov")}.

Eligible studies reported empirical clinical, economic, administrative, regulatory, or financial data on accredited CME, CPD, MOC, or medical revalidation, unrestricted by region, profession, date, or translatable language. Deterministic deduplication removed 2,067 duplicates, leaving 8,924 unique records (6,810 with abstracts). Automated Stage 1 title-and-abstract screening ran blinded to author, journal, year, and funding. The principal investigator (AG) scored a seeded random sample of 100 blinded records (seed `20261221`). Version 1 achieved 75.0% agreement, Cohen's kappa 0.500 (95% confidence interval [CI] 0.33 to 0.67), and 82.1% sensitivity (7 false negatives of 39 eligible records). Under Amendment 2, version 2 added non-English equivalents (*DPC*, *FMC*, *Fortbildung*, *EMC*, *nascholing*), English synonyms, and licensure-renewal terms, rescuing 296 records (42 non-English) and lifting internal post-hoc calibration recall to 97.4% (38 of 39; kappa 0.630; overfitting caveat disclosed).

Deterministic Stage 2A triage stripped routine journal-CME credit footers and excluded 1,445 records lacking empirical data or limited to learner perceptions, leaving 1,539 eligible records across six priority strata: Stratum A (comparative clinical or regulatory studies), Stratum B (economic or cost analyses), Stratum C (administrative, enforcement, or commercial audits), Stratum D (prior reviews; 430 combined across Strata A to D), Stratum E (933 descriptive records), and a no-abstract queue (176 records). Seven bounded extraction batches deeply evaluated 80 priority records (77 database plus 3 citation-chased UMbRELLA papers), excluding 32 and including 48 studies. The remaining 1,462 Stage 2A-eligible records were deferred and are enumerated with record ID, database, year, stratum, and disposition in Supplement S3 (`data/deferred_queue_1462.csv`). Forty-five of 48 included studies (93.8%) were audited from full text (26 open-access and 19 institutional, including one French full text{c("Beydon_2010_REC04044")}); three unavailable studies (6.2%: Lee 2007{c("Lee_2007_REC03621")}, Fore 1992{c("Fore_1992_REC02995")}, Sarana 2026{c("Sarana_2026_REC04556")}) remain abstract-only.

## 2.2 The exposure taxonomy

Every included study was coded to the primary exposure that varied in its design (coding table and rationales in Supplement S4):

- **E1 (Education; n = 7: 5 primary, 2 prior reviews):** Targeted or voluntary accredited educational interventions or quality-improvement modules evaluated for practice or patient change (e.g., Simpkins{c("Simpkins_2007_REC06154")}, Fiks{c("Fiks_2016_REC08689")}).
- **E2 (Credit; n = 21: 16 primary, 1 accreditor overview, 4 prior reviews):** Mandatory credit-hour accumulation, portfolio tracking, licensure-renewal audits, or commercial governance of accredited credit activities (e.g., Fore{c("Fore_1992_REC02995")}, Rayburn{c("Rayburn_2019_REC00942")}, Tabas{c("Tabas_2011_REC00921")}).
- **E3 (Credential and privilege; n = 20 primary studies):** High-stakes exam-based MOC, specialty recertification, or statutory revalidation tied to certification, hospital privileges, or licence standing (e.g., Gray{c("Gray_2014_REC05352")}, Gutacker{c("Gutacker_2019_BMCMed")}, disciplinary cohorts{c("McDonald_2018_REC03574", "Sheth_2022_REC03236", "Zhou_2018_REC03115")}).

Dual-exposure studies received one primary and one secondary code: McDonald and colleagues{c("McDonald_2018_REC03574")} evaluated both an E3 MOC exam and an E2 state mandatory CME index, while Simpkins{c("Simpkins_2007_REC06154")} and Fiks{c("Fiks_2016_REC08689")} tested E1 modules inside E3 MOC programmes. Exposure coding was completed by one reviewer (AG); independent second-reviewer coding and kappa will accompany human risk-of-bias verification.

## 2.3 Outcome classification

We mapped all 182 extracted outcomes from the 42 non-review empirical studies (41 primary plus 1 accreditor overview; 6 prior reviews separated) onto Moore's seven-level hierarchy (Levels 1 to 7 [L1–L7]){c("Moore2009")} in plain language: attendance and satisfaction (L1–L2), what doctors say they know or can do on a test (L3–L4), what doctors do in practice (L5), whether patients got better (L6), and whether a population got better (L7), plus an eighth category for system, regulatory, and financial metrics. The dominance of administrative metrics is an empirical finding about the field, not a flaw of individual studies.

## 2.4 Risk of bias, AI-use disclosure, affiliation audit, and synthesis rules

Deterministic Python scripts and large language model (LLM)-assisted workflows (Google Antigravity / Gemini, 21–28 December 2026) assisted deduplication, blinded Stage 1 screening (calibrated against AG), structured extraction, numeric traceability checks (zero schema errors; zero OpenAlex retractions), and provisional risk-of-bias scoring using design-matched tools (RoB 2, ROBINS-I, MMAT 2018, AMSTAR 2, CHEERS 2022/ECOBIAS, AACODS). Because independent two-reviewer human verification (AG and VDL) is not yet complete (0 of 48 studies signed off in `data/rob_two_reviewer_signoff.csv`), we removed provisional AI appraisal and GRADE certainty claims from the Abstract, running heads, and main tables, archiving all 48 provisional appraisals and a complete AI-use disclosure in Supplement S5.

A study was coded **accreditor-affiliated** if any author held current or recent employment, leadership, board or committee membership, paid stipend, or direct grant funding from an accreditor, specialty board, or statutory regulator evaluating its own programme, verified via OpenAlex `raw_affiliation_strings` (queried 21 December 2026) and full-text disclosures. Non-affiliated studies were separated into independent (commercial ties such as Sapir 2015{c("Sapir_2015_REC00202")} flagged separately) and unspecified.

Because no exposure-outcome group met our locked threshold for confirmatory meta-analysis (at least three independent comparable studies), we conducted a SWiM synthesis without confirmatory pooling. For the three US board-affiliated disciplinary cohorts (E3), exploratory restricted maximum likelihood (REML) pooling with Hartung–Knapp–Sidik–Jonkman (HKSJ) CIs{c("HK2001", "Rover2015_mKH")} and exact quasi-analytical Bayesian Normal–Normal Hierarchical Models across four proper heterogeneity priors{c("Rover2023_bayesmeta")} served strictly as sensitivity diagnostics (Supplement S6). Formal funnel plots were inapplicable without a ten-study independent pool; reporting bias was examined via affiliation stratification and abstract-versus-full-text discrepancy audits. We pre-specified the **study-level proportion-favourable comparison** (20,000-draw study permutation, corroborated by Mann–Whitney U) as our single primary cluster-aware affiliation test (weighting each study equally), reporting exchangeable generalised estimating equations (GEE) logistic regression and outcome-weighted cluster permutation (20,000 draws) as secondary sensitivity analyses (Supplement S6).

## 2.5 Protocol registration and deviations

The seven-file PRISMA-P protocol{c("PRISMAP2015")} was cryptographically locked before any database search (GitHub `v0.1.0-protocol-locked`, SHA-256 7/7 OK) and deposited on the Open Science Framework (OSF `4ec8h`, 21 December 2026, `11:05:09Z`). At drafting, OSF `4ec8h` remains embargoed until 1 June 2027 (public API HTTP 401); a public-safe metadata snapshot is archived in `protocol/osf_4ec8h_snapshot.json`, and the embargo will be lifted alongside PROSPERO upload prior to submission. Four dated amendments are logged in `protocol/AMENDMENTS.md` and mapped in Supplement S7: Amendment 1 (pre-search team, disclosures, two-reviewer risk-of-bias plan, outreach), Amendment 2 (Stage 1 v2 rescue), Amendment 3 (cluster-adjusted COI and Bayesian small-*k* sensitivity), and Amendment 4 (exposure taxonomy, non-confirmatory title, single primary COI test hierarchy, S2/S3 disclosure, removal of provisional AI risk-of-bias ratings from main text, and deletion of an invalid quality-adjusted life-year [QALY] revenue multiplication).
"""

    results = f"""# 3. Results

## 3.1 What the literature contains

Searches returned 10,991 raw records and 8,924 unique records after deduplication (PRISMA 2020 flow and checklist in Supplement S1). Blinded Stage 1 screening excluded 5,940 of 8,924 records (66.6%), showing what fills the indexed CME literature (Table 1): 3,320 of 5,940 Stage 1 exclusions (55.9%) were not continuing education for practising clinicians, 1,746 (29.4%) lacked any accreditation, licensure, or certification link, and 874 (14.7%) were opinion pieces without data. Among 2,984 records reaching Stage 2A triage, 1,445 were excluded, including 1,043 (72.2%) with no empirical data, 220 (15.2%) routine journal-CME credit footers, and 135 (9.3%) limited to learner perceptions (L1–L4). These proportions show why continuing education appears prolific in databases while offering few empirical tests of accreditation.

**Table 1. Genre census of screened records and priority-sample disposition (`N = 8,924` unique records).**

| Screening Stage and Category | Records (n) | Share of Stage (%) | Disposition / Significance |
| :--- | ---: | ---: | :--- |
| **Stage 1 exclusions (blinded title/abstract)** | **5,940** | **66.6% of 8,924** | — |
| Not CME, CPD, MOC, or revalidation | 3,320 | 55.9% of 5,940 | Student, residency, or institutional accreditation noise |
| No accreditation, licence, or board link | 1,746 | 29.4% of 5,940 | Voluntary education unable to test accreditation |
| Opinion or commentary without data | 874 | 14.7% of 5,940 | Policy debate lacking empirical outcomes |
| **Stage 2A triage exclusions (from 2,984)** | **1,445** | **48.4% of 2,984** | — |
| No empirical outcome data | 1,043 | 72.2% of 1,445 | Programme descriptions and announcements |
| Boilerplate CME footer or non-accredited | 220 | 15.2% of 1,445 | Clinical articles carrying routine credit statements |
| Learner surrogates only (Moore L1–L4) | 135 | 9.3% of 1,445 | Attendance, satisfaction, or post-tests only |
| Wrong population, duplicate, or unextractable | 47 | 3.3% of 1,445 | Non-practitioner samples or residual duplicates |
| **Stage 2A eligible pool** | **1,539** | **17.2% of 8,924** | — |
| Deeply evaluated database (+3 citation-chased) | 77 (+3) | 5.0% of 1,539 | 48 included studies (45/48 full-text audited), 32 excluded |
| Deferred priority queue (Supplement S3 CSV) | 1,462 | 95.0% of 1,539 | 919 Stratum E, 176 no-abstract, 203 A, 83 C, 53 B, 28 D |

## 3.2 What has been measured

Across 42 non-review empirical studies (41 primary plus 1 accreditor overview; 45 of 48 total studies full-text audited), we extracted 182 outcomes (Figure 1A). Nearly three-quarters (132 of 182, 72.5%) measured administrative, regulatory, or financial metrics such as credit compliance, disciplinary filings, physician time cost, workforce exits, or provider revenue. Twenty-eight (15.4%) measured what clinicians do in practice (Moore L5). Only 15 of 182 (8.2%) measured whether patients got better (L6), and 0 of 182 measured whether a population got better (L7). Seven secondary outcomes (3.8%) captured attendance or bias perceptions inside studies also reporting clinical or financial endpoints.

Six separated prior reviews confirmed identical truncation. In pharmacy continuing education and CPD, only 3 of 359 studies (0.8%) measured patient or system outcomes (all uncontrolled) and zero tested introducing or repealing a mandate (AlKhuja{c("AlKhuja_2026_REC00325")}); in statutory pharmacy reviews, 21 of 24 studies (87.5%) described mandatory CPD systems, with outcomes concentrated in awareness (22 of 24) and perceived benefits (18 of 24) rather than patient health (Ballaram{c("Ballaram_2024_BMCMedEduc")}). In CME economics, 27 of 32 papers (84%) tracked only educational delivery costs and 19 of 32 (59%) mentioned costs without supporting data (Dietze{c("Dietze_2024_REC00245")}). Reviews of low- and middle-income country regulatory systems (Vuguziga{c("Vuguziga_2026_DHPS")}), virtual CME (Cheng{c("Cheng_2023_CMEJ")}), and AI ethics training (Mwaka{c("Mwaka_2026_BMJOpen")}) likewise found zero patient-health evaluations of mandates.

![What continuing medical education research and US accredited providers measure. (A) Distribution of 182 outcomes extracted from 42 non-review empirical studies (6 prior reviews separated), translated into plain clinical language. (B) Official 2024 Accreditation Council for Continuing Medical Education (ACCME) census of 250,325 US accredited activities comparing self-reported competence and patient-health claims against objectively verified performance, patient-health, and community-health measurement.](/home/antigravity/arielgraff99/CME-ACREDITATION/analysis/figures/fig1_cmaj_measurement_gap.pdf){{width=99%}}

## 3.3 What the estimates say, by exposure

Sorting the 48 studies by the exposure that varied resolves apparent contradictions across the literature (study-level table in Supplement S4).

**E1 (Education; 7 studies: 5 primary, 2 prior reviews).** External Cochrane synthesis of 215 randomised trials (>28,000 health professionals; Forsetlund and colleagues{c("Forsetlund2021")}) shows voluntary educational meetings modestly improve practice compliance (adjusted risk difference 6.79%, 95% CI 6.62% to 6.97%; median 4.00%, interquartile range [IQR] 0.29% to 13.00%; 2009 edition median 6.0%) with near-zero median patient-health change (median 0.10%, IQR 0.00% to 4.00%). Those trials compare workshops against no workshop, not accreditation against non-accreditation.

Inside our corpus, the sole cluster-randomised trial (Simpkins{c("Simpkins_2007_REC06154")}; 16 practices, 40 internists, 741 patients; American Board of Internal Medicine [ABIM] Foundation and National Institutes of Health [NIH] co-funded) suffered 26% (5 of 19) improvement-plan completion, null primary inhaled corticosteroid fills (adjusted odds ratio [aOR] 1.00, 95% CI 0.64 to 1.56), lower asthma action-plan receipt (aOR 0.67, 0.48 to 0.93), higher trigger discussion (aOR 1.62, 1.08 to 2.42), and a null adjusted symptom score (+0.03, *p* = 0.09). Fiks and colleagues{c("Fiks_2016_REC08689")} (independent controlled before-after study across 10 practices) reported three positive human papillomavirus (HPV) vaccination-opportunity gains (+0.7 to +5.8 percentage points) alongside three null endpoints omitted from the abstract. A Genentech-funded uncontrolled chart audit (Sapir{c("Sapir_2015_REC00202")}) reported pre-post documentation gains. Two E1 operational studies documented course dissemination costs (\\$5,490 large vs \\$1,750 small; Brimmer{c("Brimmer_2009_REC00216")}) and French simulation centres where 10 of 18 (55.6%) used manufacturer loans and 4 of 18 (22.2%) reported commercial pressure (Beydon{c("Beydon_2010_REC04044")}, correcting the abstract's "more than one-third" phrasing).

**E2 (Credit; 21 studies: 16 primary, 1 overview, 4 prior reviews).** Only one study evaluated mandatory credit hours against an objective regulatory endpoint: McDonald and colleagues{c("McDonald_2018_REC03574")} tested a standardised Federation of State Medical Boards mandatory CME Z-score index across US states and found a precise null association with disciplinary actions (full-text Table 2: adjusted hazard ratio [aHR] 1.02, 95% CI 0.94 to 1.09, correcting an abstract misprint of 0.94 to 1.16). Across 16 empirical E2 audits, enforcement was thin: 14 of 22 US state boards (63.6%) accepted self-attestation alone and 13 of 17 auditing boards (76.5%) audited 10% or fewer licensees (Fore{c("Fore_1992_REC02995")}); only 10 of 30 randomly audited North Carolina pharmacists submitted CPD portfolios (Tofade{c("Tofade_2012_REC02925")}); and CME content peer review showed poor reliability (kappa 0.115, Quigg{c("Quigg_2009_REC00024")}) unless raters were predominantly ACCME surveyors (intraclass correlation 0.903, Barnes{c("Barnes_2007_REC00017")}).

International E2 audits documented certificate-buying in Georgia{c("Ruadze_2021_BMJOpen")}, portfolio gaming in New Zealand{c("Carroll_2021_REC00071")}, licence-renewal motivation in the United Arab Emirates (49.6%, *n* = 276){c("AlEssa_2026_REC00047")}, unpaid leave barriers in Australia (595 of 1,018, 58.5%){c("Morgan_2023_JMedRadiatSci")}, donor per-diem disputes in sub-Saharan Africa{c("Feldacker_2017_REC00159")}, and descriptive credit audits in China, the Philippines, and five middle-income nations{c("Liu_2024_FrontMed", "PeYan_2026_ActaMedPhilipp", "Antwi_2021_HRH")}. On commercial funding, US medical-school CME averaged \\$1.0 million median annual income (39% commercial support, 13% exhibits; Rayburn{c("Rayburn_2019_REC00942")}). While 98.4% of Cleveland Clinic attendees (mean across 346 activities; 95,429 participants) rated sessions bias-free under an asymmetric single-source firewall (Kawczak{c("Kawczak_2009_REC00981")}), 82% of clinicians surveyed by Tabas and colleagues{c("Tabas_2011_REC00921")} (512 of 627; correcting the abstract's 88% coffee-cost error) perceived moderate or large bias from single-company funding. Yet only 15.9% (107 of 675) wanted commercial support eliminated (aOR 2.43 for fee increases instead), and only 58.6% of 2,951 Chinese physicians agreed commercially funded CME could remain bias-free (Sherman{c("Sherman_2024_REC02879")}).

**E3 (Credential and privilege; 20 primary studies).** The strongest quasi-experimental evaluations found no benefit on hard patient outcomes. Imposing mandatory ABIM MOC in a difference-in-differences (DiD) cohort of 1,930 internists and 154,045 Medicare beneficiaries (Gray{c("Gray_2014_REC05352")}; ABIM-funded) had no effect on ambulatory care-sensitive hospitalisations (0.1 per 1,000, 95% CI −1.7 to 1.9, *p* = 0.92), all-cause hospitalisations (−0.5, −3.8 to 2.8), or emergency visits (−3.2, −6.8 to 0.3), while reporting lower annual Medicare spending growth (−\\$167.0 per beneficiary, −\\$270.5 to −\\$63.5, 2013 USD). Surgical MOC showed no link to high-complication outliers (odds ratio [OR] 1.23, 0.92 to 1.64; 14,598 surgeons; Xu{c("Xu_2019_REC08623")}), whereas initial board certification did (OR 0.79, 0.66 to 0.94). Independently, UK GMC revalidation showed no significant 30-day patient mortality difference among 19,334 English National Health Service (NHS) consultants (Gutacker{c("Gutacker_2019_BMCMed")}), alongside elevated consultant exit hazards awaiting revalidation (hazard ratio [HR] 2.33, 2.12 to 2.57), after deferral (HR 3.51, 2.71 to 4.55), and after positive recommendations (HR 1.85, 1.65 to 2.06).

Four board-affiliated observational cohorts reported favourable clinical or cost associations vulnerable to severe confounding: Norcini{c("Norcini_2022_BMJOpen")} (heart failure mortality aOR 0.777, myocardial infarction null at 0.853), Holmboe{c("Holmboe_2008_REC05894")} and Gray 2018{c("Gray_2018_REC08674")} (small process gains with lower-bound E-values, the minimum unmeasured confounding needed to explain away an association, of 1.05 to 1.12), and Kole and Heuer{c("Kole_2026_REC08203")} (−10.31% lower radiation cost per course alongside extreme era confounding: 94.8% [841 of 887] of non-MOC vs 2.3% [86 of 3,707] of MOC clinicians held pre-1995 lifetime certificates; adjusted per-physician cost null at −4.9%, *p* = 0.070).

Three 100%-board-affiliated US cohorts linked MOC non-completion to state disciplinary actions: McDonald{c("McDonald_2018_REC03574")} (ABIM; aHR 2.09, 1.83 to 2.39), Sheth{c("Sheth_2022_REC03236")} (American Board of Ophthalmology [ABO]; HR 2.34, 1.73 to 3.18, sex-adjusted only), and Zhou{c("Zhou_2018_REC03115")} (American Board of Anesthesiology [ABA]; aHR 4.61, 3.27 to 6.51; cohort-level time-limited MOC introduction null at aHR 1.15, 0.95 to 1.39). Full-text tables in Zhou revealed that 456 of 588 non-completers (78%) missed multiple requirements, whereas isolated cognitive exam failure did not predict sanctions (1 of 48 [2.1%]; HR 0.19, 0.02 to 1.60, *p* = 0.13). In exploratory sensitivity pooling (non-confirmatory owing to board authorship, divergent exposures, and *I*² = 88.7%, measuring between-study heterogeneity), REML with HKSJ yielded HR 2.78 (exact random-effects scaling factor $q_{{\\text{{HKSJ}}}} = 1.021$, *df* = 2, 95% CI 0.97 to 7.93; Higgins *df* = 1 prediction interval [plausible effect range for a new board] 0.008 to 1,011.6; *df* = 2 interval 0.38 to 20.3; Supplement S6). Exact Bayesian hierarchical models across four proper priors gave median HRs of 2.73 to 2.74, with every 95% prediction interval crossing 1.0 (0.80 to 9.55 under Half-Normal[0.5]; omitting Zhou halved tau from 0.423 to 0.180).

Independent E3 studies documented \\$5.68 billion in 10-year ABIM MOC costs (90% physician time; break-even \\$2,692/physician-year; Sandhu{c("Sandhu_2015_REC03076")}), general practitioner (GP) exit intentions citing revalidation (28.6% of 488 GPs intending to leave within 5 years; Dale{c("Dale_2016_BMCFamPract")}), 5.1 hours/week Responsible Officer burden (Walshe{c("Walshe_2017_JRSM")}), locum gaps (Tazzyman{c("Tazzyman_2019_RegulGov")}), thin Scottish reflection portfolios (Wakeling{c("Wakeling_2019_REC03998")}), and descriptive US, Canadian, and Russian audits{c("Lee_2007_REC03621", "Kempen_2014_REC00985", "Gosain_2011_REC01028", "Runacres_2024_REC03422", "Sarana_2026_REC04556")}.

Apparent disagreements across the literature therefore reflect **gate confusion**, not dispute over whether clinicians learn: workshops (E1) produce modest practice gains, mandatory credit hours (E2) yield a precise null on sanctions, and multi-part credentials (E3) show observational signalling correlations alongside workforce exits and multi-billion-dollar time costs.

## 3.4 Who produces the evidence

Dual OpenAlex and full-text auditing confirmed accreditor or specialty-board affiliation in 22 of 48 studies (45.8%), uncovering 14 ties beyond initial extraction (including Simpkins 2007 and Kole 2026, invisible to OpenAlex). Four accreditor-authored papers declared no competing interests{c("McMahon_2025_JCME", "Antwi_2021_HRH", "Rayburn_2019_REC00942", "Beydon_2010_REC04044")}. Affiliation concentrated sharply in E3 credential studies (13 of 20, 65.0%), including 20 of 20 authors across the three US disciplinary cohorts, 6 of 9 patient-care primary studies, and 3 of 3 cost primary studies (Table 2).

Across 182 non-review outcomes, affiliated studies reported 29 favourable versus 8 unfavourable outcomes (3.63:1), whereas independent or unspecified studies reported 22 favourable versus 24 unfavourable outcomes (0.92:1). Exposure stratification isolates the engine of this gap: inside **E3 credential studies**, affiliated authors reported **27 favourable outcomes to 1 unfavourable**, while independent studies reported **3 favourable to 14 unfavourable** (Table 2). Across 29 study clusters (14 accreditor-affiliated and 15 independent or unspecified) contributing 83 binary outcomes (intracluster correlation alpha 0.859), our single pre-specified primary study-level analysis confirmed higher favourable proportions among affiliated studies (70.2% vs 32.9%; difference +37.4 percentage points, bootstrap 95% CI +5.0 to +68.0; study permutation *p* = 0.035; Mann–Whitney *p* = 0.034). Secondary sensitivity analyses agreed under exchangeable GEE (OR 4.68, 95% CI 1.11 to 19.83, *p* = 0.036) but crossed unity under the conservative outcome-weighted cluster permutation (*p* = 0.125; cluster-bootstrap OR 0.78 to 36.64; Supplement S6). We report this divergence as a structurally concentrated risk-of-bias signal rather than definitive proof of bias.

**Table 2. Accreditor affiliation and outcome direction stratified by causal exposure (`N = 48` studies; `182` non-review empirical outcomes).**

| Primary Exposure Category | Total Studies (Non-Review) | Accreditor-Affiliated, n/N (%) | Affiliated Outcomes (Favourable : Unfavourable)* | Independent / Unspecified (Favourable : Unfavourable)* |
| :--- | :---: | :---: | :---: | :---: |
| **E1: Education** (voluntary/targeted learning) | 7 (5) | 2 / 7 (28.6%) | 1 : 1 | 15 : 0† |
| **E2: Credit** (mandatory hours, audits, market) | 21 (17) | 7 / 21 (33.3%) | 1 : 6 | 4 : 10 |
| **E3: Credential and privilege** (MOC, revalidation) | 20 (20) | 13 / 20 (65.0%) | **27 : 1** | **3 : 14** |
| **All exposures combined** | **48 (42)** | **22 / 48 (45.8%)** | **29 : 8 (3.63 : 1)** | **22 : 24 (0.92 : 1)** |

*Excludes null (19), mixed/unclear (24), and descriptive financial/volume metrics (56) among 182 non-review outcomes; 6 prior reviews separated. Primary cluster-aware test across 29 study clusters (14 affiliated vs 15 independent/unspecified): study-level mean favourable share 70.2% vs 32.9% (+37.4 percentage points, permutation p = 0.035; Mann–Whitney p = 0.034). Secondary sensitivity analyses: exchangeable GEE OR 4.68 (p = 0.036); conservative outcome-weighted cluster permutation p = 0.125 (Supplement S6). Thematic domains overlap across studies (e.g., Gray 2014 reports both clinical and cost outcomes). †Includes Sapir 2015 (Genentech/commercial CME-provider authors; omitting Sapir raises the unadjusted affiliation OR from 3.95 to 6.69).*

## 3.5 The regulatory apparatus

Ontario's statutory delegation chain shows where credit enforcement operates and where clinical verification ends (Box 1). Provincial law delegates CPD standards to national colleges by reference and enforces enrolment through administrative licence suspension. In the United States, state medical boards write credit-hour rules into code while delegating provider accreditation to ACCME. Official ACCME Data Reports (2005–2024){c("ACCME2019", "ACCME2023", "ACCME2024")} show providers consolidated by 32.8% (2,322 to 1,561) while activities rose 85.8% (134,721 to 250,325), physician interactions grew 119.7% (10.35 million to 22.75 million), and 2024 income reached \\$3.66 billion (\\$1.54 billion [42.1%] from commercial support, advertising, and exhibits). Yet ACCME 2024 Table 9 confirms that while providers claimed to measure competence in 95% of activities and patient health in 17.5% (43,807 of 250,325 activities; rounded to 18% in ACCME summary text, 81% self-reported), only 19,484 (7.8%) measured clinical performance objectively, only **6,500 of 250,325 activities (2.6%)** measured patient health objectively, and 3,859 (1.5%) measured community health objectively (Figure 1B).

> **Box 1. The statutory delegation chain in Ontario and where verification stops**
>
> 1. **Provincial regulation:** Ontario Regulation 346/11 (s. 29) under the *Medicine Act, 1991* requires all College of Physicians and Surgeons of Ontario (CPSO) registrants to participate in a CPD programme with a self-assessment component{c("OntarioOReg346_11")}.
> 2. **Standards adopted by reference:** The regulation delegates standard-setting to three national bodies: the Royal College of Physicians and Surgeons of Canada (MOC), the College of Family Physicians of Canada (CFPC; Mainpro+), and the Medical Psychotherapy Association of Canada{c("OntarioOReg346_11", "RCPSC2026")}.
> 3. **Accredited providers and credit ledgers:** Accredited organisations deliver activities; physicians log credits into the tracking body's platform. **[Verification gap: neither the tracking body nor the regulator links logged credits to objective patient-health outcomes or provincial clinical registries.]**
> 4. **Administrative enforcement:** Physicians submit enrolment confirmation to CPSO at annual renewal; non-compliance triggers a 60-day notice of intention to suspend, followed by immediate administrative licence expiry, a permanent public-register notation, and circulation of suspended names to Ontario hospitals{c("CPSORenewal2026")}.
"""

    discussion = f"""# 4. Discussion

## 4.1 What has already been said, and the persistence finding

Across 48 included studies and 250,325 US accredited activities, mandatory continuing medical education imposes a multi-billion-dollar statutory purchase without an established patient-health benefit. Criticism of mandatory CME is nearly three decades old. In 1998 in this journal, Donen argued *"No to mandatory continuing medical education, yes to mandatory practice auditing"* because credit counting lacked evidence of clinical benefit{c("Donen1998")}. In 2002, Sharp and colleagues identified the *"missing link"* between board certification and clinical outcomes{c("Sharp2002")}. In 2014, Hayes and colleagues reported in *JAMA* no meaningful ambulatory quality differences between time-limited MOC and time-unlimited internal medicine certification{c("Hayes2014")}. In 2018, an American Board of Medical Specialties (ABMS)-authored narrative review by Price and colleagues{c("Price2018")} noted associations across 39 US studies without causal proof, and Forsetlund and colleagues' Cochrane reviews{c("Forsetlund2021")} established small median practice shifts (4.0%) and near-zero median patient-health change (0.1%) even for targeted workshops.

We concede that precedence and add three elements none of those reviews supplied: an exposure taxonomy separating education (E1), credit mandates (E2), and credential gates (E3); a dual affiliation audit exposing the 27:1 versus 3:14 split inside E3; and a separated audit of official financial and measurement censuses. Placed beside Donen's 1998 critique, these findings establish a **persistence finding**: the same absence of proven patient benefit has endured for 28 years while statutory mandates expanded and US accredited CME reached \\$3.66 billion. Whenever accreditation or MOC rules changed materially, politics, not patient-outcome data, was the trigger. UK revalidation was reshaped after the 2004 Shipman Inquiry Fifth Report{c("Shipman2004")}; in the United States, physician revolt produced 15 state anti-MOC statutes between 2016 and 2019 (6 full prohibitions across licensure, hospitals, and insurers; 9 partial){c("CTOLR2019")}, prompted ABIM's February 2015 suspension of Practice Assessment, Patient Voice, and Patient Safety (*"ABIM clearly got it wrong"*){c("ABIM2015")}, and led ABIM to eliminate its two-year MOC point rule in October 2024{c("ABIM2024")}. Requirements were imposed without outcome proof and repealed without outcome proof.

## 4.2 Why estimands diverge: two gates, two kinds of law

The split between E2 credit mandates (null aHR 1.02) and E3 credential cohorts (HRs 2.09 to 4.61) reflects two legal regimes. **Licensure (E2)** sits in public administrative law: colleges and state boards enforce universal floor rules subject to statutory appeal and freedom-of-information oversight. Because passive credit hours are easy to log and rarely audited{c("Fore_1992_REC02995")}, universal credit rules produce negligible behavioural separation. **Credentials and privileges (E3)** operate largely under private law: specialty-board bylaws, hospital credentials committees, and payer network contracts. Completing multi-part MOC demands institutional stability and administrative bandwidth; non-completion therefore signals broader practice vulnerability rather than cognitive failure, explaining why Zhou and colleagues{c("Zhou_2018_REC03115")} found multi-part non-completion predicted sanctions (aHR 4.61) while isolated exam failure did not (HR 0.19). That public-versus-private boundary also explains why US physicians had to enact state anti-MOC statutes to restrain private hospital and insurer credentialing rules{c("CTOLR2019")}.

## 4.3 Why the system survives without outcome proof

Six reinforcing mechanisms, inheriting an institutional template forged between 1904 and 1910 when private standard-setting fused with state licensure delegation, explain why mandatory accreditation endures despite null evidence. First, **statutory delegation** (Box 1) gives public regulators low-cost enforcement that preserves professional self-regulation. Second, **institutional risk transfer** renders demand inelastic to clinical data: hospitals and malpractice insurers require accredited certificates as auditable documentation of due diligence, buying legal defensibility rather than verified learning. Third, **commercial revenue and scale** anchor provider attachment: \\$1.54 billion (42.1%) of US ACCME income comes from commercial support, advertising, and exhibits{c("ACCME2024")}, a financing model the Institute of Medicine warned was misaligned with clinical improvement{c("IOM2010")}. Our corpus shows the mandate is jointly sustained by regulators, providers, and clinicians: in Tabas and colleagues{c("Tabas_2011_REC00921")}, 82% perceived commercial bias, yet only 15.9% wanted industry support eliminated because doing so would raise physician fees.

Three further mechanisms lock the architecture in place. Fourth, **subscription-product governance** makes MOC a recurring revenue stream responsive to political pressure rather than clinical trials{c("ABIM2015", "ABIM2024")}. Fifth, **measurement architecture forms a moat**: L1–L4 surveys are cheap and internal, whereas objective L5–L6 evaluation requires longitudinal linkage to registries controlled exclusively by the bodies being evaluated, making non-replicability structural. Sixth, **institutional isomorphism and international export** through mutual credit-recognition agreements linking the American Medical Association (AMA), European Accreditation Council for Continuing Medical Education (EACCME), and RCPSC{c("EUMobilityCME2024", "RCPSC2026")} spread credit-counting templates globally even where audit capacity is absent{c("Ruadze_2021_BMJOpen", "Antwi_2021_HRH")}.

This account makes a falsifiable prediction: jurisdictions with weaker statutory delegation or less commercial cross-subsidy should experience faster opt-out or thinner provider revenue. Plainly, our review supplies two of the four evidence pillars needed to test regulatory capture (concentrated evaluator authorship and commercial/fee scale) and does not supply causal data on provider profit margins or lobbying expenditures.

## 4.4 The premium and the payout

Table 3 juxtaposes verified financial and time inputs against the measured clinical payout. According to the Canadian Institute for Health Information (CIHI), Canada's more than 94,000 practising physicians (93,998 in 2021, growing 2.8% in 2024 and 3.7% in 2025; \\$40 billion CAD in 2024–25 clinical payments, averaging \\$429,000 gross per physician){c("CIHI_Physicians2026")} face statutory annual CPD minimums of 25 to 80 credits{c("RCPSC2026", "CPSORenewal2026")}. The RCPSC reported \\$83.7 million CAD in audited FY2025 revenue, including \\$44.3 million in fellowship dues and \\$3.0 million in MOC fees{c("RCPSC_AFS2025")}. In the United States, ACCME income totals \\$3.66 billion USD annually{c("ACCME2024")}, and 10-year ABIM MOC compliance costs \\$5.68 billion USD (requiring \\$2,692 per physician-year in downstream savings to break even){c("Sandhu_2015_REC03076")}. Against that documented premium, the patient-health payout remains unpriced: 15 of 182 study outcomes (8.2%), zero population outcomes, 2.6% objective measurement across 250,325 US activities, and null findings in the strongest quasi-experimental studies. The benefit-to-cost ratio is not proven small; it is **undefined**.

**Table 3. Verified system premium versus measured clinical payout of accredited CME, CPD, and MOC.**

| System Dimension | Verified Premium (Sourced Inputs Only) | Measured Patient-Health Payout |
| :--- | :--- | :--- |
| **Canadian physician time and volume** | 25–80 mandatory credits/yr (CFPC 250/5 yr; RCPSC 400/5 yr){c("RCPSC2026", "CPSORenewal2026")} across >94,000 physicians (CIHI 2021: 93,998; \\$40B CAD payments, \\$429k gross/physician in 2024–25){c("CIHI_Physicians2026")}* | **Unmeasured**: zero Canadian studies in corpus link mandatory CPD credits to patient-health outcomes |
| **Canadian specialist accreditor finances** | RCPSC audited FY2025 revenue: **\\$83.7M CAD** (\\$44.3M dues, \\$3.0M MOC fees, \\$17.9M exam fees, \\$5.8M assessment fees){c("RCPSC_AFS2025")}; no national CME provider census exists | **Unmeasured**: credit ledgers are not linked to provincial clinical outcome registries |
| **US accredited CME market** | ACCME 2024 census: **\\$3.66B USD/yr** across 1,561 providers and 250,325 activities (\\$1.54B [42.1%] commercial support, advertising, and exhibits){c("ACCME2024")} | **6,500 of 250,325 activities (2.6%)** objectively measure patient health; 3,859 (1.5%) measure community health{c("ACCME2024")} |
| **US specialty MOC and global evidence** | ABIM 10-yr model: **\\$5.68B USD** (\\$23,607/internist; 90% physician time [32.7M hours]; break-even \\$2,692/physician-yr){c("Sandhu_2015_REC03076")} | **15 of 182 outcomes (8.2%)** at patient health (0/182 population); null DiD hospitalisations, surgical complications, and UK mortality; exploratory E3 disciplinary pooling crosses unity (HKSJ 95% CI 0.97 to 7.93; Bayesian PI 0.80 to 9.55); **ratio undefined** |

*Illustrative time-value scenario (not an empirical estimate): valuing 25 to 50 displaced or non-billable hours/year across ~94,000 Canadian physicians (2.35 to 4.70 million hours/year) at \\$150 to \\$250 CAD/hour corresponds to \\$353 million to \\$1.18 billion CAD annually in physician opportunity time before direct fees. Aggregate QALY multiplications across ACCME revenue are omitted because provider income is not a count of physician-years.*

## 4.5 What would settle the question

A conventional trial randomising physicians to accredited CME versus no education is unfeasible: withdrawing mandatory credits risks licence suspension, patients cannot individually consent, guidelines and hospital quality initiatives contaminate arms rapidly, and blinding requires board-held registries. Even within-mandate trials struggle with uptake (Simpkins{c("Simpkins_2007_REC06154")}: 26% completion).

Four inexpensive quasi-experimental designs using existing linked administrative data can settle the question directly (Box 2). **Ontario via ICES** (formerly the Institute for Clinical Evaluative Sciences) offers the strongest laboratory globally: universal single-payer billings, hospitalisations, emergency visits, prescriptions, and mortality are already linked at the physician-patient level. Linking CPSO, RCPSC, and CFPC enrolment and credit categories to ICES panels under independent oversight would test E2 and E3 directly at a fraction of annual accreditation fees.

> **Box 2. Four ranked causal designs to settle mandatory accreditation (and two validity cautions)**
>
> 1. **Staggered difference-in-differences on state CME mandates, repeals, and US anti-MOC statutes (Fund first):** Estimate policy effects using Callaway–Sant'Anna group-time estimators{c("CallawaySantAnna2021")} to avoid two-way fixed-effects negative weighting. *Two validity cautions:* verify a non-trivial **first stage** (did the mandate alter clinician learning?), and apply the **wild cluster bootstrap** (Cameron–Gelbach–Miller{c("CameronGelbachMiller2008")}) whenever few jurisdictions switch policy.
> 2. **Target trial emulation on linked registries (Fund second):** Emulate MOC versus time-unlimited certification or longitudinal assessment in Ontario/ICES, US Medicare, or NHS Hospital Episode Statistics with explicit time-zero alignment, grace periods, and negative-control outcomes{c("HernanRobins2016")} to fix proxy time-zero and late-passer bias.
> 3. **Interrupted time series around discrete shocks:** Track monthly NHS consultant exits and mortality around 2012 UK revalidation, and US ambulatory care around ABIM's 2015 suspension and 2024 point elimination, paired with untreated specialty controls.
> 4. **Regression discontinuity at exam pass/fail or grandfathering cutoffs:** Exploit sharp MOC score thresholds or pre-1995 vs post-1995 lifetime-certificate cutoffs (which confounded Kole and Heuer{c("Kole_2026_REC08203")}) for local quasi-randomisation{c("Venkataramani2016_RD")}; currently blocked because boards withhold continuous exam scores.

## 4.6 Interim regulatory reforms and limitations

While independent evaluations are launched, a defensible regulator would adopt four reforms: attach **statutory sunset clauses** requiring independent renewal evaluation; shift credit rules toward **audited, practice-linked outcomes** rather than passive attendance; **publish provider-level measurement ledgers** showing which activities verify L5–L6 outcomes; and **separate the standard-setter from the ledger-keeper**, funding arm's-length evaluation and mandating escrow data access.

Seven limitations bound this review. First, confirmatory meta-analysis was withheld by protocol because exposures and designs were non-comparable. Second, our 48 included studies form a **priority sample** from 1,539 Stage 2A-eligible records, with 1,462 deferred records enumerated in Supplement S3, and initial Stage 1 screening sensitivity (82.1% prior to v2 rescue) left residual false-negative risk. Third, `pubmed_1a` and `ERIC` included a four-domain outcome, economic, and administrative filter, and database queries used English terms despite multilingual screening. Fourth, independent two-reviewer human sign-off on risk of bias and exposure coding remains pending (Supplement S5), so provisional AI certainty ratings were excluded from main-text claims; OSF `4ec8h` also remains embargoed pending PI release, and PROSPERO upload is pending. Fifth, RePEc timeouts, GMC UMbRELLA HTTP 403 blocks, and unsearched subscription databases (Embase, EconLit, Scopus, Web of Science) constrained retrieval. Sixth, three of 48 studies (6.2%) remain abstract-only. Seventh, no Canadian CME provider financial census exists.

# 5. Conclusion

Mandatory continuing medical education is a large compulsory purchase whose patient-health benefit has never been established. For passive credit-hour mandates, the sole standardised state-level test shows a precise null on disciplinary actions (aHR 1.02, 95% CI 0.94 to 1.09); for exam-based credentials and revalidation, the compulsion effect itself remains untested, heavily board-authored, and accompanied by workforce exits and multi-billion-dollar clinician time costs. Four inexpensive causal designs using existing linked registries such as Ontario/ICES can settle the question promptly. What stands in the way is not methodology, but independent access to the licensing and certification ledgers controlled by the bodies being evaluated.

# 6. Declarations

**Competing interests (up-front disclosure).** Both authors (AG and VDL) are practising physicians licensed in Ontario (College of Physicians and Surgeons of Ontario) and subject to mandatory accredited CPD/MOC requirements; we write transparently as regulated insiders examining our own regulatory system. Neither author has received funding from, held governance or paid roles in, or has any financial competing interest with any CME accreditor, specialty board, commercial education provider, or pharmaceutical or device manufacturer.

**Funding.** Unfunded; no specific grant from any public, commercial, or not-for-profit agency.

**Contributors.** AG conceived the review, locked the protocol, executed OSF registration, completed blinded Stage 1 calibration, retrieved institutional full texts, coded the exposure taxonomy, and drafted the manuscript; AG is guarantor. VDL joined pre-search under Amendment 1 for methodological oversight and independent verification of risk-of-bias and exposure coding (two-reviewer sign-off pending prior to journal submission).

**AI-use disclosure.** Automated Python scripts and LLM-assisted workflows (Google Antigravity / Gemini, 21–28 December 2026) supported database retrieval, deduplication, blinded Stage 1 screening (calibrated against AG), structured extraction, numeric traceability checks, and provisional risk-of-bias scoring. Because two-reviewer human risk-of-bias verification is not yet complete (0 of 48 signed off), provisional AI appraisals are confined to Supplement S5 and excluded from main-text certainty claims.

**Data availability.** Search logs, verbatim strings (Supplement S2), deduplication logs, Stage 1 calibration files, the 1,462-record deferred queue CSV (Supplement S3), exposure coding (Supplement S4), validated extractions (`data/included_studies_master.json`), reconciliation logs, Python analysis code (`analysis/`), and figures are publicly archived at https://github.com/arielgraff99/CME-ACREDITATION (`v0.1.0-protocol-locked`). Nineteen copyrighted institutional full texts cannot be redistributed; SHA-256 checksums are archived in `data/fulltexts/institutional_ft_manifest_20261224.json`. OSF `4ec8h` metadata snapshot is archived in `protocol/osf_4ec8h_snapshot.json` pending embargo lift.

**Online Supplementary Material.** S1: PRISMA 2020 & SWiM Checklists (`manuscript/supplement/S1_PRISMA_SWIM_CHECKLISTS.md`). S2: Verbatim Search Strings (`manuscript/supplement/S2_VERBATIM_SEARCH_STRINGS.md`). S3: Deferred Queue CSV, *n* = 1,462 (`manuscript/supplement/S3_DEFERRED_QUEUE_1462.csv`). S4: Extraction & Exposure Coding Sheet, *n* = 48 (`manuscript/supplement/S4_EXTRACTION_EXPOSURE_CODING.csv`). S5: Provisional AI Risk of Bias, Affiliation Audit & AI-Use Disclosure (`manuscript/supplement/S5_RISK_OF_BIAS_AND_AI_DISCLOSURE.md`). S6: Statistical Verification of HKSJ Pooling & Cluster-Adjusted COI Suite (`manuscript/supplement/S6_SENSITIVITY_AND_HKSJ_VERIFICATION.md`). S7: Locked Protocol Mapping & Amendments Table (`manuscript/supplement/S7_PROTOCOL_DEVIATIONS_TABLE.md`).
"""

    abstract = """# Abstract

**Background:** Every licensed physician in Canada must earn accredited continuing professional development credits to keep a licence, and US accredited continuing medical education (CME) is a \\$3.66 billion annual industry. We examined whether empirical evidence shows mandatory accreditation improves patient care.

**Methods:** Following a locked protocol (`v0.1.0-protocol-locked`; Open Science Framework `4ec8h`, embargoed pending release), we searched six databases and accreditor censuses to 21 December 2026. We coded included studies by the causal exposure varied (education [E1], mandatory credits [E2], or exam-based credentials and revalidation [E3]), audited OpenAlex and full-text affiliations, and conducted a Synthesis Without Meta-analysis (SWiM) with study-level proportion-favourable permutation pre-specified as our single primary cluster-aware affiliation test.

**Results:** Searches returned 10,991 records (8,924 unique). Of 1,539 triage-eligible records, 80 priority records (3 citation-chased) yielded 48 studies (45 full-text audited; 1,462 deferred) and 5 official reports. Across 42 non-review studies (182 outcomes), only 15 (8.2%) measured patient health and 0 (0%) measured population health, while 132 (72.5%) measured administrative, regulatory, or financial metrics and 28 (15.4%) measured clinical practice; across 250,325 US accredited activities, only 6,500 (2.6%) measured patient health objectively. Quasi-experimental E3 evaluations showed null hospitalisation, complication, and mortality results alongside workforce exits and \\$5.68 billion in 10-year compliance costs; the sole E2 state credit-index test was precisely null (adjusted hazard ratio 1.02, 95% confidence interval 0.94 to 1.09). Accreditor-affiliated authors produced 22 of 48 studies (45.8%), reporting more favourable outcomes than independent studies (3.63:1 vs 0.92:1; E3 split 27:1 vs 3:14; primary study-level gap +37.4 percentage points, *p* = 0.035; conservative outcome-weighted sensitivity *p* = 0.125).

**Interpretation:** Mandatory CME is a large compulsory purchase whose patient-health benefit remains untested. No study isolates the compulsion effect; feasible quasi-experimental designs using Ontario's linked health registries (ICES) can settle the question once regulators grant independent data access.
"""

    bib = cm.render_bib()

    md = f"""---
title: "Does Mandatory Continuing Medical Education Make Care Better? What 48 Studies and 250,325 Accredited Activities Show"
subtitle: "A Systematic Review and Exposure-Disaggregated Evidence Synthesis"
author:
  - "Ariel Graff, MD (Principal Investigator and Guarantor)"
  - "Vincenzo De Luca, MD, PhD (Co-Investigator)"
date: "28 December 2026"
geometry: "margin=0.85in"
fontsize: 10pt
mainfont: "DejaVu Serif"
sansfont: "DejaVu Sans"
monofont: "DejaVu Sans Mono"
colorlinks: true
linkcolor: "blue"
urlcolor: "blue"
toc: false
---

{abstract}

**Author affiliations and correspondence**
- **Ariel Graff, MD** (Corresponding Author and Guarantor): [INSERT DEPARTMENT, INSTITUTION, CITY, CANADA]; ORCID: [INSERT ORCID]; Email: dr.ariel.graff@gmail.com
- **Vincenzo De Luca, MD, PhD** (Co-Investigator): [INSERT DEPARTMENT, INSTITUTION, CITY, CANADA]; ORCID: [INSERT ORCID]
- **Target format:** *CMAJ* Review / Analysis | **Registration:** GitHub `v0.1.0-protocol-locked`; OSF `4ec8h` (embargoed pending release); PROSPERO pending.

\\newpage

{intro}

{methods}

{results}

{discussion}

\\newpage

# 7. References

{bib}
"""

    OUT_MD.write_text(md, encoding="utf-8")

    def clean_wc(text: str) -> int:
        t = re.sub(r"!\[.*?\]\(.*?\)\{.*?\}", "", text)
        t = re.sub(r"\|.*\|", "", t)
        t = re.sub(r"\^[0-9,–-]+\^", "", t)
        t = re.sub(r"[#*>`\\]", "", t)
        return len(t.split())

    body_only = intro + "\n" + methods + "\n" + results + "\n" + discussion.split("# 6. Declarations")[0]
    print("=== EXACT WORD COUNT AUDIT ===")
    print(f"  Abstract:     {clean_wc(abstract):5d} words (target <=300)")
    print(f"  Introduction: {clean_wc(intro):5d} words (target ~450-700)")
    print(f"  Methods:      {clean_wc(methods):5d} words (target ~1,200-1,300)")
    print(f"  Results:      {clean_wc(results):5d} words (target ~1,800-2,000)")
    print(f"  Discussion+C: {clean_wc(discussion.split('# 6. Declarations')[0]):5d} words (target ~1,700-1,950)")
    print(f"  TOTAL BODY (Intro->Conclusion, excl. tables/figs/decls): {clean_wc(body_only):5d} words (target ~4,800)")
    print(f"  References:   {len(cm.order):5d} numbered Vancouver citations")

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
\fancyhead[L]{\footnotesize\color{gray}Does Mandatory Continuing Medical Education Make Care Better?}
\fancyhead[R]{\footnotesize\color{gray}Systematic Review (v2.0)}
\fancyfoot[L]{\footnotesize\color{gray}Graff \& De Luca | Locked Protocol: v0.1.0-protocol-locked}
\fancyfoot[R]{\footnotesize\color{gray}Page \thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}
\setlength{\headheight}{14pt}
"""

    with tempfile.NamedTemporaryFile("w", suffix=".tex", delete=False, encoding="utf-8") as tf:
        tf.write(header_tex)
        hdr_path = tf.name

    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as mf:
        md_docx = re.sub(r"(/analysis/figures/[^)\s]+)\.pdf\)", r"\1.png)", md)
        md_docx = md_docx.replace("\\newpage\n", "")
        mf.write(md_docx)
        docx_md_path = mf.name

    try:
        res = subprocess.run(
            ["pandoc", str(OUT_MD), "-o", str(OUT_PDF), "--pdf-engine=xelatex", "-H", hdr_path, "--standalone"],
            capture_output=True, text=True, check=False,
        )
        if res.returncode != 0:
            print("PANDOC PDF STDERR:\n", res.stderr[-4000:])
            raise SystemExit(res.returncode)
        print(f"BUILT {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")

        res_docx = subprocess.run(
            ["pandoc", docx_md_path, "-o", str(OUT_DOCX), "--standalone"],
            capture_output=True, text=True, check=False,
        )
        if res_docx.returncode != 0:
            print("PANDOC DOCX STDERR:\n", res_docx.stderr[-4000:])
            raise SystemExit(res_docx.returncode)
        print(f"BUILT {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")
    finally:
        Path(hdr_path).unlink(missing_ok=True)
        Path(docx_md_path).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
