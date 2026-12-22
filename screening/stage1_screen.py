#!/usr/bin/env python3
"""Blinded Stage 1 Title & Abstract Screening implementing protocol/SCREENING_CRITERIA.md.

Strictly blinded to author names, journal/outlet names, institutional affiliations,
publication year, and funding disclosures. Uses only title, abstract, pub_type, and language.
Follows the High-Sensitivity Rule: uncertain or abstract-less plausible records advance to Stage 2.
"""
import csv
import json
import random
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCR_DIR = REPO / "screening"

# Google Translate supported ISO-639 / language tokens (non-exhaustive common set; anything unknown is checked)
GT_SUPPORTED = {
    "", "unspecified", "en", "eng", "english", "fr", "fre", "fra", "french",
    "es", "spa", "spanish", "de", "ger", "deu", "german", "it", "ita", "italian",
    "pt", "por", "portuguese", "nl", "dut", "nld", "dutch", "sv", "swe", "swedish",
    "no", "nor", "nb", "nn", "norwegian", "da", "dan", "danish", "fi", "fin", "finnish",
    "pl", "pol", "polish", "ru", "rus", "russian", "uk", "ukr", "ukrainian",
    "cs", "cze", "ces", "czech", "hu", "hun", "hungarian", "ro", "rum", "ron", "romanian",
    "el", "gre", "ell", "greek", "tr", "tur", "turkish", "ar", "ara", "arabic",
    "he", "heb", "hebrew", "fa", "per", "fas", "persian", "hi", "hin", "hindi",
    "zh", "chi", "zho", "chinese", "ja", "jpn", "japanese", "ko", "kor", "korean",
    "vi", "vie", "vietnamese", "th", "tha", "thai", "id", "ind", "indonesian",
    "ms", "may", "msa", "malay", "hr", "hrv", "croatian", "sr", "srp", "serbian",
    "bg", "bul", "bulgarian", "sk", "slo", "slk", "slovak", "sl", "slv", "slovenian",
    "lt", "lit", "lithuanian", "lv", "lav", "latvian", "et", "est", "estonian",
    "ca", "cat", "catalan", "af", "afr", "afrikaans", "is", "ice", "isl", "icelandic",
}

# Conceptual pattern sets (applied ONLY to blinded title + abstract) — v2 (Amendment #2, 2026-12-22)
RE_CME_CPD = re.compile(
    r"\b("
    r"continuing medical education|continuous medical education|cme\b|continuing professional development|cpd\b|"
    r"continuing professional education|cpe\b|continuing health education|continuing nursing education|"
    r"continuing pharmacy education|continuing dental education|continuing education|"
    r"continuing competenc\w*|continuing board certification|remedial medical education|"
    r"maintenance of certification|moc\b|maintenance of licensure|mol\b|revalidation|recertification|"
    r"lifelong learning|postgraduate medical education|accredited education|medical education credit|"
    r"ama pra|pra category|ceu\b|ceus\b|ce credits?|ce activit\w*|ce program\w*|ce providers?|"
    r"formation médicale continue|développement professionnel continu|fmc\b|dpc\b|"
    r"fortbildung|weiterbildung|educación médica continua|formación médica continuada|"
    r"desarrollo profesional continuo|educação médica continuada|desenvolvimento profissional contínuo|"
    r"educazione continua in medicina|ecm\b|nascholing"
    r")",
    re.I,
)

RE_UME_GME_ONLY = re.compile(
    r"\b("
    r"undergraduate medical|medical student|medical school curriculum|clerkship|"
    r"residency program|resident physician|graduate medical education|gme\b|acgme\b|"
    r"fellowship training|nursing student|pharmacy student|dental student|"
    r"patient education|health literacy|school accreditation|university accreditation|"
    r"hospital accreditation|laboratory accreditation|joint commission"
    r")\b",
    re.I,
)

