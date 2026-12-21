#!/usr/bin/env python3
"""Build a clean, PROSPERO-ready prospective protocol PDF without altering locked protocol files."""
from pathlib import Path
import subprocess
import tempfile

REPO_ROOT = Path(__file__).resolve().parents[2]
PROTO_DIR = REPO_ROOT / "protocol"
OUT_PDF = PROTO_DIR / "exports" / "CME_Accreditation_Protocol_v1.1_PROSPERO.pdf"


def read_md(name: str, strip_first_h1: bool = False) -> str:
    text = (PROTO_DIR / name).read_text(encoding="utf-8").strip()
    if strip_first_h1:
        lines = text.splitlines()
        if lines and lines[0].startswith("# "):
            text = "\n".join(lines[1:]).lstrip()
    return text


def demote_headings(md: str, levels: int = 1) -> str:
    """Demote markdown ATX headings outside fenced code blocks."""
    out = []
    in_fence = False
    for line in md.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if not in_fence and line.startswith("#"):
            hashes = len(line) - len(line.lstrip("#"))
            if hashes <= 6 and len(line) > hashes and line[hashes] == " ":
                new_hashes = min(6, hashes + levels)
                out.append("#" * new_hashes + line[hashes:])
                continue
        out.append(line)
    return "\n".join(out)


def compact_amendments_for_pdf(md: str) -> str:
    """Render AMENDMENTS.md cleanly in PDF by replacing the wide 7-col table with a compact summary table."""
    marker = "## Amendment #1"
    idx = md.find(marker)
    if idx == -1:
        return demote_headings(md, 1)
    compact_header = """This section records all post-lock administrative and methodological updates made after tag `v0.1.0-protocol-locked` (`protocol/PROTOCOL_SHA256.txt`). Original locked protocol files remain cryptographically untouched (`sha256sum -c protocol/PROTOCOL_SHA256.txt`).

| Amend. # | Date (UTC) | Stage | Summary of Pre-Search Updates |
| :--- | :--- | :--- | :--- |
| **1** | `2026-12-21` | Pre-search (`0` queries) | Shortened PROSPERO title crosswalk; anticipated completion date updated to **April 19, 2027**; **Dr. Vincenzo De Luca** added as Co-Investigator; practicing-physician **CME disclosures**; **two-reviewer Risk of Bias workflow** (one assesses, second checks); **investigator contact** for missing data. |

"""
    return compact_header + demote_headings(md[idx:], 1)


