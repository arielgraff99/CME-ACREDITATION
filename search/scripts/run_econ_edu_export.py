#!/usr/bin/env python3
"""Execute and archive 100% of OpenAlex (4A, 4B, NBER 5C, Econ-field) and ERIC searches with UTC + SHA-256 logs."""
import hashlib
import json
import subprocess
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from probe_counts import OA_4A, OA_4B, ERIC_Q

REPO = Path(__file__).resolve().parents[2]
WRAPPERS = REPO / "search" / "scripts" / "wrappers"
RAW_DIR = REPO / "search" / "raw"
LOG_DIR = REPO / "search" / "logs"
DATE_PREFIX = "2026-12-21"

OA_SELECT = (
    "id,doi,ids,title,display_name,publication_year,publication_date,language,type,"
    "cited_by_count,is_retracted,open_access,primary_location,primary_topic,topics,"
    "authorships,abstract_inverted_index"
)


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def reconstruct_abstract(inv_idx: dict | None) -> str | None:
    if not inv_idx or not isinstance(inv_idx, dict):
        return None
    pos_word = []
    for word, positions in inv_idx.items():
        for p in positions:
            pos_word.append((p, word))
    if not pos_word:
        return None
    pos_word.sort(key=lambda x: x[0])
    return " ".join(w for _, w in pos_word)


def write_log(name: str, payload: dict) -> None:
    log_path = LOG_DIR / f"{DATE_PREFIX}_{name}_log.json"
    log_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def run_openalex_filter(name: str, filter_expr: str, verbatim_query: str, description: str) -> None:
    raw_path = RAW_DIR / f"{DATE_PREFIX}_{name}.json"
    log_path = LOG_DIR / f"{DATE_PREFIX}_{name}_log.json"
    if raw_path.exists() and log_path.exists():
        print(f"[{name}] SKIP (already exported: {raw_path.name})", flush=True)
        return
    t0 = now_utc()
    all_records = []
    total_hits = None
    page = 1
    import time
    while True:
        data = None
        last_err = ""
        for attempt in range(4):
            r = subprocess.run(
                [
                    "uv", "run", str(WRAPPERS / "openalex_cli.py"),
                    "filter", "works",
                    "--filter", filter_expr,
                    "--select", OA_SELECT,
                    "--per-page", "100",
                    "--page", str(page),
                ],
                capture_output=True,
                text=True,
            )
            if r.returncode == 0:
                data = json.loads(r.stdout)
                break
            last_err = r.stderr[-800:]
            print(f"[{name}] page {page} attempt {attempt+1} error: {last_err[-200:]}", flush=True)
            time.sleep(2.5 * (attempt + 1))
        if data is None:
            raise RuntimeError(f"[{name}] page {page} failed after retries:\n{last_err}")
        if total_hits is None:
            total_hits = data.get("meta", {}).get("count", 0)
        batch = data.get("results", [])
        if not batch:
            break
        for w in batch:
            w["abstract"] = reconstruct_abstract(w.pop("abstract_inverted_index", None))
            all_records.append(w)
        print(f"[{name}] page {page}: {len(all_records)}/{total_hits}", flush=True)
        if len(all_records) >= total_hits or len(batch) < 100 or page >= 100:
            break
        page += 1
        time.sleep(0.3)

    raw_path = RAW_DIR / f"{DATE_PREFIX}_{name}.json"
    raw_path.write_text(json.dumps({
        "description": description,
        "filter_expr": filter_expr,
        "verbatim_query": verbatim_query,
        "total_hits": total_hits,
        "records": all_records,
    }, indent=2), encoding="utf-8")
    t1 = now_utc()
    write_log(name, {
        "database": "OpenAlex",
        "interface": "OpenAlex REST API (via openalex_cli.py wrapper)",
        "query_id": name,
        "description": description,
        "filter_expr": filter_expr,
        "verbatim_query": verbatim_query,
        "utc_timestamp_start": t0,
        "utc_timestamp_end": t1,
        "total_hit_count": total_hits,
        "records_retrieved": len(all_records),
        "raw_file": str(raw_path.relative_to(REPO)),
        "raw_file_sha256": sha256_file(raw_path),
    })
    print(f"[{name}] DONE: total_hits={total_hits}, records={len(all_records)}", flush=True)


def run_eric() -> None:
    name = "eric"
    t0 = now_utc()
    all_docs = []
    total_hits = None
    start = 0
    rows = 200
    while True:
        url = "https://api.ies.ed.gov/eric/?" + urllib.parse.urlencode({
            "search": ERIC_Q,
            "rows": rows,
            "start": start,
            "format": "json",
        })
        with urllib.request.urlopen(url, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        block = data.get("response", {})
        if total_hits is None:
            total_hits = block.get("numFound", 0)
        docs = block.get("docs", [])
        all_docs.extend(docs)
        start += len(docs)
        if not docs or len(all_docs) >= total_hits:
            break

    raw_path = RAW_DIR / f"{DATE_PREFIX}_{name}.json"
    raw_path.write_text(json.dumps({"query": ERIC_Q, "total_hits": total_hits, "records": all_docs}, indent=2), encoding="utf-8")
    t1 = now_utc()
    write_log(name, {
        "database": "ERIC (Education Resources Information Center)",
        "interface": "IES ERIC REST API (https://api.ies.ed.gov/eric/)",
        "query_id": name,
        "verbatim_query": ERIC_Q,
        "utc_timestamp_start": t0,
        "utc_timestamp_end": t1,
        "total_hit_count": total_hits,
        "records_retrieved": len(all_docs),
        "raw_file": str(raw_path.relative_to(REPO)),
        "raw_file_sha256": sha256_file(raw_path),
    })
    print(f"[{name}] DONE: total_hits={total_hits}, records={len(all_docs)}", flush=True)


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    run_eric()

    run_openalex_filter(
        "openalex_4a_tiab",
        f"title_and_abstract.search:{OA_4A}",
        OA_4A,
        "Locked OpenAlex Query 4A executed with strict Boolean title_and_abstract.search (unrestricted domains)",
    )
    run_openalex_filter(
        "openalex_4b_tiab",
        f"title_and_abstract.search:{OA_4B}",
        OA_4B,
        "Locked OpenAlex Query 4B (economics, licensing, administrative, commercial/monetary) with strict Boolean title_and_abstract.search",
    )
    nber_q = '("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR ("continuing education" AND (physician OR doctor OR medical)))'
    run_openalex_filter(
        "nber_via_openalex",
        f"primary_location.source.id:S2809516038,title_and_abstract.search:{nber_q}",
        nber_q,
        "Locked Query 5C — NBER Working Papers indexed via OpenAlex source S2809516038",
    )
    econ_q = '("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "physician recertification" OR "medical revalidation")'
    run_openalex_filter(
        "openalex_econ_business_policy",
        f"primary_topic.field.id:20|14|33,title_and_abstract.search:{econ_q}",
        econ_q,
        "Cross-disciplinary Economics, Finance, Business/Management & Social Sciences safety-net sweep in OpenAlex",
    )
    print("ALL OPENALEX & ERIC EXPORTS COMPLETE.")


if __name__ == "__main__":
    main()