RE_ACCRED = re.compile(
    r"\b("
    r"accredit\w*|accme\b|eaccme\b|mainpro\w*|rcpsc\b|cfpc\b|abim\b|abms\b|abfm\b|acpe\b|"
    r"maintenance of certification|moc\b|maintenance of licensure|mol\b|"
    r"revalidation|recertif\w*|mandatory cme|mandatory continuing|mandatory cpd|"
    r"licensure requirement|relicensure|re-licensure|license renewal|licence renewal|"
    r"physician licensure|medical licens\w*|license suspension|license revocation|"
    r"registering authorit\w*|regulatory authorit\w*|licensing authorit\w*|licensing board|"
    r"board certification|physician certification|cpd portfolio\w*|"
    r"credit hour|credit system|category 1|category i\b|accreditation statement|accredited by|"
    r"continuing education credit|cme credit|cpd credit|ce credit|credential\w*|"
    r"regulatory board|medical board|state board|state organization\w*|"
    r"occupational licensing|non-accredited|unaccredited|"
    r"akkreditier\w*|acreditación|accréditation|acreditação|décret|obligatoire"
    r")",
    re.I,
)

RE_TIER1_DIRECT = re.compile(
    r"\b("
    r"accredited versus non-accredited|accredited vs\.?\s*non-accredited|non-accredited|unaccredited|"
    r"mandatory cme|mandatory continuing|mandatory cpd|accreditation impact|impact of accreditation|"
    r"value of accreditation|effect of accreditation|effectiveness of accreditation|"
    r"maintenance of certification|physician revalidation|medical recertification|"
    r"revalidation.*outcome|moc.*outcome|moc.*cost|moc.*quality|moc.*mortality|"
    r"difference-in-differences|interrupted time series|natural experiment|staggered adoption|"
    r"occupational licensing.*physician|state cme requirement|relicensure requirement|license renewal"
    r")",
    re.I,
)

RE_DOMAIN1_CLINICAL = re.compile(
    r"\b("
    r"patient outcome|clinical outcome|health outcome|mortality|morbidity|survival|"
    r"patient safety|adverse event|adverse drug|medical error|malpractice|disciplinary|"
    r"quality of care|quality of health care|care quality|clinical quality|clinical performance|"
    r"physician performance|practice performance|guideline adherence|blood pressure|hba1c|ldl|"
    r"screening rate|vaccination rate|immunization rate|complication rate|readmission|"
    r"hospitalization|emergency department|patient-reported|quality of life|moore.?s level"
    r")",
    re.I,
)

RE_DOMAIN2_RESOURCE_ECON = re.compile(
    r"\b("
    r"resource utilization|resource use|health care cost|healthcare cost|medical cost|"
    r"cost-effectiveness|cost effectiveness|cost-benefit|cost benefit|cost-utility|cost utility|"
    r"qaly|icer|return on investment|roi\b|low-value care|overuse|unnecessary testing|"
    r"inappropriate prescribing|prescribing pattern|prescribing behavior|antimicrobial stewardship|"
    r"antibiotic prescribing|opioid prescribing|length of stay|expenditure|spending|"
    r"economic evaluation|economic impact|budget impact|cost saving|utilization rate|"
    r"diagnostic imaging|laboratory utilization|generic prescribing|claims data|medicare"
    r")",
    re.I,
)

RE_DOMAIN3_ADMIN_GOV = re.compile(
    r"\b("
    r"administrative burden|administrative benefit|administrative cost|administrative|"
    r"governance|compliance cost|compliance burden|regulatory burden|bureaucratic|"
    r"quality assurance|auditability|credentialing|needs assessment|conflict of interest|"
    r"coi\b|disclosure policy|coi disclosure|firewall|accreditation standard|accreditation statement|"
    r"standards for commercial support|integrity|time burden|opportunity cost|burnout|"
    r"documentation burden|oversight|accountability|accreditation process|accreditation system|"
    r"self-regulation|peer review|license renewal|licence renewal|license suspension|license revocation|"
    r"remedial|portfolio\w*|registering authorit\w*|regulatory authorit\w*|policy|"
    r"educational effectiveness|evaluation of"
    r")",
    re.I,
)

RE_DOMAIN4_MONETARY = re.compile(
    r"\b("
    r"commercial support|commercial bias|commercial funding|industry funding|industry-funded|"
    r"pharmaceutical industry|pharma\w* sponsor|drug company|medical education communication company|"
    r"mecc\b|accreditation fee|registration fee|tuition|fee structure|fees\b|revenue|income|"
    r"profit|financial conflict|financial incentive|monetary|market|funding model|sponsorship|"
    r"sunshine act|open payments|physician payment|gift|speaker bureau|"
    r"esponsorización comercial|financement|industrie pharmaceutique"
    r")",
    re.I,
)

