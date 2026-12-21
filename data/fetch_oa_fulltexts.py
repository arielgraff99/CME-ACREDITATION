#!/usr/bin/env python3
"""Download open-access full texts (Europe PMC JATS XML / plain text) for core Strata A-D candidates.

Never bypasses paywalls. Records exact HTTP status, source URL, byte count, and SHA-256 hash
in data/fulltexts/manifest.json for complete audit provenance.
"""
import hashlib
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCR_DIR = REPO / "screening"
FT_DIR = REPO / "data" / "fulltexts"
UA = "Mozilla/5.0 (compatible; CME-Accreditation-SR/1.0; +https://github.com/arielgraff99/CME-ACREDITATION)"


def extract_all_text(elem) -> str:
    parts = []
    if elem.text:
        parts.append(elem.text)
    for child in elem:
        parts.append(extract_all_text(child))
        if child.tail:
            parts.append(child.tail)
    return "".join(parts)


def xml_to_text(xml_str: str) -> str:
    try:
        root = ET.fromstring(xml_str)
    except ET.ParseError:
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml_str)).strip()
    sections = []
    for t in root.iter("article-title"):
        s = extract_all_text(t).strip()
        if s:
            sections.append(f"# {s}")
        break
    for ab in root.iter("abstract"):
        s = re.sub(r"\s+", " ", extract_all_text(ab)).strip()
        if s:
            sections.append(f"## Abstract\n{s}")
    for body in root.iter("body"):
        parts = []
        for elem in body.iter():
            tag = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
            if tag == "title":
                tt = extract_all_text(elem).strip()
                if tt:
                    parts.append(f"\n## {tt}")
            elif tag == "p":
                pp = re.sub(r"\s+", " ", extract_all_text(elem)).strip()
                if pp:
                    parts.append(pp)
            elif tag == "table-wrap":
                cap = elem.find(".//caption")
                lbl = elem.findtext(".//label") or ""
                ctext = re.sub(r"\s+", " ", extract_all_text(cap)).strip() if cap is not None else ""
                if lbl or ctext:
                    parts.append(f"\n[TABLE {lbl}: {ctext}]")
        if parts:
            sections.append("\n\n".join(parts))
        break
    # Extract author/funding/COI notes from back/front matter if present
    for fn_tag in ("funding-group", "fn-group", "notes"):
        for node in root.iter(fn_tag):
            txt = re.sub(r"\s+", " ", extract_all_text(node)).strip()
            if txt and len(txt) < 2500:
                sections.append(f"## [{fn_tag}]\n{txt}")
    return "\n\n".join(sections)


def fetch_epmc_fulltext(pmcid: str) -> tuple[bool, str, str]:
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        raw = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", errors="replace")
        if "<article" in raw or "<body" in raw:
            txt = xml_to_text(raw)
            if len(txt) > 500:
                return True, txt, url
        return False, "NOT_OA_XML_OR_TOO_SHORT", url
    except Exception as e:
        return False, f"ERR:{e}", url


def main() -> None:
    FT_DIR.mkdir(parents=True, exist_ok=True)
    triage = json.loads((SCR_DIR / "stage2_triage.json").read_text())
    core_strata = {
        "Stratum_A_Tier1_Direct",
        "Stratum_B_Tier2_Clinical_Resource",
        "Stratum_C_Tier3_Admin_Monetary",
        "Stratum_D_Prior_SR",
    }

    # Check if PMC6371486 / PMC5298426 / PMC7357781 / PMC13689803 are in corpus
    existing_pmcids = {r["pmcid"] for r in triage if r.get("pmcid")}
    print("Known check PMCids in triage:", {p: (p in existing_pmcids) for p in ["PMC13689803", "PMC12587789", "PMC13676289", "PMC6371486", "PMC5298426", "PMC7357781"]})

    # Target ALL core Strata A-D records with PMCID, plus top high-scoring Stratum E records with PMCID
    targets = [r for r in triage if r.get("pmcid") and r["priority_stratum"] in core_strata]
    # Add Stratum E records with high score (>=10) and PMCID
    stratum_e_top = [r for r in triage if r.get("pmcid") and r["priority_stratum"] == "Stratum_E_Abstract_Only_Secondary" and r["priority_score"] >= 10][:25]
    targets.extend(stratum_e_top)

    # Also resolve PMCID for top non-PMCID high-score Tier 1 / Tier 2 records? Keep fast: check targets first.
    print(f"Downloading OA full texts for {len(targets)} PMC candidates ({len(targets)-len(stratum_e_top)} core A-D + {len(stratum_e_top)} top E)...")

    manifest_path = FT_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}

    ok_cnt = 0
    fail_cnt = 0
    for idx, r in enumerate(targets, 1):
        rid = r["record_id"]
        pmcid = r["pmcid"]
        if rid in manifest and manifest[rid].get("status") == "OK":
            ok_cnt += 1
            continue
        ok, payload, url = fetch_epmc_fulltext(pmcid)
        if ok:
            out_file = FT_DIR / f"{rid}_{pmcid}.txt"
            out_file.write_text(payload, encoding="utf-8")
            sha = hashlib.sha256(out_file.read_bytes()).hexdigest()
            manifest[rid] = {
                "record_id": rid,
                "pmcid": pmcid,
                "stratum": r["priority_stratum"],
                "status": "OK",
                "source_url": url,
                "file": str(out_file.relative_to(REPO)),
                "chars": len(payload),
                "sha256": sha,
                "utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            ok_cnt += 1
        else:
            manifest[rid] = {
                "record_id": rid,
                "pmcid": pmcid,
                "stratum": r["priority_stratum"],
                "status": "UNAVAILABLE",
                "detail": payload[:120],
                "source_url": url,
                "utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            fail_cnt += 1
        if idx % 15 == 0 or idx == len(targets):
            print(f"  progress {idx}/{len(targets)} -> OK={ok_cnt}, FAIL={fail_cnt}", flush=True)
        time.sleep(0.35)

    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"DONE: OK={ok_cnt}, FAIL={fail_cnt}, saved to {manifest_path}")


if __name__ == "__main__":
    main()
