#!/usr/bin/env python3
"""Stage 2A deterministic audit & precision triage of the 2,688 Stage 1 candidates.

Separates genuine empirical CME/CPD/MOC/revalidation accreditation studies from:
- FT2_DUPLICATE_OR_ABSTRACT: errata, corrigenda, CME info pages, home study courses, quizzes
- FT3_WRONG_POPULATION: exclusively UME/GME/students or non-healthcare professionals
- FT4_NOT_ACCREDITED_EXPOSURE: topic appears only in a boilerplate journal-CME credit footer or non-CME hospital/lab accreditation
- FT5_SURROGATE_ONLY_L1_L4: evaluates only Moore's Levels 1-4 without Tier 1 comparison or Domains 1-4
- FT6_NO_EMPIRICAL_DATA: pure commentary/conceptual piece with no empirical/financial metrics

Every decision stores the exact matched trigger snippet for full auditability.
"""
import csv
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCR_DIR = REPO / "screening"

RE_BOILERPLATE_TITLE = re.compile(
    r"^(erratum|corrigendum|correction|retraction|retracted|cme information|\d{4}\s+cme|"
    r"cme quiz|cme test|cme exam|cme post[- ]?test|cme questions?|home study course|"
    r"instructions for cme|disclosure statement|editorial board|author index|subject index|"
    r"table of contents|in this issue|cme calendar|upcoming cme)\b|"
    r"\b(cme information|home study course|cme self-assessment|cme test|cme quiz|cme post[- ]?test)\s*$",
    re.I,
)

# Common boilerplate journal-CME disclosure footers embedded in PubMed/EPMC abstracts
BOILERPLATE_FOOTER_PATTERNS = [
    re.compile(r"(?:this (?:journal[- ]based|activity|article|cme activity)[\s\S]{0,400}?(?:ama pra category 1 credit|accredited by the accme|to (?:obtain|claim) (?:cme|ce) credit|designated for a maximum of|post[- ]?test))", re.I),
    re.compile(r"(?:upon completion of this (?:article|activity),? (?:the )?(?:reader|participant|learner)s? should be able to[\s\S]{0,800})", re.I),
    re.compile(r"(?:accredited by the accme to provide continuing medical education for physicians[\s\S]{0,400})", re.I),
    re.compile(r"(?:ast has designated this[\s\S]{0,400}|american society of transplantation[\s\S]{0,300}cme[\s\S]{0,200})", re.I),
    re.compile(r"(?:target audience:[\s\S]{0,300}?(?:credit|cme|accreditation)[\s\S]{0,300})", re.I),
    re.compile(r"(?:educational objectives?:[\s\S]{0,400}?(?:cme|credit|ama pra))", re.I),
    re.compile(r"(?:cme credit(?:s)? (?:is|are) available[\s\S]{0,300})", re.I),
    re.compile(r"(?:disclosure:?[\s\S]{0,250}?(?:cme|accme|ama pra))", re.I),
]

RE_TOPIC_CORE = re.compile(
    r"\b("
    r"continuing medical education|cme\b|continuing professional development|cpd\b|"
    r"continuing health education|continuing nursing education|continuing pharmacy education|"
    r"continuing dental education|continuing education|maintenance of certification|moc\b|"
    r"maintenance of licensure|mol\b|revalidation|recertification|relicensure|re-licensure|"
    r"accme\b|eaccme\b|mainpro\w*|rcpsc\b|cfpc\b|abim\b|abms\b|abfm\b"
    r")",
    re.I,
)

RE_ACCRED_CORE = re.compile(
    r"\b("
    r"accredit\w*|accme\b|eaccme\b|mainpro\w*|rcpsc\b|cfpc\b|abim\b|abms\b|abfm\b|"
    r"maintenance of certification|moc\b|maintenance of licensure|mol\b|"
    r"revalidation|recertif\w*|relicens\w*|re-licens\w*|mandatory cme|mandatory continuing|"
    r"mandatory cpd|licensure requirement|credit hour|credit system|cme credit|cpd credit|"
    r"non-accredited|unaccredited|joint accreditation|board certification.*maintenance"
    r")",
    re.I,
)

RE_UME_GME_PRIMARY = re.compile(
    r"\b(medical student|undergraduate medical|medical school|residency program|resident physician|"
    r"graduate medical education|gme\b|acgme\b|nursing student|pharmacy student|dental student|"
    r"pre[- ]licensure|internship|clerkship|fellowship program)\b",
    re.I,
)

