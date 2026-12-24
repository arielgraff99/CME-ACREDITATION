#!/usr/bin/env python3
"""Apply verified Wave 2 full-text PDF audit updates for 8 studies (2026-12-24).

Brings full-text verification from 33/48 (68.8%) to 41/48 (85.4%), leaving 7 abstract-only.
Preserves strict DATA_EXTRACTION_SCHEMA.json compliance and verbatim PDF provenance.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EXT = REPO / "data" / "extracted"
RECON = REPO / "data" / "extraction_reconciliation_log.csv"
MANIFEST = json.loads((REPO / "data" / "fulltexts" / "institutional_ft_manifest_20261224.json").read_text(encoding="utf-8"))
ROB_PATH = REPO / "data" / "fulltext_rob_domains_20261224.json"
DATE_UTC = "2026-12-24T16:45:00Z"
VERIFIER = "AI Full-Text Audit Pass Wave 2 (pending human PI two-reviewer verification)"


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
    rob_domains = json.loads(ROB_PATH.read_text(encoding="utf-8"))

    # ================= BATCH 01 =================
    b1_path = EXT / "batch_01_landmarks.json"
    b1 = json.loads(b1_path.read_text(encoding="utf-8"))

    # 1. Sheth_2022_REC03236
    r = find_rec(b1, "Sheth_2022_REC03236")
    r["citation"]["year"] = 2023
    r["funding_and_coi"]["funder_category"] = "accrediting_body"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = True
    r["funding_and_coi"]["coi_notes"] = "FT verified (AJO 2023;247:1-8 p.7): Text states 'This study received no funding', yet 6/6 authors are ABO-affiliated: 1 Emeritus Director (BPS), 4 full-time salaried ABO employees, and CEO (GBB, Mayo remunerated by ABO); AOS sponsored publication."
    r["outcomes"][0]["p_value"] = 0.001
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | CRITICAL FT FINDING: HR 2.34 (1.73-3.18), P<0.001 is adjusted for SEX ONLY (no age adjustment despite Methods claim, no time-varying exposure, proxy time-zero = cert_date - 1 yr, potential reverse causation). Group 2 (n=1,038): IR 2.53/1000 PY (1.89-3.31) vs Group 1 (n=8,073): IR 1.09/1000 PY (0.94-1.26); 187,092.10 PY total; Male HR 2.02 (1.43-2.86)."
    r["outcomes"][1]["p_value"] = 0.01
    r["outcomes"][1]["notes"] = (r["outcomes"][1].get("notes") or "") + " | FT Table 5: very severe 41.5% (22/53) vs 24.3% (44/181); somewhat severe 37.7% vs 34.3%; less severe 20.8% vs 41.4%; chi2(2, n=234)=9.21, p<.01. Typo: 181/234=77.4% (text prints 77.9%)."
    r["quality_appraisal"]["overall_rating"] = "Serious"
    rob_domains["Sheth_2022_REC03236"] = {
        "instrument": "ROBINS_I",
        "overall": "Serious",
        "domains": {"D1_confounding": "Serious", "D2_selection": "Serious", "D3_classification": "Serious", "D4_deviations": "Low", "D5_missing_data": "Low", "D6_measurement": "Moderate", "D7_reporting": "Moderate"},
        "rationale": "Sex-only adjustment (omits age despite Methods claim), proxy time-zero (cert_date - 1 yr), static cumulative exposure (reverse causation risk), 6/6 ABO-affiliated authors.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (Am J Ophthalmol 2023;247:1-8; ©2022 epub, 8 pp).", ["2.34 (1.73, 3.18)", "incidence rate per 1000 person-years = 2.53, 95% CI 1.89-3.31"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Sheth_2022_REC03236", "year/funder/adjustment/RoB", "2022/not_reported/Abs-only", "2023(epub 2022)/accrediting_body/sex-only adj/ROBINS-I:Serious", "FULLTEXT_UPGRADE", "AJO 2023 PDF p.1-7", "American Board of Ophthalmology (6/6 authors)", "HR 2.34 adjusted for sex only (no age, no time-varying status); 4 salaried ABO staff + CEO + Emeritus Director.", VERIFIER])

    # 2. Fiks_2016_REC08689
    r = find_rec(b1, "Fiks_2016_REC08689")
    r["population"]["n_providers_or_activities"] = 10
    r["study_design"]["follow_up_months"] = 11
    r["funding_and_coi"]["funder_category"] = "public_academic_independent"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = False
    r["funding_and_coi"]["coi_notes"] = "FT verified (Pediatrics 2016 p.e1): CHOP William Wikoff Smith Endowed Chair in Pediatric Genomics. Zero ABP affiliation, authorship, or funding; authors disclose no financial COI."
    r["outcomes"][0]["effect_estimate"] = 5.8
    r["outcomes"][0]["ci_lower"] = 3.8
    r["outcomes"][0]["ci_upper"] = 7.7
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | FT Table 2 p.e4 prints DiD 5.8 pp (3.8 to 7.7) vs abstract 5.7; 10 practices in Methods (abstract 11); 11-mo intervention (Jan-Nov 2013 vs 2012 baseline); 0% NPs in MOC vs 18% non-MOC (P=0.01)."
    r["outcomes"][1]["ci_lower"] = 0.1
    r["outcomes"][1]["ci_upper"] = 1.2
    r["outcomes"][2]["effect_estimate"] = 5.5
    r["outcomes"][2]["ci_lower"] = 0.7
    r["outcomes"][2]["ci_upper"] = 10.3
    r["outcomes"][2]["notes"] = (r["outcomes"][2].get("notes") or "") + " | FT Table 2 prints 5.5 pp (0.7 to 10.3) vs abstract 5.6. Omitted from abstract (NS): Dose 2 prev +3.2 (-2.3 to 7.9), Dose 3 prev -2.4 (-6.5 to 2.5), Dose 3 acute +5.4 (-0.6 to 11.5)."
    r["outcomes"][3]["currency"] = "USD"
    r["outcomes"][3]["price_year"] = 2014
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT: total $17,887 ($17,064 participant time at BLS May 2014 $79/hr + $823 non-participant)."
    r["outcomes"][4]["notes"] = (r["outcomes"][4].get("notes") or "") + " | FT Table 3 (n=22/27, 81%): 20/22 (91%) cited MOC credit as participation factor; 10/22 (45%) would have joined without MOC."
    r["quality_appraisal"]["overall_rating"] = "Serious"
    rob_domains["Fiks_2016_REC08689"] = {
        "instrument": "ROBINS_I",
        "overall": "Serious",
        "domains": {"D1_confounding": "Serious", "D2_selection": "Serious", "D3_classification": "Low", "D4_deviations": "Moderate", "D5_missing_data": "Low (EHR) / Moderate (survey)", "D6_measurement": "Low (EHR) / Moderate (survey)", "D7_reporting": "Moderate"},
        "rationale": "Voluntary opt-in (27/227), unadjusted DiD with 0% vs 18% NPs (P=0.01), bundled QI precludes isolating MOC credit, abstract-vs-Table-2 discrepancies (5.7 vs 5.8, 5.6 vs 5.5, 11 vs 10 practices), independent CHOP funding.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (Pediatrics 2016;137(3):e20150675, 11 pp).", ["5.8 percentage points [95% CI 3.8 to 7.7]", "total cost of the MOC program was $17 887 ($662 per participant)"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Fiks_2016_REC08689", "funder/practices/DiDs/price_year/RoB", "not_reported/11/5.7+5.6/null/Abs-only", "public_academic_independent/10/5.8+5.5/2014 USD/ROBINS-I:Serious", "FULLTEXT_UPGRADE", "Pediatrics 2016 PDF Table 2-3", "CHOP (independent; zero ABP)", "Confirmed zero ABP affiliation; 3 NS HPV endpoints omitted from abstract; May 2014 BLS wage rate.", VERIFIER])

    # 3. Tabas_2011_REC00921 (MAJOR ABSTRACT ERROR 88% -> 82%!)
    r = find_rec(b1, "Tabas_2011_REC00921")
    r["intervention"]["accrediting_body"] = "ACCME-accredited provider (International AIDS Society-USA, IAS-USA)"
    r["intervention"]["commercial_support_present"] = "yes"
    r["funding_and_coi"]["coi_notes"] = "FT verified (Arch Intern Med 2011 p.846): Obtained funding (Baron; funder unnamed). IAS-USA receives pooled grants from 10 pharma companies (none used for this study); 2 authors (Jacobsen, Volberding) IAS-USA affiliated; no accreditor affiliation."
    r["outcomes"][0]["effect_estimate"] = 82
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | MAJOR INTERNAL PAPER ERROR: Abstract p.840 prints '88%' believing commercial support introduces bias, but Table 1/Comment p.843 show 512/627 (82%; physicians 300/351 [86%], others 212/276 [77%]) for 100% single-company support; '88% (678/770)' in Results p.842 is actually share underestimating the cost of coffee!"
    r["outcomes"][1]["notes"] = (r["outcomes"][1].get("notes") or "") + " | FT Table 2 item 10: physicians 61/368 (17%), others 46/307 (15%); pooled 107/675 (15.9%)."
    r["outcomes"][2]["outcome_name"] = "Respondents agreeing raising registration fees is effective way to decrease pharma/device support (%)"
    r["outcomes"][2]["notes"] = (r["outcomes"][2].get("notes") or "") + " | FT Table 2 item 8 construct differs from abstract ('willing to pay'): physicians 169/369 (46%), others 125/307 (41%); pooled 294/676 (43.5%). Table 4 adj OR for bias->fee: 2.43 (1.56-3.78, P<.01); bias->eliminate: 4.60 (2.16-9.83, P<.01)."
    r["quality_appraisal"]["overall_rating"] = "High risk of bias (1/5 MMAT Yes)"
    rob_domains["Tabas_2011_REC00921"] = {
        "instrument": "MMAT_2018",
        "overall": "High risk of bias / Low-to-moderate descriptive quality (1/5 criteria Yes)",
        "rationale": "Single HIV/AIDS CME provider convenience sample, 57% response rate + heavy item missingness (sex n=322/770), multiple internal reporting errors (Abstract 88% coffee-number error vs 82% bias, sex 37% vs 47.5%, NY/DC venue costs).",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (Arch Intern Med 2011;171(9):840-846, 7 pp).", ["512 of 627 [82%]", "88% (678 of 770) underestimated the cost of coffee"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Tabas_2011_REC00921", "outcomes[0]/construct/RoB", "88%/willing to pay/Abs-only", "82% (512/627)/effective way/MMAT:High(1/5 Yes)", "FULLTEXT_ERROR_FIX", "Arch Intern Med 2011 PDF p.842-844", "UCSF / IAS-USA (not accreditor)", "Abstract misprinted 88% (coffee underestimate) instead of 82% (512/627) perceived bias; extracted Table 4 ORs 2.43 and 4.60.", VERIFIER])

    # 4. Quigg_2009_REC00024
    r = find_rec(b1, "Quigg_2009_REC00024")
    r["funding_and_coi"]["coi_notes"] = "FT verified (JCEHP 2009 p.242): Authors report no disclosures; no funding statement. Academic neurologists evaluating AES CME committee slide audit (provider, not ACCME)."
    r["outcomes"][0]["p_value"] = 0.001
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | FT: observed agreement 0.36 vs chance 0.27 (P=.001); 12/14 (86%) AES reviewers, 29-slide deck, 606 total defects (incl. 50 'No defect'). Non-FDA-approved k=0.05 (P=.33), self-promotion k=0.04 (P=.25)."
    r["quality_appraisal"]["overall_rating"] = "Moderate-to-high risk of bias (2/5 MMAT Yes)"
    rob_domains["Quigg_2009_REC00024"] = {
        "instrument": "MMAT_2018",
        "overall": "Moderate-to-high risk of bias (2/5 criteria Yes)",
        "rationale": "High internal response (12/14, 86%), but tiny single-committee/single-deck convenience sample, unvalidated slide-by-slide rubric without gold-standard defect key, missing 95% CIs.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (JCEHP 2009;29(4):242-245, 4 pp).", ["only 0.115, falling into the poor range", "total of 606 defects (50.5 per reviewer)"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Quigg_2009_REC00024", "p_value/Table1_subtypes/RoB", "null/Abs-only", "p=0.001/9 defect subtypes/MMAT:Mod-High(2/5 Yes)", "FULLTEXT_UPGRADE", "JCEHP 2009 PDF Table 1 p.243", "UVA / Einstein (AES provider)", "Confirmed kappa=0.115 (obs 0.36 vs chance 0.27); non-FDA & self-promotion no better than chance.", VERIFIER])

    # 5. Barnes_2007_REC00017
    r = find_rec(b1, "Barnes_2007_REC00017")
    r["population"]["n_clinicians"] = 17
    r["population"]["n_providers_or_activities"] = 36
    r["intervention"]["accrediting_body"] = "Accreditation Council for Continuing Medical Education (ACCME)"
    r["funding_and_coi"]["funder_category"] = "public_academic_independent"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = False
    r["funding_and_coi"]["coi_notes"] = "FT verified (Jefferson Digital Commons accepted ms pp.7,12-13): Funded by CACME + Alliance for CME Collaboration Award; 'no industry funding'. Authors academic CME leaders (not ACCME staff), BUT 11/18 (61%) raters were ACCME surveyors + 2/18 (11%) ACCME staff (13/18=72% ACCME-affiliated raters)."
    r["outcomes"][0]["p_value"] = 0.0001
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | FT Table 1: single-rater ICC = .9030, p=0.000 (n=36 cases)."
    r["outcomes"][1]["notes"] = (r["outcomes"][1].get("notes") or "") + " | FT: mean 94% (SD=9.27), range 85%-99% across 36 simulated cases."
    r["outcomes"][2]["p_value"] = 0.01
    r["outcomes"][2]["notes"] = (r["outcomes"][2].get("notes") or "") + " | FT caveat: Spearman 0.932 (p<0.01, n=36) calculated after collapsing 4 risk tiers to 2 (low+mod vs high+very high)."
    r["outcomes"][3]["p_value"] = 0.0263
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT Table 1: weighted kappa = 0.5866, p=0.0263 (n=408 ratings)."
    r["quality_appraisal"]["overall_rating"] = "Moderate"
    rob_domains["Barnes_2007_REC00017"] = {
        "instrument": "MMAT_2018",
        "overall": "Moderate risk of bias (1/5 criteria clearly Yes; strong completion 17/18)",
        "rationale": "Convenience sample of 18 CME experts (13/18 ACCME surveyors/staff), simulated balanced cases, subjective expert gold standard, collapsed 4->2 tiers for Spearman rho, no CIs.",
    }
    set_prov(r, "open_access_full_text", "Green OA accepted manuscript PDF (Jefferson Digital Commons, JCEHP 2007, 20 pp).", ["Eleven were ACCME surveyors and 2 were ACCME staff", "0.5866 p = 0.0263 (n = 408)"])
    recon_rows.append([DATE_UTC, "batch_01_landmarks.json", "Barnes_2007_REC00017", "funder/rater_COI/p_values/RoB", "not_reported/null/Abs-only", "public_academic_independent/13of18 ACCME raters/MMAT:Mod", "FULLTEXT_UPGRADE", "Jefferson Digital Commons accepted ms PDF", "CACME (13/18 raters ACCME-affiliated)", "No industry funding; authors academic; 11 ACCME surveyors + 2 staff among 18 raters; 4->2 tier collapse for rho.", VERIFIER])

    b1_path.write_text(json.dumps(b1, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ================= BATCH 05 =================
    b5_path = EXT / "batch_05_tier1_quant.json"
    b5 = json.loads(b5_path.read_text(encoding="utf-8"))

    # 6. Gray_2018_REC08674
    r = find_rec(b5, "Gray_2018_REC08674")
    r["population"]["n_clinicians"] = 1260
    r["population"]["n_patients_or_encounters"] = 85931
    r["funding_and_coi"]["coi_notes"] = "FT verified (Ann Intern Med 2018 p.8): ABIM funded; ALL 5/5 authors have ABIM financial ties (3 employees [Gray, Vandergrift, Lipner], 1 consultant [Reschovsky], 1 personal fees [Landon]), despite boilerplate 'ABIM was not involved'."
    r["outcomes"][3]["effect_estimate"] = 1.4
    r["outcomes"][3]["ci_lower"] = -0.3
    r["outcomes"][3]["ci_upper"] = 3.2
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT Table 3 p.7: biennial eye exam adj diff 1.4 pp (-0.3 to 3.2, P=0.112); unadj IPTW 1.3 (-0.8 to 3.3, P=0.23). E-values for lower CI bounds: 1.05 (CHD LDL), 1.12 (DM comp), 1.25 (mammography)."
    r["quality_appraisal"]["overall_rating"] = "Serious"
    rob_domains["Gray_2018_REC08674"] = {
        "instrument": "ROBINS_I",
        "overall": "Serious",
        "domains": {"D1_confounding": "Serious", "D2_selection": "Moderate", "D3_classification": "Low", "D4_deviations": "Low", "D5_missing_data": "Low", "D6_measurement": "Moderate", "D7_reporting": "Moderate"},
        "rationale": "Self-selected maintainers vs non-maintainers within 1991 cohort (differential retention 73.5% vs 54.5%), missing practice-setting/EHR covariates for non-maintainers, tiny E-values (1.05-1.25), 5/5 authors financially tied to ABIM.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (Ann Intern Med 2018;169(2):97-105, 10 pp).", ["Biennial eye examinations | 3990 | 74.7 ± 0.6 | 73.4 ± 0.9 | 1.3 (−0.8 to 3.3) | 0.23 | 1.4 (−0.3 to 3.2) | 0.112", "E-values ranged from 1.16"])
    recon_rows.append([DATE_UTC, "batch_05_tier1_quant.json", "Gray_2018_REC08674", "outcomes[3]/n/COI/RoB", "null est/null/Abs-only", "1.4(-0.3 to 3.2)/1260+85931/5of5 ABIM ties/ROBINS-I:Serious", "FULLTEXT_UPGRADE", "Ann Intern Med 2018 PDF Table 3 p.7-8", "ABIM (5/5 authors)", "All 6 adjusted diffs match; added eye exam est/CI & E-values (1.05-1.25); differential retention 73.5% vs 54.5%.", VERIFIER])

    # 7. Gosain_2011_REC01028
    r = find_rec(b5, "Gosain_2011_REC01028")
    r["funding_and_coi"]["funder_category"] = "unfunded"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = True
    r["funding_and_coi"]["coi_notes"] = "FT verified (PRS 2011;128(4):995-999): Header explicitly labeled 'EDITORIAL'. Disclosure: 'no financial interests or commercial associations... No funding was required.' ABPS listed as institutional affiliation + supplied data."
    r["outcomes"][1]["notes"] = (r["outcomes"][1].get("notes") or "") + " | FT denominator error confirmed: 169 (5%) + 3,222 (95%) = 3,391 active certificate holders, NOT 2,413 participants; misplaced '(71 percent)' = 2,413/3,391=71.2%."
    r["outcomes"][3]["effect_estimate"] = 50
    r["outcomes"][3]["notes"] = (r["outcomes"][3].get("notes") or "") + " | FT Table 1: Cosmetic 1,048 (43.4%), Comp 1,002 (41.4% printed / 41.53% exact), Hand 256 (10.6%), CMF 107 (4.4%). Top 2 tracers: aug mammaplasty 687 (28.5%) + reduction 582 (24.1%) = 1,269/2,413 (52.6%; prose 'over 50 percent')."
    r["quality_appraisal"]["overall_rating"] = "Low (editorial advocacy with embedded ABPS uptake counts; AACODS)"
    rob_domains["Gosain_2011_REC01028"] = {
        "instrument": "grey_literature_AACODS",
        "overall": "Low (MMAT does not pass screening — editorial/commentary)",
        "rationale": "Explicitly labeled EDITORIAL advocating ABPS MOC with embedded descriptive counts; 3 reporting/rounding errors; Low objectivity and coverage (1 of 4 MOC components only).",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (PRS 2011;128(4):995-999, 5 pp).", ["EDITORIAL", "over 50 percent of participation is limited to two specific tracer procedures"])
    recon_rows.append([DATE_UTC, "batch_05_tier1_quant.json", "Gosain_2011_REC01028", "design_note/funder/errors/RoB", "not_reported/Abs-only", "EDITORIAL/unfunded/3 prose errors/AACODS:Low", "FULLTEXT_UPGRADE", "PRS 2011 PDF p.995-999", "ABPS (institutional affiliation)", "Explicit advocacy editorial with embedded ABPS uptake table; 169+3,222=3,391 vs 2,413 error confirmed.", VERIFIER])

    b5_path.write_text(json.dumps(b5, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ================= BATCH 07 =================
    b7_path = EXT / "batch_07_amendment2_rescued.json"
    b7 = json.loads(b7_path.read_text(encoding="utf-8"))

    # 8. Tofade_2012_REC02925 (CRITICAL DENOMINATOR FIX n=30 -> n=10!)
    r = find_rec(b7, "Tofade_2012_REC02925")
    r["population"]["n_clinicians"] = 10
    r["intervention"]["mandatory_vs_voluntary"] = "mixed"
    r["funding_and_coi"]["funder_category"] = "unfunded"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = False
    r["funding_and_coi"]["coi_notes"] = "FT verified (J Pharm Pract 26(3):237-247, ©2012): No financial support; no COI declared. Academic team (UMD, UVA, UNC Eshelman) appointed by NCBOP to self-evaluate NC CPD pilot they developed."
    r["outcomes"][0]["effect_estimate"] = 80
    r["outcomes"][0]["notes"] = (r["outcomes"][0].get("notes") or "") + " | CRITICAL DENOMINATOR FIX: of 30 randomly selected pharmacists claiming CPD, ONLY 10 ACTUALLY USED CPD and submitted portfolios (20/30=67% did NOT use CPD!). 80%=8/10 using NCBOP DB overrides (#1: 5->10h, #9: 3->18h); raw portfolio >=15h was 7/10 (70%)."
    r["outcomes"][1]["notes"] = (r["outcomes"][1].get("notes") or "") + " | CRITICAL DENOMINATOR FIX: 60% = 6/10 submitted portfolios (2 comprehensive, 4 adequate, 3 insufficient, 1 incomplete), NOT 60% of 30. Mid-audit abandoned independent dual review for simultaneous wall-screen scoring (no IRR)."
    r["quality_appraisal"]["overall_rating"] = "High risk of bias (1/5 MMAT Yes)"
    rob_domains["Tofade_2012_REC02925"] = {
        "instrument": "MMAT_2018",
        "overall": "High risk of bias (1/5 criteria Yes)",
        "rationale": "Tiny effective sample (n=10 of 30 selected; 67% non-use among self-reported CPD adopters), mid-audit abandonment of independent review (no IRR), portfolio vs DB hour discrepancies (#1, #9), self-evaluation of NC pilot.",
    }
    set_prov(r, "institutional_full_text", "U of T institutional PDF (J Pharm Pract 26(3):237-247, ©2012, 11 pp).", ["only 10 actually did so", "80% had more than15 hours", "60% had an overall assessment"])
    recon_rows.append([DATE_UTC, "batch_07_amendment2_rescued.json", "Tofade_2012_REC02925", "n_clinicians/funder/RoB", "30/not_reported/Abs-only", "10 (of 30 sampled)/unfunded/MMAT:High(1/5 Yes)", "FULLTEXT_DENOM_FIX", "J Pharm Pract 2012 PDF p.239-240", "UNC/UMD/UVA (NCBOP-appointed)", "20/30 self-reported CPD adopters did not actually use CPD; 80%=8/10 (7/10 raw), 60%=6/10; abandoned independent review.", VERIFIER])

    b7_path.write_text(json.dumps(b7, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    ROB_PATH.write_text(json.dumps(rob_domains, indent=2) + "\n", encoding="utf-8")
    with RECON.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(recon_rows)

    print(f"UPDATED 8 Wave 2 studies, updated {ROB_PATH.name} ({len(rob_domains)} total full-text RoB appraisals), appended {len(recon_rows)} reconciliation rows.")


if __name__ == "__main__":
    main()
