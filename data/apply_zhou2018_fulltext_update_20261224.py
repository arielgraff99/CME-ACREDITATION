#!/usr/bin/env python3
"""Apply verified Wave 3 full-text PDF audit update for Zhou 2018 (REC_03115).

Brings full-text verification from 41/48 (85.4%) to 42/48 (87.5%), leaving 6
abstract-only studies confirmed unavailable by user (2026-12-24).
Preserves strict DATA_EXTRACTION_SCHEMA.json compliance and verbatim PDF provenance.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EXT = REPO / "data" / "extracted"
RECON = REPO / "data" / "extraction_reconciliation_log.csv"
MANIFEST_PATH = REPO / "data" / "fulltexts" / "institutional_ft_manifest_20261224.json"
ROB_PATH = REPO / "data" / "fulltext_rob_domains_20261224.json"
MASTER_PATH = REPO / "data" / "included_studies_master.json"
PDF_PATH = REPO / "data" / "fulltexts" / "drive_inbox_20261224" / "REC_03115_Zhou2018.pdf"
TXT_PATH = REPO / "data" / "fulltexts" / "drive_inbox_20261224" / "REC_03115_PDF_TEXT.txt"

DATE_UTC = "2026-12-24T17:48:00Z"
VERIFIER = "AI Full-Text Audit Pass Wave 3 (pending human PI two-reviewer verification)"


def main() -> None:
    pdf_bytes = PDF_PATH.read_bytes()
    txt_str = TXT_PATH.read_text(encoding="utf-8")
    pdf_sha = hashlib.sha256(pdf_bytes).hexdigest()
    txt_sha = hashlib.sha256(TXT_PATH.read_bytes()).hexdigest()

    # 1. Update manifest (entry #20)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest["Zhou_2018_REC03115"] = {
        "record_id": "REC_03115",
        "pdf_file": "00000542-201810000-00036.pdf",
        "txt_file": "data/fulltexts/drive_inbox_20261224/REC_03115_PDF_TEXT.txt",
        "pages": 9,
        "pdf_bytes": len(pdf_bytes),
        "pdf_sha256": pdf_sha,
        "txt_chars": len(txt_str),
        "txt_sha256": txt_sha,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    # 2. Update batch_01_landmarks.json
    b1_path = EXT / "batch_01_landmarks.json"
    b1 = json.loads(b1_path.read_text(encoding="utf-8"))
    r = next(x for x in b1 if x.get("study_id") == "Zhou_2018_REC03115")

    r["translation"]["numeric_tables_verified_against_original"] = True
    r["study_design"]["follow_up_months"] = 180
    r["funding_and_coi"]["funder_category"] = "accrediting_body"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = True
    r["funding_and_coi"]["coi_notes"] = (
        "FT verified (Anesthesiology 2018;129(4):812-820, p.819): Research Support states "
        "'Support was provided solely from institutional and/or departmental sources', "
        "yet 9/9 (100%) authors are ABA-affiliated: 4 salaried ABA staff members (Harman, Sun, Wang, Zhou), "
        "4 ABA Directors receiving a stipend (Keegan, Macario, Patterson, Warner), and "
        "1 ABA Research Committee member (Minhaj). All 3/3 US disciplinary HR cohorts are now "
        "verified at 100% board-affiliated authorship (20/20 authors)."
    )

    # Update existing 3 outcomes with exact full-text Table 3/4 details & p-values
    r["outcomes"][0]["p_value"] = 0.147
    r["outcomes"][0]["notes"] = (
        "FT Table 3 (Multivariable Model 1, adj. sex + medical school country only; omits age despite "
        "35.6 vs 36.8 yr, p<0.0001): 1994-1999 non-time-limited (n=9,463; 420 cases, 4.4%) vs "
        "2000-2005 time-limited ref (n=6,023; 167 cases, 2.8%); univariate HR 1.18 (0.98-1.42, p=0.084), "
        "aHR 1.15 (0.95-1.39, p=0.147). First-attempt primary cert pass rates differed (67.6% vs 64.7%, "
        "p=0.0002) and IMG share doubled (19% vs 39%, p<0.0001)."
    )

    r["outcomes"][1]["outcome_name"] = (
        "Postcertification prejudicial license actions: 1994-1999 voluntary MOC vs 2000-2005 time-limited MOC ref"
    )
    r["outcomes"][1]["p_value"] = 0.025
    r["outcomes"][1]["notes"] = (
        "CRITICAL ABSTRACT-VS-TABLE CLARIFICATION (Table 3, Multivariable Model 2, p.815): "
        "abstract implies comparison against 1994-1999 non-volunteers, whereas Table 3 actually uses "
        "the 2000-2005 time-limited cohort (n=6,023; 167 cases) as reference group (excludes 69 ABA "
        "volunteers required to do MOC). 1994-1999 voluntary MOC (n=953; 22 cases): aHR 0.60 (0.38-0.94, "
        "p=0.025); non-voluntary (n=8,441; 398 cases): aHR 1.22 (1.01-1.48, p=0.039). Clear self-selection."
    )

    r["outcomes"][2]["p_value"] = 0.0001
    r["outcomes"][2]["notes"] = (
        "FT Table 4 (2000-2005 cohort, N=5,917 after excluding 122 + 21 pre-cert actions; adj. sex + "
        "medical school country only): 5,329 completers (99 cases, 1.9%; 15-yr KM 2.0% [1.6-2.4%]) vs "
        "588 non-completers (48 cases, 8.2%; 15-yr KM 8.5% [6.2-11.2%]). Unadj HR 4.63 (3.28-6.54); "
        "aHR 4.61 (3.27-6.51, p<0.0001). CRITICAL: 456/588 (78%) had deficits in >1 MOC element "
        "(414 [70%] Part II, 521 [89%] Part III, 391 [66%] Part IV); static 10-yr exposure assigned "
        "retrospectively from Day 0 primary certification (time-zero misalignment / immortal-time risk)."
    )

    # Append 3 crucial null Part III exam-specific full-text outcomes (missing from abstract!)
    new_outcomes = [
        {
            "domain": "domain_3_administrative_governance",
            "moore_level": "system_admin_economic_non_moore",
            "economic_perspective": "accreditor_regulator",
            "outcome_name": "License actions among MOC non-completers: passed Part III exam (missed other part) vs did not take/pass exam",
            "metric_type": "hazard_ratio",
            "effect_estimate": 1.17,
            "ci_lower": 0.50,
            "ci_upper": 2.75,
            "p_value": 0.72,
            "currency_original": None,
            "price_year": None,
            "value_2026_usd_ppp": None,
            "direction_of_effect": "null_no_effect",
            "notes": "FT-only subgroup omitted from abstract (p.817): 6/67 (9.0%) actions in exam passers missing >=1 other requirement vs 42/521 (8.1%) in those who did not take or did not pass exam; univariate HR 1.17 (0.50-2.75, p=0.72).",
        },
        {
            "domain": "domain_3_administrative_governance",
            "moore_level": "system_admin_economic_non_moore",
            "economic_perspective": "accreditor_regulator",
            "outcome_name": "License actions among MOC non-completers: failed MOC solely due to Part III exam failure vs passed exam (missed other part)",
            "metric_type": "hazard_ratio",
            "effect_estimate": 0.19,
            "ci_lower": 0.02,
            "ci_upper": 1.60,
            "p_value": 0.13,
            "currency_original": None,
            "price_year": None,
            "value_2026_usd_ppp": None,
            "direction_of_effect": "null_no_effect",
            "notes": "FT-only subgroup omitted from abstract (p.817): among 48 physicians (0.8% of cohort) failing MOC solely because they failed the MOCA exam (met all other requirements), only 1 (2.1%) had a license action vs 6/67 (9.0%) who passed exam but missed another part; univariate HR 0.19 (0.02-1.60, p=0.13). Took & failed exam (n=134): 6 (4.5%), HR 0.43 (0.14-1.35, p=0.15).",
        },
        {
            "domain": "domain_3_administrative_governance",
            "moore_level": "system_admin_economic_non_moore",
            "economic_perspective": "accreditor_regulator",
            "outcome_name": "License actions among MOCA exam passers: multiple attempts vs single attempt",
            "metric_type": "hazard_ratio",
            "effect_estimate": 1.09,
            "ci_lower": 0.35,
            "ci_upper": 3.44,
            "p_value": 0.88,
            "currency_original": None,
            "price_year": None,
            "value_2026_usd_ppp": None,
            "direction_of_effect": "null_no_effect",
            "notes": "FT-only result (p.819): 3.2% of passers needed >1 attempt; univariate HR 1.09 (0.35-3.44, p=0.88). First-time exam pass rate averaged 94%.",
        },
    ]
    # Idempotency: keep only first 3 base outcomes then append
    r["outcomes"] = r["outcomes"][:3] + new_outcomes

    r["quality_appraisal"]["overall_rating"] = "Serious risk of bias (AI full-text pass; ROBINS-I)"
    r["quality_appraisal"]["instrument"] = "ROBINS_I"

    prov = r.setdefault("_provenance", {})
    prov["source_type"] = "institutional_full_text"
    prov["source_file"] = "data/fulltexts/drive_inbox_20261224/REC_03115_PDF_TEXT.txt"
    prov["fulltext_pdf_sha256"] = pdf_sha
    prov["fulltext_verified_date"] = "2026-12-24"
    prov["fulltext_note"] = "U of T / institutional LWW PDF (Anesthesiology 2018;129(4):812-820, 9 pp, 45,473 chars)."
    if isinstance(prov.get("outcome_quotes"), list):
        prov["outcome_quotes"].extend([
            "6 (9.0%) license action cases in these physicians, compared with 42 (8.1%) cases in the 521 physicians who either did not take or did not pass the anesthesiology maintenance of certification examination (hazard ratio = 1.17; 95% CI, 0.50 to 2.75; P = 0.72, univariate).",
            "48 physicians (0.8% of the 5,917 physicians issued time-limited certificates) who failed to complete maintenance of certification solely because they failed the anesthesiology maintenance of certification examination... There was 1 (2.1%) case among these 48 physicians (hazard ratio = 0.19; 95% CI, 0.02 to 1.60; P = 0.13, univariate",
            "Drs. Harman, Sun, Wang, and Zhou are staff members of the American Board of Anesthesiology... Drs. Keegan, Macario, Patterson, and Warner are American Board of Anesthesiology Directors and receive a stipend... Dr. Minhaj is a nondirector member of the American Board of Anesthesiology Research Committee.",
        ])

    b1_path.write_text(json.dumps(b1, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3. Update fulltext_rob_domains_20261224.json (entry #20)
    rob_domains = json.loads(ROB_PATH.read_text(encoding="utf-8"))
    rob_domains["Zhou_2018_REC03115"] = {
        "instrument": "ROBINS_I",
        "overall": "Serious",
        "domains": {
            "D1_confounding": "Serious",
            "D2_selection": "Moderate-to-Serious",
            "D3_classification": "Serious",
            "D4_deviations": "Moderate",
            "D5_missing_data": "Low-to-Moderate",
            "D6_measurement": "Low-to-Moderate",
            "D7_reporting": "Moderate",
        },
        "rationale": (
            "9/9 (100%) ABA-affiliated authors (4 staff, 4 stipend Directors, 1 committee). "
            "Adjusts only for sex + US/IMG (omits age, baseline scores, health/substance use). "
            "Static 10-yr non-completion assigned retrospectively from Day 0 certification (immortal-time / time-zero bias). "
            "Blends administrative non-participation (78% multi-part deficits) with exam failure; isolated MOCA exam failure was null (1/48 [2.1%], HR 0.19, p=0.13). "
            "Abstract simplifies Model 2 reference group (2000-2005, not 1994-1999 non-volunteers) and omits null exam-only subgroup results."
        ),
    }
    ROB_PATH.write_text(json.dumps(rob_domains, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. Append reconciliation row (avoid duplicate if re-run)
    existing_recon = RECON.read_text(encoding="utf-8")
    if "REC_03115_PDF_TEXT.txt" not in existing_recon:
        with RECON.open("a", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerow([
                DATE_UTC,
                "batch_01_landmarks.json",
                "Zhou_2018_REC03115",
                "funder/COI/Model2_ref/exam_subgroups/RoB",
                "not_reported/Abs-only/3 outcomes",
                "accrediting_body (9/9 ABA)/Table3 ref=2000-2005/3 null exam HRs added/ROBINS-I:Serious",
                "FULLTEXT_UPGRADE",
                "Anesthesiology 2018;129(4):812-820 PDF p.812-819",
                "American Board of Anesthesiology (9/9: 4 staff, 4 stipend Directors, 1 committee)",
                "Exam-only failure 1/48 (2.1%, HR 0.19, p=0.13) & exam-passed vs missed-exam HR 1.17 (p=0.72) null; 78% of 588 non-completers had multi-part deficits; static 10-yr exposure from Day 0.",
                VERIFIER,
            ])

    # 5. Update included_studies_master.json record in-place (preserving exact order)
    master = json.loads(MASTER_PATH.read_text(encoding="utf-8"))
    for i, rec in enumerate(master["records"]):
        if rec.get("study_id") == "Zhou_2018_REC03115":
            r_copy = json.loads(json.dumps(r))
            r_copy["_batch"] = rec.get("_batch", "batch_01_landmarks.json")
            master["records"][i] = r_copy
            break
    MASTER_PATH.write_text(json.dumps(master, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"UPDATED Zhou_2018_REC03115 | PDF SHA256={pdf_sha[:16]}... | Outcomes: {len(r['outcomes'])} | RoB: Serious")


if __name__ == "__main__":
    main()