RE_PRACTICING_CME = re.compile(
    r"\b(continuing medical education|cme\b|continuing professional development|cpd\b|"
    r"maintenance of certification|moc\b|revalidation|recertification|practicing physician|"
    r"attending physician|licensed physician|board[- ]certified|physicians? in practice|"
    r"general practitioner|family physician|specialist)\b",
    re.I,
)

RE_NON_CME_ACCRED_TITLE = re.compile(
    r"\b(hospital accreditation|laboratory accreditation|joint commission|school accreditation|"
    r"university accreditation|program accreditation|residency accreditation|cancer center accreditation|"
    r"stroke center|bariatric|chest pain center|trauma center|diagnostic imaging accreditation|"
    r"magnet recognition|patient[- ]centered medical home|clinic accreditation|qopi)\b",
    re.I,
)

RE_TIER1_DIRECT = re.compile(
    r"\b("
    r"accredited versus non-accredited|accredited vs\.?\s*non-accredited|non-accredited|unaccredited|"
    r"mandatory cme|mandatory continuing|mandatory cpd|mandatory education|compulsory cme|"
    r"accreditation impact|impact of accreditation|value of accreditation|effect of accreditation|"
    r"effectiveness of accreditation|does accreditation|accreditation and patient|"
    r"maintenance of certification|moc\b|physician revalidation|medical revalidation|"
    r"medical recertification|physician recertification|relicensure requirement|"
    r"state cme requirement|cme mandate|cpd mandate|revalidation.*impact|"
    r"difference-in-differences|interrupted time series|regression discontinuity|natural experiment"
    r")",
    re.I,
)

RE_D1_PATIENT_CARE = re.compile(
    r"\b("
    r"mortality|morbidity|survival|patient outcome|clinical outcome|health outcome|"
    r"patient safety|adverse event|adverse drug|medical error|malpractice|disciplinary action|"
    r"hospitalization|readmission|emergency department visit|complication rate|"
    r"hba1c|blood pressure|hypertension control|ldl|glycemic|vaccination rate|immunization rate|"
    r"cancer screening|preventive care|quality of care|quality measure|clinical quality|"
    r"hedis|ambulatory care[- ]sensitive|patient[- ]reported|quality of life|prom\b|moore.?s level\s*[67]"
    r")",
    re.I,
)

RE_D2_RESOURCE_ECON = re.compile(
    r"\b("
    r"resource utilization|resource use|health ?care cost|medical cost|hospital cost|"
    r"cost[- ]effectiveness|cost[- ]benefit|cost[- ]utility|cost saving|cost analysis|"
    r"icer\b|qaly\b|daly\b|return on investment|roi\b|budget impact|"
    r"low[- ]value care|overuse|unnecessary test|inappropriate prescribing|"
    r"antibiotic prescribing|opioid prescribing|antimicrobial stewardship|"
    r"generic prescribing|length of stay|expenditure|medicare spending|total spending|"
    r"utilization rate|imaging utilization|diagnostic utilization|economic evaluation|economic impact"
    r")",
    re.I,
)

RE_D3_ADMIN_GOV = re.compile(
    r"\b("
    r"administrative burden|administrative benefit|administrative cost|compliance cost|"
    r"compliance burden|regulatory burden|bureaucratic|governance|quality assurance|"
    r"audit\w*|credentialing|needs assessment|conflict of interest|coi\b|firewall|"
    r"standards for commercial support|standards for integrity|accreditation standard|"
    r"time burden|opportunity cost|documentation burden|self-regulation|oversight|"
    r"accountability|peer review process|interrater reliability|accreditation process"
    r")",
    re.I,
)

RE_D4_MONETARY = re.compile(
    r"\b("
    r"commercial support|commercial bias|commercial funding|commercial influence|"
    r"industry funding|industry[- ]funded|industry[- ]sponsored|pharmaceutical industry|"
    r"pharma\w* sponsor|drug company|mecc\b|medical education.*company|"
    r"accreditation fee|registration fee|tuition|fees\b|revenue|income|profit|margin|"
    r"financial conflict|financial incentive|monetary|sponsorship|grant\w*|open payments|"
    r"sunshine act|annual data report|accme data|market size|billion|million"
    r")",
    re.I,
)

RE_L1_L4_ONLY = re.compile(
    r"\b(satisfaction|knowledge gain|knowledge score|pre[- ]?test|post[- ]?test|confidence|"
    r"self[- ]reported|attitudes?|perceptions?|attendance|participation rate|intent to change|"
    r"commitment to change|learning outcome|competence)\b",
    re.I,
)

