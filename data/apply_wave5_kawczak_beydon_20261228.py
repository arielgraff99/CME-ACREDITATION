#!/usr/bin/env python3
"""Apply verified Wave 5 full-text PDF audit updates for Kawczak 2009/2010 (REC_00981)
and Beydon 2010 (REC_04044).

NOTE: REC_04556_Sarana2026.pdf uploaded on 2026-12-28 is a ResearchGate abstract-only
print-to-PDF ('Full-text requested', no body/tables/references) and is intentionally NOT
upgraded to full text.

Brings full-text verification from 43/48 (89.6%) to 45/48 (93.8%), leaving 3
abstract-only studies unavailable (Lee 2007, Fore 1992, Sarana 2026).
Preserves DATA_EXTRACTION_SCHEMA.json compliance and verbatim provenance.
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
INBOX = REPO / "data" / "fulltexts" / "drive_inbox_20261224"

DATE_UTC = "2026-12-28T18:52:00Z"
VERIFIER = "AI Full-Text Audit Pass Wave 5 (pending human PI two-reviewer verification)"


def sha256_file(path: Path) -> tuple[int, str]:
    data = path.read_bytes()
    return len(data), hashlib.sha256(data).hexdigest()


def main() -> None:
    k_pdf = INBOX / "REC_00981_Kawczak2009.pdf"
    k_txt = INBOX / "REC_00981_PDF_TEXT.txt"
    b_pdf = INBOX / "REC_04044_Beydon2010.pdf"
    b_txt = INBOX / "REC_04044_PDF_TEXT.txt"

    k_bytes, k_pdf_sha = sha256_file(k_pdf)
    _, k_txt_sha = sha256_file(k_txt)
    k_chars = len(k_txt.read_text(encoding="utf-8"))

    b_bytes, b_pdf_sha = sha256_file(b_pdf)
    _, b_txt_sha = sha256_file(b_txt)
    b_chars = len(b_txt.read_text(encoding="utf-8"))

    # 1. Update institutional full-text manifest (entries #22 and #23)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest["Kawczak_2009_REC00981"] = {
        "record_id": "REC_00981",
        "pdf_file": "REC_00981_Kawczak2009.pdf",
        "txt_file": "data/fulltexts/drive_inbox_20261224/REC_00981_PDF_TEXT.txt",
        "pages": 5,
        "pdf_bytes": k_bytes,
        "pdf_sha256": k_pdf_sha,
        "txt_chars": k_chars,
        "txt_sha256": k_txt_sha,
    }
    manifest["Beydon_2010_REC04044"] = {
        "record_id": "REC_04044",
        "pdf_file": "REC_04044_Beydon2010.pdf",
        "txt_file": "data/fulltexts/drive_inbox_20261224/REC_04044_PDF_TEXT.txt",
        "pages": 5,
        "pdf_bytes": b_bytes,
        "pdf_sha256": b_pdf_sha,
        "txt_chars": b_chars,
        "txt_sha256": b_txt_sha,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    # 2. Update Kawczak_2009_REC00981 in batch_01_landmarks.json
    b1_path = EXT / "batch_01_landmarks.json"
    b1 = json.loads(b1_path.read_text(encoding="utf-8"))
    rk = next(x for x in b1 if x.get("study_id") == "Kawczak_2009_REC00981")

    # Note: Canonical print issue is Acad Med. 2010;85(1):80-84 (PubMed epub/indexed 2009).
    rk["citation"]["year"] = 2010
    rk["citation"]["authors"] = [
        "Steven Kawczak",
        "William Carey",
        "Rocio Lopez",
        "Donna Jackman",
    ]
    rk["translation"]["numeric_tables_verified_against_original"] = True
    rk["funding_and_coi"]["funder_category"] = "unfunded"
    rk["funding_and_coi"]["accreditor_affiliated_authors"] = False
    rk["funding_and_coi"]["coi_notes"] = (
        "FT verified (Acad Med 2010;85(1):80-84, epub/indexed 2009): "
        "Funding/Support: None. Other disclosures: None. Ethical approval: Not applicable. "
        "All 4 authors are employees of Cleveland Clinic (3 at Center for Continuing Education [CCE], "
        "1 at Quantitative Health Sciences). CCE is an ACCME-accredited provider ('accreditation with "
        "commendation'), NOT an accrediting body (accreditor_affiliated_authors=False), though "
        "institutional provider self-evaluation interest is notable as authors conclude 'the prohibition "
        "of commercial support for CME is not needed.'"
    )

    rk["outcomes"][0]["notes"] = (
        "FT verified (Tables 1-4, pp.81-82): 346 completed 2007 CME activities, 95,429 participants "
        "(range 1-3,080, median 276); evaluation response rate ~70% (omitted from abstract). "
        "Q2 ('yes' satisfactorily free from commercial bias): activity-type means 97.3% (RSS, 95% CL "
        "96.2-98.4) to 99.2% (journal-related 97.0-100.0; other enduring 96.9-100.0); overall abstract "
        "mean 98.4%. Q1 (4-pt scale 'excellent'/'good'): 95.8% (RSS: 73.3%+22.5%) to 99.3% (journal: "
        "78.3%+21.0%); 'fair'/'poor' 1.0%-6.8%; 'poor' 0% (dinner) to 0.7% (RSS). Despite abstract "
        "wording 'prospective analysis', Methods describe retrospective analysis of completed 2007 "
        "administrative evaluations."
    )
    rk["outcomes"][1]["notes"] = (
        "FT verified (Table 1, 3, 4, pp.81-82): No commercial support = 149 activities (43.1%), "
        "1,987 credits (53%), 52,044 participants (54.5%). Q2 'yes': 98.0% (95% CL 97.3-98.8). "
        "Q1 4-pt scale: Excellent 73.6% (71.0-76.3), Good 23.5% (21.3-25.7), Fair 2.5% (0.8-4.2), "
        "Poor 0.4% (0.1-0.6). ANOVA P>.05 (no exact F-statistic or p-value printed)."
    )
    rk["outcomes"][2]["notes"] = (
        "FT verified (Table 1, 3, 4, pp.81-82): Single-source commercial support = 79 activities (22.8%), "
        "124 credits (3.3%), 10,753 participants (11.3%). Q2 'yes': 98.5% (95% CL 97.5-99.5). "
        "Q1 4-pt scale: Excellent 73.0% (69.4-76.7), Good 25.5% (22.1-29.0), Fair 1.3% (0.6-2.0), "
        "Poor 0.1% (0.0-0.2). CRITICAL CONFOUNDING OMITTED FROM ABSTRACT: single-source activities "
        "received extra firewall oversight (independent content-expert review of slides/syllabus/"
        "subject matter + promotional color/branding review). ANOVA P>.05 (no exact p-value)."
    )
    rk["outcomes"][3]["notes"] = (
        "FT verified (Table 1, 3, 4, pp.81-82): Multiple-source commercial support = 118 activities "
        "(34.1%), 1,638 credits (43.7%), 32,632 participants (34.2%). Total commercially supported = "
        "197 (56.9%). Q2 'yes': 98.3% (95% CL 97.4-99.1). Q1 4-pt scale: Excellent 72.9% (70.2-75.6), "
        "Good 24.5% (22.1-26.9), Fair 2.4% (1.4-3.4), Poor 0.2% (0.1-0.2). ANOVA P>.05 (no exact p-value)."
    )

    rk["quality_appraisal"]["instrument"] = "ROBINS_I"
    rk["quality_appraisal"]["overall_rating"] = "Serious (AI full-text pass)"

    pk = rk.setdefault("_provenance", {})
    pk["source_type"] = "institutional_full_text"
    pk["source_file"] = "data/fulltexts/drive_inbox_20261224/REC_00981_PDF_TEXT.txt"
    pk["fulltext_pdf_sha256"] = k_pdf_sha
    pk["fulltext_verified_date"] = "2026-12-28"
    pk["fulltext_note"] = (
        "Institutional 5-page PDF (Acad Med 2010;85(1):80-84; epub/indexed 2009; 31,173 bytes UTF-8 text; "
        "Tables 1-4 verified verbatim)."
    )

    b1_path.write_text(json.dumps(b1, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3. Update Beydon_2010_REC04044 in batch_07_amendment2_rescued.json
    b7_path = EXT / "batch_07_amendment2_rescued.json"
    b7 = json.loads(b7_path.read_text(encoding="utf-8"))
    rb = next(x for x in b7 if x.get("study_id") == "Beydon_2010_REC04044")

    rb["translation"]["numeric_tables_verified_against_original"] = True
    rb["funding_and_coi"]["funder_category"] = "public_academic_independent"
    rb["funding_and_coi"]["accreditor_affiliated_authors"] = True
    rb["funding_and_coi"]["coi_notes"] = (
        "FT verified (Ann Fr Anesth Reanim 2010;29(11):782-786, French original): "
        "5/5 authors hold CFAR leadership roles (Commission formation initiale, Commission accréditation, "
        "Commission pédagogique, Conseil scientifique, Présidente du Cfar). Yet Conflit d'intérêt (p.786) "
        "states: 'Les auteurs sont membres du Collège français des AR. Ils n'ont pas de conflit d'intérêt "
        "par rapport au thème traité dans cet article.' Funded internally by Pôle d'anesthésie réanimation, "
        "CHU d'Angers."
    )

    rb["outcomes"][0]["notes"] = (
        "FT verified (p.783-784): 18/21 (86%) French university-hospital (CHU) simulation centres "
        "responded (Dec 2009-Jan 2010; 52 closed + 2 open questions; 29 five-point Likert items). "
        "Note paper itself omits the questionnaire and contains minor print typos (p.784: '(n = 39%)' "
        "for 3-4 doctors; '20-50 % : (33%)' for annual external physician capacity). Capacity for "
        "external senior doctors/yr: 5-10 (17%), 10-20 (33%), 20-50 (33%), 50-100 (17%). Only 38% "
        "supported external audit before opening centres to outsiders; 24% supported mandatory "
        "simulation diploma; 28% (5/18) had full and 28% (5/18) partial maintenance budgets. "
        "Shared scenarios supported by 75%, shared learning objectives 93%, mandatory core scenarios 85%, "
        "1-day module 72%. Cites Kurrek & Devitt 1997 Canadian cost benchmark (CAD 650,000 setup, "
        "CAD 320,000/yr salaries, 10% fee recovery)."
    )
    rb["outcomes"][1]["outcome_name"] = (
        "Share of French simulation centres declaring total autonomy from manufacturer equipment loans (8/18; complement 10/18 use >=1 loan)"
    )
    rb["outcomes"][1]["effect_estimate"] = 44.0
    rb["outcomes"][1]["notes"] = (
        "FT ABSTRACT-VS-FULL-TEXT DISCREPANCY (p.783): French abstract states 'plus d'un tiers' and "
        "English abstract 'one third', but Results p.783 report loans by item type: adult simulators "
        "7/18 (39%), intubation heads 8/18 (44%), pediatric 4/18 (22%), central-line mannequins 3/18 "
        "(16%), echo-ALR 1/18 (5%)—with ONLY 8/18 (44%) declaring total autonomy from manufacturer "
        "loans (implied complement: 10/18 = 55.6% used at least one loan; verbatim printed figure 44% "
        "recorded as effect_estimate per strict digit-provenance rule). OMITTED FROM BOTH ABSTRACTS: "
        "4/18 (22%) perceived 'tangible commercial pressure' ('pression commerciale tangible'), "
        "11/18 (61%) said loans generated no COI, 11/18 (61%) favoured complete independence from "
        "industry, and 6/18 (33%) participated in events organised by industry."
    )

    # Append 2 newly uncovered full-text descriptive outcomes (keep direction neutral so Amendment 3 counts stay invariant)
    existing_names = {o["outcome_name"] for o in rb["outcomes"]}
    new_beydon_outcomes = [
        {
            "domain": "domain_4_monetary_commercial",
            "moore_level": "system_admin_economic_non_moore",
            "economic_perspective": "clinician_provider",
            "outcome_name": "French simulation centres perceiving tangible commercial pressure from manufacturers (4/18)",
            "metric_type": "percentage",
            "effect_estimate": 22.0,
            "ci_lower": None,
            "ci_upper": None,
            "p_value": None,
            "currency_original": None,
            "price_year": None,
            "value_2026_usd_ppp": None,
            "direction_of_effect": "descriptive_financial_metric",
            "notes": (
                "FT verified (p.783, omitted from both French and English abstracts): "
                "4/18 (22%) perceived 'une pression commerciale tangible' from manufacturers; "
                "11/18 (61%) reported loans did not generate COI; 11/18 (61%) favoured complete "
                "independence from industry."
            ),
        },
        {
            "domain": "domain_3_administrative_governance",
            "moore_level": "system_admin_economic_non_moore",
            "economic_perspective": "clinician_provider",
            "outcome_name": "French simulation centres supporting external audit before opening to external clinicians",
            "metric_type": "percentage",
            "effect_estimate": 38.0,
            "ci_lower": None,
            "ci_upper": None,
            "p_value": None,
            "currency_original": None,
            "price_year": None,
            "value_2026_usd_ppp": None,
            "direction_of_effect": "descriptive_financial_metric",
            "notes": (
                "FT verified (p.784, omitted from abstract): 'L'idée de dépendre d'un audit extérieur "
                "pour s'ouvrir à l'extérieur est marginale (38 %)'; mandatory simulation diploma supported "
                "by only 24%; 60% preferred opening when feeling capable."
            ),
        },
    ]
    for no in new_beydon_outcomes:
        if no["outcome_name"] not in existing_names:
            rb["outcomes"].append(no)

    rb["quality_appraisal"]["instrument"] = "MMAT_2018"
    rb["quality_appraisal"]["overall_rating"] = "Moderate-to-high RoB (small n=18 volunteer survey; AI full-text pass)"

    pb = rb.setdefault("_provenance", {})
    pb["source_type"] = "institutional_full_text"
    pb["source_file"] = "data/fulltexts/drive_inbox_20261224/REC_04044_PDF_TEXT.txt"
    pb["fulltext_pdf_sha256"] = b_pdf_sha
    pb["fulltext_verified_date"] = "2026-12-28"
    pb["fulltext_note"] = (
        "Institutional 5-page French PDF (Ann Fr Anesth Reanim 2010;29(11):782-786; "
        "32,910 bytes UTF-8 text; full text verified verbatim)."
    )

    b7_path.write_text(json.dumps(b7, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. Update fulltext_rob_domains_20261224.json (entries #22 and #23)
    rob_domains = json.loads(ROB_PATH.read_text(encoding="utf-8"))
    rob_domains["Kawczak_2009_REC00981"] = {
        "instrument": "ROBINS_I",
        "overall": "Serious",
        "domains": {
            "D1_confounding": "Serious (single-source activities received extra independent content-expert and branding/color firewall review absent from unsupported/multi-source arms; no multivariable adjustment)",
            "D2_selection": "Moderate (all completed 2007 Cleveland Clinic CCE activities included; ~70% evaluation response rate; non-responder bias unassessed)",
            "D3_classification": "Low (administrative funding source classification: none/single/multiple)",
            "D4_deviations": "Moderate (differential internal review protocol applied specifically to single-source arm)",
            "D5_missing_data": "Moderate (~30% missing participant evaluations; unweighted/missing denominators)",
            "D6_measurement": "Serious (self-reported post-activity learner perception only; extreme 97-99% ceiling effect; insensitive to subtle framing/topic-selection bias)",
            "D7_reporting": "Moderate (no exact F-statistics or p-values; ANOVA on bounded ceiling proportions without clustering by activity size 1-3,080; abstract calls retrospective query 'prospective')",
        },
        "rationale": (
            "All Table 1-4 figures verified verbatim (n=346 activities, 95,429 participants, ~70% response). "
            "Serious RoB driven by confounding from extra single-source firewall oversight, ceiling-compressed "
            "self-reported perception outcomes (98.4%), unclustered ANOVA without exact p-values, and single "
            "academic-provider setting concluding against commercial-support prohibition."
        ),
    }
    rob_domains["Beydon_2010_REC04044"] = {
        "instrument": "MMAT_2018",
        "overall": "Moderate-to-high RoB (AI full-text pass)",
        "domains": {
            "Q4_1_sampling": "Low risk (national census attempt targeting all 21 French CHU simulation centres)",
            "Q4_2_representativeness": "Moderate risk (18/21 [86%] responded; 3 non-responding centres uncharacterised; excludes private/non-CHU settings)",
            "Q4_3_measurements": "High risk (questionnaire not published; self-reported COI/pressure; minor text typos e.g. '(n = 39%)', '20-50 % : (33%)')",
            "Q4_4_nonresponse_bias": "Moderate risk (86% response rate good, but non-responder bias not assessed)",
            "Q4_5_statistics": "Moderate risk (descriptive percentages only; denominator ambiguity on items not matching n=18 integers, e.g. 38%, 93%, 85%)",
        },
        "rationale": (
            "All French full-text sections verified verbatim. Important abstract-vs-full-text discrepancy: "
            "abstracts report 'one third'/'plus d'un tiers' benefiting from manufacturer loans, whereas "
            "Results p.783 show only 8/18 (44%) totally autonomous (10/18 = 55.6% using >=1 loan type), "
            "4/18 (22%) perceiving tangible commercial pressure, 11/18 (61%) favouring full independence "
            "from industry, and only 38% supporting external audit. 5/5 authors hold CFAR leadership roles "
            "(incl. Commission accréditation & President) yet declare no COI."
        ),
    }
    ROB_PATH.write_text(json.dumps(rob_domains, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 5. Append reconciliation rows
    existing_recon = RECON.read_text(encoding="utf-8")
    with RECON.open("a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if "REC_00981_PDF_TEXT.txt" not in existing_recon:
            w.writerow([
                DATE_UTC,
                "batch_01_landmarks.json",
                "Kawczak_2009_REC00981",
                "year/COI/response_rate/confounding/RoB",
                "2009/abs-only/pending",
                "2010 print (epub 2009)/unfunded+provider self-eval/70% resp/extra single-source firewall/ROBINS-I:Serious",
                "FULLTEXT_UPGRADE",
                "Acad Med 2010;85(1):80-84 PDF (5 pp, 31,173 B txt)",
                "Non-accreditor provider (Cleveland Clinic CCE; ACCME-accredited with commendation; Funding/Disclosures: None)",
                "Tables 1-4 verified (149/79/118; 98.0%/98.5%/98.3%; poor 0.4%/0.1%/0.2%). Omitted from abs: ~70% resp rate, extra single-source content+branding review, no exact p-values, retrospective query called 'prospective'.",
                VERIFIER,
            ])
        if "REC_04044_PDF_TEXT.txt" not in existing_recon:
            w.writerow([
                DATE_UTC,
                "batch_07_amendment2_rescued.json",
                "Beydon_2010_REC04044",
                "loans/commercial_pressure/COI/audit/RoB",
                "abs 'one third'/pending",
                "10/18 (55.6%) >=1 loan type; 4/18 (22%) pressure; 11/18 (61%) want independence; 38% ext audit; MMAT:Mod-high",
                "FULLTEXT_UPGRADE",
                "Ann Fr Anesth Reanim 2010;29(11):782-786 PDF (5 pp, 32,910 B txt)",
                "Accreditor-affiliated (5/5 CFAR leaders incl. Commission accréditation & President; declare no COI; CHU d'Angers funded)",
                "Abstract says 'one third'/'plus d'un tiers' vs Results p.783 only 8/18 (44%) totally autonomous (adult 39%, intubation 44%, ped 22%, CVC 16%, echo 5%). 6/18 (33%) industry-organised events. Print typos '(n = 39%)' & '20-50 % : (33%)'.",
                VERIFIER,
            ])

    # 6. Update included_studies_master.json
    master = json.loads(MASTER_PATH.read_text(encoding="utf-8"))
    by_id = {
        "Kawczak_2009_REC00981": (rk, "batch_01_landmarks.json"),
        "Beydon_2010_REC04044": (rb, "batch_07_amendment2_rescued.json"),
    }
    for i, rec in enumerate(master["records"]):
        sid = rec.get("study_id")
        if sid in by_id:
            updated, batch_name = by_id[sid]
            r_copy = json.loads(json.dumps(updated))
            r_copy["_batch"] = rec.get("_batch", batch_name)
            master["records"][i] = r_copy
    MASTER_PATH.write_text(json.dumps(master, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(
        f"UPDATED Kawczak_2009_REC00981 (PDF SHA256={k_pdf_sha[:16]}...) | "
        f"Beydon_2010_REC04044 (PDF SHA256={b_pdf_sha[:16]}...) | "
        f"manifest={len(manifest)} entries | Sarana_2026_REC04556 kept abstract-only"
    )


if __name__ == "__main__":
    main()
