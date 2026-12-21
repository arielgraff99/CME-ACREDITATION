#!/usr/bin/env python3
"""Execute and archive 100% of locked biomedical & clinical database searches with UTC + SHA-256 audit logs."""
import hashlib
import json
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from probe_counts import PUBMED_1A, PUBMED_1B, EPMC_Q, CT_T1, CT_T2

REPO = Path(__file__).resolve().parents[2]
WRAPPERS = REPO / "search" / "scripts" / "wrappers"
RAW_DIR = REPO / "search" / "raw"
LOG_DIR = REPO / "search" / "logs"
DATE_PREFIX = "2026-12-21"


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_log(name: str, payload: dict) -> None:
    log_path = LOG_DIR / f"{DATE_PREFIX}_{name}_log.json"
    log_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def run_pubmed(name: str, query: str) -> None:
    raw_path = RAW_DIR / f"{DATE_PREFIX}_{name}.json"
    log_path = LOG_DIR / f"{DATE_PREFIX}_{name}_log.json"
    if raw_path.exists() and log_path.exists():
        print(f"[{name}] SKIP (already exported: {raw_path.name})", flush=True)
        return
    t0 = now_utc()
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        cnt_f = t / "count.json"
        subprocess.run(
            ["uv", "run", str(WRAPPERS / "pubmed_api.py"), str(cnt_f), "global_database_discovery", query],
            check=True,
            capture_output=True,
            text=True,
        )
        total_hits = json.loads(cnt_f.read_text()).get("pubmed", 0)

        ids_f = t / "pmids.json"
        subprocess.run(
            ["uv", "run", str(WRAPPERS / "pubmed_api.py"), str(ids_f), "search_pubmed", query, "--max_results", "10000", "--sort_by", "relevance"],
            check=True,
            capture_output=True,
            text=True,
        )
        pmids = json.loads(ids_f.read_text())

        records = []
        batch_size = 200
        for i in range(0, len(pmids), batch_size):
            batch = pmids[i : i + batch_size]
            bf = t / f"batch_{i}.json"
            subprocess.run(
                ["uv", "run", str(WRAPPERS / "pubmed_api.py"), str(bf), "fetch_article_abstracts", ",".join(batch)],
                check=True,
                capture_output=True,
                text=True,
            )
            records.extend(json.loads(bf.read_text()))
            if (i // batch_size) % 5 == 0 or i + batch_size >= len(pmids):
                print(f"[{name}] fetched {len(records)}/{len(pmids)} abstracts", flush=True)

    raw_path.write_text(json.dumps({"query": query, "total_hits": total_hits, "pmids_count": len(pmids), "records": records}, indent=2), encoding="utf-8")
    t1 = now_utc()
    write_log(name, {
        "database": "PubMed / MEDLINE",
        "interface": "NCBI E-utilities REST API (via pubmed_api.py wrapper)",
        "query_id": name,
        "verbatim_query": query,
        "utc_timestamp_start": t0,
        "utc_timestamp_end": t1,
        "total_hit_count": total_hits,
        "pmids_retrieved": len(pmids),
        "records_retrieved": len(records),
        "raw_file": str(raw_path.relative_to(REPO)),
        "raw_file_sha256": sha256_file(raw_path),
    })
    print(f"[{name}] DONE: total_hits={total_hits}, records={len(records)}", flush=True)


def run_europepmc() -> None:
    name = "europepmc_oa"
    raw_path = RAW_DIR / f"{DATE_PREFIX}_{name}.json"
    log_path = LOG_DIR / f"{DATE_PREFIX}_{name}_log.json"
    if raw_path.exists() and log_path.exists():
        print(f"[{name}] SKIP (already exported)", flush=True)
        return
    t0 = now_utc()
    all_records = []
    total_hits = None
    cursor = "*"
    page = 0
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        while True:
            page += 1
            pf = t / f"epmc_p{page}.json"
            subprocess.run(
                [
                    "uv", "run", str(WRAPPERS / "europepmc_api.py"),
                    "search", EPMC_Q,
                    "--max_results", "500",
                    "--result_type", "lite",
                    "--cursor", cursor,
                    "--output", str(pf),
                ],
                check=True,
                capture_output=True,
                text=True,
                timeout=90,
            )
            data = json.loads(pf.read_text())
            if total_hits is None:
                total_hits = data.get("hitCount", 0)
            batch = data.get("results", [])
            all_records.extend(batch)
            print(f"[{name}] page {page}: {len(all_records)}/{total_hits}", flush=True)
            next_c = data.get("nextCursorMark", "")
            if not next_c or next_c == cursor or not batch:
                break
            cursor = next_c

    raw_path = RAW_DIR / f"{DATE_PREFIX}_{name}.json"
    raw_path.write_text(json.dumps({"query": EPMC_Q, "note": "europepmc_api.py enforces OPEN_ACCESS:y", "total_hits": total_hits, "records": all_records}, indent=2), encoding="utf-8")
    t1 = now_utc()
    write_log(name, {
        "database": "Europe PMC (Open Access subset via wrapper)",
        "interface": "Europe PMC REST API (via europepmc_api.py wrapper; OPEN_ACCESS:y enforced)",
        "query_id": name,
        "verbatim_query": EPMC_Q,
        "utc_timestamp_start": t0,
        "utc_timestamp_end": t1,
        "total_hit_count": total_hits,
        "records_retrieved": len(all_records),
        "raw_file": str(raw_path.relative_to(REPO)),
        "raw_file_sha256": sha256_file(raw_path),
    })
    print(f"[{name}] DONE: total_hits={total_hits}, records={len(all_records)}", flush=True)


def run_ctgov(name: str, term: str) -> None:
    t0 = now_utc()
    fields = (
        "NCTId,BriefTitle,OfficialTitle,OverallStatus,StudyType,Phase,BriefSummary,"
        "StartDate,CompletionDate,PrimaryCompletionDate,LeadSponsorName,HasResults,"
        "Condition,InterventionName,PrimaryOutcomeMeasure,SecondaryOutcomeMeasure,LocationCountry"
    )
    all_studies = []
    total_hits = None
    token = None
    page = 0
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        while True:
            page += 1
            pf = t / f"ct_p{page}.json"
            cmd = [
                "uv", "run", str(WRAPPERS / "clinical_trials_api.py"),
                "search", "--term", term, "--fields", fields, "--limit", "1000", "--count-total",
                "--output", str(pf),
            ]
            if token:
                cmd.extend(["--page-token", token])
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            data = json.loads(pf.read_text())
            if total_hits is None:
                total_hits = data.get("totalCount", 0)
            batch = data.get("studies", [])
            all_studies.extend(batch)
            token = data.get("nextPageToken")
            if not token or not batch:
                break

    raw_path = RAW_DIR / f"{DATE_PREFIX}_{name}.json"
    raw_path.write_text(json.dumps({"query": term, "total_hits": total_hits, "records": all_studies}, indent=2), encoding="utf-8")
    t1 = now_utc()
    write_log(name, {
        "database": "ClinicalTrials.gov",
        "interface": "ClinicalTrials.gov API v2 (via clinical_trials_api.py wrapper)",
        "query_id": name,
        "verbatim_query": term,
        "utc_timestamp_start": t0,
        "utc_timestamp_end": t1,
        "total_hit_count": total_hits,
        "records_retrieved": len(all_studies),
        "raw_file": str(raw_path.relative_to(REPO)),
        "raw_file_sha256": sha256_file(raw_path),
    })
    print(f"[{name}] DONE: total_hits={total_hits}, records={len(all_studies)}", flush=True)


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    run_pubmed("pubmed_1b", PUBMED_1B)
    run_pubmed("pubmed_1a", PUBMED_1A)
    run_ctgov("ctgov_t1", CT_T1)
    run_ctgov("ctgov_t2", CT_T2)
    run_europepmc()
    print("ALL BIOMEDICAL & CLINICAL EXPORTS COMPLETE.")


if __name__ == "__main__":
    main()