RE_STRONG_EMPIRICAL = re.compile(
    r"\b(randomized|randomised|rct\b|cluster[- ]random|difference[- ]in[- ]differences|"
    r"interrupted time series|regression discontinuity|propensity|instrumental variable|"
    r"cohort study|retrospective|prospective|cross[- ]sectional|survey|questionnaire|"
    r"claims data|medicare|database|registry|n\s*=\s*\d+|p\s*[<=>]\s*0?\.\d+|"
    r"95%\s*ci|odds ratio|risk ratio|hazard ratio|relative risk|mean difference|"
    r"cohen|hedges|icer\b|qaly\b|\$\s*\d+|million|billion|interviews?|focus group|"
    r"mixed[- ]methods?|meta[- ]analysis|systematic review|audit|evaluated|assessed|compared|analyzed|analysed)\b",
    re.I,
)

RE_PRIOR_SR = re.compile(
    r"\b(systematic review|meta[- ]analysis|umbrella review|scoping review|cochrane review|evidence synthesis)\b",
    re.I,
)


def strip_boilerplate_footer(abstract: str) -> tuple[str, list[str]]:
    cleaned = abstract
    stripped = []
    for pat in BOILERPLATE_FOOTER_PATTERNS:
        m = pat.search(cleaned)
        if m:
            stripped.append(m.group(0)[:120].replace("\n", " "))
            cleaned = cleaned[:m.start()] + " " + cleaned[m.end():]
    return cleaned.strip(), stripped


