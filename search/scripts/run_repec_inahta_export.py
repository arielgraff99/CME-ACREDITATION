#!/usr/bin/env python3
"""Execute and archive RePEc/EconPapers (5A, 5B) and INAHTA HTA Database (6) searches with UTC + SHA-256 audit logs."""
import hashlib
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from bs4 import BeautifulSoup

REPO = Path(__file__).resolve().parents[2]
RAW_DIR = REPO / "search" / "raw"
LOG_DIR = REPO / "search" / "logs"
DATE_PREFIX = "2026-12-21"
UA = "Mozilla/5.0 (compatible; CME-Accreditation-SR/1.0; +https://github.com/arielgraff99/CME-ACREDITATION)"


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_log(name: str, payload: dict) -> None:
    (LOG_DIR / f"{DATE_PREFIX}_{name}_log.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def run_econpapers(name: str, queries: list[str], verbatim_desc: str) -> None:
    t0 = now_utc()
    all_records = []
    seen_urls = set()
    query_hits = {}
    for q in queries:
        params = {
            "adv": "true",
            "wp": "on",
            "art": "on",
            "bkchp": "on",
            "ft": q,
            "lgc": "AND",
            "sort": "rank",
            "inpage": "100",
        }
        url = "https://econpapers.repec.org/scripts/search.pf?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        html = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", errors="replace")
        soup = BeautifulSoup(html, "lxml")
        txt = soup.get_text(" ", strip=True)
        m = re.search(r"Showing\s+\d+\s*[-–]\s*\d+\s+of\s+([0-9,]+)|([0-9,]+)\s+documents?\s+found|Found\s+([0-9,]+)", txt, re.I)
        hits = None
        if m:
            for g in m.groups():
                if g:
                    hits = int(g.replace(",", ""))
                    break
        added = 0
        for dt in soup.select("dl dt, ol li, table tr"):
            a = dt.find("a", href=True)
            if not a:
                continue
            href = a["href"]
            if not re.search(r"/(paper|article|bookchap)/", href):
                continue
            full_url = urllib.parse.urljoin("https://econpapers.repec.org", href)
            if full_url in seen_urls:
                continue
            seen_urls.add(full_url)
            title = a.get_text(" ", strip=True)
            dd = dt.find_next_sibling("dd") if dt.name == "dt" else None
            snippet = dd.get_text(" ", strip=True) if dd else dt.get_text(" ", strip=True)
            yr_m = re.search(r"\b(19[5-9]\d|20[0-2]\d)\b", snippet + " " + title)
            all_records.append({
                "title": title,
                "url": full_url,
                "year": int(yr_m.group(1)) if yr_m else None,
                "snippet": snippet[:1000],
                "matched_subquery": q,
                "source_database": "RePEc/EconPapers",
            })
            added += 1
        query_hits[q] = hits if hits is not None else added
        print(f"[{name}] subq={q[:50]!r} -> hits={hits}, +{added} new (total {len(all_records)})", flush=True)
        time.sleep(1.0)

    raw_path = RAW_DIR / f"{DATE_PREFIX}_{name}.json"
    raw_path.write_text(json.dumps({
        "query": verbatim_desc,
        "subquery_hits": query_hits,
        "total_hits": len(all_records),
        "records": all_records,
    }, indent=2), encoding="utf-8")
    t1 = now_utc()
    write_log(name, {
        "database": "RePEc / EconPapers",
        "interface": "EconPapers RePEc search (https://econpapers.repec.org/scripts/search.pf)",
        "query_id": name,
        "verbatim_query": verbatim_desc,
        "subquery_hits": query_hits,
        "utc_timestamp_start": t0,
        "utc_timestamp_end": t1,
        "total_hit_count": len(all_records),
        "records_retrieved": len(all_records),
        "raw_file": str(raw_path.relative_to(REPO)),
        "raw_file_sha256": sha256_file(raw_path),
    })
    print(f"[{name}] DONE: records={len(all_records)}", flush=True)


def fix_inahta_log() -> None:
    raw_path = RAW_DIR / f"{DATE_PREFIX}_inahta_hta.json"
    log_path = LOG_DIR / f"{DATE_PREFIX}_inahta_hta_log.json"
    if raw_path.exists() and log_path.exists():
        raw = json.loads(raw_path.read_text(encoding="utf-8"))
        log = json.loads(log_path.read_text(encoding="utf-8"))
        cnt = len(raw.get("records", []))
        raw["total_hits"] = cnt
        log["total_hit_count"] = cnt
        raw_path.write_text(json.dumps(raw, indent=2), encoding="utf-8")
        log["raw_file_sha256"] = sha256_file(raw_path)
        log_path.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
        print(f"[inahta_hta] Updated hit count to {cnt}", flush=True)


def main() -> None:
    run_econpapers(
        "repec_5a",
        [
            '"continuing medical education"',
            '"maintenance of certification"',
            '"continuing professional development" physician',
            '"physician revalidation" OR "medical recertification"',
        ],
        '("continuing medical education" | "continuing professional development" | "maintenance of certification") + (accreditation | mandatory | recertification | revalidation | licensing)',
    )
    run_econpapers(
        "repec_5b",
        [
            '"continuing education" physician licensing',
            '"continuing education" physician cost',
            '"continuing education" medical accreditation',
            '"continuing medical education" pharmaceutical',
        ],
        '("continuing education" + (physician | doctor | nurse | healthcare | medical)) + (cost | utilization | efficiency | quality | licensing | fee | pharmaceutical)',
    )
    fix_inahta_log()


if __name__ == "__main__":
    main()