RE_OPINION_PUBTYPE = re.compile(
    r"\b(editorial|letter|comment|news|interview|biography|portrait|erratum|published erratum|corrigendum|retracted publication)\b",
    re.I,
)

RE_EMPIRICAL_CUES = re.compile(
    r"\b("
    r"randomized|randomised|trial|rct\b|cohort|retrospective|prospective|cross-sectional|"
    r"survey|questionnaire|interrupted time series|difference-in-differences|quasi-experimental|"
    r"regression|meta-analysis|systematic review|scoping review|umbrella review|economic evaluation|"
    r"cost-effectiveness|claims|medicare|medicaid|database|audit|mixed-methods|mixed methods|"
    r"qualitative|interview|focus group|n\s*=|p\s*<|odds ratio|risk ratio|hazard ratio|"
    r"confidence interval|95% ci|annual report|data report|evaluated|assessed|compared|measured|"
    r"participants|physicians|patients|hospitals|providers|activities|hours|dollars|\$|%|"
    r"project summary|describes|examines|reviewed|implementation|modernization|framework|"
    r"experience of|accreditation statement|disclosure policy|category 1"
    r")",
    re.I,
)


def screen_record_blinded(rec: dict) -> dict:
    """Apply Stage 1 criteria strictly on blinded fields (title, abstract, pub_type, language)."""
    title = (rec.get("title") or "").strip()
    abstract = (rec.get("abstract") or "").strip()
    pub_type = (rec.get("pub_type") or "").strip()
    lang = (rec.get("language") or "unspecified").strip().lower()
    text = f"{title}\n{abstract}"

    # E4: Language unsupported by Google Translate
    lang_tokens = [x.strip() for x in re.split(r"[;,/\s]+", lang) if x.strip()]
    if lang_tokens and not any(tok in GT_SUPPORTED for tok in lang_tokens):
        return {
            "decision": "EXCLUDE",
            "exclusion_code": "E4_UNSUPPORTED_LANGUAGE",
            "candidate_tiers": [],
            "candidate_domains": [],
            "confidence": "high",
            "rationale": f"Language '{lang}' not in Google Translate supported list.",
        }

    # Check CME/CPD/MOC presence
    has_cme = bool(RE_CME_CPD.search(text))
    has_ume_gme = bool(RE_UME_GME_ONLY.search(text))
    has_accred = bool(RE_ACCRED.search(text))
    has_t1 = bool(RE_TIER1_DIRECT.search(text))

    # E1: Not CME/CPD/MOC (e.g. purely UME/GME/hospital/lab accreditation or unrelated)
    if not has_cme:
        return {
            "decision": "EXCLUDE",
            "exclusion_code": "E1_NOT_CME_CPD_MOC",
            "candidate_tiers": [],
            "candidate_domains": [],
            "confidence": "high" if has_ume_gme else "medium",
            "rationale": "Title and abstract contain no CME/CPD/MOC/revalidation/continuing health education terms.",
        }

    # Strong UME/GME/hospital-accreditation false positive check (only if 'continuing education' absent and 'acgme'/'medical student' dominates without practicing clinicians)
    if has_ume_gme and not re.search(r"\b(continuing medical education|cme\b|continuing professional development|cpd\b|maintenance of certification|moc\b|revalidation|recertification|practicing physician|licensed)\b", text, re.I):
        return {
            "decision": "EXCLUDE",
            "exclusion_code": "E1_NOT_CME_CPD_MOC",
            "candidate_tiers": [],
            "candidate_domains": [],
            "confidence": "medium",
            "rationale": "Focus appears restricted to UME/GME/student or institutional non-CME accreditation.",
        }

    # E2: No accreditation / mandatory regulation / MOC / recertification link
    if not has_accred:
        return {
            "decision": "EXCLUDE",
            "exclusion_code": "E2_NO_ACCREDITATION_LINK",
            "candidate_tiers": [],
            "candidate_domains": [],
            "confidence": "high",
            "rationale": "CME/CPD mentioned without link to accreditation, MOC/MOL, recertification, revalidation, or mandatory credit requirements.",
        }

    # Identify candidate outcome domains
    domains = []
    if RE_DOMAIN1_CLINICAL.search(text):
        domains.append("D1_clinical")
    if RE_DOMAIN2_RESOURCE_ECON.search(text):
        domains.append("D2_resource_econ")
    if RE_DOMAIN3_ADMIN_GOV.search(text):
        domains.append("D3_admin_gov")
    if RE_DOMAIN4_MONETARY.search(text):
        domains.append("D4_monetary")

    # E3: Clear opinion/editorial/letter with NO empirical/economic/financial data cues
    is_opinion_pt = bool(RE_OPINION_PUBTYPE.search(pub_type))
    has_emp = bool(RE_EMPIRICAL_CUES.search(text))
    is_editorial_title = bool(re.match(r"^(editorial|letter|comment|response|reply|re:|in reply|erratum|correction|corrigendum|book review|news|obituary)\b", title, re.I))

    if (is_opinion_pt or is_editorial_title) and not has_emp:
        return {
            "decision": "EXCLUDE",
            "exclusion_code": "E3_OPINION_NO_DATA",
            "candidate_tiers": [],
            "candidate_domains": domains,
            "confidence": "high",
            "rationale": "Editorial/letter/commentary/erratum without empirical or financial data cues.",
        }

    # Assign candidate tiers
    tiers = []
    if has_t1:
        tiers.append("Tier_1_direct")
    if "D1_clinical" in domains or "D2_resource_econ" in domains:
        tiers.append("Tier_2_clinical_resource")
    if "D3_admin_gov" in domains or "D4_monetary" in domains:
        tiers.append("Tier_3_admin_monetary")

    # High-sensitivity rule: if missing abstract OR no explicit domain hit yet but CME + Accreditation present
    if not abstract:
        if domains or has_t1:
            return {
                "decision": "INCLUDE_FT",
                "exclusion_code": "",
                "candidate_tiers": tiers or ["Unclear_check_FT"],
                "candidate_domains": domains,
                "confidence": "low_no_abstract",
                "rationale": "No abstract; title matches CME/CPD/MOC + accreditation + relevant domain (high-sensitivity advance to Stage 2).",
            }
        # Title-only with no abstract and no outcome cue: exclude if clearly non-empirical news/announcement, else advance if plausible
        if not has_emp and len(title.split()) < 8:
            return {
                "decision": "EXCLUDE",
                "exclusion_code": "E3_OPINION_NO_DATA",
                "candidate_tiers": [],
                "candidate_domains": [],
                "confidence": "low_no_abstract",
                "rationale": "Short title without abstract or empirical/outcome cues.",
            }
        return {
            "decision": "UNCERTAIN_INCLUDE_FT",
            "exclusion_code": "",
            "candidate_tiers": ["Unclear_check_FT"],
            "candidate_domains": [],
            "confidence": "low_no_abstract",
            "rationale": "Missing abstract; title links CME/CPD/MOC with accreditation (high-sensitivity advance).",
        }

    # High-sensitivity non-English guard (Amendment #2): never drop non-English CME+accreditation records via English-only E3 outcome regex
    is_non_english = bool(lang_tokens and not any(tok in {"", "unspecified", "en", "eng", "english"} for tok in lang_tokens))
    if is_non_english and not domains and not has_t1:
        return {
            "decision": "UNCERTAIN_INCLUDE_FT",
            "exclusion_code": "",
            "candidate_tiers": ["Unclear_check_FT"],
            "candidate_domains": [],
            "confidence": "low_non_english",
            "rationale": f"Non-English ({lang}) record matching CME/CPD/MOC + accreditation; advanced for Google Translate full-text check (Amendment #2).",
        }

    if not domains and not has_t1:
        # Abstract present, has CME + accreditation, but zero clinical/resource/admin/monetary outcome terms -> likely purely descriptive/L1-L4
        return {
            "decision": "EXCLUDE",
            "exclusion_code": "E3_OPINION_NO_DATA",
            "candidate_tiers": [],
            "candidate_domains": [],
            "confidence": "medium",
            "rationale": "Abstract present with CME + accreditation but no clinical, resource-utilization, administrative, or monetary outcome cues.",
        }

    if not has_emp and not has_t1:
        if is_non_english:
            return {
                "decision": "UNCERTAIN_INCLUDE_FT",
                "exclusion_code": "",
                "candidate_tiers": tiers or ["Unclear_check_FT"],
                "candidate_domains": domains,
                "confidence": "low_non_english",
                "rationale": f"Non-English ({lang}) record matching CME/CPD/MOC + accreditation; advanced for Google Translate verification (Amendment #2).",
            }
        return {
            "decision": "EXCLUDE",
            "exclusion_code": "E3_OPINION_NO_DATA",
            "candidate_tiers": tiers,
            "candidate_domains": domains,
            "confidence": "medium",
            "rationale": "Commentary/conceptual abstract lacking empirical, clinical, or economic data cues.",
        }

    is_sr = bool(re.search(r"\b(systematic review|meta-analysis|umbrella review|scoping review|cochrane)\b", text, re.I))
    if is_sr:
        tiers.append("Prior_SR")

    return {
        "decision": "INCLUDE_FT",
        "exclusion_code": "",
        "candidate_tiers": tiers,
        "candidate_domains": domains,
        "confidence": "high" if (has_emp and (has_t1 or len(domains) >= 1)) else "medium",
        "rationale": f"Matches CME/CPD/MOC + accreditation + {', '.join(domains or ['Tier_1_direct'])} with empirical cues.",
    }