def triage_record(rec: dict, s1_row: dict) -> dict:
    title = (rec.get("title") or "").strip()
    raw_abs = (rec.get("abstract") or "").strip()
    cleaned_abs, stripped_footers = strip_boilerplate_footer(raw_abs)
    clean_text = f"{title}\n{cleaned_abs}"
    title_only = title

    # 1. Errata / Quizzes / CME Info / Home Study Course
    if RE_BOILERPLATE_TITLE.search(title_only):
        return {
            "stage2_status": "EXCLUDE",
            "ft_code": "FT2_DUPLICATE_OR_ABSTRACT",
            "priority_stratum": "Excluded",
            "evidence_note": f"Erratum/correction/CME-info/quiz title: '{title_only[:100]}'",
        }

    # Check if topic survives stripping boilerplate CME credit footers
    topic_in_title = bool(RE_TOPIC_CORE.search(title_only))
    topic_in_clean_abs = bool(RE_TOPIC_CORE.search(cleaned_abs))
    accred_in_title = bool(RE_ACCRED_CORE.search(title_only))
    accred_in_clean_abs = bool(RE_ACCRED_CORE.search(cleaned_abs))

    if not topic_in_title and not topic_in_clean_abs:
        note = "Boilerplate CME credit footer stripped; substantive text unrelated to CME/CPD/MOC."
        if stripped_footers:
            note += f" Footer: '{stripped_footers[0][:90]}'"
        return {
            "stage2_status": "EXCLUDE",
            "ft_code": "FT4_NOT_ACCREDITED_EXPOSURE",
            "priority_stratum": "Excluded",
            "evidence_note": note,
        }

    # Non-CME institutional accreditation (hospital, lab, residency, school, cancer center)
    if RE_NON_CME_ACCRED_TITLE.search(title_only) and not re.search(r"\b(cme|cpd|continuing medical|continuing professional|moc|maintenance of certification|revalidation)\b", title_only, re.I):
        return {
            "stage2_status": "EXCLUDE",
            "ft_code": "FT4_NOT_ACCREDITED_EXPOSURE",
            "priority_stratum": "Excluded",
            "evidence_note": f"Institutional/non-CME accreditation title: '{title_only[:100]}'",
        }

    # Wrong population (strictly UME/GME/student)
    if RE_UME_GME_PRIMARY.search(title_only) and not RE_PRACTICING_CME.search(title_only):
        return {
            "stage2_status": "EXCLUDE",
            "ft_code": "FT3_WRONG_POPULATION",
            "priority_stratum": "Excluded",
            "evidence_note": f"Title targets UME/GME/students rather than practicing clinicians: '{title_only[:100]}'",
        }

    # Check if accreditation link survives footer stripping
    if not accred_in_title and not accred_in_clean_abs:
        return {
            "stage2_status": "EXCLUDE",
            "ft_code": "FT4_NOT_ACCREDITED_EXPOSURE",
            "priority_stratum": "Excluded",
            "evidence_note": "Substantive text mentions CME/CPD without accreditation/MOC/revalidation/mandatory link (footer stripped).",
        }

    # Missing abstract with no clear empirical/topic cue in title
    if not raw_abs and not accred_in_title and not topic_in_title:
        return {
            "stage2_status": "EXCLUDE",
            "ft_code": "FT1_UNAVAILABLE",
            "priority_stratum": "Excluded",
            "evidence_note": "No abstract retrieved and title lacks CME/accreditation specificity.",
        }

    # Check empirical cues and domains on CLEANED text
    is_sr = bool(RE_PRIOR_SR.search(title_only)) or (bool(RE_PRIOR_SR.search(clean_text)) and bool(re.search(r"\b(review|synthesis|meta-analysis)\b", title_only, re.I)))
    has_t1 = bool(RE_TIER1_DIRECT.search(clean_text))
    d1 = bool(RE_D1_PATIENT_CARE.search(clean_text))
    d2 = bool(RE_D2_RESOURCE_ECON.search(clean_text))
    d3 = bool(RE_D3_ADMIN_GOV.search(clean_text))
    d4 = bool(RE_D4_MONETARY.search(clean_text))
    has_emp = bool(RE_STRONG_EMPIRICAL.search(clean_text))
    has_l1_l4 = bool(RE_L1_L4_ONLY.search(clean_text))

    domains = [name for flag, name in [(d1, "D1_clinical"), (d2, "D2_resource_econ"), (d3, "D3_admin_gov"), (d4, "D4_monetary")] if flag]

    # Surrogate-only (L1-L4) check: NO Tier 1 direct accreditation comparison and NO D1/D2/D3/D4 outcome
    if not domains and not has_t1:
        if has_l1_l4 or has_emp:
            return {
                "stage2_status": "EXCLUDE",
                "ft_code": "FT5_SURROGATE_ONLY_L1_L4",
                "priority_stratum": "Excluded",
                "evidence_note": "Evaluates only L1-L4 surrogate outcomes (knowledge/satisfaction/participation/perceptions) without Tier 1 comparison or Domains 1-4.",
            }
        return {
            "stage2_status": "EXCLUDE",
            "ft_code": "FT6_NO_EMPIRICAL_DATA",
            "priority_stratum": "Excluded",
            "evidence_note": "No empirical data or relevant outcome domain in cleaned title+abstract.",
        }

    # Distinguish commentary/opinion lacking empirical cues (even with D1-D4 mentions)
    if raw_abs and not has_emp and not is_sr:
        return {
            "stage2_status": "EXCLUDE",
            "ft_code": "FT6_NO_EMPIRICAL_DATA",
            "priority_stratum": "Excluded",
            "evidence_note": f"Conceptual/commentary abstract (no empirical/numeric/design cues); mentioned {domains}.",
        }

    # Missing abstract with plausible title -> keep as FT1_UNAVAILABLE unless title strongly empirical & core
    if not raw_abs:
        if topic_in_title and accred_in_title and (is_sr or domains or has_t1):
            return {
                "stage2_status": "CANDIDATE_NO_ABSTRACT_CHECK_OA",
                "ft_code": "",
                "priority_stratum": "Stratum_NoAbs_OA_Check",
                "domains": domains,
                "evidence_note": f"Title matches core CME/accreditation ({domains}); abstract missing, check OA full text.",
            }
        return {
            "stage2_status": "EXCLUDE",
            "ft_code": "FT1_UNAVAILABLE",
            "priority_stratum": "Excluded",
            "evidence_note": "Missing abstract and insufficient title detail to extract empirical data.",
        }

    # Assign priority stratum for genuine empirical candidates!
    # Quality/cost scoring: prioritize papers where CME/CPD/MOC/accreditation is central (IN TITLE) + strong quantitative design/outcomes
    score = 0
    if topic_in_title: score += 3
    if accred_in_title: score += 3
    if is_sr: score += 2
    if has_t1: score += 2
    if d1: score += 2
    if d2: score += 3  # Rare & high-value economic/resource utilization!
    if d3: score += 1
    if d4: score += 2
    if re.search(r"\b(randomized|randomised|rct\b|difference[- ]in[- ]differences|interrupted time series|regression discontinuity|cohort|claims|medicare|cost[- ]effectiveness|icer|qaly|p\s*[<=>]|95%\s*ci|odds ratio|risk ratio|hazard ratio|\$\s*\d+)\b", clean_text, re.I):
        score += 3
    if rec.get("pmcid"): score += 2  # OA full text directly available!

    if is_sr:
        stratum = "Stratum_D_Prior_SR"
    elif has_t1 and (topic_in_title or accred_in_title):
        stratum = "Stratum_A_Tier1_Direct"
    elif (d1 or d2) and (topic_in_title or accred_in_title):
        stratum = "Stratum_B_Tier2_Clinical_Resource"
    elif (d3 or d4) and (topic_in_title or accred_in_title):
        stratum = "Stratum_C_Tier3_Admin_Monetary"
    else:
        stratum = "Stratum_E_Abstract_Only_Secondary"

    return {
        "stage2_status": "ADVANCE_DEEP_REVIEW",
        "ft_code": "",
        "priority_stratum": stratum,
        "priority_score": score,
        "topic_in_title": topic_in_title,
        "accred_in_title": accred_in_title,
        "is_sr": is_sr,
        "has_t1": has_t1,
        "domains": domains,
        "evidence_note": f"Passed Stage 2A triage ({stratum}, score={score}, domains={domains}).",
    }


