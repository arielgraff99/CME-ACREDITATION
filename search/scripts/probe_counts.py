#!/usr/bin/env python3
"""Run verbatim locked search count probes across PubMed, Europe PMC, ClinicalTrials.gov, OpenAlex, and ERIC."""
import json
import subprocess
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WRAPPERS = REPO / "search" / "scripts" / "wrappers"

PUBMED_1A = (
    '("Education, Medical, Continuing"[MeSH] OR "Education, Continuing"[MeSH] '
    'OR "Education, Nursing, Continuing"[MeSH] OR "Education, Pharmacy, Continuing"[MeSH] '
    'OR "Education, Dental, Continuing"[MeSH] OR "Specialty Boards"[MeSH] '
    'OR "continuing medical education"[tiab] OR "continuing professional development"[tiab] '
    'OR "continuing health education"[tiab] OR "maintenance of certification"[tiab] '
    'OR "maintenance of licensure"[tiab] OR "physician revalidation"[tiab] '
    'OR "medical recertification"[tiab]) '
    'AND ("Accreditation"[MeSH] OR "Certification"[MeSH] OR "Licensure"[MeSH] '
    'OR accredit*[tiab] OR ACCME[tiab] OR EACCME[tiab] OR Mainpro*[tiab] '
    'OR "mandatory continuing"[tiab] OR "licensure requirement*"[tiab] '
    'OR "credit requirement*"[tiab] OR "continuing education credit*"[tiab]) '
    'AND ("Outcome Assessment, Health Care"[MeSH] OR "Treatment Outcome"[MeSH] '
    'OR "Patient Safety"[MeSH] OR "Quality of Health Care"[MeSH] '
    'OR "Health Resources"[MeSH] OR "Health Care Costs"[MeSH] '
    'OR "Cost-Benefit Analysis"[MeSH] OR "Economics, Medical"[MeSH] '
    'OR "Conflict of Interest"[MeSH] OR "Administrative Personnel"[MeSH] '
    'OR "patient outcome*"[tiab] OR "clinical outcome*"[tiab] OR "health outcome*"[tiab] '
    'OR mortality[tiab] OR morbidity[tiab] OR "patient safety"[tiab] '
    'OR "quality of care"[tiab] OR "guideline adherence"[tiab] '
    'OR "resource utilization"[tiab] OR "resource use"[tiab] OR "low-value care"[tiab] '
    'OR "inappropriate prescribing"[tiab] OR hospitalization*[tiab] OR readmission*[tiab] '
    'OR "cost-effectiveness"[tiab] OR "cost benefit"[tiab] OR "cost utility"[tiab] '
    'OR "return on investment"[tiab] OR "health care cost*"[tiab] OR "healthcare cost*"[tiab] '
    'OR expenditure*[tiab] OR "commercial support"[tiab] OR "commercial bias"[tiab] '
    'OR "industry funding"[tiab] OR "conflict of interest"[tiab] '
    'OR "administrative burden"[tiab] OR "administrative benefit*"[tiab] '
    'OR "compliance cost*"[tiab] OR fee[tiab] OR fees[tiab] OR revenue*[tiab])'
)

PUBMED_1B = (
    '("continuing medical education"[tiab] OR "continuing professional development"[tiab] '
    'OR "maintenance of certification"[tiab]) '
    'AND ("accredited versus non-accredited"[tiab] OR "accredited vs"[tiab] '
    'OR "non-accredited"[tiab] OR "unaccredited"[tiab] OR "mandatory CME"[tiab] '
    'OR "mandatory continuing medical education"[tiab] OR "accreditation impact"[tiab] '
    'OR "impact of accreditation"[tiab] OR "value of accreditation"[tiab])'
)

EPMC_Q = (
    '("continuing medical education" OR "continuing professional development" '
    'OR "maintenance of certification" OR "maintenance of licensure" OR "physician revalidation") '
    'AND (accredit* OR ACCME OR EACCME OR Mainpro* OR "mandatory continuing" OR "recertification" OR "licensure requirement") '
    'AND ("patient outcome" OR "clinical outcome" OR "quality of care" OR "resource utilization" '
    'OR "resource use" OR "low-value care" OR "cost-effectiveness" OR "cost-benefit" '
    'OR "healthcare cost" OR "health care cost" OR "return on investment" OR "commercial support" '
    'OR "commercial bias" OR "conflict of interest" OR "administrative burden" OR "administrative" '
    'OR "governance" OR "fee" OR "revenue" OR "readmission" OR "hospitalization" OR "prescribing")'
)

CT_T1 = '"continuing medical education" AND (accreditation OR accredited OR "maintenance of certification")'
CT_T2 = '"continuing professional development" AND (accreditation OR accredited OR "patient outcome" OR cost)'