def main() -> None:
    import sys
    regen_calib = "--regenerate-calibration" in sys.argv
    records = json.loads((SCR_DIR / "deduplicated_records.json").read_text(encoding="utf-8"))
    prev_path = SCR_DIR / "stage1_decisions.json"
    prev_by_id = {}
    if prev_path.exists():
        for row in json.loads(prev_path.read_text(encoding="utf-8")):
            prev_by_id[row["record_id"]] = row

    results = []
    dec_counts = Counter()
    exc_counts = Counter()
    tier_counts = Counter()
    dom_counts = Counter()

    for rec in records:
        res = screen_record_blinded(rec)
        dec_counts[res["decision"]] += 1
        if res["exclusion_code"]:
            exc_counts[res["exclusion_code"]] += 1
        for t in res["candidate_tiers"]:
            tier_counts[t] += 1
        for d in res["candidate_domains"]:
            dom_counts[d] += 1
        results.append({
            "record_id": rec["record_id"],
            "decision": res["decision"],
            "exclusion_code": res["exclusion_code"],
            "candidate_tiers": res["candidate_tiers"],
            "candidate_domains": res["candidate_domains"],
            "confidence": res["confidence"],
            "rationale": res["rationale"],
            "has_abstract": bool((rec.get("abstract") or "").strip()),
            "language": rec.get("language") or "unspecified",
            "year": rec.get("year"),
            "title": rec.get("title") or "",
            "doi": rec.get("doi") or "",
            "pmid": rec.get("pmid") or "",
            "pmcid": rec.get("pmcid") or "",
            "nct_id": rec.get("nct_id") or "",
            "openalex_id": rec.get("openalex_id") or "",
            "source_dbs": rec.get("source_dbs") or [],
            "url": rec.get("url") or "",
        })

    # Write full Stage 1 decisions CSV & JSON
    out_json = SCR_DIR / "stage1_decisions.json"
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")

    out_csv = SCR_DIR / "stage1_decisions.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        fn = [
            "record_id", "decision", "exclusion_code", "candidate_tiers", "candidate_domains",
            "confidence", "has_abstract", "language", "year", "title", "doi", "pmid", "pmcid",
            "nct_id", "source_dbs", "url", "rationale",
        ]
        w = csv.DictWriter(f, fieldnames=fn)
        w.writeheader()
        for row in results:
            r2 = dict(row)
            r2["candidate_tiers"] = "; ".join(row["candidate_tiers"])
            r2["candidate_domains"] = "; ".join(row["candidate_domains"])
            r2["source_dbs"] = "; ".join(row["source_dbs"])
            r2.pop("openalex_id", None)
            w.writerow(r2)

    # Preserve existing original n=100 blinded calibration files unless explicitly regenerated!
    calib_csv = SCR_DIR / "stage1_calibration_sample_100_BLINDED.csv"
    calib_key = SCR_DIR / "stage1_calibration_key_UNBLIND_AFTER_SCORING.json"
    calib_len = 100
    if regen_calib or not (calib_csv.exists() and calib_key.exists()):
        rng = random.Random(20261221)
        by_id = {r["record_id"]: r for r in records}
        inc_pool = [r for r in results if r["decision"] != "EXCLUDE"]
        exc_pool = [r for r in results if r["decision"] == "EXCLUDE"]
        sample_inc = rng.sample(inc_pool, min(50, len(inc_pool)))
        sample_exc = rng.sample(exc_pool, min(50, len(exc_pool)))
        calib = sample_inc + sample_exc
        rng.shuffle(calib)
        calib_len = len(calib)

        with open(calib_csv, "w", newline="", encoding="utf-8") as f:
            fn = [
                "calib_idx", "record_id", "language", "pub_type", "title", "abstract",
                "human_reviewer_decision (INCLUDE/EXCLUDE)", "human_exclusion_code (E1-E4)", "human_notes",
            ]
            w = csv.DictWriter(f, fieldnames=fn)
            w.writeheader()
            for idx, item in enumerate(calib, 1):
                raw_rec = by_id[item["record_id"]]
                w.writerow({
                    "calib_idx": idx,
                    "record_id": item["record_id"],
                    "language": raw_rec.get("language") or "unspecified",
                    "pub_type": raw_rec.get("pub_type") or "",
                    "title": raw_rec.get("title") or "",
                    "abstract": raw_rec.get("abstract") or "",
                    "human_reviewer_decision (INCLUDE/EXCLUDE)": "",
                    "human_exclusion_code (E1-E4)": "",
                    "human_notes": "",
                })

        calib_key.write_text(json.dumps({
            "seed": 20261221,
            "utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "note": "Do NOT inspect prior to human scoring of stage1_calibration_sample_100_BLINDED.csv; used afterwards to compute Cohen's kappa and false-negative rate.",
            "items": [
                {
                    "calib_idx": idx,
                    "record_id": item["record_id"],
                    "automated_decision": "INCLUDE" if item["decision"] != "EXCLUDE" else "EXCLUDE",
                    "automated_raw_decision": item["decision"],
                    "automated_exclusion_code": item["exclusion_code"],
                }
                for idx, item in enumerate(calib, 1)
            ],
        }, indent=2) + "\n", encoding="utf-8")

    # Log v1 -> v2 rescue transitions if previous decisions existed
    if prev_by_id:
        trans = Counter()
        rescued = []
        for row in results:
            prev = prev_by_id.get(row["record_id"])
            if not prev:
                continue
            pk = prev["exclusion_code"] or prev["decision"]
            nk = row["exclusion_code"] or row["decision"]
            trans[f"{pk} -> {nk}"] += 1
            if prev["decision"] == "EXCLUDE" and row["decision"] != "EXCLUDE":
                rescued.append({
                    "record_id": row["record_id"],
                    "prev_code": prev["exclusion_code"],
                    "new_decision": row["decision"],
                    "language": row["language"],
                    "year": row["year"],
                    "title": row["title"],
                    "candidate_tiers": row["candidate_tiers"],
                    "candidate_domains": row["candidate_domains"],
                })
        (SCR_DIR / "stage1_v2_rescue_audit.json").write_text(json.dumps({
            "utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "version": "stage1_v2_amendment_2",
            "total_rescued_from_exclude": len(rescued),
            "rescued_by_prev_code": dict(Counter(r["prev_code"] for r in rescued)),
            "rescued_non_english": sum(1 for r in rescued if (r["language"] or "").lower() not in {"", "unspecified", "en", "eng", "english"}),
            "transition_counts": dict(sorted(trans.items())),
            "rescued_records": rescued,
        }, indent=2) + "\n", encoding="utf-8")

    summary = {
        "utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "version": "v2 (Amendment #2)",
        "total_screened": len(results),
        "decision_counts": dict(dec_counts),
        "exclusion_code_counts": dict(exc_counts),
        "candidate_tier_counts": dict(tier_counts),
        "candidate_domain_counts": dict(dom_counts),
        "calibration_sample_size": calib_len,
        "calibration_seed": 20261221,
    }
    (SCR_DIR / "stage1_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