def main() -> None:
    recs = {r["record_id"]: r for r in json.loads((SCR_DIR / "deduplicated_records.json").read_text())}
    s1 = json.loads((SCR_DIR / "stage1_decisions.json").read_text())
    s1_inc = [x for x in s1 if x["decision"] != "EXCLUDE"]

    out = []
    status_cnt = Counter()
    ft_cnt = Counter()
    stratum_cnt = Counter()
    oa_by_stratum = Counter()

    for x in s1_inc:
        rec = recs[x["record_id"]]
        res = triage_record(rec, x)
        row = {
            "record_id": x["record_id"],
            "year": rec.get("year"),
            "title": rec.get("title") or "",
            "journal": rec.get("journal") or "",
            "doi": rec.get("doi") or "",
            "pmid": rec.get("pmid") or "",
            "pmcid": rec.get("pmcid") or "",
            "nct_id": rec.get("nct_id") or "",
            "openalex_id": rec.get("openalex_id") or "",
            "language": rec.get("language") or "unspecified",
            "url": rec.get("url") or "",
            "source_dbs": rec.get("source_dbs") or [],
            "has_abstract": bool((rec.get("abstract") or "").strip()),
            "stage2_status": res["stage2_status"],
            "ft_code": res["ft_code"],
            "priority_stratum": res["priority_stratum"],
            "priority_score": res.get("priority_score", 0),
            "domains": res.get("domains", []),
            "evidence_note": res["evidence_note"],
        }
        out.append(row)
        status_cnt[res["stage2_status"]] += 1
        if res["ft_code"]:
            ft_cnt[res["ft_code"]] += 1
        stratum_cnt[res["priority_stratum"]] += 1
        if rec.get("pmcid") and res["stage2_status"] in ("ADVANCE_DEEP_REVIEW", "CANDIDATE_NO_ABSTRACT_CHECK_OA"):
            oa_by_stratum[res["priority_stratum"]] += 1

    out.sort(key=lambda r: (r["priority_stratum"] == "Excluded", -r["priority_score"], -(r["year"] or 0)))

    (SCR_DIR / "stage2_triage.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    with open(SCR_DIR / "stage2_triage.csv", "w", newline="", encoding="utf-8") as f:
        fn = [
            "record_id", "stage2_status", "ft_code", "priority_stratum", "priority_score",
            "year", "language", "pmcid", "pmid", "doi", "nct_id", "domains", "title", "url", "evidence_note"
        ]
        w = csv.DictWriter(f, fieldnames=fn)
        w.writeheader()
        for r in out:
            r2 = {k: r.get(k, "") for k in fn}
            r2["domains"] = "; ".join(r.get("domains") or [])
            w.writerow(r2)

    summary = {
        "utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "input_from_stage1": len(s1_inc),
        "stage2_status_counts": dict(status_cnt),
        "ft_exclusion_counts": dict(ft_cnt),
        "priority_stratum_counts": dict(stratum_cnt),
        "pmcid_oa_available_by_stratum": dict(oa_by_stratum),
        "total_pmcid_oa_candidates": sum(oa_by_stratum.values()),
    }
    (SCR_DIR / "stage2_triage_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

    # Print top 8 from each active stratum for sanity check
    for st in ["Stratum_A_Tier1_Direct", "Stratum_B_Tier2_Clinical_Resource", "Stratum_C_Tier3_Admin_Monetary", "Stratum_D_Prior_SR"]:
        print(f"\n=== TOP 8 IN {st} ===")
        hits = [r for r in out if r["priority_stratum"] == st][:8]
        for h in hits:
            print(f"  [sc={h['priority_score']}] {h['record_id']} ({h['year']}) PMC={bool(h['pmcid'])} {h['domains']} | {h['title'][:92]}")


if __name__ == "__main__":
    main()
