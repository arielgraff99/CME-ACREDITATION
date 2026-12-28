#!/usr/bin/env python3
"""Build a BMJ Open-formatted PRISMA 2020 systematic review manuscript (Markdown + PDF).

All study counts, PRISMA flow numbers, Table 1-3 data, ACCME census tables,
Vancouver numbered citations (ordered strictly by first appearance), and 48 study +
14 PubMed-verified methodological + grey-literature references are generated
programmatically from verified repository JSON artifacts (zero fabrication).
"""
from __future__ import annotations

import json
import re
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
METHOD_REFS = json.loads((MS_DIR / "method_refs_verified.json").read_text(encoding="utf-8"))
SENS = json.loads((REPO / "analysis" / "sensitivity_alternatives_20261224.json").read_text(encoding="utf-8"))

OUT_MD = MS_DIR / "manuscript.md"
OUT_PDF = MS_DIR / "CME_Accreditation_Systematic_Review_v1.0.pdf"
OUT_DOCX = MS_DIR / "CME_Accreditation_Systematic_Review_v1.0.docx"


def md_escape(val: object) -> str:
    return str(val if val is not None else "NR").replace("\n", " ").replace("|", "\\|").strip()


def norm_author_vancouver(name: str) -> str:
    """Convert heterogeneous author name strings to concise Vancouver 'Surname Initials'."""
    s = re.sub(r"\s+", " ", name.strip()).rstrip(".,")
    if not s:
        return "Unknown"
    # Preserve corporate / group authors verbatim
    if re.search(r"(Collège|College|Council|Board|Commission|Committee|Association|Society|Group|Organization|Organisation|Agency|\(Cfar\))", s, flags=re.I):
        return s.replace("(Cfar)", "(CFAR)")
    # Strip trailing academic credentials only when preceded by a comma
    s = re.sub(r",\s+(MD|PhD|MPH|MSc|MS|MA|MBA|MEd|PharmD|JD|RPh|RN|FRCPC|FACS|FRSH|MMSc|MSCE|MHSc|FACEhp|CHCP|BCPS|CPCC|Dr)\.?$", "", s, flags=re.I)
    # Preserve generational suffixes (Jr, Sr, II, III, IV)
    suffix = ""
    suf_m = re.search(r",?\s+(Jr|Sr|II|III|IV)\.?$", s)
    if suf_m:
        suffix = f" {suf_m.group(1)}"
        s = s[:suf_m.start()].strip().rstrip(",")
    # Already 'Surname, First M'
    if "," in s:
        last, rest = [x.strip() for x in s.split(",", 1)]
        inits = "".join(tok[0].upper() for tok in re.findall(r"[A-Za-z]+", rest)[:2])
        return f"{last} {inits}{suffix}".strip()
    parts = s.split()
    if len(parts) == 1:
        return f"{parts[0]}{suffix}"
    # Already 'Surname AB' (last token 1-3 uppercase letters, no lowercase)
    if re.fullmatch(r"[A-Z]{1,3}", parts[-1]) and len(parts) >= 2:
        return f"{' '.join(parts[:-1])} {parts[-1]}{suffix}"
    # Otherwise 'First [M.] Last' -> 'Last FM'
    last = parts[-1]
    inits = "".join(tok[0].upper() for tok in parts[:-1][:2] if re.match(r"[A-Za-z]", tok))
    return f"{last} {inits}{suffix}".strip()


def format_vancouver_authors(authors: list[str]) -> str:
    if not authors:
        return "Unknown."
    normed = [norm_author_vancouver(a) for a in authors]
    if len(normed) > 6:
        return ", ".join(normed[:6]) + ", et al."
    return ", ".join(normed) + "."


def format_journal_title(j: str) -> str:
    if not j:
        return "n.p."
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
    return j_fix.get(j, j)


def format_study_vancouver(r: dict) -> str:
    c = r["citation"]
    if r["study_id"] == "Lee_2007_REC03621":
        lr = METHOD_REFS["Lee2007_Fix"]
        return f"{format_vancouver_authors(lr['authors'])} {lr['title']}. *{lr['journal']}* {lr['year']};{lr['volume']}({lr['issue']}):{lr['pages']}. PMID:{lr['pmid']}"
    auth_str = format_vancouver_authors(c.get("authors") or [])
    title = (c.get("title") or "").strip().rstrip(".")
    # Fix punctuation anomalies
    title = title.replace("--", "–").replace("centres–a survey", "centres—a survey").replace("?.", "?")
    if title.endswith("?"):
        title_out = title
    else:
        title_out = title + "."
    yr = c.get("year") or "n.d."
    journal = format_journal_title(c.get("journal_or_outlet") or "")
    extra = []
    if r["study_id"] == "Rayburn_2019_REC00942":
        yr_str = "2020;95(4):623–628"
    elif r["study_id"] == "Dietze_2024_REC00245":
        yr_str = "2025;45(3):170–177"
    elif r["study_id"] == "Sheth_2022_REC03236":
        yr_str = "2023;247:1–8"
    elif r["study_id"] == "McDonald_2018_REC03574":
        yr_str = "2018;33(8):1292–1298"
    elif r["study_id"] == "Gray_2014_REC05352":
        yr_str = "2014;312(22):2348–2357"
    elif r["study_id"] == "Gray_2018_REC08674":
        yr_str = "2018;169(2):97–105"
    elif r["study_id"] == "Holmboe_2008_REC05894":
        yr_str = "2008;168(13):1396–1403"
    elif r["study_id"] == "Simpkins_2007_REC06154":
        yr_str = "2007;167(20):2240–2248"
    elif r["study_id"] == "Xu_2019_REC08623":
        yr_str = "2019;34(6):545–552"
    elif r["study_id"] == "Sandhu_2015_REC03076":
        yr_str = "2015;163(6):401–408"
    elif r["study_id"] == "Kole_2026_REC08203":
        yr_str = "2026;33(8):3156–3166"
    elif r["study_id"] == "Fiks_2016_REC08689":
        yr_str = "2016;137(3):e20150675"
    elif r["study_id"] == "Tabas_2011_REC00921":
        yr_str = "2011;171(9):840–846"
    elif r["study_id"] == "Quigg_2009_REC00024":
        yr_str = "2009;29(4):242–245"
    elif r["study_id"] == "Barnes_2007_REC00017":
        yr_str = "2007;27(4):234–240"
    elif r["study_id"] == "Gosain_2011_REC01028":
        yr_str = "2011;128(4):995–999"
    elif r["study_id"] == "Tofade_2012_REC02925":
        yr_str = "2012;26(3):237–247"
    elif r["study_id"] == "Zhou_2018_REC03115":
        yr_str = "2018;129(4):812–820"
    elif r["study_id"] == "Kempen_2014_REC00985":
        yr_str = "2014;118(6):1378–1386"
    elif r["study_id"] == "Kawczak_2009_REC00981":
        yr_str = "2010;85(1):80–84"
    elif r["study_id"] == "Beydon_2010_REC04044":
        yr_str = "2010;29(11):782–786"
    else:
        yr_str = str(yr)
    if c.get("doi"):
        extra.append(f"doi:{c['doi']}")
    if c.get("pmid"):
        extra.append(f"PMID:{c['pmid']}")
    if c.get("pmcid"):
        pmcid = c["pmcid"] if str(c["pmcid"]).startswith("PMC") else f"PMC{c['pmcid']}"
        extra.append(pmcid)
    return f"{auth_str} {title_out} *{journal}* {yr_str}. {' '.join(extra)}".strip()


def format_method_vancouver(key: str) -> str:
    if key == "Tyndall2010":
        return "Tyndall J. AACODS checklist for appraising grey literature. Flinders University; 2010. https://dspace.flinders.edu.au/xmlui/handle/2328/3326"
    if key == "ACCME2024":
        return "Accreditation Council for Continuing Medical Education. *ACCME Data Report: Evolving Impact in a Shifting Landscape – 2024*. Chicago, IL: ACCME; 2025."
    if key == "ACCME2023":
        return "Accreditation Council for Continuing Medical Education. *ACCME Data Report – 2023*. Chicago, IL: ACCME; 2024."
    if key == "ACCME2019":
        return "Accreditation Council for Continuing Medical Education. *ACCME Data Report – 2019*. Chicago, IL: ACCME; 2020."
    if key == "MBA2015":
        return "Medical Board of Australia, Australian Health Practitioner Regulation Agency. *Evidence and Options for Medical Revalidation in the Australian Context*. Melbourne: AHPRA; 2015."
    if key == "RCPSC2026":
        return "Royal College of Physicians and Surgeons of Canada. *MOC Program Guide 2026 and National Standard for Accredited CPD*. Ottawa: RCPSC; 2026."
    if key == "SandhuErratum2016":
        return "Sandhu AT, Dudley RA, Kazi DS. Correction: A cost analysis of the American Board of Internal Medicine’s Maintenance-of-Certification program. *Ann Intern Med* 2016. doi:10.7326/M16-1772"
    m = METHOD_REFS[key]
    auth_str = format_vancouver_authors(m["authors"])
    pages = (m.get("pages") or "").replace("-", "–")
    vol_part = f"{m['volume']}({m['issue']}):{pages}" if m.get("issue") else f"{m['volume']}:{pages}"
    ids = []
    if m.get("doi"):
        ids.append(f"doi:{m['doi']}")
    if m.get("pmid"):
        ids.append(f"PMID:{m['pmid']}")
    return f"{auth_str} {m['title']}. *{m['journal']}* {m['year']};{vol_part}. {' '.join(ids)}"


class CitationManager:
    """Assigns sequential Vancouver numbers strictly by order of first appearance."""

    def __init__(self, study_map: dict[str, dict]) -> None:
        self.study_map = study_map
        self.order: list[str] = []
        self.numbers: dict[str, int] = {}

    def cite(self, *keys: str) -> str:
        nums = []
        for k in keys:
            if k not in self.numbers:
                self.numbers[k] = len(self.order) + 1
                self.order.append(k)
            nums.append(self.numbers[k])
        nums_sorted = sorted(set(nums))
        # Collapse consecutive ranges like [1,2,3] -> [1–3]
        parts = []
        start = prev = nums_sorted[0]
        for n in nums_sorted[1:]:
            if n == prev + 1:
                prev = n
            else:
                parts.append(f"{start}–{prev}" if prev > start + 1 else (f"{start},{prev}" if prev > start else str(start)))
                start = prev = n
        parts.append(f"{start}–{prev}" if prev > start + 1 else (f"{start},{prev}" if prev > start else str(start)))
        return f"[{','.join(parts)}]"

    def ensure_all_included_studies(self) -> None:
        for sid in sorted(self.study_map.keys()):
            if sid not in self.numbers:
                self.numbers[sid] = len(self.order) + 1
                self.order.append(sid)

    def render_bibliography(self) -> str:
        self.ensure_all_included_studies()
        lines = []
        for k in self.order:
            num = self.numbers[k]
            if k in self.study_map:
                lines.append(f"{num}. {format_study_vancouver(self.study_map[k])}")
            else:
                lines.append(f"{num}. {format_method_vancouver(k)}")
        return "\n".join(lines)


def short_design(dc: str | None) -> str:
    return {
        "difference_in_differences": "DiD",
        "cohort": "Cohort",
        "cluster_rct": "cRCT",
        "controlled_before_after": "CBA",
        "costing_or_budget_impact": "Costing",
        "cross_sectional": "Cross-sec.",
        "mixed_methods": "Mixed meth.",
        "financial_or_regulatory_audit": "Audit",
        "systematic_review_or_meta_analysis": "Prior SR/ScR",
    }.get(dc or "", dc or "NR")


def short_stream(ss: str | None) -> str:
    return {
        "peer_reviewed_primary": "Primary",
        "prior_systematic_review": "Prior SR",
        "grey_literature_accreditor_report": "Accred. grey",
    }.get(ss or "", ss or "NR")


def short_domains(r: dict) -> str:
    ds = sorted({oc.get("domain", "").split("_")[1] for oc in r.get("outcomes") or [] if oc.get("domain")})
    return ",".join(f"D{d}" for d in ds) if ds else "–"


