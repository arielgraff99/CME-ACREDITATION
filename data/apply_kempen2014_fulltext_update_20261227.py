#!/usr/bin/env python3
"""Apply verified Wave 4 full-text HTML audit update for Kempen 2014 (REC_00985).

Brings full-text verification from 42/48 (87.5%) to 43/48 (89.6%), leaving 5
abstract-only studies unavailable (Kawczak 2009, Beydon 2010, Lee 2007, Fore 1992,
Sarana 2026). Preserves DATA_EXTRACTION_SCHEMA.json compliance and verbatim provenance.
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
HTML_PATH = REPO / "data" / "fulltexts" / "drive_inbox_20261224" / "REC_00985_Kempen2014.html"
TXT_PATH = REPO / "data" / "fulltexts" / "drive_inbox_20261224" / "REC_00985_FULLTEXT.txt"

DATE_UTC = "2026-12-27T12:20:00Z"
VERIFIER = "AI Full-Text Audit Pass Wave 4 (pending human PI two-reviewer verification)"


def main() -> None:
    html_bytes = HTML_PATH.read_bytes()
    txt_str = TXT_PATH.read_text(encoding="utf-8")
    html_sha = hashlib.sha256(html_bytes).hexdigest()
    txt_sha = hashlib.sha256(TXT_PATH.read_bytes()).hexdigest()

    # 1. Update manifest (entry #21)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest["Kempen_2014_REC00985"] = {
        "record_id": "REC_00985",
        "pdf_file": "REC_00985_Kempen2014.html (Ovid/LWW HTML full text)",
        "txt_file": "data/fulltexts/drive_inbox_20261224/REC_00985_FULLTEXT.txt",
        "pages": 9,
        "pdf_bytes": len(html_bytes),
        "pdf_sha256": html_sha,
        "txt_chars": len(txt_str),
        "txt_sha256": txt_sha,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    # 2. Update batch_05_tier1_quant.json
    b5_path = EXT / "batch_05_tier1_quant.json"
    b5 = json.loads(b5_path.read_text(encoding="utf-8"))
    r = next(x for x in b5 if x.get("study_id") == "Kempen_2014_REC00985")

    r["translation"]["numeric_tables_verified_against_original"] = True
    r["funding_and_coi"]["funder_category"] = "not_reported"
    r["funding_and_coi"]["accreditor_affiliated_authors"] = False
    r["funding_and_coi"]["coi_notes"] = (
        "FT verified (Anesth Analg 2014;118(6):1378-1386, 'The Open Mind' essay): "
        "DISCLOSURES block lists only Name (Paul Martin Kempen, MD, PhD), Contribution, "
        "Attestation, and Handling Editor (Steven L. Shafer, MD)—no explicit Funding or "
        "Competing Interests statement. Author is an independent practising anesthesiologist "
        "(certified 1989, recertified 2005) writing explicitly in opposition to MOC/MOL."
    )

    r["outcomes"][0]["notes"] = (
        "FT verified (The Open Mind essay, p.1379): 'With 182 disciplinary actions from >42,000 "
        "licensed physicians in Ohio, incompetency remained clearly a rare instigating problem.' "
        "No MOC/CME stratification. Secondary external citations in essay (not primary data): "
        "2007 CME gross receipts/registration fees $2.5B, 2011 ABMS IRS 990 income $374M "
        "(Table 1 embedded as image in HTML, not OCR text), 2014 ABA exam fee $3,650, "
        "2009 ABP chair salary $1,241,588 vs $2,713,406 deficit."
    )
    r["outcomes"][4]["notes"] = (
        "FT verified (p.1379): FOIA returned 6 records from 5 physicians (1 retired, "
        "3 'sexual boundaries', 1 left state after '2 lawsuits/license cycle'). Author concludes "
        "'only 2 of these disciplined physicians were actually incompetent... 0.005%' without "
        "specifying criteria or which 2 of the 5 physicians were classified incompetent. "
        "Single-author advocacy essay with no independent rater or MOC comparator."
    )

    r["quality_appraisal"]["instrument"] = "grey_literature_AACODS"
    r["quality_appraisal"]["overall_rating"] = "Low quality (essay with unverified FOIA count; AI full-text pass)"

    prov = r.setdefault("_provenance", {})
    prov["source_type"] = "institutional_full_text"
    prov["source_file"] = "data/fulltexts/drive_inbox_20261224/REC_00985_FULLTEXT.txt"
    prov["fulltext_pdf_sha256"] = html_sha
    prov["fulltext_verified_date"] = "2026-12-27"
    prov["fulltext_note"] = "Ovid/LWW institutional HTML full text (Anesth Analg 2014;118(6):1378-1386, 'The Open Mind', 51,441 chars; Table 1 image-only)."

    b5_path.write_text(json.dumps(b5, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3. Update fulltext_rob_domains_20261224.json (entry #21)
    rob_domains = json.loads(ROB_PATH.read_text(encoding="utf-8"))
    rob_domains["Kempen_2014_REC00985"] = {
        "instrument": "grey_literature_AACODS",
        "overall": "Low quality (essay)",
        "domains": {
            "Authority": "Moderate (practising anesthesiologist; no regulatory/audit credentials)",
            "Accuracy": "Low (single-author FOIA; unspecified '2 of 5' incompetency criteria; Table 1 image-only)",
            "Coverage": "Low (single state, 1 FY, no MOC/CME stratification)",
            "Objectivity": "Low (strongly polemical 'The Open Mind' essay opposing MOC/MOL; links to changeboardrecert.com)",
            "Date": "High (FY2011 data; 2014 publication)",
            "Significance": "Moderate (rare primary FOIA benchmark for US state-board action causes)",
        },
        "rationale": (
            "Explicitly published as 'The Open Mind' advocacy essay opposing MOC/MOL. "
            "All 5 extracted Ohio FY2011 FOIA counts verified verbatim, yet single-author review "
            "lacks independent rater, case definitions, or MOC stratification, and leaves unexplained "
            "which 2 of 5 returned physicians were judged incompetent. Omits Funding/COI statements."
        ),
    }
    ROB_PATH.write_text(json.dumps(rob_domains, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. Append reconciliation row
    existing_recon = RECON.read_text(encoding="utf-8")
    if "REC_00985_FULLTEXT.txt" not in existing_recon:
        with RECON.open("a", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerow([
                DATE_UTC,
                "batch_05_tier1_quant.json",
                "Kempen_2014_REC00985",
                "article_type/COI/FOIA_details/RoB",
                "Abs-only/pending",
                "The Open Mind essay/no Funding or COI statement/FY2011 FOIA verified verbatim/AACODS:Low qual",
                "FULLTEXT_UPGRADE",
                "Anesth Analg 2014;118(6):1378-1386 Ovid HTML (51,441 chars)",
                "Independent (no accreditor affiliation; no Funding/COI disclosed)",
                "All Ohio counts verified (182/>42k; 48%/17%/7%; 6 recs/5 phys; 2=0.005%); criteria for '2 of 5' unspecified; Table 1 image-only in HTML.",
                VERIFIER,
            ])

    # 5. Update included_studies_master.json
    master = json.loads(MASTER_PATH.read_text(encoding="utf-8"))
    for i, rec in enumerate(master["records"]):
        if rec.get("study_id") == "Kempen_2014_REC00985":
            r_copy = json.loads(json.dumps(r))
            r_copy["_batch"] = rec.get("_batch", "batch_05_tier1_quant.json")
            master["records"][i] = r_copy
            break
    MASTER_PATH.write_text(json.dumps(master, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"UPDATED Kempen_2014_REC00985 | HTML SHA256={html_sha[:16]}... | AACODS: Low qual (essay)")


if __name__ == "__main__":
    main()
