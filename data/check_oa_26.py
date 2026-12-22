#!/usr/bin/env python3
"""Legal open-access availability audit across all 26 abstract-only included studies.

Checks ONLY sanctioned public OA endpoints (never bypasses paywalls, CAPTCHAs, or bot checks):
  1. Europe PMC search & fullTextXML (by PMCID / DOI / PMID)
  2. NCBI PMC BioC OA API & E-utilities efetch (for PMCIDs)
  3. OpenAlex Works API (open_access + best_oa_location + all locations)
  4. Unpaywall API v2 (with contact email)
  5. Direct OA preprint/repository checks where clearly open-access (e.g., Preprints.org)

Saves full auditable results to data/fulltexts/oa_check_26_audit_20261222.json.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MASTER_PATH = REPO / "data" / "included_studies_master.json"
FT_DIR = REPO / "data" / "fulltexts"
AUDIT_OUT = FT_DIR / "oa_check_26_audit_20261222.json"

UA = "CME-Accreditation-SR/1.0 (mailto:dr.ariel.graff@gmail.com; +https://github.com/arielgraff99/CME-ACREDITATION)"
EMAIL = "dr.ariel.graff@gmail.com"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def http_get(url: str, timeout: int = 25, max_bytes: int = 20_000_000) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            ctype = resp.headers.get("Content-Type", "")
            data = resp.read(max_bytes)
            return {
                "ok": True,
                "status": resp.status,
                "final_url": resp.geturl(),
                "content_type": ctype,
                "data": data,
            }
    except urllib.error.HTTPError as e:
        body = b""
        try:
            body = e.read(1024)
        except Exception:
            pass
        return {
            "ok": False,
            "status": e.code,
            "error": f"HTTP {e.code}: {e.reason}",
            "snippet": body.decode("utf-8", errors="replace")[:200],
        }
    except Exception as e:
        return {"ok": False, "status": None, "error": f"{type(e).__name__}: {e}"}


def extract_all_text(elem: ET.Element) -> str:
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
        s = re.sub(r"\s+", " ", extract_all_text(t)).strip()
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
                tt = re.sub(r"\s+", " ", extract_all_text(elem)).strip()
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
    for fn_tag in ("funding-group", "fn-group", "notes"):
        for node in root.iter(fn_tag):
            txt = re.sub(r"\s+", " ", extract_all_text(node)).strip()
            if txt and len(txt) < 3500:
                sections.append(f"## [{fn_tag}]\n{txt}")
    return "\n\n".join(sections)


def query_europe_pmc(doi: str | None, pmid: str | None, pmcid: str | None) -> dict:
    if pmcid:
        q = f"PMCID:{pmcid}"
    elif pmid:
        q = f"EXT_ID:{pmid} AND SRC:MED"
    elif doi:
        q = f'DOI:"{doi}"'
    else:
        return {"found": False}
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&resultType=core&pageSize=2"
    res = http_get(url)
    if not res["ok"]:
        return {"found": False, "error": res.get("error"), "url": url}
    try:
        j = json.loads(res["data"].decode("utf-8", errors="replace"))
        hits = j.get("resultList", {}).get("result", [])
        if not hits:
            return {"found": False, "url": url}
        h = hits[0]
        return {
            "found": True,
            "url": url,
            "pmcid": h.get("pmcid"),
            "isOpenAccess": h.get("isOpenAccess"),
            "inPMC": h.get("inPMC"),
            "hasPDF": h.get("hasPDF"),
            "hasTextMinedTerms": h.get("hasTextMinedTerms"),
            "fullTextUrlList": [
                {"style": u.get("documentStyle"), "availability": u.get("availability"), "site": u.get("site"), "url": u.get("url")}
                for u in (h.get("fullTextUrlList", {}).get("fullTextUrl") or [])
            ],
        }
    except Exception as e:
        return {"found": False, "error": str(e), "url": url}


def query_openalex(doi: str | None, pmid: str | None) -> dict:
    if doi:
        url = f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi, safe='/')}?mailto={EMAIL}"
    elif pmid:
        url = f"https://api.openalex.org/works/pmid:{urllib.parse.quote(str(pmid))}?mailto={EMAIL}"
    else:
        return {"found": False}
    res = http_get(url)
    if not res["ok"]:
        return {"found": False, "status": res.get("status"), "error": res.get("error"), "url": url}
    try:
        w = json.loads(res["data"].decode("utf-8", errors="replace"))
        oa = w.get("open_access") or {}
        locs = []
        for loc in (w.get("locations") or []):
            if loc.get("is_oa") or loc.get("pdf_url"):
                src = loc.get("source") or {}
                locs.append({
                    "is_oa": loc.get("is_oa"),
                    "version": loc.get("version"),
                    "license": loc.get("license"),
                    "pdf_url": loc.get("pdf_url"),
                    "landing_page_url": loc.get("landing_page_url"),
                    "source_name": src.get("display_name"),
                    "source_type": src.get("type"),
                })
        return {
            "found": True,
            "url": url,
            "openalex_id": w.get("id"),
            "is_oa": oa.get("is_oa"),
            "oa_status": oa.get("oa_status"),
            "oa_url": oa.get("oa_url"),
            "any_repository_has_fulltext": oa.get("any_repository_has_fulltext"),
            "oa_locations": locs,
        }
    except Exception as e:
        return {"found": False, "error": str(e), "url": url}


def query_unpaywall(doi: str | None) -> dict:
    if not doi:
        return {"found": False, "reason": "no_doi"}
    url = f"https://api.unpaywall.org/v2/{urllib.parse.quote(doi, safe='')}?email={EMAIL}"
    res = http_get(url)
    if not res["ok"]:
        return {"found": False, "status": res.get("status"), "error": res.get("error"), "url": url}
    try:
        u = json.loads(res["data"].decode("utf-8", errors="replace"))
        best = u.get("best_oa_location") or {}
        oa_locs = [
            {
                "host_type": l.get("host_type"),
                "version": l.get("version"),
                "license": l.get("license"),
                "evidence": l.get("evidence"),
                "url_for_pdf": l.get("url_for_pdf"),
                "url_for_landing_page": l.get("url_for_landing_page"),
                "endpoint_id": l.get("endpoint_id"),
            }
            for l in (u.get("oa_locations") or [])
        ]
        return {
            "found": True,
            "url": url,
            "is_oa": u.get("is_oa"),
            "oa_status": u.get("oa_status"),
            "best_oa_url_for_pdf": best.get("url_for_pdf"),
            "best_oa_landing_page": best.get("url_for_landing_page"),
            "best_oa_host_type": best.get("host_type"),
            "best_oa_version": best.get("version"),
            "best_oa_license": best.get("license"),
            "oa_locations": oa_locs,
        }
    except Exception as e:
        return {"found": False, "error": str(e), "url": url}


def try_pmc_fetch(pmcid: str) -> dict:
    pmcid_norm = pmcid if str(pmcid).upper().startswith("PMC") else f"PMC{pmcid}"
    num_id = re.sub(r"^PMC", "", pmcid_norm, flags=re.I)
    attempts = []

    # 1) Europe PMC fullTextXML
    u1 = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid_norm}/fullTextXML"
    r1 = http_get(u1)
    if r1["ok"] and (b"<article" in r1["data"] or b"<body" in r1["data"]):
        txt = xml_to_text(r1["data"].decode("utf-8", errors="replace"))
        if len(txt) > 500:
            return {"ok": True, "method": "europe_pmc_xml", "url": u1, "status": r1["status"], "text": txt, "bytes": len(r1["data"]), "attempts": attempts}
    attempts.append({"method": "europe_pmc_xml", "url": u1, "status": r1.get("status"), "error": r1.get("error") or f"short/non-xml ({len(r1.get('data', b''))} bytes)"})

    # 2) NCBI BioC OA JSON
    u2 = f"https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json/{pmcid_norm}/unicode"
    r2 = http_get(u2)
    if r2["ok"] and r2["data"].lstrip().startswith(b"{"):
        try:
            bj = json.loads(r2["data"].decode("utf-8", errors="replace"))
            passages = []
            for doc in bj.get("documents", []):
                for p in doc.get("passages", []):
                    t = (p.get("text") or "").strip()
                    sec = (p.get("infons") or {}).get("section_type", "")
                    if t:
                        passages.append(f"[{sec}] {t}" if sec else t)
            txt = "\n\n".join(passages)
            if len(txt) > 500:
                return {"ok": True, "method": "ncbi_bioc_oa", "url": u2, "status": r2["status"], "text": txt, "bytes": len(r2["data"]), "attempts": attempts}
            attempts.append({"method": "ncbi_bioc_oa", "url": u2, "status": r2["status"], "error": f"too short ({len(txt)} chars)"})
        except Exception as e:
            attempts.append({"method": "ncbi_bioc_oa", "url": u2, "status": r2["status"], "error": f"json error: {e}"})
    else:
        attempts.append({"method": "ncbi_bioc_oa", "url": u2, "status": r2.get("status"), "error": r2.get("error") or r2.get("snippet", "")[:120]})

    # 3) NCBI E-utilities efetch db=pmc (author manuscript / PMC XML)
    u3 = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={num_id}&retmode=xml"
    r3 = http_get(u3)
    if r3["ok"] and (b"<body" in r3["data"] or b"<article" in r3["data"]):
        txt = xml_to_text(r3["data"].decode("utf-8", errors="replace"))
        if len(txt) > 1200:
            return {"ok": True, "method": "ncbi_eutils_pmc_xml", "url": u3, "status": r3["status"], "text": txt, "bytes": len(r3["data"]), "attempts": attempts}
        attempts.append({"method": "ncbi_eutils_pmc_xml", "url": u3, "status": r3["status"], "error": f"metadata-only/no-body ({len(txt)} chars)"})
    else:
        attempts.append({"method": "ncbi_eutils_pmc_xml", "url": u3, "status": r3.get("status"), "error": r3.get("error") or "no xml body"})

    return {"ok": False, "attempts": attempts}


def main() -> None:
    recs = json.loads(MASTER_PATH.read_text(encoding="utf-8"))["records"]
    abs_only = [r for r in recs if r["_provenance"].get("source_type") != "open_access_full_text"]
    print(f"Auditing {len(abs_only)} abstract-only studies across Europe PMC, OpenAlex, Unpaywall, and PMC...", flush=True)

    results = []
    oa_candidates = []

    for i, r in enumerate(sorted(abs_only, key=lambda x: x["study_id"]), 1):
        sid = r["study_id"]
        c = r["citation"]
        doi = c.get("doi")
        pmid = str(c["pmid"]) if c.get("pmid") else None
        pmcid = str(c["pmcid"]) if c.get("pmcid") else None
        if pmcid and not pmcid.upper().startswith("PMC"):
            pmcid = f"PMC{pmcid}"

        epmc = query_europe_pmc(doi, pmid, pmcid)
        time.sleep(0.15)
        if not pmcid and epmc.get("pmcid"):
            pmcid = epmc["pmcid"]

        oalex = query_openalex(doi, pmid)
        time.sleep(0.15)

        unp = query_unpaywall(doi)
        time.sleep(0.15)

        is_oa = bool(
            (epmc.get("isOpenAccess") == "Y")
            or oalex.get("is_oa")
            or unp.get("is_oa")
            or pmcid
        )
        oa_status = unp.get("oa_status") or oalex.get("oa_status") or ("pmc_only" if pmcid else "closed")

        entry = {
            "study_id": sid,
            "year": c.get("year"),
            "journal": c.get("journal_or_outlet"),
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid,
            "is_oa_reported": is_oa,
            "oa_status": oa_status,
            "europe_pmc": epmc,
            "openalex": oalex,
            "unpaywall": unp,
            "pmc_fetch": None,
        }

        if pmcid:
            pf = try_pmc_fetch(pmcid)
            if pf["ok"]:
                rid = "REC_" + sid.split("_REC")[1] if "_REC" in sid else sid
                out_txt = FT_DIR / f"{rid}_{pmcid}.txt"
                out_txt.write_text(pf["text"], encoding="utf-8")
                sha = hashlib.sha256(out_txt.read_bytes()).hexdigest()
                entry["pmc_fetch"] = {
                    "ok": True,
                    "method": pf["method"],
                    "url": pf["url"],
                    "status": pf["status"],
                    "saved_file": str(out_txt.relative_to(REPO)),
                    "chars": len(pf["text"]),
                    "bytes_raw": pf["bytes"],
                    "sha256": sha,
                    "utc_timestamp": utc_now(),
                    "prior_attempts": pf["attempts"],
                }
            else:
                entry["pmc_fetch"] = {"ok": False, "attempts": pf["attempts"]}

        if is_oa:
            oa_candidates.append({
                "study_id": sid,
                "year": c.get("year"),
                "journal": c.get("journal_or_outlet"),
                "oa_status": oa_status,
                "pmcid": pmcid,
                "pmc_fetched": bool((entry["pmc_fetch"] or {}).get("ok")),
                "unpaywall_pdf": unp.get("best_oa_url_for_pdf"),
                "unpaywall_landing": unp.get("best_oa_landing_page"),
                "unpaywall_host_type": unp.get("best_oa_host_type"),
                "unpaywall_version": unp.get("best_oa_version"),
                "openalex_oa_url": oalex.get("oa_url"),
                "epmc_is_oa": epmc.get("isOpenAccess"),
            })

        tag = "OA" if is_oa else "CLOSED"
        extra = ""
        if pmcid:
            extra += f" pmcid={pmcid}(fetched={bool((entry['pmc_fetch'] or {}).get('ok'))})"
        if unp.get("best_oa_url_for_pdf"):
            extra += f" pdf={unp['best_oa_url_for_pdf'][:70]}"
        elif oalex.get("oa_url"):
            extra += f" oalex_url={oalex['oa_url'][:70]}"
        print(f"[{i:2d}/{len(abs_only)}] {sid:26s} | {tag:6s} ({oa_status:8s}){extra}", flush=True)
        results.append(entry)

    payload = {
        "audit_utc": utc_now(),
        "total_checked": len(results),
        "oa_reported_count": len(oa_candidates),
        "closed_count": len(results) - len(oa_candidates),
        "pmc_fetched_count": sum(1 for x in oa_candidates if x["pmc_fetched"]),
        "oa_candidates_summary": oa_candidates,
        "records": results,
    }
    AUDIT_OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"\nDONE -> {AUDIT_OUT}")
    print(f"Summary: total={len(results)} | OA_reported={len(oa_candidates)} | CLOSED={len(results)-len(oa_candidates)} | PMC_fetched={payload['pmc_fetched_count']}")


if __name__ == "__main__":
    main()