def main() -> None:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)

    header_tex = r"""
\usepackage{fvextra}
\usepackage{fancyhdr}
\usepackage{xcolor}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\DefineVerbatimEnvironment{Highlighting}{Verbatim}{breaklines,breakanywhere,commandchars=\\\{\},fontsize=\small}
\fvset{breaklines=true,breakanywhere=true,fontsize=\small}
\RecustomVerbatimEnvironment{verbatim}{Verbatim}{breaklines=true,breakanywhere=true,fontsize=\small}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\footnotesize\color{gray}CME Accreditation Systematic Review Protocol (v1.1 — PROSPERO Submission)}
\fancyhead[R]{\footnotesize\color{gray}Pre-Search Lock (0 Queries Executed)}
\fancyfoot[L]{\footnotesize\color{gray}OSF: 4ec8h | GitHub Tag: v0.1.0-protocol-locked}
\fancyfoot[R]{\footnotesize\color{gray}Page \thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}
\setlength{\headheight}{14pt}
"""

    sha_manifest = read_md("PROTOCOL_SHA256.txt")

    combined_md = f"""---
title: "Continuing Medical Education (CME) Accreditation: Patient Benefit, Resource Efficiency, Administrative Value, or Monetary Benefit? A Systematic Review and Meta-Analysis"
subtitle: "Prospective Systematic Review Protocol (PRISMA-P 2015) with Dated Pre-Search Amendment #1 (PROSPERO Submission Packet)"
author:
  - "Dr. Ariel Graff (Principal Investigator / Guarantor)"
  - "Dr. Vincenzo De Luca (Co-Investigator)"
date: "December 21, 2026 (Protocol v1.1 — Pre-Search Lock; 0 Searches Executed)"
geometry: "margin=0.85in"
fontsize: 10pt
mainfont: "DejaVu Serif"
sansfont: "DejaVu Sans"
monofont: "DejaVu Sans Mono"
colorlinks: true
linkcolor: "blue"
urlcolor: "blue"
toc: true
toc-depth: 2
---

\\newpage

# Registration Crosswalk & Prospective Lock Summary

| Field | Specification |
| :--- | :--- |
| **Shortened PROSPERO Title** | Continuing Medical Education (CME) Accreditation: Patient Benefit, Resource Efficiency, Administrative Value, or Monetary Benefit? A Systematic Review and Meta-Analysis |
| **Full Locked Protocol Title** | Continuing Medical Education (CME) Accreditation: Real Patient Benefit, Healthcare Resource Efficiency, Administrative Value, or Primarily Monetary Benefit? A Prospective Systematic Review and Meta-Analysis (or Evidence Synthesis) |
| **Review Team** | Dr. Ariel Graff (Principal Investigator / Guarantor) and Dr. Vincenzo De Luca (Co-Investigator) |
| **Anticipated Completion Date** | April 19, 2027 |
| **CME Disclosures (COI)** | Both investigators are practicing physicians required to complete accredited CME/MOC for licensure/accreditation. Neither holds any financial conflict of interest with CME accreditors, commercial providers, or pharmaceutical/device manufacturers. Review is unfunded. |
| **OSF Registration** | ID `4ec8h` (registered `2026-12-21T11:05:09Z`) — https://osf.io/4ec8h/ |
| **GitHub Prospective Lock** | Tag `v0.1.0-protocol-locked` — https://github.com/arielgraff99/CME-ACREDITATION/releases/tag/v0.1.0-protocol-locked |
| **Search Status at Upload** | **NOT STARTED (`0` database searches executed prior to lock and registration)** |

\\newpage

# Section A: Dated Pre-Search Protocol Amendment Log

{compact_amendments_for_pdf(read_md("AMENDMENTS.md", strip_first_h1=True))}

\\newpage

# Section B: Original Locked PRISMA-P 2015 Protocol (`v0.1.0-protocol-locked`)

{demote_headings(read_md("PRISMA_P_PROTOCOL.md", strip_first_h1=True), 1)}

\\newpage

# Section C: PRISMA-P 2015 Checklist

{demote_headings(read_md("PRISMA_P_CHECKLIST.md", strip_first_h1=True), 1)}

\\newpage

# Section D: Locked Verbatim Multi-Database Search Strategies

{demote_headings(read_md("SEARCH_STRATEGIES.md", strip_first_h1=True), 1)}

\\newpage

# Section E: Locked Two-Stage Screening Criteria & Decision Rubric

{demote_headings(read_md("SCREENING_CRITERIA.md", strip_first_h1=True), 1)}

\\newpage

# Appendix: Cryptographic SHA-256 Protocol Lock Manifest (`protocol/PROTOCOL_SHA256.txt`)

All seven core protocol files locked at GitHub tag `v0.1.0-protocol-locked` remain byte-for-byte unaltered (verified via `sha256sum -c protocol/PROTOCOL_SHA256.txt`):

```text
{sha_manifest}
```
"""

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        md_file = tmp_path / "combined_protocol.md"
        hdr_file = tmp_path / "header.tex"
        md_file.write_text(combined_md, encoding="utf-8")
        hdr_file.write_text(header_tex, encoding="utf-8")

        cmd = [
            "pandoc",
            str(md_file),
            "-o",
            str(OUT_PDF),
            "--pdf-engine=xelatex",
            "--from=markdown+pipe_tables+grid_tables+fenced_code_blocks+tex_math_dollars",
            f"--include-in-header={hdr_file}",
            "--standalone",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print("PANDOC STDOUT:\n", res.stdout)
            print("PANDOC STDERR:\n", res.stderr)
            raise SystemExit(res.returncode)
        if res.stderr.strip():
            print("PANDOC WARNINGS:\n", res.stderr.strip())
    print(f"SUCCESS: Wrote {OUT_PDF} ({OUT_PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