OA_4A = (
    '("continuing medical education" OR "continuing professional development" OR "maintenance of certification") '
    'AND (accreditation OR accredited OR mandatory OR recertification OR revalidation) '
    'AND ("patient outcomes" OR "clinical outcomes" OR "resource utilization" OR "health care costs" '
    'OR "cost-effectiveness" OR "low-value care" OR prescribing OR hospitalization)'
)
OA_4B = (
    '("continuing medical education" OR "continuing professional development" OR "maintenance of certification" OR "occupational licensing") '
    'AND (accreditation OR mandatory OR recertification OR ACCME OR EACCME) '
    'AND (economic OR cost OR fee OR revenue OR "commercial support" OR "pharmaceutical industry" '
    'OR "conflict of interest" OR administrative OR governance OR efficiency OR expenditure)'
)

ERIC_Q = (
    '("continuing medical education" OR "continuing professional development" '
    'OR "maintenance of certification" OR "continuing health education") '
    'AND (accreditation OR accredited OR "mandatory continuing" OR recertification OR revalidation) '
    'AND (outcome OR patient OR cost OR economic OR resource OR utilization OR administrative '
    'OR governance OR commercial OR funding OR fee)'
)

def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def main():
    summary = {"utc_timestamp": now_utc(), "counts": {}}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)

        # 1. PubMed 1A & 1B via global_database_discovery + search_pubmed
        for name, q in [("pubmed_1a", PUBMED_1A), ("pubmed_1b", PUBMED_1B)]:
            out = t / f"{name}.json"
            r = subprocess.run(["uv", "run", str(WRAPPERS / "pubmed_api.py"), str(out), "global_database_discovery", q], capture_output=True, text=True)
            if r.returncode == 0 and out.exists():
                data = json.loads(out.read_text())
                summary["counts"][name] = data.get("pubmed", data)
            else:
                summary["counts"][name] = f"ERR: {r.stdout} {r.stderr}"
            print(name, "->", summary["counts"][name], flush=True)

        # 2. Europe PMC
        out = t / "epmc.json"
        r = subprocess.run(["uv", "run", str(WRAPPERS / "europepmc_api.py"), "search", EPMC_Q, "--max_results", "1", "--result_type", "lite", "--output", str(out)], capture_output=True, text=True)
        if r.returncode == 0 and out.exists():
            summary["counts"]["europepmc_oa"] = json.loads(out.read_text()).get("hitCount")
        else:
            summary["counts"]["europepmc_oa"] = f"ERR: {r.stderr}"
        print("europepmc_oa ->", summary["counts"]["europepmc_oa"], flush=True)

        # 3. ClinicalTrials.gov
        for name, term in [("ctgov_t1", CT_T1), ("ctgov_t2", CT_T2)]:
            out = t / f"{name}.json"
            r = subprocess.run(["uv", "run", str(WRAPPERS / "clinical_trials_api.py"), "search", "--term", term, "--fields", "NCTId", "--limit", "1", "--count-total", "--output", str(out)], capture_output=True, text=True)
            if r.returncode == 0 and out.exists():
                summary["counts"][name] = json.loads(out.read_text()).get("totalCount")
            else:
                summary["counts"][name] = f"ERR: {r.stderr}"
            print(name, "->", summary["counts"][name], flush=True)

        # 4. OpenAlex 4A & 4B
        for name, q in [("openalex_4a", OA_4A), ("openalex_4b", OA_4B)]:
            r = subprocess.run(["uv", "run", str(WRAPPERS / "openalex_cli.py"), "filter", "works", "--search", q, "--per-page", "1", "--select", "id"], capture_output=True, text=True)
            if r.returncode == 0:
                data = json.loads(r.stdout)
                summary["counts"][name] = data.get("meta", {}).get("count")
            else:
                summary["counts"][name] = f"ERR: {r.stderr[:250]}"
            print(name, "->", summary["counts"][name], flush=True)

        # 5. ERIC
        url = "https://api.ies.ed.gov/eric/?" + urllib.parse.urlencode({"search": ERIC_Q, "rows": 1, "format": "json"})
        try:
            with urllib.request.urlopen(url, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                summary["counts"]["eric"] = data.get("response", {}).get("numFound")
        except Exception as e:
            summary["counts"]["eric"] = f"ERR: {e}"
        print("eric ->", summary["counts"]["eric"], flush=True)

    out_log = REPO / "search" / "logs" / "2026-12-21_initial_count_probe.json"
    out_log.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("\nSaved probe log to", out_log)

if __name__ == "__main__":
    main()