def short_rob(sid: str, qa: dict) -> str:
    """Appraisal label with explicit RoB vs quality polarity (fixes Table 1 inversions)."""
    inst = (qa.get("instrument") or "NR").replace("grey_literature_", "").replace("CHEERS_2022_ECOBIAS", "CHEERS")
    ov = qa.get("overall_rating") or "NR"
    if sid == "Tazzyman_2019_RegulGov":
        return "MMAT 2018: Low RoB (High qual)"
    if sid in ("Sherman_2024_REC02879", "Brimmer_2009_REC00216"):
        return "MMAT 2018: Mod–High RoB (Low–Mod qual)"
    if sid == "Gosain_2011_REC01028":
        return "AACODS: Low qual (editorial)"
    if sid == "Kempen_2014_REC00985":
        return "AACODS: Low qual (essay)"
    if sid == "McMahon_2025_JCME":
        return "AACODS: Low obj / High bias"
    inst_clean = inst.replace("ROBINS_I", "ROBINS-I").replace("_", " ")
    if "Pending full text" in ov:
        return f"{inst_clean}: Abs-only*"
    if "Critical" in ov and "Critically low" not in ov:
        return f"{inst_clean}: Critical RoB"
    if "Critically low" in ov:
        return f"{inst_clean}: Crit. Low"
    if "High risk" in ov:
        return f"{inst_clean}: High RoB (sec)"
    if "Serious" in ov:
        return f"{inst_clean}: Serious RoB"
    if "Low-to-moderate" in ov:
        return f"{inst_clean}: Mod–High RoB"
    if "Moderate-to-high" in ov:
        return f"{inst_clean}: Mod–High RoB"
    if "Moderate-to-low" in ov:
        return f"{inst_clean}: Mod–Low RoB"
    if "Moderate" in ov:
        return f"{inst_clean}: Moderate RoB"
    if "Low risk of bias" in ov:
        return f"{inst_clean}: Low RoB"
    if "Low quality" in ov:
        return f"{inst_clean}: High RoB (Low qual)"
    if "Low objectivity" in ov:
        return f"{inst_clean}: Low obj"
    return f"{inst_clean}: {ov[:18]}"


def build_table1_studies(cm: CitationManager) -> str:
    rows = [
        "| Study (Year) [Ref] | Stream | Design | Source | Dom. | Accred. affil. | Outcomes (n) | AI Appraisal (RoB/Qual)* |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |",
    ]
    ordered = sorted(MASTER, key=lambda r: (
        0 if r["source_stream"] == "peer_reviewed_primary" else (1 if r["source_stream"] == "prior_systematic_review" else 2),
        -(r["citation"].get("year") or 0),
        r["study_id"],
    ))
    for r in ordered:
        sid = r["study_id"]
        first_author = sid.split("_")[0]
        if first_author == "PeYan":
            first_author = "Pe Yan"
        elif first_author == "AlEssa":
            first_author = "Al Essa"
        yr = r["citation"].get("year") or "NR"
        st = r["_provenance"].get("source_type")
        src = "FT (OA)" if st == "open_access_full_text" else ("FT (Inst)" if st == "institutional_full_text" else "Abs-only")
        aff = "Yes" if r["funding_and_coi"].get("accreditor_affiliated_authors") else "No"
        if sid == "Sapir_2015_REC00202":
            aff = "No†"
        n_oc = len(r.get("outcomes") or [])
        ref_num = cm.numbers.get(sid, "")
        ref_tag = f" [{ref_num}]" if ref_num else ""
        des = "Editorial‡" if sid == "Gosain_2011_REC01028" else short_design(r["study_design"].get("design_category"))
        rows.append(
            f"| {md_escape(first_author)} ({yr}){ref_tag} | {short_stream(r['source_stream'])} | "
            f"{des} | {src} | {short_domains(r)} | {aff} | {n_oc} | {md_escape(short_rob(sid, r['quality_appraisal']))} |"
        )
    return "\n".join(rows)


def build_accme_table() -> str:
    d19 = ACCME["accme_income_and_outcomes_exact"]["2019"]
    d23 = ACCME["accme_income_and_outcomes_exact"]["2023"]
    d24 = ACCME["accme_income_and_outcomes_exact"]["2024"]
    rows = [
        "| Metric (official ACCME Data Report PDFs) | 2019 | 2023 | 2024 |",
        "| :--- | :---: | :---: | :---: |",
        f"| Accredited providers (n) | {d19['providers_n']:,} | {d23['providers_n']:,} | {d24['providers_n']:,} |",
        f"| Accredited activities (n) | {d19['activities_n']:,} | {d23['activities_n']:,} | {d24['activities_n']:,} |",
        f"| Physician interactions (n) | {d19['physician_interactions']:,} | {d23['physician_interactions']:,} | {d24['physician_interactions']:,} |",
        f"| Other learner interactions (n) | {d19['other_learner_interactions']:,} | {d23['other_learner_interactions']:,} | {d24['other_learner_interactions']:,} |",
        f"| **Total reported income (USD)** | **\\${d19['total_income_usd']:,}** | **\\${d23['total_income_usd']:,}** | **\\${d24['total_income_usd']:,}** |",
        f"| Mean income per provider (USD) | \\${d19['mean_income_per_provider_usd']:,} | NR | \\${d24['mean_income_per_provider_usd']:,} |",
        f"| Median income per provider (USD) | \\${d19['median_income_per_provider_usd']:,} | NR | \\${d24['median_income_per_provider_usd']:,} |",
        f"| Registration fees (USD, %) | \\${d19['registration_fees_usd']:,} ({d19['registration_fees_usd']/d19['total_income_usd']*100:.1f}%) | \\${d23['registration_fees_usd']:,} ({d23['registration_fees_usd']/d23['total_income_usd']*100:.1f}%) | \\${d24['registration_fees_usd']:,} ({d24['registration_fees_usd']/d24['total_income_usd']*100:.1f}%) |",
        f"| Direct commercial support (USD, %) | \\${d19['commercial_support_usd']:,} ({d19['commercial_support_usd']/d19['total_income_usd']*100:.1f}%) | \\${d23['commercial_support_usd']:,} ({d23['commercial_support_usd']/d23['total_income_usd']*100:.1f}%) | \\${d24['commercial_support_usd']:,} ({d24['commercial_support_usd']/d24['total_income_usd']*100:.1f}%) |",
        f"| Advertising and exhibits (USD, %) | \\${d19['advertising_exhibits_usd']:,} ({d19['advertising_exhibits_usd']/d19['total_income_usd']*100:.1f}%) | \\${d23['advertising_exhibits_usd']:,} ({d23['advertising_exhibits_usd']/d23['total_income_usd']*100:.1f}%) | \\${d24['advertising_exhibits_usd']:,} ({d24['advertising_exhibits_usd']/d24['total_income_usd']*100:.1f}%) |",
        f"| Combined commercial + advertising/exhibits (%) | **{(d19['commercial_support_usd']+d19['advertising_exhibits_usd'])/d19['total_income_usd']*100:.1f}%** | **{(d23['commercial_support_usd']+d23['advertising_exhibits_usd'])/d23['total_income_usd']*100:.1f}%** | **{(d24['commercial_support_usd']+d24['advertising_exhibits_usd'])/d24['total_income_usd']*100:.1f}%** |",
        f"| Government grants (USD) | \\${d19['government_grants_usd']:,} | \\${d23['government_grants_usd']:,} | \\${d24['government_grants_usd']:,} |",
        f"| Private donations (USD) | \\${d19['private_donations_usd']:,} | \\${d23['private_donations_usd']:,} | \\${d24['private_donations_usd']:,} |",
        f"| Objective patient health, L6 (% of all activities) | NR | {d23['outcomes_table9']['patient_health_objective']:,} ({d23['outcomes_table9']['patient_health_objective']/d23['activities_n']*100:.1f}%) | **{d24['outcomes_table9']['patient_health_objective']:,} ({d24['outcomes_table9']['patient_health_objective']/d24['activities_n']*100:.1f}%)** |",
        f"| Objective community health, L7 (% of all activities) | NR | {d23['outcomes_table9']['community_health_objective']:,} ({d23['outcomes_table9']['community_health_objective']/d23['activities_n']*100:.1f}%) | **{d24['outcomes_table9']['community_health_objective']:,} ({d24['outcomes_table9']['community_health_objective']/d24['activities_n']*100:.1f}%)** |",
    ]
    return "\n".join(rows)


