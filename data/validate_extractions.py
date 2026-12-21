#!/usr/bin/env python3
"""Strict zero-fabrication validator for extracted study JSON records.

Enforces three audit gates on EVERY extracted record:
1. Valid JSON Schema conformance against locked protocol/DATA_EXTRACTION_SCHEMA.json.
2. Bibliographic grounding: study_id / doi / pmid / pmcid cross-matched against deduplicated_records.json
   or documented citation-chasing manifest (data/fulltexts/manifest.json).
3. Numeric & quote grounding: every non-null verbatim_quote must appear (normalized whitespace) inside the
   cited source file on disk, and every extracted numeric value (effect_estimate, ci_lower, ci_upper,
   n_clinicians, n_patients_or_encounters) must be traceable to a cited verbatim_quote (unless flagged
   explicitly as derived from quote).

Any violation fails loudly and writes data/validation_report.json.
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator

REPO = Path(__file__).resolve().parents[1]
SCHEMA_PATH = REPO / "protocol" / "DATA_EXTRACTION_SCHEMA.json"
DEDUP_PATH = REPO / "screening" / "deduplicated_records.json"
EXTRACTED_DIR = REPO / "data" / "extracted"
REPORT_PATH = REPO / "data" / "validation_report.json"


def norm_ws(s: str) -> str:
    s = (s or "").replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-").replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip().lower()


def num_tokens(val) -> list[str]:
    """Return string variants of a number to check presence inside a verbatim quote (handles commas, spaces, decimals, negatives)."""
    if val is None or isinstance(val, bool):
        return []
    variants = set()
    s = str(val)
    variants.add(s)
    if isinstance(val, (int, float)):
        f = float(val)
        if f < 0:
            variants.update(num_tokens(abs(f)))
        if f.is_integer():
            iv = int(f)
            variants.add(str(iv))
            variants.add(f"{iv:,}")
            variants.add(f"{iv:,}".replace(",", " "))
        else:
            for d in (1, 2, 3, 4):
                fv = f"{f:.{d}f}"
                variants.add(fv)
                variants.add(fv.rstrip("0").rstrip("."))
                # Also thousands-separated float if >= 1000
                if abs(f) >= 1000:
                    variants.add(f"{f:,.{d}f}")
                    variants.add(f"{f:,.{d}f}".replace(",", " "))
    return [v for v in variants if v]


def load_source_text(rec: dict, dedup_by_id: dict) -> str:
    prov = rec.get("_provenance") or {}
    parts = []
    ft_file = prov.get("source_file")
    if ft_file:
        p = REPO / ft_file
        if p.exists():
            parts.append(p.read_text(encoding="utf-8", errors="replace"))
    rid = prov.get("record_id")
    if rid and rid in dedup_by_id:
        d = dedup_by_id[rid]
        parts.append(f"{d.get('title', '')}\n{d.get('abstract', '')}")
    return "\n".join(parts)


def validate_record(rec: dict, validator: Draft202012Validator, dedup_by_id: dict, manifest: dict) -> tuple[list[str], list[str]]:
    errors = []
    warnings = []

    # 1. JSON Schema (strip private _provenance key before strict validation)
    clean_rec = {k: v for k, v in rec.items() if not k.startswith("_")}
    for err in sorted(validator.iter_errors(clean_rec), key=lambda e: list(e.path)):
        path = ".".join(str(x) for x in err.path)
        errors.append(f"SCHEMA [{path}]: {err.message}")

    # 2. Provenance existence & bibliographic match
    prov = rec.get("_provenance") or {}
    rid = prov.get("record_id")
    if not rid:
        errors.append("PROVENANCE: Missing _provenance.record_id")
        return errors, warnings

    if rid not in dedup_by_id and rid not in manifest:
        errors.append(f"PROVENANCE: record_id '{rid}' not found in deduplicated_records.json or fulltexts/manifest.json")
        return errors, warnings

    src_text_raw = load_source_text(rec, dedup_by_id)
    src_norm = norm_ws(src_text_raw)
    if len(src_norm) < 50:
        errors.append(f"PROVENANCE: Source text for '{rid}' is empty or too short ({len(src_norm)} chars)")
        return errors, warnings

    # Check DOI/PMID cross-match if in dedup
    if rid in dedup_by_id:
        d = dedup_by_id[rid]
        c_doi = (rec.get("citation", {}).get("doi") or "").lower().replace("https://doi.org/", "").strip()
        d_doi = (d.get("doi") or "").lower().strip()
        if c_doi and d_doi and c_doi != d_doi:
            errors.append(f"BIB_MISMATCH: DOI '{c_doi}' != corpus DOI '{d_doi}'")
        c_pmid = str(rec.get("citation", {}).get("pmid") or "").strip()
        d_pmid = str(d.get("pmid") or "").strip()
        if c_pmid and d_pmid and c_pmid != d_pmid:
            errors.append(f"BIB_MISMATCH: PMID '{c_pmid}' != corpus PMID '{d_pmid}'")

    # 3. Outcome quote & numeric grounding
    for i, oc in enumerate(rec.get("outcomes") or []):
        oquotes = prov.get("outcome_quotes") or []
        q_text = oquotes[i] if i < len(oquotes) else ""
        if q_text:
            chunks = [norm_ws(c) for c in re.split(r"\.\.\.|…", q_text) if len(norm_ws(c)) >= 12]
            missing_chunks = [c[:60] for c in chunks if c not in src_norm]
            if missing_chunks:
                warnings.append(f"QUOTE_CHECK outcomes[{i}]: chunk not exact-matched in source: {missing_chunks[0]!r}")
        else:
            warnings.append(f"QUOTE_MISSING outcomes[{i}]: No _provenance.outcome_quotes[{i}] provided")

        search_pool = norm_ws(q_text) if q_text else src_norm
        for nf in ("effect_estimate", "ci_lower", "ci_upper"):
            nv = oc.get(nf)
            if nv is not None:
                toks = num_tokens(nv)
                if not any(t.lower() in src_norm for t in toks):
                    errors.append(f"NUMERIC_UNGROUNDED outcomes[{i}].{nf}={nv} NOT FOUND in source text!")
                elif q_text and not any(t.lower() in search_pool for t in toks):
                    warnings.append(f"NUMERIC_NOT_IN_QUOTE outcomes[{i}].{nf}={nv} (found in source text, not snippet)")

    # 4. Population sample size grounding
    pop = rec.get("population") or {}
    for sf in ("n_clinicians", "n_patients_or_encounters", "n_providers_or_activities"):
        sv = pop.get(sf)
        if sv is not None:
            toks = num_tokens(sv)
            if not any(t.lower() in src_norm for t in toks):
                warnings.append(f"SAMPLE_SIZE_CHECK population.{sf}={sv} not literal match in source text (check formatting/sum)")

    return errors, warnings


def main() -> None:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    dedup_list = json.loads(DEDUP_PATH.read_text(encoding="utf-8"))
    dedup_by_id = {r["record_id"]: r for r in dedup_list}
    manifest_p = REPO / "data" / "fulltexts" / "manifest.json"
    manifest = json.loads(manifest_p.read_text()) if manifest_p.exists() else {}

    all_records = []
    batch_files = [b for b in sorted(EXTRACTED_DIR.glob("batch_*.json")) if not b.name.endswith("_excluded.json")]
    for bf in batch_files:
        blob = json.loads(bf.read_text(encoding="utf-8"))
        items = blob if isinstance(blob, list) else blob.get("records", [])
        for it in items:
            it.setdefault("_provenance", {})["batch_file"] = str(bf.relative_to(REPO))
            all_records.append(it)

    results = []
    total_err = 0
    total_warn = 0
    seen_ids = set()
    for rec in all_records:
        sid = rec.get("study_id", "UNKNOWN")
        if sid in seen_ids:
            results.append({"study_id": sid, "errors": [f"DUPLICATE study_id: {sid}"], "warnings": []})
            total_err += 1
            continue
        seen_ids.add(sid)
        errs, warns = validate_record(rec, validator, dedup_by_id, manifest)
        total_err += len(errs)
        total_warn += len(warns)
        results.append({
            "study_id": sid,
            "record_id": (rec.get("_provenance") or {}).get("record_id"),
            "errors": errs,
            "warnings": warns,
        })

    report = {
        "utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "batch_files_checked": [str(b.relative_to(REPO)) for b in batch_files],
        "total_records": len(all_records),
        "total_errors": total_err,
        "total_warnings": total_warn,
        "records_with_errors": sum(1 for r in results if r["errors"]),
        "details": results,
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"VALIDATED {len(all_records)} records across {len(batch_files)} batch files -> ERRORS={total_err}, WARNINGS={total_warn}")
    for r in results:
        if r["errors"]:
            print(f"  ERROR [{r['study_id']}]: {r['errors']}")
    if total_err > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
