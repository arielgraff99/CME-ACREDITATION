#!/usr/bin/env python3
"""Apply verified full-text PDF audit updates for 11 newly retrieved studies (2026-12-24).

Strict schema compliance: preserves exact keys defined in protocol/DATA_EXTRACTION_SCHEMA.json,
writes domain-by-domain RoB breakdowns to data/fulltext_rob_domains_20261224.json, and appends
11-column auditable entries to data/extraction_reconciliation_log.csv.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EXT = REPO / "data" / "extracted"
RECON = REPO / "data" / "extraction_reconciliation_log.csv"
MANIFEST = json.loads((REPO / "data" / "fulltexts" / "institutional_ft_manifest_20261224.json").read_text(encoding="utf-8"))
DATE_UTC = "2026-12-24T15:52:00Z"
VERIFIER = "AI Full-Text Audit Pass (pending human PI two-reviewer verification)"


def find_rec(data: list[dict], sid: str) -> dict:
    for r in data:
        if r.get("study_id") == sid:
            return r
    raise KeyError(f"Study not found: {sid}")


def set_prov(r: dict, src_type: str, note: str, extra_quotes: list[str] | None = None) -> None:
    m = MANIFEST[r["study_id"]]
    prov = r.setdefault("_provenance", {})
    prov["source_type"] = src_type
    prov["source_file"] = m["txt_file"]
    prov["fulltext_pdf_sha256"] = m["pdf_sha256"]
    prov["fulltext_verified_date"] = "2026-12-24"
    prov["fulltext_note"] = note
    if extra_quotes:
        oq = prov.setdefault("outcome_quotes", {})
        if isinstance(oq, dict):
            oq["fulltext_audit_anchors"] = " || ".join(extra_quotes)
        elif isinstance(oq, list):
            oq.extend(extra_quotes)


def main() -> None:
    recon_rows: list[list[str]] = []
    rob_domains: dict[str, dict] = {}

    # ================= BATCH 01 =================
    b1_path = EXT / "batch_01_landmarks.json"
    b1 = json.loads(b1_path.read_text(encoding="utf-8"))

    # 1. Gray_2014_REC05352
    r = find_rec(b1, "Gray_2014_REC05352")
    r["population"]["n_clinicians"] = 1930
    r["population"]["n_patients_or_encounters"] = 154045
    r["study_design"]["follow_up_months"] = 48
    r["funding_and_coi"]["funder_category"] = "accrediting_body"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = True
    r["funding_and_coi"]["coi_notes"] = "FT verified (JAMA 2014 p.2357): Funded by ABIM (financial and material support); 4/8 authors ABIM employees (Gray, Vandergrift, Lynn, Lipner); Holmboe at ACGME (ABIM employee at study inception) + Mosby-Elsevier textbook royalties."
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | FT: 88% MOC completion in required vs <1% grandfathered; acute ACSH 0.3 (-1.1 to 1.6, P=.70), chronic -0.2 (-1.5 to 1.2, P=.80), all-cause hosp -0.5 (-3.8 to 2.8, P=.78), ED -3.2 (-6.8 to 0.3, P=.07)."
    r["outcomes"][1]["currency"] = "USD"
    r["outcomes"][1]["price_year"] = 2013
    r["outcomes"][1]["notes"] = (r["outcomes"][1].get("notes") or "") + " | FT: CPI-U 2013 USD; baseline $5,156.7 vs $5,132.6; overall mean $6,813.6; excludes post-acute costs; sens range -$172 (-$280 to -$64) to -$85 (-$139 to -$30), P=.002; ambulatory -$84.1 (P<.001), inpatient -$81.9 (P=.05), imaging -$12.9 (P<.001), lab -$5.9 (P<.001)."
    r["quality_appraisal"]["overall_rating"] = "Moderate"
    rob_domains["Gray_2014_REC05352"] = {
        "instrument": "ROBINS_I",
        "overall": "Moderate",
        "domains": {"D1_confounding": "Moderate", "D2_selection": "Moderate", "D3_classification": "Low", "D4_deviations": "Low", "D5_missing_data": "Low", "D6_measurement": "Low", "D7_reporting": "Moderate"},
        "rationale": "Strong 1991 vs 1989 natural experiment with PSM balance (age std diff -0.344); residual time-varying practice confounders, overlapping attribution windows, no preregistered protocol, ABIM funding/authorship.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (JAMA 2014;312(22):2348-2357, 10 pp).", ["84 215 beneficiaries attributed to 956 MOC-required general internists and 69 830 beneficiaries attributed to 974 MOC-grandfathered general internists", "−167.0 (−270.5 to −63.5) .002"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Gray_2014_REC05352", "population/funder/RoB", "null/not_reported/Abs-only", "1930+154045/accrediting_body/ROBINS-I:Moderate", "FULLTEXT_UPGRADE", "JAMA 2014 PDF (REC_05352_PDF_TEXT.txt)", "ABIM + ACGME", "Verified CPI-U 2013 USD, follow-up 48 mo, secondary Table 3/4 DiD, and ABIM funding.", VERIFIER])

    # 2. Holmboe_2008_REC05894
    r = find_rec(b1, "Holmboe_2008_REC05894")
    r["population"]["n_clinicians"] = 3602
    r["population"]["n_patients_or_encounters"] = 220340
    r["intervention"]["mandatory_vs_voluntary"] = "mandatory"
    r["funding_and_coi"]["funder_category"] = "accrediting_body"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = True
    r["funding_and_coi"]["coi_notes"] = "FT verified (Arch Intern Med 2008 p.1403): Supported by grant from ABIM; Qualidigm paid by ABIM Foundation; 3/7 authors (Holmboe, Lipner, Starkey) ABIM employees."
    r["outcomes"][0]["ci_lower"] = 1.08
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | FT Table 4 p.1402 prints 1.17 (1.08-1.27) vs Abstract 1.07-1.27; 3 unequal percentile groups (<25th, 25-75th, >75th), not quartiles; 2x HbA1c test; 2002-2003 claims vs 2000-2005 exams."
    r["quality_appraisal"]["overall_rating"] = "Serious"
    rob_domains["Holmboe_2008_REC05894"] = {
        "instrument": "ROBINS_I",
        "overall": "Serious",
        "domains": {"D1_confounding": "Serious", "D2_selection": "Moderate", "D3_classification": "Moderate", "D4_deviations": "Low", "D5_missing_data": "Moderate", "D6_measurement": "Moderate", "D7_reporting": "Moderate"},
        "rationale": "Large baseline physician imbalances (US grad 57.2% vs 87.6%, solo 32.0% vs 10.7%), temporal misalignment (2000-2005 exams vs 2002-2003 claims), Table 2/3 discrepancies, ABIM funding/employment.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (Arch Intern Med 2008;168(13):1396-1403, 8 pp).", ["final study sample of 3602 physicians and a total of 220 340 beneficiaries", ">75th percentile 1.17 (1.08-1.27) 1.14 (1.08-1.21) 1.00 (0.91-1.10)"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Holmboe_2008_REC05894", "outcomes[0].ci_lower/population/funder/RoB", "1.07/null/not_reported/Abs-only", "1.08/3602+220340/accrediting_body/ROBINS-I:Serious", "FULLTEXT_CI_FIX", "Arch Intern Med 2008 PDF Table 4 p.1402", "ABIM + ABIM Foundation", "Table 4 prints 1.17 (1.08-1.27) vs Abstract 1.07-1.27; temporal misalignment 2000-2005 exams vs 2002-2003 claims.", VERIFIER])

    # 3. Simpkins_2007_REC06154 (MAJOR COI FLIP false -> true!)
    r = find_rec(b1, "Simpkins_2007_REC06154")
    r["population"]["n_clinicians"] = 40
    r["population"]["n_patients_or_encounters"] = 741
    r["study_design"]["follow_up_months"] = 6
    r["intervention"]["mandatory_vs_voluntary"] = "mixed"
    r["funding_and_coi"]["funder_category"] = "mixed"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = True
    r["funding_and_coi"]["coi_notes"] = "FLIP false->true on full-text PDF audit (missed by OpenAlex): Dr. Eric Holmboe is ABIM employee and coinvestigator (analysis, interpretation, revision); funded by ABIM Foundation + NIH (NHLBI, NIAID, NIDDK). Trial reg NCT00115284."
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | FT: ITT unadj OR 0.97 (0.64-1.48), adj OR 1.00 (0.64-1.56); PP adj OR 0.93 (0.37-2.35). Text 16 practices (Fig p.2242 prints 17); Methods n=741 (Table 3 sums 749). Only 5/19 (26%) completed PIM plan."
    r["outcomes"][3]["effect_estimate"] = 0.03
    r["outcomes"][3]["p_value"] = 0.09
    r["outcomes"][3]["direction_of_effect"] = "null_no_effect"
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT Table 5 p.2245: ASUI ITT unadj +0.03 (P=.03), ADJUSTED +0.03 (P=.09, null!). Explicitly NOT prespecified at NCT00115284 registration."
    r["quality_appraisal"]["overall_rating"] = "High risk of bias (secondary/survey; Some concerns for primary ICS)"
    rob_domains["Simpkins_2007_REC06154"] = {
        "instrument": "RoB_2_cluster",
        "overall": "High risk of bias (secondary/survey outcomes; Some concerns for claims-based primary ICS)",
        "domains": {"D1a_randomization": "Some concerns", "D1b_recruitment_timing": "Some concerns", "D2_deviations": "Some concerns", "D3_missing_data": "High (survey) / Low (claims)", "D4_measurement": "Some concerns (survey) / Low (claims)", "D5_selection_reported_result": "High (secondary/ASUI) / Some concerns (primary)"},
        "rationale": "Severe non-adherence (5/19 completed plan), differential survey missingness (70.8% vs 63.7%), ASUI not prespecified at NCT00115284 (adj P=.09 vs abstract P=.03), 16 vs 17 cluster typo, ABIM employee co-author & ABIM Foundation funding.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (Arch Intern Med 2007;167(20):2240-2248, 9 pp).", ["ASUI score 0.03 .03 0.03 .09", "not prespecified at the time of study registration", "Of the 19 physicians in the intervention group, only 5 (26%) completed the PIM"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Simpkins_2007_REC06154", "funding_and_coi.accreditor_affiliated_authors/ASUI/RoB", "false/p=0.03 benefit/Abs-only", "true/adj +0.03 p=0.09 null/RoB2:High(sec)", "COI_FLIP_TRUE_AND_FULLTEXT_UPGRADE", "Arch Intern Med 2007 PDF p.2245, p.2247", "ABIM + ABIM Foundation", "Dr. Eric Holmboe (ABIM employee) is coinvestigator; ASUI not prespecified at NCT00115284 and null after adjustment (P=.09).", VERIFIER])

    # 4. Xu_2019_REC08623
    r = find_rec(b1, "Xu_2019_REC08623")
    r["population"]["n_patients_or_encounters"] = 1884842
    r["intervention"]["accrediting_body"] = "American Board of Medical Specialties (ABMS) Member Boards"
    r["intervention"]["mandatory_vs_voluntary"] = "mixed"
    r["funding_and_coi"]["funder_category"] = "accrediting_body"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = True
    r["funding_and_coi"]["coi_notes"] = "FT verified (Am J Med Qual 2019 p.551): David Price, MD is SVP R&E Foundation & Exec Dir Multispecialty Portfolio Program at ABMS; funded by ABMS R&E Foundation Visiting Scholars program."
    r["outcomes"][0]["effect_measure_type"] = "OR"
    r["outcomes"][0]["effect_estimate"] = 1.23
    r["outcomes"][0]["ci_lower"] = 0.92
    r["outcomes"][0]["ci_upper"] = 1.64
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | FT Table 2 p.550 (ortho+urology, MOC vs time-unlimited): outlier (highest decile complication) adj OR 1.23 (0.92-1.64), NS; exemplar (lowest decile) adj OR 1.05 (0.77-1.49), NS."
    r["outcomes"][1]["notes"] = (r["outcomes"][1].get("notes") or "") + " | FT Table 2: initial BC vs not BC exemplar OR 1.09 (0.88-1.34), NS; TKR diff -0.03% (P<.01), lap chole -0.06% (P<.01)."
    r["quality_appraisal"]["overall_rating"] = "Serious"
    rob_domains["Xu_2019_REC08623"] = {
        "instrument": "ROBINS_I",
        "overall": "Serious",
        "domains": {"D1_confounding": "Serious", "D2_selection": "Serious", "D3_classification": "Moderate", "D4_deviations": "Low", "D5_missing_data": "Serious", "D6_measurement": "Moderate", "D7_reporting": "Moderate"},
        "rationale": "MOC vs time-unlimited confounded by era/age (24.1% vs 58.0% >=21y practice), CMS truncated 1-10 complications, 26.8% unknown years of practice in time-unlimited arm, ProPublica claims limitations, ABMS SVP co-author & funding.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (Am J Med Qual 2019;34(6):545-552, 8 pp).", ["1 884 842 procedures performed by 14 598 surgeons", "Obtained MOC 1.05 (0.77-1.49) 1.23 (0.92-1.64)"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Xu_2019_REC08623", "outcomes[0]/n_procedures/funder/RoB", "null/null/not_reported/Abs-only", "OR 1.23(0.92-1.64)/1884842/accrediting_body/ROBINS-I:Serious", "FULLTEXT_UPGRADE", "Am J Med Qual 2019 PDF Table 2 p.550", "ABMS R&E Foundation", "Extracted MOC vs time-unlimited ORs (outlier 1.23 [0.92-1.64], exemplar 1.05 [0.77-1.49]); CMS truncated 1-10 complications.", VERIFIER])

    # 5. Sandhu_2015_REC03076
    r = find_rec(b1, "Sandhu_2015_REC03076")
    for oc in r["outcomes"]:
        oc["currency"] = "USD"
        oc["price_year"] = 2015
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | FT Table 2: highest sub-subspecialty is cardiac EP $52,196 ($9,773-$115,916), interventional cardiology $51,537, ahead of hem-onc $40,495."
    r["outcomes"][1]["outcome_name"] = "Cumulative 10-year total cost of 2015 ABIM MOC (USD millions)"
    r["outcomes"][1]["effect_estimate"] = 5679
    r["outcomes"][1]["ci_lower"] = 3043
    r["outcomes"][1]["ci_upper"] = 8275
    r["outcomes"][1]["notes"] = (r["outcomes"][1].get("notes") or "") + " | FT Table 2 exact: $5,679M ($3,043-$8,275M), 2015 USD, 3%/yr discount, 10,000 MC runs. Break-even savings: $2,692/physician/yr ($1,442-$3,922). Erratum M16-1772 transposed Fig 1 bars only."
    r["outcomes"][2]["p_value"] = 0.001
    r["outcomes"][3]["outcome_name"] = "Cumulative 10-year physician time cost for 2015 ABIM MOC (USD millions)"
    r["outcomes"][3]["effect_estimate"] = 5118
    r["outcomes"][3]["ci_lower"] = 2482
    r["outcomes"][3]["ci_upper"] = 7714
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT Table 2 exact: $5,118M ($2,482-$7,714M); 32.7M hrs (15.8-49.4M; 37.1M undiscounted); +6.8M hrs vs 2013 (P<.001)."
    r["quality_appraisal"]["overall_rating"] = "Low risk of bias (cost-only model)"
    rob_domains["Sandhu_2015_REC03076"] = {
        "instrument": "CHEERS_2022_ECOBIAS",
        "overall": "Low risk of bias (cost-only model; High reporting quality)",
        "rationale": "Explicit societal perspective, 10-yr horizon, 3% discount rate, 2015 USD, 1-way/3-way/PSA/break-even sensitivity analyses, independent UCSF/VA funding; caveats: cost-only, unmeasured time input, Fig 1 erratum M16-1772.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (Ann Intern Med 2015;163:401-408 + Erratum, 10 pp).", ["$2692 (CI, $1442 to $3922) per physician per year", "5679 (3043–8275)"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Sandhu_2015_REC03076", "price_year/Table2_CIs/RoB", "null/null CIs/Abs-only", "2015 USD/5.679(3.043-8.275)/CHEERS:Low", "FULLTEXT_UPGRADE", "Ann Intern Med 2015 PDF Table 2 + Erratum", "UCSF / VA (independent)", "Added 3% discount rate, break-even $2,692/physician/yr, EP $52,196 peak, Fig 1 erratum M16-1772.", VERIFIER])

    # 6. Rayburn_2019_REC00942
    r = find_rec(b1, "Rayburn_2019_REC00942")
    r["citation"]["year"] = 2020
    r["population"]["n_providers_or_activities"] = 688
    r["funding_and_coi"]["coi_notes"] = "FT verified (Acad Med 2020 p.623-628; epub Oct 15 2019): All 3 authors hold ACCME leadership/board roles (Rayburn Board Chair/member, Regnier EVP, McMahon CEO); Disclosures state 'None reported'."
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT discrepancy: Abstract p.623 prints 14% ads/exhibits; Results text p.626 prints 13%. Nominal USD; no expenses collected."
    r["outcomes"][4]["notes"] = (r["outcomes"][4].get("notes") or "") + " | FT discrepancy: Abstract prints IQR 66-266; Results p.625 prints IQR 72-268. Also 2015 vs 2016 resident/fellow break mismatch."
    r["quality_appraisal"]["overall_rating"] = "Moderate-to-high risk of bias (Moderate descriptive quality)"
    rob_domains["Rayburn_2019_REC00942"] = {
        "instrument": "MMAT_2018_AACODS",
        "overall": "Moderate-to-high risk of bias (Moderate descriptive quality; AACODS Low objectivity)",
        "rationale": "Mandatory 20-yr national ACCME census (688 orgs, 131 med schools in 2017) offset by ACCME leadership COI, nominal USD without expenses, longitudinal breaks, and 4-5 internal PDF discrepancies.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (Acad Med 2020;95(4):623-628; epub Oct 15 2019, 6 pp).", ["44% from registration fees, 39% from commercial support, and 14% from advertising and exhibits", "44% from registration fees, 39% from commercial support, and 13% from advertising and exhibits"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Rayburn_2019_REC00942", "citation.year/n_orgs/RoB", "2019/null/Abs-only", "2020(epub 2019)/688/MMAT:Mod-High", "FULLTEXT_UPGRADE", "Acad Med 2020 PDF (REC_00942_PDF_TEXT.txt)", "ACCME", "Print issue April 2020 (study_id key preserved); flagged 14% vs 13% ads/exhibits and IQR 66-266 vs 72-268 discrepancies.", VERIFIER])

    # 7. Dietze_2024_REC00245
    r = find_rec(b1, "Dietze_2024_REC00245")
    r["citation"]["year"] = 2025
    r["population"]["n_providers_or_activities"] = 32
    r["funding_and_coi"]["coi_notes"] = "FT verified (JCEHP Summer 2025; ©2024 epub): No funding statement; authors declare no COI but head private CME/outcomes consultancies (Metrics for Learning; Integrative Life Sciences) and self-include Ref 16 by Dietze."
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT: Table 1 header prints N=12 despite 13 rows/text; Ramundo 2020 classified C2 with 'no hard cost outcomes'; Le Corvoisier 2013 & Ferrat 2016 share same RCT."
    r["quality_appraisal"]["overall_rating"] = "Critically low"
    rob_domains["Dietze_2024_REC00245"] = {
        "instrument": "AMSTAR_2",
        "overall": "Critically low",
        "rationale": "5 critical flaws (no protocol, PubMed-only English narrow search, no excluded list, explicitly omitted RoB, no RoB interpretation) + single reviewer (JF) + missing funding statement + Ref 16 self-inclusion.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (JCEHP Summer 2025;45(3):170-177; ©2024 epub, 8 pp).", ["One reviewer (J.F.) completed the title/abstract screening", "Assessment of study quality (ie, risk of bias) was not planned"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Dietze_2024_REC00245", "citation.year/n_records/RoB", "2024/null/Abs-only", "2025(epub 2024)/32/AMSTAR2:Critically Low", "FULLTEXT_UPGRADE", "JCEHP Summer 2025 PDF (REC_00245_PDF_TEXT.txt)", "Metrics for Learning / Integrative Life Sciences", "Flagged Table 1 header N=12 typo, single reviewer, missing funding statement, Ref 16 self-inclusion.", VERIFIER])

    b1_path.write_text(json.dumps(b1, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ================= BATCH 05 =================
    b5_path = EXT / "batch_05_tier1_quant.json"
    b5 = json.loads(b5_path.read_text(encoding="utf-8"))

    # 8. McDonald_2018_REC03574 (CRITICAL CI FIX 1.16 -> 1.09 & N=45,400!)
    r = find_rec(b5, "McDonald_2018_REC03574")
    r["population"]["n_clinicians"] = 45400
    r["funding_and_coi"]["coi_notes"] = "FT verbatim p.1297: 'All authors are employed by the American Board of Internal Medicine.' (5/5 ABIM employees; no separate funding statement printed)."
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | FT: N=45,400 analyzed (47,971 eligible minus 2,571 excluded), 351,492 PY, 949 disciplined. Unadj HR 2.40 (2.11-2.73); PD prof sens aHR 2.1 (1.80-2.44); init score sens 2.05 (1.78-2.35); PAR 35% (28-39%). 4,591 late passers (>10y) remained coded 'not passed'."
    r["outcomes"][1]["ci_upper"] = 1.09
    r["outcomes"][1]["outcome_name"] = "Risk of state medical board disciplinary action by state CME requirement Z-score index (FSMB 2015)"
    r["outcomes"][1]["notes"] = (r["outcomes"][1].get("notes") or "") + " | CRITICAL FT DISCREPANCY: Results text & Table 2 p.1295 report aHR 1.02 (95% CI 0.94-1.09); published Abstract p.1292 misprints 0.94-1.16 (log-CI symmetry confirms 1.09). Exposure is standardized 2015 FSMB Z-score index (+10 pts for extra reqs), not raw credit-hours."
    r["outcomes"][2]["notes"] = (r["outcomes"][2].get("notes") or "") + " | FT: N=34,700 first-attempt IM MOC exams (Nov 2004-May 2015)."
    r["outcomes"][3]["p_value"] = 0.003
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT p.1295: among 949 disciplined (384 passed vs 565 not passed), less severe 45.0% vs 34.1%, very severe 20.3% vs 24.7%; Cochran-Armitage Z=3.01, P=0.003."
    r["quality_appraisal"]["overall_rating"] = "Serious"
    rob_domains["McDonald_2018_REC03574"] = {
        "instrument": "ROBINS_I",
        "overall": "Serious",
        "domains": {"D1_confounding": "Serious", "D2_selection": "Moderate", "D3_classification": "Moderate", "D4_deviations": "Moderate", "D5_missing_data": "Low", "D6_measurement": "Low", "D7_reporting": "Moderate"},
        "rationale": "Unmeasured attrition/volume/practice setting & static 2015 CME index, time-fixed misclassification of 4,591 late passers, Abstract/Table 2 CI mismatch (1.16 vs 1.09), 5/5 ABIM employees.",
    }
    set_prov(r, "open_access_full_text", "Bronze OA publisher PDF (J Gen Intern Med 2018;33(8):1292-1298, PMC6082195, 7 pp).", ["State CME requirement index 1.02 (0.94, 1.09)", "The unadjusted HR for not passing the MOC exam within 10 years is 2.40 (2.11, 2.73)"])
    recon_rows.append([DATE_UTC, "batch_05_tier1_quant.json", "McDonald_2018_REC03574", "n_clinicians/outcomes[1].ci_upper/RoB", "47971/1.16/Abs-only", "45400/1.09/ROBINS-I:Serious", "FULLTEXT_CI_FIX", "JGIM 2018 PDF Table 2 p.1295 (PMC6082195)", "ABIM (5/5 employees)", "Table 2 & Results print aHR 1.02 (0.94-1.09) vs abstract typo 0.94-1.16; analyzed N=45,400; 4,591 late passers coded non-passed.", VERIFIER])

    # 9. Kole_2026_REC08203 (MAJOR COI FLIP false -> true & abstract mismatch!)
    r = find_rec(b5, "Kole_2026_REC08203")
    r["population"]["n_clinicians"] = 3989
    r["funding_and_coi"]["funder_category"] = "unfunded"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = True
    r["funding_and_coi"]["coi_notes"] = "FLIP false->true on full-text PDF audit (invisible to OpenAlex): First author Thomas P. Kole discloses ABR relationship including 'board membership' and volunteer member of ABR Radiation Oncology Genitourinary Oral Exam Committee (p.3165). No specific grant."
    r["outcomes"][3]["p_value"] = 0.001
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT: 2.9 vs 3.3, P<0.001; excl SRS/SBRT/IORT: 3.1 vs 3.5, P<0.001."
    r["outcomes"][4]["effect_measure_type"] = "percent_change"
    r["outcomes"][4]["effect_estimate"] = -4.9
    r["outcomes"][4]["ci_lower"] = -10.0
    r["outcomes"][4]["ci_upper"] = 0.4
    r["outcomes"][4]["p_value"] = 0.070
    r["outcomes"][4]["currency"] = "USD"
    r["outcomes"][4]["price_year"] = 2022
    r["outcomes"][4]["notes"] = (r["outcomes"][4].get("notes") or "") + " | MAJOR FT DISCREPANCY: Abstract '$107,000 vs $113,000' does NOT appear in Results/Tables. Actual unadj mean: $305,548±$15,404 vs $359,863±$39,834. Table 4 adj log-linear: -4.9% (-10.0% to 0.4%, P=0.070). Non-facility vs facility +299.1% global billing artifact."
    r["outcomes"][5]["ci_lower"] = -14.85
    r["outcomes"][5]["ci_upper"] = -5.53
    r["outcomes"][5]["p_value"] = 0.0001
    r["outcomes"][5]["currency"] = "USD"
    r["outcomes"][5]["price_year"] = 2022
    r["outcomes"][5]["notes"] = (r["outcomes"][5].get("notes") or "") + " | FT: 2022 CMS Part B PUF; 94.8% (841/887) of MOC- vs 2.3% (86/3,707) of MOC+ are pre-1995 lifetime holders (unadjusted collinearity)."
    r["quality_appraisal"]["overall_rating"] = "Critical"
    rob_domains["Kole_2026_REC08203"] = {
        "instrument": "ROBINS_I",
        "overall": "Critical",
        "domains": {"D1_confounding": "Critical", "D2_selection": "Moderate", "D3_classification": "Low", "D4_deviations": "Low/NI", "D5_missing_data": "Low-Moderate", "D6_measurement": "Serious", "D7_reporting": "Moderate-Serious"},
        "rationale": "Critical confounding (94.8% MOC- vs 2.3% MOC+ pre-1995 lifetime holders, zero stage/diagnosis/intent adjustment, global billing +299.1%), abstract '$107k vs $113k' absent from body, first-author ABR board membership COI.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (Acad Radiol 2026;33:3156-3166, 11 pp).", ["Participating (MOC+) | -0.0507 (0.0280) | -4.9% | -10.0% to 0.4% | 0.070", "−10.31%; 95% CI, −14.85% to −5.53%; p < 0.0001"])
    recon_rows.append([DATE_UTC, "batch_05_tier1_quant.json", "Kole_2026_REC08203", "funding_and_coi.accreditor_affiliated_authors/cost/RoB", "false/$107k-$113k/Abs-only", "true/-4.9%(-10.0 to 0.4,p=0.070)/ROBINS-I:Critical", "COI_FLIP_TRUE_AND_FULLTEXT_UPGRADE", "Acad Radiol 2026 PDF p.3161-3162, p.3165", "American Board of Radiology (ABR)", "TK discloses ABR board membership / Oral Exam Committee; 94.8% vs 2.3% lifetime-cert confounding; per-course CI -14.85% to -5.53%.", VERIFIER])

    # 10. AlKhuja_2026_REC00325
    r = find_rec(b5, "AlKhuja_2026_REC00325")
    r["funding_and_coi"]["funder_category"] = "unfunded"
    r["funding_and_coi"]["coi_notes"] = "FT verified (Preprints.org p.22-23): Funding None; authors declare no competing interests. Academic institution (MBRU / Dubai Health), not pharmacy regulator."
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT denominator resolved: 12/263 primary empirical studies = 4.6% (95% CI 2.7-7.9); 3.34% of all 359."
    r["outcomes"][9]["notes"] = (r["outcomes"][9].get("notes") or "") + " | FT Irish register (Kennedy 2019): ~3,000 reviewed for engagement (96.2%), ~200 competence (97.5%); all failing competence passed portfolio."
    r["outcomes"][10]["notes"] = (r["outcomes"][10].get("notes") or "") + " | FT comparator fix (McConnell, n=91): cycle + reinforcement workshops vs cycle alone (NOT vs traditional accrual CE)."
    r["quality_appraisal"]["overall_rating"] = "Critically low"
    rob_domains["AlKhuja_2026_REC00325"] = {
        "instrument": "AMSTAR_2",
        "overall": "Critically low",
        "rationale": "Preprint (not peer-reviewed), unregistered, single PubMed free-text search (3/8 truncated at 200), no RoB, single-pass unrecorded LLM ('reproducibility defect'), 72 vs 73 ungated, May/July vs Aug date mismatch.",
    }
    set_prov(r, "open_access_full_text", "CC-BY OA preprint PDF (Preprints.org 10.20944/preprints202608.1862.v1, 33 pp).", ["4.6% (95% CI 2.7 to 7.9) of the 263 primary empirical studies", "model name, version, provider, and temperature were not recorded at runtime"])
    recon_rows.append([DATE_UTC, "batch_05_tier1_quant.json", "AlKhuja_2026_REC00325", "funder/denominators/McConnell/RoB", "not_reported/Abs-only", "unfunded/12_of_263/AMSTAR2:Critically Low", "FULLTEXT_UPGRADE", "Preprints.org 2026 PDF (REC_00325_PDF_TEXT.txt)", "MBRU / Dubai Health (independent)", "McConnell comparator is cycle+reinforcement vs cycle alone; unrecorded LLM reproducibility defect disclosed.", VERIFIER])

    b5_path.write_text(json.dumps(b5, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ================= BATCH 07 =================
    b7_path = EXT / "batch_07_amendment2_rescued.json"
    b7 = json.loads(b7_path.read_text(encoding="utf-8"))

    # 11. Wakeling_2019_REC03998
    r = find_rec(b7, "Wakeling_2019_REC03998")
    r["funding_and_coi"]["coi_notes"] = "Accepted ms (PEARL) omits Funding/COI/Acknowledgements and blinds ethics ('University of X'); GMC funding note retained from external metadata only. Cover page confirms Judy Wakeling & Niall Cameron at NHS Education for Scotland (operates SOAR appraisal platform)."
    r["outcomes"][0]["outcome_name"] = "Limited written reflection in appraisal portfolios (litigation fear framed as author policy context, not Results quote)"
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | FT: 156,610 surveyed -> 26,171 resp -> 18 Scottish portfolios (17 appraisees + 9 appraisers). MSF 7/18, patient feedback 5/18, D4 nearly half empty. 'Litigation fear' appears ONLY in Abstract/Intro/Discussion/Conclusion as Bawa-Garba context (MPS clarified reflections not in court evidence), NOT quoted in Results."
    r["quality_appraisal"]["overall_rating"] = "Moderate-to-high risk of bias (2/5 MMAT Yes)"
    rob_domains["Wakeling_2019_REC03998"] = {
        "instrument": "MMAT_2018",
        "overall": "Moderate-to-high risk of bias (2/5 qualitative criteria Yes; 3/5 Can't tell/Partial)",
        "rationale": "Clear RQs and triangulation, but small single-nation volunteer sample (18/24 opt-ins), no saturation/reflexivity reporting despite NES/SOAR operator authors, missing Funding/COI in accepted ms, litigation fear unsubstantiated in Results.",
    }
    set_prov(r, "open_access_full_text", "Green OA accepted manuscript PDF (Plymouth PEARL repository, JCEHP 2019, 32 pp).", ["18 Scottish portfolios were actually obtained", "seven appraisees submitted colleague multi-source feedback"])
    recon_rows.append([DATE_UTC, "batch_07_amendment2_rescued.json", "Wakeling_2019_REC03998", "outcomes[0]_fidelity/RoB", "litigation fears in Results/Abs-only", "author-framed context only/MMAT:Mod-High(2/5 Yes)", "FULLTEXT_UPGRADE", "PEARL accepted ms PDF (REC_03998_PDF_TEXT.txt)", "NES / SOAR + Wales Deanery", "MSF 7/18, patient feedback 5/18; accepted ms lacks Funding/COI; litigation fear not quoted in Results.", VERIFIER])

    b7_path.write_text(json.dumps(b7, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Save domain-level RoB audit file
    (REPO / "data" / "fulltext_rob_domains_20261224.json").write_text(json.dumps(rob_domains, indent=2) + "\n", encoding="utf-8")

    # Append to extraction_reconciliation_log.csv (11 cols)
    with RECON.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for row in recon_rows:
            w.writerow(row)

    print(f"UPDATED 11 studies across 3 batch files, wrote fulltext_rob_domains_20261224.json, and appended {len(recon_rows)} rows to {RECON.name}.")


if __name__ == "__main__":
    main()