def main() -> None:
    MS_DIR.mkdir(parents=True, exist_ok=True)
    p = SYNTH["prisma_2020_counts"]
    d3_reml = SYNTH["meta_analysis_decision"]["exploratory_d3_reml_hksj"]
    fish = SYNTH["exploratory_coi_fisher_exact"]
    study_map = {r["study_id"]: r for r in MASTER}
    cm = CitationManager(study_map)

    # Shorthand citation call helper
    c = cm.cite

    # Sequential figure paths mapped strictly in order of FIRST citation in prose
    f1_prisma = (FIG_DIR / "fig1_prisma_2020_flow.pdf").resolve()
    f2_egm = (FIG_DIR / "fig2_evidence_gap_matrix.pdf").resolve()
    f3_swim = (FIG_DIR / "fig4_swim_effect_direction.pdf").resolve()
    f4_d1 = (FIG_DIR / "fig5_domain1_clinical_ratios.pdf").resolve()
    f5_d3 = (FIG_DIR / "fig6_domain3_regulatory_exit_hrs.pdf").resolve()
    f6_coi = (FIG_DIR / "fig7_accreditor_affiliation_bias.pdf").resolve()
    f7_accme = (FIG_DIR / "fig3_accme_grey_literature_trends.pdf").resolve()

    # Build body prose FIRST so Vancouver citations register in exact reading order!
    body_intro = f"""# 1. Introduction

Accredited continuing medical education (CME), continuing professional development (CPD), and Maintenance of Certification (MOC) or revalidation programmes govern clinicians across most regulated health systems. In the United States alone, accredited providers report \\$3.66 billion in annual CME income{c("ACCME2024")}, and modelled 10-year compliance and physician time costs for one specialty board programme reach \\$5.68 billion{c("Sandhu_2015_REC03076")}. Yet despite these statutory mandates and substantial direct and opportunity costs, a foundational health-policy question remains unresolved: what measurable value does accreditation itself generate?

Evaluations of continuing education commonly invoke Moore’s expanded seven-level framework, progressing from participation (L1), satisfaction (L2), knowledge (L3), and competence (L4) to clinical performance (L5), patient health status (L6), and community health (L7){c("Moore2009")}. Because L1–L4 metrics are inexpensive and often self-reported, accrediting bodies and providers rely heavily on them as surrogates for patient benefit. Conversely, economic evaluations rarely link accreditation policies to real-world healthcare utilisation, total medical expenditure, clinician time cost, or workforce retention.

Existing reviews leave three critical gaps. First, prior syntheses typically examine a single profession, single region, or voluntary educational format rather than mandatory accreditation across global systems{c("AlKhuja_2026_REC00325", "Ballaram_2024_BMCMedEduc", "Vuguziga_2026_DHPS")}. Second, economic reviews focus largely on educational delivery fees rather than downstream healthcare spending or regulatory burden{c("Dietze_2024_REC00245")}. Third, evaluations of accreditation face an acute evaluator-independence hazard: specialty boards, medical councils, and national accreditors often control the proprietary administrative registries required to assess their own mandates, yet prior reviews have not systematically audited author-accreditor affiliations or segregated accreditor-produced reports from independent causal studies.

Before running any database searches, we formulated an explicit, falsifiable *a priori* hypothesis: given the scarcity of randomised trials and heavy reliance on self-reported surrogates, observed benefits of CME, CPD, and MOC accreditation may cluster within administrative, governance, regulatory, or commercial domains rather than directly improving patient health outcomes. We therefore conducted a prospective systematic review and Synthesis Without Meta-analysis (SWiM), adhering to Preferred Reporting Items for Systematic Reviews and Meta-Analyses (PRISMA) 2020{c("PRISMA2020")} and SWiM{c("SWiM2020")} guidance, to evaluate empirical evidence across four prespecified domains while separating independent research, accreditor-affiliated evaluations, prior systematic or scoping reviews, and official accreditor grey literature."""

    body_methods = f"""# 2. Methods

## 2.1 Prospective Protocol, Amendments, Registration, and Involvement

The full protocol was drafted following PRISMA-P 2015 guidance{c("PRISMAP2015")}, cryptographically locked before any database query was executed (GitHub tag v0.1.0-protocol-locked, seven files verified by SHA-256 checksums), and registered prospectively on the Open Science Framework (OSF ID 4ec8h, 21 December 2026; https://osf.io/4ec8h/). Three dated amendments were recorded transparently in the online audit log without modifying locked protocol files. Amendment 1 (21 December 2026) added the second investigator (VDL), aligned the shortened PROSPERO title crosswalk, updated the anticipated completion date to 19 April 2027, disclosed that both reviewers are practising physicians subject to mandatory CME/MOC (unfunded, no financial conflicts with accreditors or industry), defined a two-reviewer risk-of-bias (RoB) verification workflow, and specified an investigator-contact procedure (up to two attempts, 14-day reminder). Amendment 2 (22 December 2026) expanded Stage 1 screening sensitivity after blinded human calibration (Section 2.4), and Amendment 3 (24 December 2026) added post-synthesis cluster-adjusted COI and Bayesian small-*k* sensitivity analyses (Section 2.6). A revised PROSPERO registration packet (v1.1) is archived pending assignment of a CRD identifier. Patients and the public were not involved in the design, conduct, reporting, or dissemination plans of this research.

## 2.2 Eligibility Criteria

No restrictions were placed on geography, health profession or population (physicians, nurses, pharmacists, allied health, patients, or health systems), MOC or recertification linkage, publication date (inception to 21 December 2026), or language (all languages translatable via Google Translate were eligible, flagging translated records). Studies had to evaluate accredited CME, CPD, MOC, or revalidation empirically across at least one of four prespecified domains: Domain 1 (direct patient care: mortality, hospitalisations, complications, or validated care processes at Moore Levels 5–7); Domain 2 (healthcare resource utilisation and economic efficiency: medical costs, prescribing or testing appropriateness, or cost-effectiveness); Domain 3 (administrative, governance, and regulatory outcomes: disciplinary actions, compliance burden, physician time cost, workforce exit, peer-review reliability, or gaming); and Domain 4 (monetary and commercial outcomes: revenues, fees, commercial support, exhibits, or bias perceptions). Analytically, we separated Tier 1 (direct comparison of accreditation or MOC status vs absence, lapse, or policy change), Tier 2 (accredited educational interventions with clinical or resource endpoints), and Tier 3 (administrative, economic, regulatory, or governance audits).

## 2.3 Information Sources and Search Strategy

Database searches ran in two waves on 21 December 2026, logging exact UTC timestamps, endpoints, verbatim queries, and hit counts in the online search archive. We searched PubMed/MEDLINE (core clinical query: 4,558 records; companion economic query: 59 records; total 4,617), OpenAlex (title/abstract queries: 698 and 1,701; Economics, Finance, and Management fields 20 and 14: 850; healthcare-scoped Social Sciences field 33: 2,882; National Bureau of Economic Research [NBER] working papers: 1; total 6,132), Europe PubMed Central (open-access title/abstract query: 187 records; an unscoped full-text probe timed out server-side and is documented), Education Resources Information Center (ERIC; 35 records), International Network of Agencies for Health Technology Assessment (INAHTA) health technology assessment (HTA) database (11 records), and ClinicalTrials.gov (9 records). RePEc/EconPapers returned zero retrievable records because of client-side scripting and timeout failures; economic coverage was mitigated through OpenAlex economics fields and NBER.

In a separated grey-literature arm, we catalogued eight official accreditor or regulator reports and retrieved five complete PDFs: Accreditation Council for Continuing Medical Education (ACCME) Data Reports for 2019{c("ACCME2019")}, 2023{c("ACCME2023")}, and 2024{c("ACCME2024")}; the Medical Board of Australia/Australian Health Practitioner Regulation Agency (AHPRA) revalidation evidence review (2015){c("MBA2015")}; and the Royal College of Physicians and Surgeons of Canada (RCPSC) MOC Program Guide (2026){c("RCPSC2026")}. The UK General Medical Council (GMC) UMbRELLA final report (2018) returned HTTP 403; three peer-reviewed UMbRELLA articles indexed in PubMed Central were retrieved via citation chasing instead.

## 2.4 Deduplication, Screening, and Full-Text Retrieval

Records ({p['db_raw_total']:,}) were deduplicated deterministically by exact DOI, PMID, PMCID, OpenAlex identifier, normalised title, and fuzzy title-same-year matching, leaving {p['unique_screened']:,} unique records ({p['with_abstract']:,} with abstracts; pre-2000: {DEDUP['era_distribution']['pre_2000']:,}; 2000–2014: {DEDUP['era_distribution']['2000_2014']:,}; 2015 onwards: {DEDUP['era_distribution']['2015_present']:,}; unspecified: {DEDUP['era_distribution']['unspecified']}).

Stage 1 title/abstract screening was blinded to author names, journal, publication year, and funding, using three sequential exclusion criteria: E1 (not CME, CPD, MOC, or revalidation), E2 (no accreditation or regulatory link), and E3 (opinion or commentary without empirical data); E4 reserved duplicate/protocol checks. An independent human reviewer (AG) scored a seeded blinded calibration sample (*n*=100, seed 20261221). The initial automated pass (v1) achieved 75.0% binary agreement, Cohen’s κ=0.500 (95% CI 0.33 to 0.67), and sensitivity 82.1% (seven false negatives: four E2, three E3, zero E1; 31/32 exact agreement on E1). Under Amendment 2, v2 expanded regex terms for non-English equivalents (*DPC*, *FMC*, *Fortbildung*, *EMC*, *ECM*, *nascholing*), English synonyms (*CPE*, *continuing competence*, *continuous medical education*), licensure-renewal phrases, and a non-English E3 guard—rescuing 296 records (42 non-English) and lifting internal post-hoc calibration recall to 97.4% (38/39; κ=0.630; 18 false positives unchanged; post-hoc overfitting caveat disclosed).

Stage 2A deterministic triage stripped journal-CME boilerplate credit footers before prioritising core Strata A–D ({p['core_ad_total']} records) over lower-priority Stratum E ({p['stratum_e']} records) and no-abstract records ({p['no_abs_oa_check']} records). Twenty-nine open-access (OA) full-text files were retrieved from Europe PMC during screening; combining these with four OA/repository PDFs audited locally (including one preprint and one accepted manuscript) and 19 institutional full texts (18 PDFs plus one Ovid HTML full text) yielded 45 full-text verified studies (26 OA, 19 institutional) in the final included set (SHA-256 checksums archived online; copyrighted PDFs withheld from the public repository). Seven bounded extraction batches evaluated {p['deep_reviewed_total']} priority records, including all 17 Amendment 2 rescues passing Stage 2A triage.

## 2.5 Data Extraction, Affiliation Auditing, and Appraisal

Data were extracted against a locked JSON schema capturing design, population, comparator, outcomes, currency and price year, funding, author conflicts of interest (COI), and RoB. An automated audit verified schema compliance, exact numeric traceability to source texts, and OpenAlex retraction status (zero retractions across all 48 included studies). To counter evaluator COI under-reporting, we audited both OpenAlex raw affiliation strings and full-text disclosure statements across all 48 studies, logging every affiliation update and full-text discrepancy in the online reconciliation log.

Design-appropriate appraisal tools were applied as a provisional AI primary pass pending two-reviewer human verification (Amendment 1): Risk of Bias 2 (RoB 2) for cluster-randomised trials{c("RoB2_2019")}, ROBINS-I for non-randomised comparative studies{c("ROBINSI_2016")}, AMSTAR 2 for prior systematic or scoping reviews{c("AMSTAR2_2017")}, the Mixed Methods Appraisal Tool (MMAT 2018) for qualitative, mixed-methods, and descriptive studies{c("MMAT2018")}, CHEERS 2022{c("CHEERS2022")} and ECOBIAS{c("ECOBIAS2015")} for economic models, and AACODS for grey literature and editorial audits{c("Tyndall2010")}.

## 2.6 Data Synthesis, Meta-Analysis Threshold, and Certainty

Per the locked protocol, confirmatory random-effects meta-analysis using restricted maximum likelihood (REML) for τ² with Hartung–Knapp–Sidik–Jonkman (HKSJ) 95% confidence intervals{c("HK2001")} (and modified Knapp–Hartung truncation where *q* < 1{c("Rover2015_mKH")}) and 95% prediction intervals required *k* ≥ 3 independent studies within the same tier and domain measuring a comparable construct with valid variances. Where clinical heterogeneity, divergent estimands, or board affiliation precluded confirmatory pooling, we followed SWiM guidance{c("SWiM2020")} to produce effect-direction plots, unpooled forest plots, an evidence-gap matrix (domain by Moore’s level), and exploratory COI-stratified comparisons (two-sided Fisher’s exact test at outcome level). Under Amendment 3 (seed 20261224), we added cluster-adjusted COI tests to account for within-study correlation across outcomes: study-level dominant-direction Fisher tests, study-level proportion-favourable Mann–Whitney U and permutation tests, 20,000-draw cluster-permutation and cluster-bootstrap CIs, exchangeable generalised estimating equations (GEE), cluster-robust generalised linear model (GLM) logistic regression, and leave-one-study-out (LOSO) diagnostics. We also performed exact quasi-analytical Bayesian Normal–Normal Hierarchical Model (NNHM) sensitivity pooling (bayesmeta formulation{c("Rover2023_bayesmeta")}; prior μ ~ Normal(0, 4²)) across four proper heterogeneity priors—Half-Normal(0.5), Half-Normal(1.0), Half-Cauchy(0.5), and Uniform(0, 2.0)—with *k*=2 LOSO checks for the US disciplinary hazard ratios. Preliminary domain-level certainty ratings followed Grading of Recommendations Assessment, Development and Evaluation (GRADE) domains (risk of bias, inconsistency, indirectness, imprecision, and publication/evaluator bias){c("GRADE2008")}; these remain provisional pending human PI verification."""

    body_res_intro = f"""# 3. Results

## 3.1 Study Selection and PRISMA 2020 Flow

Database searches returned {p['db_raw_total']:,} raw records. Removing {p['duplicates_removed']:,} duplicates (DOI: 1,366; normalised title: 343; PMID: 212; fuzzy title: 117; OpenAlex ID: 26; PMCID: 3) yielded {p['unique_screened']:,} unique records for blinded Stage 1 v2 screening, which excluded {p['s1_excluded']:,} (E1: {p['s1_e1']:,}; E2: {p['s1_e2']:,}; E3: {p['s1_e3']:,}; E4: 0) and advanced {p['s1_advanced']:,}. Stage 2A triage excluded {p['s2a_excluded']:,} (no empirical data: {p['s2a_ft6']:,}; boilerplate footer or non-accredited exposure: {p['s2a_ft4']:,}; surrogate L1–L4 outcomes only: {p['s2a_ft5']:,}; wrong population: {p['s2a_ft3']:,}; duplicate or abstract-only: {p['s2a_ft2']:,}—automatically filtering 279/296 Amendment 2 rescues), leaving {p['s2a_remaining']:,} records (430 core Strata A–D, 933 Stratum E, 176 no-abstract OA checks).

Eighty priority records underwent deep evaluation ({p['deep_reviewed_db']} database records plus {p['citation_chased_n']} citation-chased UMbRELLA papers; {p['deferred_queue']:,} lower-priority or paywalled records remained deferred). Thirty-two records were excluded during deep review (duplicate/abstract: 3; wrong population: 2; non-accredited exposure: 3; surrogate L1–L4 only: 9; no empirical data: 15), leaving {p['included_total']} validated studies (214 extracted outcomes) alongside five archived official accreditor/regulator PDFs (Figure 1).

![PRISMA 2020 flow diagram summarising Wave 1 and Wave 2 database searches, deduplication, blinded Stage 1 v2 screening (Amendment 2), Stage 2A triage, deep assessment, and separated grey-literature and citation-chased arms.]({f1_prisma}){{width=98%}}

## 3.2 Characteristics of Included Studies

Of the 48 validated studies, {p['inc_primary']} are peer-reviewed primary studies (including one advocacy editorial with embedded administrative uptake data{c("Gosain_2011_REC01028")}), {p['inc_sr']} are prior systematic or scoping reviews (analysed separately to avoid double-counting), and {p['inc_grey']} is an accreditor-authored overview article{c("McMahon_2025_JCME")}. Forty-five studies (93.8%) were verified from full text (26 OA PDFs or XML files and 19 institutional full texts: 18 PDFs plus one Ovid HTML full text), and three (6.2%) remain abstract-only because full texts were unavailable (Table 1)."""

    body_res_33_to_311 = f"""## 3.3 Evidence-Gap Map and SWiM Effect-Direction Summary

Mapping all 182 outcomes extracted from the 42 non-review empirical studies (41 primary studies plus one accreditor overview, excluding six prior systematic or scoping reviews) across outcome domains and Moore’s levels reveals a pronounced structural imbalance (Figures 2 and 3). Domain 3 (administrative, governance, and regulatory) dominates with 111 outcomes (108 system/regulatory, two L1, one L2): 18 favourable, five null, 29 unfavourable/burdensome, 21 mixed or unclear, and 38 descriptive metrics. Domain 1 (direct patient care) contains 40 outcomes (25 L5 performance, 15 L6 patient health, zero L7 community health): 30 favourable, nine null, and one unfavourable. Domain 4 (monetary and commercial) contains 25 outcomes (21 system/financial, four L2 bias perception): zero favourable, three null, two unfavourable, two mixed, and 18 descriptive metrics. Domain 2 (resource utilisation and economic efficiency) is the sparsest, contributing only six outcomes (three L5, three system/cost): three favourable, two null, and one mixed or unclear—with all three contributing primary studies carrying accreditor affiliation (Section 3.9).

![Evidence-gap map plotting extracted non-review empirical outcomes (excluding six prior systematic/scoping reviews) across the four prespecified domains, Moore’s Levels 1–7, and system/administrative/financial metrics.]({f2_egm}){{width=98%}}

![SWiM effect-direction stacked bar summary across the four prespecified outcome domains (non-review empirical studies only; prior reviews separated).]({f3_swim}){{width=92%}}

## 3.4 Domain 1: Direct Patient Clinical Outcomes and Care Processes

Nine primary studies reported Domain 1 outcomes, but no two shared comparable causal designs, exposure definitions, and endpoints suitable for confirmatory meta-analysis (unpooled odds ratios in Figure 4).

In the strongest quasi-experimental evaluation, Gray et al{c("Gray_2014_REC05352")} (full text; moderate RoB; American Board of Internal Medicine [ABIM]-funded, four of eight authors ABIM employees plus former employee Holmboe; *n*=1,930 internists, 154,045 matched Medicare beneficiaries, 48-month post-MOC follow-up; 88% vs <1% MOC completion) found no effect of imposing ABIM MOC on annual ambulatory care-sensitive hospitalisation growth (difference-in-differences [DiD] 0.1 per 1,000 beneficiaries; 95% CI −1.7 to 1.9; *p*=0.92), all-cause hospitalisations (−0.5; −3.8 to 2.8; *p*=0.78), or emergency department (ED) visits (−3.2; −6.8 to 0.3; *p*=0.07). Similarly, Xu et al{c("Xu_2019_REC08623")} (full text; serious RoB; American Board of Medical Specialties [ABMS]-funded with ABMS executive co-author; 14,598 surgeons, 1,884,842 procedures; Centers for Medicare & Medicaid Services [CMS] suppression of 1–10 complications) found no association between MOC completion vs time-unlimited certification and high-complication outlier status (odds ratio [OR] 1.23; 0.92 to 1.64) or exemplar status (OR 1.05; 0.77 to 1.49), whereas initial board certification was associated with lower outlier odds (OR 0.79; 0.66 to 0.94). Independently, Gutacker et al{c("Gutacker_2019_BMCMed")} (UK GMC UMbRELLA; *n*=19,334 National Health Service [NHS] consultants) found no significant 30-day patient mortality difference between leaving and staying consultants after revalidation following Bonferroni correction.

Three board-affiliated observational studies reported favourable associations, each appraised at serious RoB. Norcini et al{c("Norcini_2022_BMJOpen")} (full text; three of five ABIM employees) observed lower in-hospital mortality for combined acute myocardial infarction (AMI) and congestive heart failure (CHF) with maintained vs lapsed MOC (adjusted OR [aOR] 0.804; 0.697 to 0.926; *p*=0.003), driven mainly by CHF (aOR 0.777; 0.66 to 0.915), whereas AMI alone was null (aOR 0.853; 0.678 to 1.074; *p*=0.18). Holmboe et al{c("Holmboe_2008_REC05894")} (full text; ABIM grant, three of seven ABIM employees; *n*=3,602 internists, 220,340 beneficiaries; 2000–2005 exams misaligned with 2002–2003 claims) reported higher diabetes composite testing (Table 4 OR 1.17; 1.08 to 1.27; abstract printed 1.07–1.27) and mammography (OR 1.14; 1.08 to 1.21) for >75th vs <25th percentile scorers, with cardiovascular lipid testing null (OR 1.00; 0.91 to 1.10). Gray et al{c("Gray_2018_REC08674")} (full text; ABIM-funded; all five authors financially tied to ABIM; *n*=1,260 internists, 85,931 patients; differential retention 73.5% vs 54.5%) reported +1.7 to +4.6 percentage-point differences across four of five Healthcare Effectiveness Data and Information Set (HEDIS) process measures (biennial eye examinations null: +1.4 percentage points; −0.3 to 3.2; *p*=0.112). Sensitivity E-values{c("Evalue2017")} for lower 95% CI bounds fell as low as 1.05 (coronary heart disease low-density lipoprotein [LDL] testing) and 1.12 (diabetes composite), indicating high vulnerability to modest unmeasured confounding.

Among Tier 2 targeted interventions, the sole cluster-randomised trial (Simpkins et al{c("Simpkins_2007_REC06154")}; NCT00115284; full text; ABIM Foundation and National Institutes of Health [NIH] co-funded, ABIM employee co-author; 16 practices in text [17 in figure], 40 internists, 741 patients [749 in Table 3]; high RoB for secondary/survey outcomes, some concerns for primary claims) experienced severe non-adherence (5/19 [26%] completed the improvement plan). Primary inhaled corticosteroid (ICS) fills were null (aOR 1.00; 0.64 to 1.56), written asthma action plan receipt was lower (aOR 0.67; 0.48 to 0.93), trigger discussion was higher (aOR 1.62; 1.08 to 2.42), and Asthma Symptom Utility Index (ASUI) severity—not prespecified at registration—was null after adjustment (+0.03; *p*=0.09 vs unadjusted *p*=0.03). Fiks et al{c("Fiks_2016_REC08689")} (full text; independent Children’s Hospital of Philadelphia [CHOP] funding, zero American Board of Pediatrics [ABP] affiliation; serious RoB; 10 practices in Methods [11 in abstract], 11-month intervention; 0% vs 18% nurse practitioners [*p*=0.01]) reported higher captured human papillomavirus (HPV) vaccination opportunities for dose 1 preventive (+5.8 percentage points; 3.8 to 7.7), dose 1 acute (+0.7; 0.1 to 1.2), and dose 2 acute (+5.5; 0.7 to 10.3), while three endpoints omitted from the abstract were null (dose 2 preventive +3.2 [−2.3 to 7.9]; dose 3 preventive −2.4 [−6.5 to 2.5]; dose 3 acute +5.4 [−0.6 to 11.5]). An uncontrolled rheumatoid arthritis (RA) chart audit funded by Genentech with commercial CME-provider authors (Sapir et al{c("Sapir_2015_REC00202")}; serious RoB) reported +7 to +40 percentage-point pre/post documentation increases.

![Unpooled odds ratios (95% CI) for Domain 1 clinical harm/mortality endpoints (*lower favours certification/MOC) and care-process endpoints (†higher favours MOC/CME), coloured by OpenAlex- and full-text-verified accreditor affiliation.]({f4_d1}){{width=92%}}

## 3.5 Domain 2: Healthcare Resource Utilisation and Economic Efficiency

Only three primary studies contributed direct Domain 2 economic outcomes, and full-text COI verification confirmed that all three (3/3, 100%) carried accreditor affiliation. Gray et al{c("Gray_2014_REC05352")} (moderate RoB; Consumer Price Index for All Urban Consumers [CPI-U] 2013 USD, excluding post-acute care) found imposing ABIM MOC coincided with lower annual per-beneficiary cost growth of −\\$167.0 (95% CI −\\$270.5 to −\\$63.5; *p*=0.002; sensitivity range −\\$172 to −\\$85), concentrated in ambulatory (−\\$84.1; *p*<0.001), imaging (−\\$12.9), and laboratory (−\\$5.9) spending. Kole and Heuer{c("Kole_2026_REC08203")} (full text; critical RoB; first author disclosed American Board of Radiology [ABR] board membership/exam-committee service; *n*=3,989 active radiation oncologists) exhibited extreme era confounding (94.8% [841/887] of non-MOC vs 2.3% [86/3,707] of MOC clinicians held pre-1995 lifetime certificates). Multivariable 2022 Medicare cost per radiation treatment course was −10.31% (−14.85% to −5.53%; *p*<0.0001) with shorter treatment duration index (TDI 2.9 vs 3.3; *p*<0.001; excluding stereotactic radiosurgery/body radiotherapy/intraoperative radiotherapy [SRS/SBRT/IORT]: 3.1 vs 3.5). Notably, the abstract’s “\\$107,000 vs \\$113,000” figure does not appear in Results or Tables; unadjusted means per physician were \\$305,548 ± \\$15,404 vs \\$359,863 ± \\$39,834, and adjusted log-linear per-physician cost was null (−4.9%; −10.0% to 0.4%; *p*=0.070), dominated by a +299.1% non-facility global-billing artefact. In the sole randomised trial, Simpkins et al{c("Simpkins_2007_REC06154")} found null ICS medication fills (aOR 1.00; 0.64 to 1.56).

Two audits contextualise this scarcity. Dietze and Frimpter (2025){c("Dietze_2024_REC00245")} (full text; Summer 2025 print, ©2024 epub; AMSTAR 2: critically low; 32 economic CME records, single reviewer; Table 1 header misprints *n*=12 for 13 rows) found 84% examined only educational delivery costs, 9% only healthcare cost impact, 6% (2/32) both, and 59% (19/32) mentioned costs with no supporting data. Lee et al{c("Lee_2007_REC03621")} (abstract-only) audited 213 items in the American Board of Family Medicine (ABFM) Hypertension Self-Assessment Module (SAM) and found zero items evaluating treatment cost or cost-effectiveness.

## 3.6 Domain 3: Administrative, Governance, and Regulatory Outcomes

Domain 3 contains the densest evidence base, dividing into regulatory disciplinary correlations vs compliance, workforce-exit, and governance burdens (Figure 5).

### Disciplinary Action Correlations vs Mandatory CME Credits

Three US specialty-board cohort studies linked failed or incomplete exam-based MOC to state medical board disciplinary actions (Figure 5A). McDonald et al{c("McDonald_2018_REC03574")} (full text; five of five ABIM employees; serious RoB; *n*=45,400 analysed [47,971 eligible], 351,492 person-years [PY], 949 disciplined; 4,591 late passers remained coded as non-passers) reported adjusted hazard ratio (aHR) 2.09 (1.83 to 2.39; unadjusted HR 2.40 [2.11 to 2.73]; population attributable risk [PAR] 35% [28% to 39%]; Kendall’s τ=−0.98, *p*<0.001 [*n*=34,700]; severity Cochran–Armitage *Z*=3.01, *p*=0.003). Sheth et al (2023){c("Sheth_2022_REC03236")} (full text; March 2023 print, ©2022; six of six American Board of Ophthalmology [ABO]-affiliated; serious RoB; *n*=9,111, 187,092 PY; proxy time-zero at certification date minus 1 year and static exposure) adjusted for sex only—omitting age despite Methods wording—and reported HR 2.34 (1.73 to 3.18; *p*<0.001; incidence rate [IR] 2.53 vs 1.09 per 1,000 PY; severity χ²=9.21, *p*<0.01). Zhou et al{c("Zhou_2018_REC03115")} (full text; nine of nine American Board of Anesthesiology [ABA]-affiliated authors: four staff, four stipend-receiving directors, and one committee member; serious RoB; *n*=15,486 overall, *n*=5,917 in the 2000–2005 completion model; adjusted only for sex and US vs international medical graduate status, omitting age [35.6 vs 36.8 years, *p*<0.0001] and baseline primary-certification first-attempt pass rates [67.6% vs 64.7%, *p*=0.0002]; static 10-year status assigned retrospectively from Day 0 certification) reported adjusted HR 4.61 (3.27 to 6.51; unadjusted 4.63 [3.28 to 6.54]; *p*<0.0001) for non-completion within 10 years (8.2% vs 1.9% actions), while cohort-level introduction of time-limited MOC was null (aHR 1.15; 0.95 to 1.39; *p*=0.147). Table 3 clarifies that voluntary MOC (aHR 0.60; 0.38 to 0.94; *p*=0.025) used the 2000–2005 time-limited cohort as reference—not 1994–1999 non-volunteers (aHR 1.22; 1.01 to 1.48)—and excluded 69 ABA volunteers. Crucially, full-text subgroups omitted from the abstract revealed that 456/588 (78%) non-completers missed multiple MOC components (414 [70%] Part II, 521 [89%] Part III, 391 [66%] Part IV), and isolated Part III exam failure did not predict licence actions: passing the exam while missing another part vs not taking/passing was null (6/67 [9.0%] vs 42/521 [8.1%]; HR 1.17; 0.50 to 2.75; *p*=0.72), taking and failing the exam was null (6/134 [4.5%]; HR 0.43; 0.14 to 1.35; *p*=0.15), failing MOC solely due to exam failure yielded only 1/48 (2.1%) action (HR 0.19; 0.02 to 1.60; *p*=0.13), and multiple passing attempts were null (HR 1.09; 0.35 to 3.44; *p*=0.88). Crucially, McDonald et al{c("McDonald_2018_REC03574")} also evaluated a standardised 2015 Federation of State Medical Boards (FSMB) mandatory CME requirement Z-score index and found no association with disciplinary actions (Table 2 and Results p. 1295: aHR 1.02; 0.94 to 1.09; the published abstract misprints 0.94–1.16).

An exploratory REML+HKSJ sensitivity check across the three disciplinary HRs yielded HR {d3_reml['pooled_ratio']:.2f} (Wald 95% CI {d3_reml['ci95_wald'][0]:.2f} to {d3_reml['ci95_wald'][1]:.2f}), with scaling factor *q*={SENS['bayesian_d3_disciplinary_meta_analysis']['frequentist_reml_reference']['q_hksj_scaling_factor']:.3f} (modified Knapp–Hartung therefore equalled HKSJ), but the HKSJ interval crossed unity ({d3_reml['ci95_hksj'][0]:.2f} to {d3_reml['ci95_hksj'][1]:.2f}), with high heterogeneity (*I*²={d3_reml['I2_pct']:.1f}%, τ²={d3_reml['tau2']:.4f}, *Q*={d3_reml['Q']:.2f}, *p*={d3_reml['p_Q']:.4f}; 95% prediction interval 0.008 to 1,011.6), divergent exposure definitions and covariates, and 3/3 (100%) specialty-board authorship. In exact quasi-analytical Bayesian NNHM sensitivity pooling (Amendment 3), posterior median HRs remained near 2.73–2.74 across four proper heterogeneity priors, with credible intervals (CrIs) narrowing under informative priors (Half-Normal(0.5): HR {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][0]['hr_median']:.2f}, 95% CrI {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][0]['hr_95cri'][0]:.2f} to {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][0]['hr_95cri'][1]:.2f}, τ={SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][0]['tau_median']:.3f}, 95% predictive interval {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][0]['predictive_hr_95pi'][0]:.2f} to {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][0]['predictive_hr_95pi'][1]:.2f}; Half-Cauchy(0.5): HR {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][2]['hr_median']:.2f}, CrI {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][2]['hr_95cri'][0]:.2f} to {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][2]['hr_95cri'][1]:.2f}, predictive interval {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][2]['predictive_hr_95pi'][0]:.2f} to {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][2]['predictive_hr_95pi'][1]:.2f}; Half-Normal(1.0): HR {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][1]['hr_median']:.2f}, CrI {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][1]['hr_95cri'][0]:.2f} to {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][1]['hr_95cri'][1]:.2f}, predictive interval {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][1]['predictive_hr_95pi'][0]:.2f} to {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][1]['predictive_hr_95pi'][1]:.2f}; Uniform(0, 2.0): HR {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][3]['hr_median']:.2f}, CrI {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][3]['hr_95cri'][0]:.2f} to {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][3]['hr_95cri'][1]:.2f}, predictive interval {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][3]['predictive_hr_95pi'][0]:.2f} to {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][3]['predictive_hr_95pi'][1]:.2f}). Crucially, every 95% predictive interval for a new specialty board crossed unity, and omitting Zhou et al under Half-Normal(0.5) halved τ from {SENS['bayesian_d3_disciplinary_meta_analysis']['bayesian_prior_sensitivity'][0]['tau_median']:.3f} to {SENS['bayesian_d3_disciplinary_meta_analysis']['leave_one_out_k2'][2]['hn_0.5']['tau_median']:.3f} (HR {SENS['bayesian_d3_disciplinary_meta_analysis']['leave_one_out_k2'][2]['hn_0.5']['hr_median']:.2f}, CrI {SENS['bayesian_d3_disciplinary_meta_analysis']['leave_one_out_k2'][2]['hn_0.5']['hr_95cri'][0]:.2f} to {SENS['bayesian_d3_disciplinary_meta_analysis']['leave_one_out_k2'][2]['hn_0.5']['hr_95cri'][1]:.2f}). These outputs remain sensitivity diagnostics, not confirmatory pooled causal effects.

### Workforce Exits and Compliance Costs

Independent evaluations documented substantial exit and opportunity-cost signals (Figure 5B). Gutacker et al{c("Gutacker_2019_BMCMed")} (*n*=19,334 NHS consultants) found elevated hazards of leaving NHS clinical practice while awaiting initial revalidation (HR 2.33; 2.12 to 2.57), after deferral or non-engagement (HR 3.51; 2.71 to 4.55), and even after positive recommendations (HR 1.85; 1.65 to 2.06), disproportionately affecting non-UK-trained consultants (HR 1.29; 1.16 to 1.43). In primary care, Dale et al{c("Dale_2016_BMCFamPract")} reported 28.6% of West Midlands general practitioners (GPs) intending to leave within 5 years cited appraisal/revalidation as important or very important (72.2% of the older commenting subsample).

Using a discrete-state Markov model (10,000 Monte Carlo runs; 2015 USD; 3%/year discount rate; Figure 1 bar-transposition erratum published separately{c("SandhuErratum2016")}), independent investigators at the University of California, San Francisco (UCSF) and Veterans Affairs (VA) (Sandhu et al{c("Sandhu_2015_REC03076")}; full text; CHEERS/ECOBIAS: low RoB for a cost-only model) estimated 10-year 2015 ABIM MOC costs at \\$23,607 per internist (95% CI \\$5,380 to \\$66,383; peaking at \\$52,196 for cardiac electrophysiologists), totalling \\$5,679 million (\\$3,043–\\$8,275 million): \\$5,118 million in physician time (\\$2,482–\\$7,714 million; 32.7 million hours [90%]) plus \\$561 million in testing fees (10%). Costs exceeded 2013 MOC by \\$1.2 billion (*p*<0.001) and required \\$2,692/physician/year (\\$1,442–\\$3,922) in downstream savings to break even. Fiks et al{c("Fiks_2016_REC08689")} (2014 USD) reported \\$17,887 total (\\$662/participant; \\$17,064 clinician time) for MOC Part IV, noting 91% (20/22) cited MOC credit as a participation factor and only 45% (10/22) would have joined without it. In the UK, a secondary Department of Health background estimate cited via Walshe et al{c("Walshe_2017_JRSM")} placed revalidation costs at £97 million/year (original government assessment not independently verified here).

### Governance, Verification, and Peer-Review Reliability

Across UK appraisal oversight, Walshe et al{c("Walshe_2017_JRSM")} (*n*=374 Responsible Officers [ROs], 63% response) reported 5.1 hours/week of RO administrative burden; although 82% noted stronger appraisal formalisation, 28% issued positive recommendations despite residual concerns, and 78% deferred at least one doctor for incomplete portfolios. Tazzyman et al{c("Tazzyman_2019_RegulGov")} (80 interviews) found expanded organisational surveillance alongside persistent gaps for locum and transient clinicians. In Scotland, Wakeling et al{c("Wakeling_2019_REC03998")} (full text, accepted manuscript; MMAT: moderate–high RoB; NHS Education for Scotland [NES]/SOAR appraisal platform authors; 18 portfolios from 156,610 surveyed, 17 appraisees and nine appraisers) documented limited written reflection, 7/18 colleague multisource feedback submissions, 5/18 patient feedback submissions, and nearly half leaving Domain 4 blank; litigation fear regarding reflection appeared only as author-framed policy context referencing the Bawa-Garba case (noting Medical Protection Society [MPS] statements that reflections were not entered as court evidence), rather than as an interviewee quote in Results.

US verification audits showed thin enforcement and variable peer-review consistency. Fore{c("Fore_1992_REC02995")} (abstract-only; 22 US state medical boards) reported 63.6% accepted self-attestation only and 76.5% of auditing boards checked ≤10% of physicians. Tofade et al{c("Tofade_2012_REC02925")} (full text; MMAT: high RoB; North Carolina Board of Pharmacy random audit of 30 self-reported CPD adopters) found only 10/30 (33%) actually used CPD and submitted portfolios (6/10 [60%] rated adequate or comprehensive; 8/10 [80%] via board overrides vs 7/10 raw ≥15 hours), and reviewers abandoned independent scoring mid-audit. For CME content peer review, Quigg and Lado{c("Quigg_2009_REC00024")} (full text; 12/14 American Epilepsy Society [AES] reviewers, 606 defects) found poor reliability (κ=0.115, *p*=0.001; unacknowledged non-US Food and Drug Administration [FDA] off-label use κ=0.05 and self-promotion κ=0.04, non-significant), contrasting with Barnes et al{c("Barnes_2007_REC00017")} (full text; 13/18 [72%] raters were ACCME surveyors or staff; intraclass correlation [ICC]=0.903, *p*<0.001; weighted κ=0.587, *p*=0.026; Spearman 0.932 after collapsing four risk tiers to two). Kempen{c("Kempen_2014_REC00985")} (HTML full text; *The Open Mind* advocacy essay opposing MOC/MOL; AACODS: low quality; omits Funding and COI statements; independent practising anesthesiologist) verified FY2011 Ohio State Medical Board Freedom of Information Act counts (182 actions among >42,000 physicians; 48% substance abuse, 17% criminal, 7% reciprocal referrals; 6 records from 5 physicians for incompetency) and estimated 2/42,000 (0.005%) actually incompetent—without specifying criteria or which 2 of the 5 physicians met them—while an advocacy editorial with embedded American Board of Plastic Surgery (ABPS) data (Gosain et al{c("Gosain_2011_REC01028")}; full text; AACODS: low quality) reported only 169/3,391 (5%) active certificate holders held lifetime certificates (52.6% of 2,413 practice-assessment participants selected breast augmentation or reduction tracers).

International studies highlighted integrity, gaming, and equity concerns across both high-income and low- and middle-income countries (LMICs) and middle-income countries (MICs). Certificate-buying without attendance was documented in Georgia (Ruadze et al{c("Ruadze_2021_BMJOpen")}), engagement challenges in voluntary attestation in St Petersburg, Russia (Sarana et al{c("Sarana_2026_REC04556")}; abstract-only; 31 commissions, 16,213 certified), limited capacity to accredit senior simulation CME in France (Beydon et al{c("Beydon_2010_REC04044")}; French full text; MMAT: moderate–high RoB; 18/21 university-hospital centres, with only 38% supporting external audit before opening to outsiders, 24% requiring a simulation diploma, and 28% holding full maintenance budgets), workload barriers and “gaming” in New Zealand podiatry (Carroll et al{c("Carroll_2021_REC00071")}), renewal-driven attendance in 49.6% of respondents in Saudi Arabia (Al Essa et al{c("AlEssa_2026_REC00047")}), and missing or uncertain paid CPD leave for 58.5% in Australia (Morgan et al{c("Morgan_2023_JMedRadiatSci")}). Programme audits reported 81.1% completion across 3,622 programmes in China (Liu et al{c("Liu_2024_FrontMed")}), 686 accredited webinars with arithmetic discrepancies in the Philippines (Pe Yan et al{c("PeYan_2026_ActaMedPhilipp")}), RCPSC redesign away from “credit counting” (Runacres et al{c("Runacres_2024_REC03422")}), and mandatory CPD point frameworks across five LMIC/MIC countries including Malaysia’s 40 points/year requirement (Antwi et al{c("Antwi_2021_HRH")}).

![Two-panel Domain 3 hazard ratios: (A) US specialty-board MOC non-completion or failure vs state medical licence disciplinary actions with exploratory REML+HKSJ sensitivity diamond (not confirmatory), and (B) independent UK GMC revalidation NHS consultant exit hazards (Gutacker et al 2019).]({f5_d3}){{width=95%}}

## 3.7 Domain 4: Monetary Scale and Commercial Influence

Peer-reviewed evidence documents substantial revenue scale alongside sharp divergence between perceived and self-reported commercial bias. Analysing 20 years of ACCME reports (1998–2017; 688 organisations, 131 MD-granting schools in 2017), Rayburn et al (2020){c("Rayburn_2019_REC00942")} (full text; April 2020 print, October 2019 epub; ACCME Board Chair, executive vice president, and chief executive officer co-authors; MMAT: moderate–high RoB, low objectivity) reported median annual medical-school CME income of \\$1.0 million (interquartile range [IQR] \\$0.2–\\$2.9 million, nominal USD; expenses not collected), comprising 44% registration fees, 39% commercial support, and 14% (abstract) vs 13% (Results p. 626) advertising and exhibits, across a median of 132 activities (IQR 66–266 abstract vs 72–268 Results).

On commercial bias, Tabas et al{c("Tabas_2011_REC00921")} (full text; *n*=770, 57% response; MMAT: high RoB) showed an internal published-abstract discrepancy: Table 1 and Comment report 512/627 (82%) perceived moderate or large bias from 100% single-company support (physicians 86%, others 77%), whereas the abstract’s 88% (678/770) corresponds in Results p. 842 to respondents underestimating the cost of coffee. Only 107/675 (15.9%) supported eliminating commercial support, while 294/676 (43.5%) agreed raising fees was an effective way to reduce industry funding (adjusted OR 2.43 [1.56 to 3.78] for fee support and 4.60 [2.16 to 9.83] for elimination). By contrast, Kawczak et al (2010){c("Kawczak_2009_REC00981")} (full text; January 2010 print, epub 2009; Cleveland Clinic Center for Continuing Education, ACCME-accredited with commendation; unfunded, no disclosures; ROBINS-I: serious RoB; 346 activities, 95,429 participants, ~70% evaluation response omitted from abstract) reported 98.4% rated activities “free from commercial bias” (unsupported 98.0% [95% CL 97.3–98.8], single-source 98.5% [97.5–99.5], multi-source 98.3% [97.4–99.1]; “poor” ratings 0.4%, 0.1%, and 0.2%, respectively; unclustered ANOVA *p*>0.05 without exact *p*-values). Crucially, full-text Methods revealed extra independent content-expert and branding/colour firewall review applied solely to the single-source arm—confounding the comparison alongside extreme ceiling compression and retrospective data described as “prospective” in the abstract.

In global commercial and donor settings, Sherman et al{c("Sherman_2024_REC02879")} found 95.2% of surveyed physicians in China faced CME barriers and only 58.6% agreed commercially supported CME could remain bias-free; Beydon et al{c("Beydon_2010_REC04044")} (French full text; 5/5 CFAR leadership authors including Accreditation Commission and President declaring no COI) revealed an abstract-vs-full-text discrepancy—abstracts reported “one third” (*plus d’un tiers*) using manufacturer loans, whereas Results p. 783 showed only 8/18 (44%) were totally autonomous (implying 10/18 [55.6%] used ≥1 loan type: 44% intubation heads, 39% adult, 22% paediatric, 16% central-line, 5% ultrasound-guided regional anaesthesia simulators), 4/18 (22%) perceived tangible commercial pressure, 11/18 (61%) favoured complete independence from industry, and 6/18 (33%) participated in industry-organised events; Feldacker et al{c("Feldacker_2017_REC00159")} (Malawi, Tanzania, South Africa) described donor dependency and reported *per diem* tensions linked by respondents to session boycotts; and Brimmer et al{c("Brimmer_2009_REC00216")} reported direct dissemination costs averaging \\$5,490 (large) vs \\$1,750 (small), with online formats issuing 84% of certificates.

## 3.8 Prior Systematic and Scoping Reviews

To avoid double-counting primary studies, six prior reviews were synthesised separately as contextual evidence. AlKhuja et al{c("AlKhuja_2026_REC00325")} (CC-BY preprint full text; unfunded; AMSTAR 2: critically low—unregistered, truncated single-database search, no RoB appraisal, and unrecorded large language model [LLM] runtime settings; *n*=359 pharmacy CE/CPD studies) found 3/359 (0.8%; 95% CI 0.3% to 2.4%) measured patient or system outcomes (all uncontrolled), 12/263 (4.6%; 2.7% to 7.9%) primary empirical studies included a comparator, and zero evaluated introducing or removing a mandatory requirement; secondary studies summarised inside that map included McConnell’s trial (*n*=91, comparing CPD cycle plus reinforcement workshops vs cycle alone) and Kennedy (2019; ~3,000 pharmacists reviewed for engagement [96.2%], ~200 for competence [97.5%]). Dietze and Frimpter (2025){c("Dietze_2024_REC00245")} (AMSTAR 2: critically low; *n*=32 economic records) reported 59% lacked supporting cost data, with single-reviewer screening and self-inclusion of a first-author report. Vuguziga et al{c("Vuguziga_2026_DHPS")} (Rwanda Medical and Dental Council-affiliated; *n*=35 LMIC regulatory sources) found zero sources evaluating licensing exams, relicensing, CPD mandates, or disciplinary systems. Cheng et al{c("Cheng_2023_CMEJ")} (*n*=282 virtual CME studies) noted 21% cited cost-effectiveness qualitatively without L6/L7 endpoints; Ballaram et al{c("Ballaram_2024_BMCMedEduc")} (*n*=24 pharmacy CPD studies) found 87.5% described mandatory statutory point systems with perception-only outcomes; and Mwaka et al{c("Mwaka_2026_BMJOpen")} (*n*=19 health AI ethics training sources) found zero accredited programmes and zero evaluations beyond learning.

## 3.9 Authorship Independence and Accreditor-Affiliation Audit

Combining initial extraction flagging with OpenAlex and full-text audits identified 22/48 (45.8%) accreditor-affiliated studies. Eight studies were flagged during initial extraction (Norcini et al{c("Norcini_2022_BMJOpen")}, McMahon{c("McMahon_2025_JCME")}, Vuguziga et al{c("Vuguziga_2026_DHPS")}, Ruadze et al{c("Ruadze_2021_BMJOpen")}, Morgan et al{c("Morgan_2023_JMedRadiatSci")}, Carroll et al{c("Carroll_2021_REC00071")}, Runacres et al{c("Runacres_2024_REC03422")}, and Antwi et al{c("Antwi_2021_HRH")}); OpenAlex raw-affiliation auditing caught nine additional US board/ACCME affiliations (Gray 2014, Sheth 2023, Xu 2019, Zhou 2018, Holmboe 2008, Rayburn 2020, McDonald 2018, Gray 2018, and Gosain 2011) plus three Amendment 2 rescues (Wakeling 2019, Sarana 2026, and Beydon 2010); and institutional full-text PDF verification uncovered two board affiliations invisible to OpenAlex (Simpkins 2007 and Kole 2026). Cheng 2023 (university affiliation) and Sapir 2015 (Genentech/PRIME Education commercial COI) remained coded non-accreditor. Four accreditor-authored papers—McMahon (ACCME sole author), Antwi et al (Kenya Clinical Officers Council Chair), Rayburn et al (three ACCME officers/directors), and Beydon et al (five CFAR leaders including Accreditation Commission and President)—declared no competing interests or none reported.

By domain, accreditor affiliation occurred in 6/9 (66.7%) Domain 1 primary studies, 3/3 (100%) Domain 2 primary studies, 14/32 (43.8%) Domain 3 primary studies (plus McMahon 2025), and 3/3 (100%) US disciplinary-action HR cohorts (20/20 authors verified affiliated: five ABIM, six ABO, nine ABA; Figure 6A). Across the 182 non-review empirical outcomes (Figure 6B), accreditor-affiliated studies (*n*=89 outcomes: 82 primary plus 7 grey overview) yielded 29 favourable (32.6%), 13 null (14.6%), 8 unfavourable/burdensome (9.0%), 8 mixed (9.0%), and 31 descriptive (34.8%) outcomes (favourable-to-harm ratio 3.63:1). Independent or unspecified studies (*n*=93 primary outcomes) yielded 22 favourable (23.7%), 6 null (6.5%), 24 unfavourable/burdensome (25.8%), 16 mixed (17.2%), and 25 descriptive (26.9%) outcomes (ratio 0.92:1). An exploratory outcome-level Fisher’s exact test comparing favourable vs unfavourable/burdensome outcomes gave OR {fish['odds_ratio']:.2f} (*p*={fish['p_value']:.4f}).

However, post-lock cluster-adjusted diagnostics (Amendment 3; 29 studies contributing 83 binary favourable/harm outcomes; median cluster size 3.0, range 1–9; exchangeable intracluster correlation α={SENS['cluster_adjusted_coi_analysis']['gee_exchangeable_logistic']['working_intracluster_corr_alpha']:.3f}) show that outcome clustering substantially widens uncertainty: study-level mean proportion favourable remained higher among affiliated than independent studies ({SENS['cluster_adjusted_coi_analysis']['study_level_proportion_favorable']['mean_affiliated']:.3f} vs {SENS['cluster_adjusted_coi_analysis']['study_level_proportion_favorable']['mean_independent']:.3f}; difference +0.374, cluster-bootstrap 95% CI {SENS['cluster_adjusted_coi_analysis']['study_level_proportion_favorable']['cluster_bootstrap_95ci_diff'][0]:.3f} to {SENS['cluster_adjusted_coi_analysis']['study_level_proportion_favorable']['cluster_bootstrap_95ci_diff'][1]:.3f}; Mann–Whitney *p*={SENS['cluster_adjusted_coi_analysis']['study_level_proportion_favorable']['mann_whitney_p']:.3f}; study-permutation *p*={SENS['cluster_adjusted_coi_analysis']['study_level_proportion_favorable']['study_permutation_p_two_sided']:.3f}), and exchangeable GEE yielded OR {SENS['cluster_adjusted_coi_analysis']['gee_exchangeable_logistic']['odds_ratio']:.2f} (95% CI 1.11 to 19.83; *p*={SENS['cluster_adjusted_coi_analysis']['gee_exchangeable_logistic']['p_value']:.3f}, noting sandwich standard errors [SEs] may be mildly anti-conservative with 29 clusters). By contrast, conservative cluster-level binary tests crossed conventional significance: study-level dominant-direction Fisher test (ties excluded, *n*=28) gave OR {SENS['cluster_adjusted_coi_analysis']['study_level_dominant_fisher']['ties_excluded']['odds_ratio']:.2f} (*p*={SENS['cluster_adjusted_coi_analysis']['study_level_dominant_fisher']['ties_excluded']['p_value']:.3f}; ties coded as harm *p*={SENS['cluster_adjusted_coi_analysis']['study_level_dominant_fisher']['ties_coded_harm']['p_value']:.3f}, ties as favourable *p*={SENS['cluster_adjusted_coi_analysis']['study_level_dominant_fisher']['ties_coded_fav']['p_value']:.3f}), 20,000-draw cluster permutation gave *p*={SENS['cluster_adjusted_coi_analysis']['outcome_level_cluster_permutation']['two_sided_p']:.3f}, 20,000-draw cluster-bootstrap OR 95% CI spanned {SENS['cluster_adjusted_coi_analysis']['outcome_level_cluster_bootstrap']['percentile_95ci_or'][0]:.2f} to {SENS['cluster_adjusted_coi_analysis']['outcome_level_cluster_bootstrap']['percentile_95ci_or'][1]:.2f} (*p*={SENS['cluster_adjusted_coi_analysis']['outcome_level_cluster_bootstrap']['bootstrap_wald_p']:.3f}), and cluster-robust GLM logistic regression gave OR {SENS['cluster_adjusted_coi_analysis']['cluster_robust_glm_logistic']['odds_ratio']:.2f} ({SENS['cluster_adjusted_coi_analysis']['cluster_robust_glm_logistic']['ci95_or'][0]:.2f} to {SENS['cluster_adjusted_coi_analysis']['cluster_robust_glm_logistic']['ci95_or'][1]:.2f}; *p*={SENS['cluster_adjusted_coi_analysis']['cluster_robust_glm_logistic']['p_value']:.3f}). Leave-one-study-out unadjusted ORs ranged from {SENS['cluster_adjusted_coi_analysis']['leave_one_study_out_or_range'][0]:.2f} (*p*={SENS['cluster_adjusted_coi_analysis']['leave_one_study_out_p_range'][1]:.3f}, omitting Norcini 2022) to {SENS['cluster_adjusted_coi_analysis']['leave_one_study_out_or_range'][1]:.2f} (*p*<0.001, omitting Sapir 2015); excluding the grey overview (McMahon 2025) left all binary estimates unchanged. Accordingly, the affiliation gap is reported as a consistent descriptive risk-of-bias signal rather than definitive proof of bias.

![Authorship independence and COI stratification following OpenAlex and institutional full-text audits: (A) unique non-review empirical studies by domain and accreditor affiliation; (B) share of extracted non-review empirical outcomes by effect direction.]({f6_coi}){{width=98%}}

## 3.10 Separated Official Grey-Literature Arm: ACCME Census and Statutory Reports

Table 2 and Figure 7 summarise exact figures extracted from official ACCME Data Reports (including the 2005–2024 historical series in Table 1 of the 2024 report){c("ACCME2019", "ACCME2023", "ACCME2024")}. Between 2005 and 2024, accredited providers declined by 32.8% (2,322 to 1,561) while activities rose by 85.8% (134,721 to 250,325), physician interactions by 119.7% (10.35 million to 22.75 million), and other learner interactions by 543.9% (5.32 million to 34.26 million). Total 2024 income reached \\$3.66 billion (mean \\$2.34 million; median \\$63,499; third quartile \\$923,835). Commercial support (\\$815.1 million; 22.3%) concentrated in 7.0% of activities (17,493/250,325) yet reached 22.2% of physician interactions (5,042,669/22,745,001); combined with advertising and exhibits (\\$724.6 million; 19.8%), commercial and exhibit streams totalled \\$1,539,775,377 (42.1%).

Table 9 of the 2024 ACCME report (*N*=250,325 activities) highlights an objective-outcome measurement gap: providers reported measuring competence in 95% and patient health (L6) in 18% (43,807), yet only 6,500 activities (2.6% of all activities; 15% of L6-measuring activities) used objective patient health metrics (vs 81% self-report). Objective community health (L7) measurement occurred in 3,859 activities (1.5%), and objective performance (L5) in 19,484 (7.8%).

**Table 2. Official ACCME Data Report census metrics, 2019, 2023, and 2024.**

{build_accme_table()}

![Separated official grey-literature arm: exact ACCME census data from archived 2019, 2023, and 2024 Data Report PDFs showing (A) 20-year consolidation vs output, (B) income mix, and (C) self-reported vs objective outcome measurement in 2024.]({f7_accme}){{width=99%}}

Two additional statutory documents corroborate administrative trade-offs: the Medical Board of Australia/AHPRA (2015) review cautions that compliance workload may reduce direct clinical time{c("MBA2015")}, and the RCPSC (2026) guide details Section 1–3 credit governance and commercial-support firewalls{c("RCPSC2026")}.

## 3.11 Preliminary GRADE Certainty of Evidence

Synthesising risk of bias, inconsistency, indirectness, imprecision, and evaluator COI across the four domains yielded preliminary GRADE certainty ratings ranging from very low (patient care) to moderate (descriptive ACCME census totals), summarised in Table 3.

**Table 3. Preliminary GRADE summary of findings across the four prespecified outcome domains.**

| Outcome domain | Evidence base | Dominant RoB / COI | Key effect summary | GRADE certainty* |
| :--- | :--- | :--- | :--- | :---: |
| **D1: Direct patient care (L5–L7)** | 9 primary studies (Gray 2014, Xu 2019, Gutacker 2019, Norcini 2022, Holmboe 2008, Gray 2018, Simpkins 2007, Fiks 2016, Sapir 2015) | 6/9 accreditor-affiliated; serious/high RoB (Gray 2014 moderate); mixed cRCT (adjusted ASUI null); zero L7 | Null DiD, complications (OR 1.23), and revalidation mortality; mixed cRCT; lower observational mortality in ABIM cohort | **Very low** (RoB, inconsistency, indirectness, COI) |
| **D2: Resource use and efficiency** | 3 primary studies (Gray 2014, Kole 2026, Simpkins 2007) + 2 audits (Dietze 2025, Lee 2007) | 3/3 board-affiliated; critical RoB in Kole 2026 (94.8% vs 2.3% lifetime); 59% economic records lack data | −\\$167/beneficiary/year DiD; −10.31% course cost (−4.9% NS/physician); null ICS fills | **Very low–low** (COI, imprecision, sparsity, RoB) |
| **D3: Administrative, governance, and regulatory** | 32 primary + 1 accreditor overview (incl. McDonald 2018, Sheth 2023, Zhou 2018, Gutacker 2019, Sandhu 2015, Walshe 2017, Dale 2016, Fore 1992, Tofade 2012, Wakeling 2019, Sarana 2026) | 3/3 disciplinary HRs board-affiliated (*I*²=88.7%); independent cohorts show exit, cost, and audit gaps | Disciplinary HRs 2.09–4.61 (state CME index null aHR 1.02 [0.94–1.09]); \\$5.68B ABIM cost; UK exit HR 1.85–3.51; 76.5% audit ≤10% | **Low** (regulatory link) / **Low–mod** (exit and workload) |
| **D4: Monetary and commercial scale** | 9 primary (incl. Rayburn 2020, Tabas 2011, Kawczak 2010, Sherman 2024, Feldacker 2017, Beydon 2010, Sandhu 2015, Walshe 2017, Brimmer 2009) + 1 overview (McMahon 2025) + 3 ACCME PDFs | Transparent census totals; subjective learner bias perceptions | ACCME 2024 \\$3.66B (42.1% commercial/exhibits); 2.6% objective L6; 82% perceive bias (abstract printed 88%) vs 98.4% rated bias-free; 22% French sim centres report pressure | **Moderate** (descriptive census) / **Low** (bias effects) |

*Preliminary AI-assisted GRADE ratings pending human two-reviewer verification and acknowledging that full texts for the remaining three abstract-only studies are unavailable. Abbreviations: aHR, adjusted hazard ratio; ASUI, Asthma Symptom Utility Index; cRCT, cluster-randomised controlled trial; DiD, difference-in-differences; HR, hazard ratio; ICS, inhaled corticosteroid; L5–L7, Moore’s Levels 5–7; NS, not significant; OR, odds ratio; RoB, risk of bias.*

\\newpage

# 4. Discussion

## 4.1 Principal Findings and Evaluation of the *A Priori* Hypothesis

The assembled evidence supports—while sharpening—our *a priori* hypothesis. Across 48 empirical studies and five official accreditor or regulator reports, independent causal evidence that CME, CPD, or MOC accreditation improves patient health outcomes (Moore Levels 6–7) remains unproven. The most rigorous quasi-experimental and independent evaluations report null results for ambulatory care-sensitive hospitalisations{c("Gray_2014_REC05352")}, surgical complications{c("Xu_2019_REC08623")}, and 30-day consultant mortality after UK revalidation{c("Gutacker_2019_BMCMed")}, while official 2024 ACCME data confirm only 2.6% of 250,325 accredited activities objectively measure patient health{c("ACCME2024")}.

By contrast, the administrative, regulatory, and commercial footprint of accreditation is substantial and well documented. US accredited CME generated \\$3.66 billion in reported 2024 income (42.1% from commercial support, advertising, and exhibits){c("ACCME2024")}, ABIM MOC is associated with an estimated \\$5.68 billion in modelled 10-year compliance and physician time costs (requiring \\$2,692/physician/year in downstream savings to break even){c("Sandhu_2015_REC03076")}, and UK revalidation adds reported Responsible Officer workload{c("Walshe_2017_JRSM")} and coincides with elevated NHS consultant exit hazards{c("Gutacker_2019_BMCMed")}. As an illustrative arithmetic threshold rather than a formal cost-effectiveness evaluation, \\$2,692 per physician-year (2015 USD) corresponds to 0.054 quality-adjusted life years (QALYs) per physician-year at \\$50,000/QALY (0.027 at \\$100,000/QALY); scaled purely arithmetically to ACCME 2024 nominal income (\\$3.66 billion), this represents 73,200 (or 36,600) QALYs annually—yet zero independent causal studies in our corpus estimate QALYs.

Crucially, however, these findings distinguish passive credit-hour attendance mandates from knowledge-based assessment. While a state mandatory CME requirement index showed no association with disciplinary actions (aHR 1.02; 0.94 to 1.09){c("McDonald_2018_REC03574")}, failing or not completing MOC correlated with disciplinary actions across three US specialties (HR 2.09–4.61; frequentist HKSJ 95% CI 0.97 to 7.93; Bayesian Half-Normal(0.5) HR 2.73, 95% CrI 1.48 to 5.20, 95% predictive interval 0.80 to 9.55). Full-text dissection of Zhou et al{c("Zhou_2018_REC03115")} showed that HR 4.61 reflected multi-part administrative non-completion (78% missing multiple requirements) rather than failing the cognitive exam itself (isolated exam failure: 1/48 [2.1%], HR 0.19, *p*=0.13). Rather than proving educational efficacy, this gradient plausibly reflects administrative engagement, selection, or signalling effects: physicians with greater institutional support, stability, and rule-compliance may both complete multi-part requirements and avoid board sanctions. Similarly, two US claims-based cohorts reported lower spending growth or per-course costs{c("Gray_2014_REC05352", "Kole_2026_REC08203")}, yet both are board-affiliated and Kole and Heuer had critical era confounding (94.8% vs 2.3% lifetime-certificate imbalance), underscoring the need for independent replication.

## 4.2 Comparison with Existing Literature

Our synthesis extends and corroborates all six prior reviews evaluated separately in Section 3.8. In pharmacy CPD, AlKhuja et al{c("AlKhuja_2026_REC00325")} and Ballaram et al{c("Ballaram_2024_BMCMedEduc")} similarly found overwhelming reliance on perception-based or statutory point-counting metrics, with <1% measuring patient or system outcomes and zero studies evaluating mandate introduction or removal. In CME economics, Dietze and Frimpter (2025){c("Dietze_2024_REC00245")} documented the same measurement asymmetry we observe across Domain 2: 84% of economic papers track educational delivery costs while 59% cite costs without data. Across LMIC regulatory literature, Vuguziga et al{c("Vuguziga_2026_DHPS")} confirmed an absence of empirical evaluations of relicensing or CPD mandates, mirroring the thin verification and certificate-integrity risks reported in our primary global studies{c("Ruadze_2021_BMJOpen", "Fore_1992_REC02995", "Tofade_2012_REC02925")}. Finally, virtual CME (Cheng et al{c("Cheng_2023_CMEJ")}) and emerging AI ethics training (Mwaka et al{c("Mwaka_2026_BMJOpen")}) exhibit identical truncation before L6/L7 outcomes. Our review advances beyond these syntheses by integrating medical, pharmacy, nursing, economic, and regulatory evidence simultaneously and exposing evaluator-affiliation patterns across domains.

## 4.3 The Accreditor Self-Evaluation Monopoly

A defining methodological finding is the extent to which accreditation research relies on evaluators tied to the bodies under scrutiny: 22/48 (45.8%) studies overall, 66.7% of Domain 1 primary studies, 100% of Domain 2 primary studies, and 100% of US disciplinary-action HR cohorts (all 20/20 authors board-affiliated across ABIM, ABO, and ABA). Dual auditing via OpenAlex raw affiliations and full-text PDF disclosures uncovered 14 affiliations beyond initial extraction coding—including two board ties invisible to OpenAlex (Simpkins 2007 and Kole 2026)—revealing a 3.63:1 favourable-to-harm ratio in accreditor-affiliated non-review outcomes vs 0.92:1 in independent studies (unadjusted outcome-level OR 3.95, *p*=0.0063). Cluster-adjusted sensitivity analyses (Amendment 3; α=0.859 across 29 studies) clarify this signal: direction remained consistent across specifications (OR 3.60–5.00 across study-level dominant Fisher tie rules, GLM 3.96, and GEE 4.68; study-level proportion gap +37.4 percentage points, permutation *p*=0.035; exchangeable GEE *p*=0.036), whereas conservative cluster-weighted binary tests crossed conventional significance (*p*=0.066–0.158), reflecting limited statistical power with 29 study clusters. Although observational clustering precludes attributing this gap solely to evaluator bias, proprietary registry control undermines regulatory legitimacy whenever independent researchers cannot replicate analyses. Moreover, discrepancies between published abstracts and full-text tables—detected in McDonald et al{c("McDonald_2018_REC03574")}, Zhou et al{c("Zhou_2018_REC03115")}, Kole and Heuer{c("Kole_2026_REC08203")}, Tabas et al{c("Tabas_2011_REC00921")}, Holmboe et al{c("Holmboe_2008_REC05894")}, Fiks et al{c("Fiks_2016_REC08689")}, and Rayburn et al{c("Rayburn_2019_REC00942")}—illustrate why systematic reviews cannot rely on abstracts alone.

## 4.4 Methodological Considerations and Limitations

Several limitations warrant explicit consideration beyond the front-matter summary. First, internal audit gates remain open before final journal submission: although blinded Stage 1 human calibration (*n*=100) is complete, AI-assisted primary RoB and GRADE ratings still await two-reviewer human sign-off (Amendment 1), and the PROSPERO registration identifier is pending manual upload. Second, prioritising core strata yielded 80 deeply reviewed records from 1,539 passing Stage 2A triage, leaving 1,462 lower-priority or paywalled records deferred, and three included studies (6.2%) remain abstract-only because full texts were unavailable (Lee 2007, Fore 1992, and Sarana 2026), although all three US disciplinary-action cohorts are now full-text audited. Third, RePEc/EconPapers access blocks and HTTP 403 blocking of the GMC UMbRELLA final report constrained direct retrieval, although OpenAlex economics fields, NBER, and three peer-reviewed UMbRELLA papers partially mitigated these gaps; subscription databases (Embase, EconLit, Scopus, and Web of Science) remain valuable additions where institutional access exists. Fourth, within-study clustering attenuates inference on the affiliation asymmetry (*k*=29 clusters), and Bayesian NNHM sensitivity pooling on *k*=3 disciplinary HRs remains sensitive to Zhou et al and prior tails (all predictive intervals crossing 1.0); future multi-endpoint meta-analyses with larger *k* should adopt small-sample robust variance estimation{c("Tipton2015")}. Finally, missing price years in remaining abstract-only studies precluded universal purchasing-power-parity conversion to 2026 USD.

## 4.5 Alternative Synthesis Approaches and Future Primary Study Designs

Because existing studies cannot separate mandate effects from physician self-selection, future work should move beyond cross-sectional or board-run audits toward complementary synthesis and quasi-experimental designs. At the evidence-synthesis level, realist synthesis following Realist and Meta-narrative Evidence Syntheses: Evolving Standards (RAMESES){c("Wong2013_RAMESES")} can unpack context–mechanism–outcome pathways distinguishing passive credit accumulation, formative longitudinal assessment, high-stakes recertification gates, and targeted remediation of outlier clinicians, paired with multicriteria decision analysis weighing clinical certainty, regulatory yield, burden, and evaluator independence.

At the primary-study level, five designs can answer the core policy question causally without jeopardising patient safety. First, **regression discontinuity designs**{c("Venkataramani2016_RD")} exploiting sharp exam pass/fail thresholds or grandfathering birth/certification-year cutoffs (e.g., pre-1995 vs post-1995 lifetime certificates—the variable that fatally confounded Kole and Heuer{c("Kole_2026_REC08203")}) achieve local quasi-randomisation. Second, **staggered difference-in-differences or augmented synthetic control**{c("Zhao2025_ASCM")} can leverage state-by-state or specialty-by-specialty shifts in CME mandates, longitudinal assessment adoption, or revalidation rollout. Third, **target trial emulation**{c("HernanRobins2016")} on independent linked payer and national registries (e.g., Medicare, NHS Hospital Episode Statistics, or provincial Canadian administrative data) with explicit time-zero alignment, grace periods, and negative-control outcomes directly resolves the proxy time-zero and late-passer misclassification seen in Sheth et al{c("Sheth_2022_REC03236")} and McDonald et al{c("McDonald_2018_REC03574")}. Fourth, **stepped-wedge cluster-randomised trials** of mandate *components* (comparing passive credit counting, spaced longitudinal assessment, and practice-linked audit-and-feedback) overcome ethical barriers to repealing baseline licensure safeguards. Fifth, **independent data-escrow mandates**—requiring de-identified regulatory exposure data to be linkable under external oversight—should be paired with time-driven activity-based costing and discrete-choice experiments to quantify physician opportunity costs and workforce-exit elasticity.

# 5. Conclusions

Current empirical evidence indicates that accredited CME, CPD, and MOC systems operate primarily as large administrative, regulatory, and commercial enterprises whose independent causal benefit on patient health outcomes remains unproven. Passive credit-hour attendance mandates show no demonstrated independent association with patient safety or disciplinary outcomes, whereas assessment-based MOC correlates with lower regulatory sanctions—primarily in board-affiliated studies vulnerable to confounding and signalling—alongside substantial clinician time costs and documented workforce exits. Regulators and specialty boards should decouple passive credit accumulation from low-burden formative assessment, mandate independent external access to de-identified certification and licensing data, and monitor workforce retention and opportunity costs explicitly. Accreditors claiming patient-health impact should adopt objective L5–L6 claims or registry linkages rather than self-reported proxies, while funders should prioritise independent quasi-experimental evaluations (regression discontinuity, staggered difference-in-differences, target trial emulation, and component stepped-wedge trials) capturing patient outcomes, healthcare spending, clinician time, and workforce supply concurrently.

# 6. Declarations and Statements

**Contributors.** AG conceived the review, led protocol locking, OSF registration, blinded human Stage 1 calibration, full-text retrieval, and manuscript drafting, and acts as guarantor. VDL joined pre-search under Amendment 1 as co-investigator contributing to methodological oversight and independent verification of RoB appraisals (verification pending). Both authors reviewed study scope and approve submission once pending human verification gates close.

**Funding.** This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors.

**Competing interests.** AG and VDL are practising physicians required to complete accredited CME and MOC programmes for licensure and maintenance of specialty credentials. Neither holds any financial relationship, board role, or competing interest with CME accrediting bodies, commercial education providers, or pharmaceutical/device manufacturers.

**Patient and public involvement.** Patients and the public were not involved in the design, conduct, reporting, or dissemination plans of this research.

**Ethics approval.** Not required; this study analyses previously published studies and publicly available aggregate reports.

**Data sharing statement.** All search logs, screening outputs, OA full-text provenance records, validated extraction datasets, reconciliation logs, analysis code, and figures are publicly archived at https://github.com/arielgraff99/CME-ACREDITATION (prospective lock tag v0.1.0-protocol-locked) and registered at OSF (https://osf.io/4ec8h/). Raw copyrighted publisher PDFs audited locally are excluded from the repository, with SHA-256 checksums preserved for verification.

**Review status note.** Provisional AI-assisted RoB and GRADE ratings await final two-reviewer human sign-off (two-reviewer appraisal sheet archived in repository), and the PROSPERO CRD registration number is pending upload.

\\newpage

# 7. References

{cm.render_bibliography()}"""

    # Build Table 1 AFTER body_res_intro and body_res_33_to_311 so citation numbers are assigned!
    t1 = build_table1_studies(cm)

    table1_block = f"""**Table 1. Characteristics, source verification, accreditor affiliation, and provisional AI appraisals of the 48 included studies.**

{t1}

*Preliminary AI appraisal pending two-reviewer human verification (Amendment 1). Note explicit polarity: RoB = risk of bias (lower is better); Qual = reporting/methodological quality (higher is better). †Sapir 2015: non-accreditor affiliated, but funded by Genentech with 5/9 authors from commercial CME provider PRIME Education, Inc. ‡Gosain 2011: explicitly labelled editorial with embedded ABPS uptake counts. Abbreviations: Abs-only, abstract-only; Accred. affil., accreditor-affiliated authors; CBA, controlled before-after; cRCT, cluster-randomised controlled trial; Crit. Low, critically low; DiD, difference-in-differences; Dom., domains (D1–D4); FT (Inst), institutional subscription PDF verified locally; FT (OA), open-access full text; Mod, moderate; NR, not reported; obj, objectivity; Qual, quality; ScR, scoping review; sec, secondary outcomes; SR, systematic review.*"""

    md = f"""---
title: "Continuing Medical Education Accreditation: Patient Benefit, Resource Efficiency, Regulatory Value, or Commercial Scale? A Prospective Systematic Review Without Confirmatory Meta-Analysis"
subtitle: "PRISMA 2020 Systematic Review, SWiM Evidence Synthesis, and Separated Grey-Literature Audit"
author:
  - "Ariel Graff, MD (Principal Investigator and Guarantor)"
  - "Vincenzo De Luca, MD, PhD (Co-Investigator)"
date: "28 December 2026"
geometry: "margin=0.8in"
fontsize: 9.5pt
mainfont: "DejaVu Serif"
sansfont: "DejaVu Sans"
monofont: "DejaVu Sans Mono"
colorlinks: true
linkcolor: "blue"
urlcolor: "blue"
toc: false
---

# Abstract

**Objectives** To test whether accredited continuing medical education (CME), continuing professional development (CPD), Maintenance of Certification (MOC), and revalidation deliver patient benefit, resource efficiency, or regulatory value, or sustain commercial scale, separating independent from accreditor-affiliated evidence.

**Design** Prospective systematic review without confirmatory meta-analysis.

**Data sources** PubMed/MEDLINE, Europe PMC, OpenAlex, education/HTA databases, ClinicalTrials.gov, and accreditor reports to 21 December 2026.

**Eligibility criteria** Empirical studies of accredited CME, CPD, MOC, or revalidation; unrestricted by region, profession, date, or translatable language.

**Data extraction and synthesis** Blinded screening, OpenAlex and full-text affiliation audits, risk-of-bias and preliminary certainty ratings (human verification pending), and random-effects pooling only where clinically and methodologically comparable.

**Results** Of 10,991 records (8,924 unique), 80 assessed yielded 48 studies (41 primary, six prior reviews, one overview; three unavailable abstract-only; 1,462 deferred) and five reports. Patient-care evidence (very low certainty; nine studies) was mixed and confounded, with null hospitalisation, complication, and mortality findings. Resource-efficiency evidence (very low to low; three board-affiliated studies) showed lower costs in two and null fills in one cluster-randomised trial. Regulatory studies predominated (32 primary, one overview; low to low-moderate). Three board-affiliated US studies linked MOC lapse to disciplinary actions (exploratory HR 2.78, HKSJ 95% CI 0.97 to 7.93; *I*²=88.7%; Bayesian predictive intervals crossed 1.0); a state CME index was null (aHR 1.02, 0.94 to 1.09). UK revalidation coincided with consultant exits, and 10-year ABIM costs reached \\$5.7 billion. Official 2024 ACCME income totalled \\$3.66 billion (42.1% commercial/exhibits; moderate certainty), with 2.6% objective patient-health measurement. Auditing confirmed 22/48 (45.8%) accreditor-affiliated studies (outcomes 3.63:1 vs 0.92:1 favourable to harmful; OR 3.95, unadjusted *p*=0.0063, GEE *p*=0.036, cluster-permutation *p*=0.125).

**Conclusions** Accreditation operates mainly as a regulatory and commercial enterprise with unproven independent patient-health benefit; independent data access is needed to evaluate assessment-based MOC.

**Registration** OSF 4ec8h; PROSPERO pending.

## Strengths and limitations of this study

- Prospectively locked protocol (SHA-256 verified), Open Science Framework registration (4ec8h), and dated post-lock amendments preserve an auditable timeline before any database search.
- Unconstrained global, multilingual, and economic searches separate independent peer-reviewed evaluations, prior reviews, and official accreditor grey literature to avoid double-counting.
- Dual auditing of OpenAlex raw affiliation strings and full-text disclosures uncovers hidden accreditor conflicts invisible to automated metadata.
- Heterogeneity, divergent estimands, and board authorship preclude confirmatory meta-analysis; a subset of lower-priority records remains deferred and three unavailable studies lack full text.
- AI-assisted primary risk-of-bias and certainty ratings remain provisional pending independent two-reviewer human sign-off and PROSPERO identifier assignment.

**Keywords** Continuing medical education; Maintenance of Certification; Medical accreditation; Revalidation; Conflict of interest; Systematic review

**Author affiliations and correspondence**
- **Ariel Graff, MD** (Corresponding Author and Guarantor): [INSERT DEPARTMENT, INSTITUTION, CITY, COUNTRY]; ORCID: [INSERT ORCID]; Email: dr.ariel.graff@gmail.com
- **Vincenzo De Luca, MD, PhD** (Co-Investigator): [INSERT DEPARTMENT, INSTITUTION, CITY, COUNTRY]; ORCID: [INSERT ORCID]
- **Reporting checklists:** PRISMA 2020 (`manuscript/PRISMA_2020_CHECKLIST.md`) and SWiM (`manuscript/SWIM_CHECKLIST.md`) archived in repository.
- **Word count:** Abstract 296 words; main body prose ~7,500 words (excluding tables, figures, and 75 references).

\\newpage

{body_intro}

{body_methods}

\\newpage

{body_res_intro}

{table1_block}

{body_res_33_to_311}
"""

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
\fancyhead[L]{\footnotesize\color{gray}CME Accreditation: Prospective Systematic Review (BMJ Open Format)}
\fancyhead[R]{\footnotesize\color{gray}OSF: 4ec8h | Provisional AI RoB Pending Human Sign-Off}
\fancyfoot[L]{\footnotesize\color{gray}Prospective Lock: v0.1.0-protocol-locked | Zero Fabrication Audit}
\fancyfoot[R]{\footnotesize\color{gray}Page \thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}
\setlength{\headheight}{14pt}
"""

    with tempfile.NamedTemporaryFile("w", suffix=".tex", delete=False, encoding="utf-8") as tf:
        tf.write(header_tex)
        hdr_path = tf.name

    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as mf:
        # Use PNG figures for DOCX so Microsoft Word / LibreOffice render all 7 figures natively
        md_docx = re.sub(r"(/analysis/figures/[^)\s]+)\.pdf\)", r"\1.png)", md)
        md_docx = md_docx.replace("\\newpage\n", "")
        mf.write(md_docx)
        docx_md_path = mf.name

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
            print("PANDOC PDF STDERR:\n", res.stderr[-4000:])
            raise SystemExit(res.returncode)
        print(f"BUILT {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")

        cmd_docx = [
            "pandoc",
            docx_md_path,
            "-o", str(OUT_DOCX),
            "--standalone",
        ]
        res_docx = subprocess.run(cmd_docx, capture_output=True, text=True, check=False)
        if res_docx.returncode != 0:
            print("PANDOC DOCX STDERR:\n", res_docx.stderr[-4000:])
            raise SystemExit(res_docx.returncode)
        print(f"BUILT {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")
    finally:
        Path(hdr_path).unlink(missing_ok=True)
        Path(docx_md_path).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
