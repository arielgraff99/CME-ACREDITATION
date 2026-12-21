#!/usr/bin/env python3
"""Merge, deduplicate, and validate all timestamped multi-database search exports."""
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RAW_DIR = REPO / "search" / "raw"
LOG_DIR = REPO / "search" / "logs"
SCR_DIR = REPO / "screening"


def norm_doi(doi: str | None) -> str | None:
    if not doi:
        return None
    d = str(doi).strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "http://dx.doi.org/", "https://dx.doi.org/", "doi:"):
        if d.startswith(prefix):
            d = d[len(prefix):]
    d = d.strip().rstrip(".")
    return d if d.startswith("10.") else None


def norm_title(title: str | None) -> str:
    if not title:
        return ""
    t = re.sub(r"<[^>]+>", " ", str(title)).lower()
    t = re.sub(r"[^a-z0-9]+", " ", t).strip()
    return t


def extract_year(val) -> int | None:
    if val is None:
        return None
    m = re.search(r"\b(18\d\d|19\d\d|20[0-2]\d)\b", str(val))
    return int(m.group(1)) if m else None


def normalize_records() -> tuple[list[dict], dict]:
    records = []
    per_source_counts = {}

    for raw_file in sorted(RAW_DIR.glob("2026-12-21_*.json")):
        qid = raw_file.stem.replace("2026-12-21_", "")
        blob = json.loads(raw_file.read_text(encoding="utf-8"))
        items = blob.get("records", [])
        per_source_counts[qid] = {
            "total_hits": blob.get("total_hits", len(items)),
            "records_retrieved": len(items),
        }

        for r in items:
            if qid.startswith("pubmed"):
                pmid = str(r.get("pmid") or "").strip() or None
                records.append({
                    "query_id": qid,
                    "source_db": "PubMed/MEDLINE",
                    "title": r.get("title") or "",
                    "authors": r.get("authors") or [],
                    "year": extract_year(r.get("pubdate")),
                    "journal": r.get("journal") or "",
                    "doi": norm_doi(r.get("doi")),
                    "pmid": pmid,
                    "pmcid": None,
                    "nct_id": None,
                    "openalex_id": None,
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else None,
                    "language": None,
                    "abstract": r.get("abstract") or "",
                    "pub_type": "",
                    "is_retracted": False,
                    "cited_by_count": None,
                })
            elif qid.startswith("europepmc"):
                pmid = str(r.get("pmid") or "").strip() or None
                pmcid = str(r.get("pmcid") or "").strip() or None
                authors = [a.get("fullName") for a in (r.get("authorList", {}).get("author") or []) if a.get("fullName")]
                if not authors and r.get("authorString"):
                    authors = [a.strip() for a in str(r["authorString"]).rstrip(".").split(",") if a.strip()]
                url = f"https://europepmc.org/article/PMC/{pmcid}" if pmcid else (f"https://europepmc.org/article/MED/{pmid}" if pmid else None)
                pub_types = (r.get("pubTypeList") or {}).get("pubType") or r.get("pubType") or []
                records.append({
                    "query_id": qid,
                    "source_db": "Europe PMC (OA)",
                    "title": r.get("title") or "",
                    "authors": authors,
                    "year": extract_year(r.get("pubYear")),
                    "journal": (r.get("journalInfo") or {}).get("journal", {}).get("title") or r.get("journalTitle") or "",
                    "doi": norm_doi(r.get("doi")),
                    "pmid": pmid,
                    "pmcid": pmcid,
                    "nct_id": None,
                    "openalex_id": None,
                    "url": url,
                    "language": r.get("language"),
                    "abstract": r.get("abstractText") or "",
                    "pub_type": "; ".join(pub_types) if isinstance(pub_types, list) else str(pub_types),
                    "is_retracted": False,
                    "cited_by_count": r.get("citedByCount"),
                })
            elif qid.startswith("ctgov"):
                ps = r.get("protocolSection") or {}
                ident = ps.get("identificationModule") or {}
                status = ps.get("statusModule") or {}
                desc = ps.get("descriptionModule") or {}
                design = ps.get("designModule") or {}
                sponsor = (ps.get("sponsorCollaboratorsModule") or {}).get("leadSponsor") or {}
                nct = ident.get("nctId")
                records.append({
                    "query_id": qid,
                    "source_db": "ClinicalTrials.gov",
                    "title": ident.get("officialTitle") or ident.get("briefTitle") or "",
                    "authors": [sponsor.get("name")] if sponsor.get("name") else [],
                    "year": extract_year((status.get("startDateStruct") or {}).get("date") or (status.get("studyFirstPostDateStruct") or {}).get("date")),
                    "journal": f"ClinicalTrials.gov ({status.get('overallStatus', '')})",
                    "doi": None,
                    "pmid": None,
                    "pmcid": None,
                    "nct_id": nct,
                    "openalex_id": None,
                    "url": f"https://clinicaltrials.gov/study/{nct}" if nct else None,
                    "language": "en",
                    "abstract": desc.get("briefSummary") or "",
                    "pub_type": design.get("studyType") or "ClinicalTrialRegistry",
                    "is_retracted": False,
                    "cited_by_count": None,
                })
            elif qid.startswith("openalex") or qid.startswith("nber"):
                ids = r.get("ids") or {}
                pmid_raw = ids.get("pmid") or ""
                pmid = pmid_raw.rstrip("/").split("/")[-1] if pmid_raw else None
                pmcid_raw = ids.get("pmcid") or ""
                pmcid = pmcid_raw.rstrip("/").split("/")[-1] if pmcid_raw else None
                oa_id = (r.get("id") or "").rstrip("/").split("/")[-1] or None
                authors = [((a.get("author") or {}).get("display_name") or "") for a in (r.get("authorships") or [])]
                authors = [a for a in authors if a]
                src = ((r.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
                db_label = "NBER (via OpenAlex)" if qid.startswith("nber") else "OpenAlex"
                records.append({
                    "query_id": qid,
                    "source_db": db_label,
                    "title": r.get("title") or r.get("display_name") or "",
                    "authors": authors,
                    "year": extract_year(r.get("publication_year")),
                    "journal": src,
                    "doi": norm_doi(r.get("doi") or ids.get("doi")),
                    "pmid": pmid,
                    "pmcid": pmcid,
                    "nct_id": None,
                    "openalex_id": oa_id,
                    "url": r.get("doi") or r.get("id"),
                    "language": r.get("language"),
                    "abstract": r.get("abstract") or "",
                    "pub_type": r.get("type") or "",
                    "is_retracted": bool(r.get("is_retracted")),
                    "cited_by_count": r.get("cited_by_count"),
                })
            elif qid == "eric":
                eid = r.get("id")
                records.append({
                    "query_id": qid,
                    "source_db": "ERIC",
                    "title": r.get("title") or "",
                    "authors": r.get("author") or [],
                    "year": extract_year(r.get("publicationdateyear")),
                    "journal": r.get("source") or "",
                    "doi": norm_doi(r.get("doi")),
                    "pmid": None,
                    "pmcid": None,
                    "nct_id": None,
                    "openalex_id": None,
                    "url": r.get("url") or (f"https://eric.ed.gov/?id={eid}" if eid else None),
                    "language": "; ".join(r.get("language") or []) if isinstance(r.get("language"), list) else r.get("language"),
                    "abstract": r.get("description") or "",
                    "pub_type": "; ".join(r.get("publicationtype") or []) if isinstance(r.get("publicationtype"), list) else "",
                    "is_retracted": False,
                    "cited_by_count": None,
                })
            else:
                records.append({
                    "query_id": qid,
                    "source_db": r.get("source_database") or qid,
                    "title": r.get("title") or "",
                    "authors": r.get("authors") or [],
                    "year": extract_year(r.get("year")),
                    "journal": r.get("journal") or r.get("source_database") or "",
                    "doi": norm_doi(r.get("doi")),
                    "pmid": None,
                    "pmcid": None,
                    "nct_id": None,
                    "openalex_id": None,
                    "url": r.get("url"),
                    "language": None,
                    "abstract": r.get("snippet") or r.get("abstract") or "",
                    "pub_type": "",
                    "is_retracted": False,
                    "cited_by_count": None,
                })

    return records, per_source_counts


def merge_into(target: dict, src: dict) -> None:
    if src["query_id"] not in target["query_ids"]:
        target["query_ids"].append(src["query_id"])
    if src["source_db"] not in target["source_dbs"]:
        target["source_dbs"].append(src["source_db"])
    for field in ("doi", "pmid", "pmcid", "nct_id", "openalex_id", "url", "language", "journal", "pub_type"):
        if not target.get(field) and src.get(field):
            target[field] = src[field]
    if not target.get("year") and src.get("year"):
        target["year"] = src["year"]
    if len(src.get("abstract") or "") > len(target.get("abstract") or ""):
        target["abstract"] = src["abstract"]
    if len(src.get("authors") or []) > len(target.get("authors") or []):
        target["authors"] = src["authors"]
    if len(src.get("title") or "") > len(target.get("title") or ""):
        target["title"] = src["title"]
    if src.get("is_retracted"):
        target["is_retracted"] = True
    if src.get("cited_by_count") is not None:
        if target.get("cited_by_count") is None or src["cited_by_count"] > target["cited_by_count"]:
            target["cited_by_count"] = src["cited_by_count"]


def deduplicate(records: list[dict]) -> tuple[list[dict], dict]:
    unique = []
    idx_doi = {}
    idx_pmid = {}
    idx_pmcid = {}
    idx_nct = {}
    idx_oa = {}
    idx_title_exact = {}
    buckets_year = defaultdict(list)

    dup_reasons = Counter()

    for rec in records:
        nt = norm_title(rec["title"])
        matched_idx = None
        reason = None

        if rec["doi"] and rec["doi"] in idx_doi:
            matched_idx, reason = idx_doi[rec["doi"]], "exact_doi"
        elif rec["pmid"] and rec["pmid"] in idx_pmid:
            matched_idx, reason = idx_pmid[rec["pmid"]], "exact_pmid"
        elif rec["pmcid"] and rec["pmcid"] in idx_pmcid:
            matched_idx, reason = idx_pmcid[rec["pmcid"]], "exact_pmcid"
        elif rec["nct_id"] and rec["nct_id"] in idx_nct:
            matched_idx, reason = idx_nct[rec["nct_id"]], "exact_nct"
        elif rec["openalex_id"] and rec["openalex_id"] in idx_oa:
            matched_idx, reason = idx_oa[rec["openalex_id"]], "exact_openalex_id"
        elif nt and len(nt) >= 20 and nt in idx_title_exact:
            cand_i = idx_title_exact[nt]
            cy = unique[cand_i].get("year")
            ry = rec.get("year")
            if cy is None or ry is None or abs(cy - ry) <= 1:
                matched_idx, reason = cand_i, "exact_normalized_title"

        if matched_idx is None and nt and len(nt) >= 35 and rec.get("year") is not None:
            key = (rec["year"], nt[:16])
            for cand_i in buckets_year.get(key, []):
                if SequenceMatcher(None, nt, unique[cand_i]["_norm_title"]).ratio() >= 0.94:
                    matched_idx, reason = cand_i, "fuzzy_title_same_year"
                    break

        if matched_idx is not None:
            merge_into(unique[matched_idx], rec)
            dup_reasons[reason] += 1
            # Update identifier indices with newly merged IDs
            u = unique[matched_idx]
            if u["doi"]: idx_doi[u["doi"]] = matched_idx
            if u["pmid"]: idx_pmid[u["pmid"]] = matched_idx
            if u["pmcid"]: idx_pmcid[u["pmcid"]] = matched_idx
            if u["nct_id"]: idx_nct[u["nct_id"]] = matched_idx
            if u["openalex_id"]: idx_oa[u["openalex_id"]] = matched_idx
        else:
            new_idx = len(unique)
            entry = dict(rec)
            entry["record_id"] = f"REC_{new_idx + 1:05d}"
            entry["query_ids"] = [rec["query_id"]]
            entry["source_dbs"] = [rec["source_db"]]
            entry["_norm_title"] = nt
            del entry["query_id"]
            del entry["source_db"]
            unique.append(entry)
            if entry["doi"]: idx_doi[entry["doi"]] = new_idx
            if entry["pmid"]: idx_pmid[entry["pmid"]] = new_idx
            if entry["pmcid"]: idx_pmcid[entry["pmcid"]] = new_idx
            if entry["nct_id"]: idx_nct[entry["nct_id"]] = new_idx
            if entry["openalex_id"]: idx_oa[entry["openalex_id"]] = new_idx
            if nt and len(nt) >= 20: idx_title_exact[nt] = new_idx
            if nt and len(nt) >= 35 and entry.get("year") is not None:
                buckets_year[(entry["year"], nt[:16])].append(new_idx)

    for u in unique:
        u.pop("_norm_title", None)

    stats = {
        "total_raw_records_ingested": len(records),
        "total_duplicates_removed": sum(dup_reasons.values()),
        "total_unique_records": len(unique),
        "duplicate_match_breakdown": dict(dup_reasons),
    }
    return unique, stats


def sentinel_check(unique: list[dict]) -> list[dict]:
    """Check recall of known landmark CME/MOC accreditation sentinel literature across all 3 tiers."""
    sentinels = [
        ("Cervero & Gaines (2015) — CME effectiveness umbrella synthesis", lambda r: "cervero" in " ".join(r["authors"]).lower() and "continuing medical education" in r["title"].lower()),
        ("Forsetlund et al. (Cochrane) — Continuing education meetings & patient outcomes", lambda r: "forsetlund" in " ".join(r["authors"]).lower()),
        ("Davis et al. (JAMA) — Impact of formal CME on physician performance & health care outcomes", lambda r: "davis" in " ".join(r["authors"]).lower() and "continuing medical education" in r["title"].lower() and (r.get("year") or 0) in (1995, 1999, 2003, 2006)),
        ("Gray / Holmboe — Maintenance of Certification (MOC) & clinical/cost outcomes", lambda r: any(a in " ".join(r["authors"]).lower() for a in ("gray", "holmboe")) and "maintenance of certification" in (r["title"] + " " + r["abstract"]).lower()),
        ("Commercial support / Pharma funding & CME bias", lambda r: any(k in (r["title"] + " " + r["abstract"]).lower() for k in ("commercial support", "commercial bias", "pharmaceutical industry")) and "continuing medical education" in (r["title"] + " " + r["abstract"]).lower()),
        ("Accredited vs non-accredited / Mandatory CME policy evaluations", lambda r: any(k in (r["title"] + " " + r["abstract"]).lower() for k in ("non-accredited", "unaccredited", "mandatory cme", "mandatory continuing medical education"))),
    ]
    results = []
    for label, fn in sentinels:
        hits = [r for r in unique if fn(r)]
        results.append({
            "sentinel_category": label,
            "matches_found": len(hits),
            "sample_matches": [{"record_id": h["record_id"], "year": h["year"], "title": h["title"][:120], "source_dbs": h["source_dbs"]} for h in hits[:3]],
        })
    return results


def main() -> None:
    SCR_DIR.mkdir(parents=True, exist_ok=True)
    records, per_source = normalize_records()
    unique, stats = deduplicate(records)
    sentinels = sentinel_check(unique)

    # Save deduplicated JSON & CSV
    dedup_json = SCR_DIR / "deduplicated_records.json"
    dedup_json.write_text(json.dumps(unique, indent=2), encoding="utf-8")

    dedup_csv = SCR_DIR / "deduplicated_records.csv"
    fieldnames = [
        "record_id", "year", "title", "authors", "journal", "source_dbs", "query_ids",
        "doi", "pmid", "pmcid", "nct_id", "openalex_id", "language", "pub_type",
        "is_retracted", "cited_by_count", "url", "has_abstract",
    ]
    with open(dedup_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for u in unique:
            w.writerow({
                "record_id": u["record_id"],
                "year": u["year"],
                "title": u["title"],
                "authors": "; ".join(u["authors"][:10]),
                "journal": u["journal"],
                "source_dbs": "; ".join(u["source_dbs"]),
                "query_ids": "; ".join(u["query_ids"]),
                "doi": u["doi"] or "",
                "pmid": u["pmid"] or "",
                "pmcid": u["pmcid"] or "",
                "nct_id": u["nct_id"] or "",
                "openalex_id": u["openalex_id"] or "",
                "language": u["language"] or "",
                "pub_type": u["pub_type"] or "",
                "is_retracted": u["is_retracted"],
                "cited_by_count": u["cited_by_count"] if u["cited_by_count"] is not None else "",
                "url": u["url"] or "",
                "has_abstract": bool((u.get("abstract") or "").strip()),
            })

    # Summary breakdowns
    db_unique_counts = Counter()
    lang_counts = Counter()
    era_counts = Counter()
    with_abstract = 0
    for u in unique:
        for db in u["source_dbs"]:
            db_unique_counts[db] += 1
        lang_counts[(u.get("language") or "unspecified").lower()] += 1
        y = u.get("year")
        if y is None:
            era_counts["unspecified"] += 1
        elif y < 2000:
            era_counts["pre_2000"] += 1
        elif y <= 2014:
            era_counts["2000_2014"] += 1
        else:
            era_counts["2015_present"] += 1
        if (u.get("abstract") or "").strip():
            with_abstract += 1

    dedup_log = {
        "utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "per_query_raw_counts": per_source,
        "deduplication_stats": stats,
        "unique_records_with_abstract": with_abstract,
        "unique_records_by_source_db": dict(db_unique_counts),
        "era_distribution": dict(era_counts),
        "top_languages": dict(lang_counts.most_common(15)),
        "sentinel_recall_validation": sentinels,
    }
    (SCR_DIR / "deduplication_log.json").write_text(json.dumps(dedup_log, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({
        "deduplication_stats": stats,
        "with_abstract": with_abstract,
        "era_distribution": dict(era_counts),
        "sentinels": [{k: v for k, v in s.items() if k != "sample_matches"} for s in sentinels],
    }, indent=2))


if __name__ == "__main__":
    main()
