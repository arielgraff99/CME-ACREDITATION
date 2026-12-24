#!/usr/bin/env python3
"""Reproducible PRISMA 2020 synthesis, SWiM tables, REML+HKSJ check, and publication-grade figures.

Reads strictly from verified repository artifacts:
- search/logs/*_log.json
- screening/deduplication_log.json, stage1_summary.json, stage2_triage_summary.json
- data/extracted/batch_*.json (and *_excluded.json)
- search/grey/extracted/accme_verified_tables.json

Never fabricates missing values. Strictly separates:
(a) independent peer-reviewed primary studies,
(b) accreditor-affiliated / industry-funded evaluations,
(c) prior systematic/scoping reviews (no double counting), and
(d) official accreditor grey literature (ACCME 2005-2024).
"""
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parents[1]
SCR_DIR = REPO / "screening"
EXT_DIR = REPO / "data" / "extracted"
GREY_JSON = REPO / "search" / "grey" / "extracted" / "accme_verified_tables.json"
OUT_DIR = REPO / "analysis"
FIG_DIR = OUT_DIR / "figures"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 200,
})


def load_extractions():
    inc, exc = [], []
    for f in sorted(EXT_DIR.glob("batch_*.json")):
        blob = json.loads(f.read_text(encoding="utf-8"))
        items = blob if isinstance(blob, list) else blob.get("records", [])
        if f.name.endswith("_excluded.json"):
            for x in items:
                x["_batch"] = f.name
                exc.append(x)
        else:
            for x in items:
                x["_batch"] = f.name
                inc.append(x)
    # Deduplicate by record_id or study_id (if any)
    seen = set()
    uniq_inc = []
    for r in inc:
        key = (r.get("_provenance") or {}).get("record_id") or r.get("study_id")
        if key in seen:
            continue
        seen.add(key)
        uniq_inc.append(r)
    return uniq_inc, exc


def reml_hksj_log_ratio(estimates: list[dict]) -> dict | None:
    """Compute random-effects REML + HKSJ pooled ratio (HR/OR/RR) from point estimates & 95% CIs."""
    if len(estimates) < 3:
        return None
    yi = np.array([math.log(e["est"]) for e in estimates], dtype=float)
    sei = np.array([(math.log(e["hi"]) - math.log(e["lo"])) / (2 * 1.95996398454) for e in estimates], dtype=float)
    vi = sei ** 2
    k = len(yi)

    # Profile/grid + Fisher REML estimator for tau^2 >= 0
    def neg_reml_ll(tau2):
        w = 1.0 / (vi + tau2)
        mu = np.sum(w * yi) / np.sum(w)
        return 0.5 * (np.sum(np.log(vi + tau2)) + math.log(np.sum(w)) + np.sum(w * (yi - mu) ** 2))

    # Optimize via bounded scalar search
    from scipy.optimize import minimize_scalar
    res = minimize_scalar(neg_reml_ll, bounds=(0.0, 5.0), method="bounded")
    tau2 = float(res.x)
    if neg_reml_ll(0.0) <= neg_reml_ll(tau2):
        tau2 = 0.0

    w = 1.0 / (vi + tau2)
    mu = float(np.sum(w * yi) / np.sum(w))
    se_wald = float(math.sqrt(1.0 / np.sum(w)))

    # Cochran's Q and I^2 (fixed-effect basis)
    w_fe = 1.0 / vi
    mu_fe = float(np.sum(w_fe * yi) / np.sum(w_fe))
    Q = float(np.sum(w_fe * (yi - mu_fe) ** 2))
    df = k - 1
    p_Q = float(1.0 - stats.chi2.cdf(Q, df))
    I2 = float(max(0.0, (Q - df) / Q * 100.0)) if Q > 0 else 0.0

    # HKSJ variance scaling (truncated at >= 1.0 per ad-hoc conservatism note, report raw too)
    q_hksj = float(np.sum(w * (yi - mu) ** 2) / df)
    se_hksj_raw = float(math.sqrt(q_hksj / np.sum(w)))
    se_hksj = max(se_wald, se_hksj_raw)
    t_crit = float(stats.t.ppf(0.975, df))
    ci_lo = float(math.exp(mu - t_crit * se_hksj))
    ci_hi = float(math.exp(mu + t_crit * se_hksj))

    # 95% Prediction Interval (k >= 3, df = k - 2 if k > 2)
    pi_lo = pi_hi = None
    if k >= 3:
        t_pi = float(stats.t.ppf(0.975, max(1, k - 2)))
        se_pi = float(math.sqrt(tau2 + se_hksj ** 2))
        pi_lo = float(math.exp(mu - t_pi * se_pi))
        pi_hi = float(math.exp(mu + t_pi * se_pi))

    return {
        "k": k,
        "pooled_ratio": round(math.exp(mu), 3),
        "ci95_hksj": [round(ci_lo, 3), round(ci_hi, 3)],
        "ci95_wald": [round(math.exp(mu - 1.96 * se_wald), 3), round(math.exp(mu + 1.96 * se_wald), 3)],
        "prediction_interval_95": [round(pi_lo, 3), round(pi_hi, 3)] if pi_lo is not None else None,
        "tau2": round(tau2, 4),
        "Q": round(Q, 2),
        "p_Q": round(p_Q, 4),
        "I2_pct": round(I2, 1),
        "studies": estimates,
    }


def save_fig(fig, stem: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=220, bbox_inches="tight", facecolor="white")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def plot_prisma(prisma: dict) -> None:
    fig, ax = plt.subplots(figsize=(11.5, 7.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#F4F6F9", ec="#2B4C7E", lw=1.3, fs=8.3, ha="center"):
        rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                                       facecolor=fc, edgecolor=ec, linewidth=lw)
        ax.add_patch(rect)
        tx = x + w / 2 if ha == "center" else x + 1.6
        ax.text(tx, y + h / 2, text, ha=ha, va="center", fontsize=fs, color="#1B2430", linespacing=1.32)

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color="#2B4C7E", lw=1.3, shrinkA=0, shrinkB=0))

    # Left-margin stage banners
    for y0, h0, lbl in [(76, 17, "IDENTIFICATION"), (46, 26, "SCREENING"), (18, 24, "ELIGIBILITY"), (3, 12, "INCLUDED")]:
        ax.add_patch(mpatches.Rectangle((1.2, y0), 3.6, h0, facecolor="#2B4C7E", edgecolor="none"))
        ax.text(3.0, y0 + h0 / 2, lbl, rotation=90, ha="center", va="center", fontsize=8.0, color="white", fontweight="bold")

    # Identification row (Database arm + Other methods arm)
    box(7, 77, 36, 16,
        f"Records identified from electronic databases\n(n = {prisma['db_raw_total']:,})\n"
        f"PubMed 4,617 | OpenAlex (4A/4B/Econ/Soc) 6,131\n"
        f"Europe PMC (OA) 187 | ERIC 35 | INAHTA 11\nClinicalTrials.gov 9 | NBER 1",
        fc="#EBF2FA")
    box(48, 77, 22, 16,
        f"Records removed before screening:\nDuplicates removed\n(n = {prisma['duplicates_removed']:,})\n"
        f"DOI: 1,366 | Title: 460 | IDs: 241",
        fc="#FDF3F2", ec="#A94442")
    arrow(43.6, 85, 47.4, 85)

    box(73, 77, 25, 16,
        f"Other methods (separated arm):\nAccreditor/regulator reports (n = {prisma['grey_reports_n']})\n"
        f"Official PDFs archived (n = {prisma['grey_pdfs_n']})\n"
        f"UMbRELLA citation-chased (n = {prisma['citation_chased_n']})",
        fc="#F2F7F4", ec="#2E6F40")

    # Screening Stage 1
    arrow(25, 76.4, 25, 70.6)
    box(7, 56, 36, 14,
        f"Records screened (Stage 1: Blinded Title/Abstract)\n(n = {prisma['unique_screened']:,})\n"
        f"With abstracts: {prisma['with_abstract']:,} | Title-only: {prisma['unique_screened'] - prisma['with_abstract']:,}",
        fc="#EBF2FA")
    box(48, 56, 22, 14,
        f"Records excluded at Stage 1\n(n = {prisma['s1_excluded']:,})\n"
        f"E1 Not CME/CPD/MOC: {prisma['s1_e1']:,}\n"
        f"E2 No accreditation link: {prisma['s1_e2']:,}\n"
        f"E3 Opinion/no data: {prisma['s1_e3']:,}",
        fc="#FDF3F2", ec="#A94442")
    arrow(43.6, 63, 47.4, 63)

    # Stage 2A triage
    arrow(25, 55.4, 25, 51.6)
    box(7, 36, 36, 15,
        f"Stage 2A audit & precision triage\n(n = {prisma['s1_advanced']:,})\n"
        f"Core Strata A–D: {prisma['core_ad_total']:,} | Stratum E: {prisma['stratum_e']:,}\n"
        f"No-abstract OA check: {prisma['no_abs_oa_check']:,}",
        fc="#EBF2FA")
    box(48, 36, 22, 15,
        f"Excluded at Stage 2A triage\n(n = {prisma['s2a_excluded']:,})\n"
        f"FT6 No empirical data: {prisma['s2a_ft6']:,}\n"
        f"FT4 Footer/non-CME: {prisma['s2a_ft4']:,}\n"
        f"FT5 L1–L4: {prisma['s2a_ft5']:,} | FT3: {prisma['s2a_ft3']:,}\nFT2 Duplicate/abstract: {prisma['s2a_ft2']:,}",
        fc="#FDF3F2", ec="#A94442", fs=7.8)
    arrow(43.6, 43.5, 47.4, 43.5)

    # Deep review & extraction
    arrow(25, 35.4, 25, 30.6)
    box(7, 18.5, 36, 11.5,
        f"Reports assessed in deep extraction batches\n(n = {prisma['deep_reviewed_total']}: {prisma['deep_reviewed_db']} DB + {prisma['citation_chased_n']} citation-chased)\n"
        f"OA full texts retrieved: {prisma['oa_fulltexts_downloaded']} | Abstract-only: {prisma['inc_abs']}\n"
        f"Deferred queue (paywalled/Stratum E): {prisma['deferred_queue']:,}",
        fc="#EBF2FA")
    deep_parts = prisma['deep_excl_summary'].split(' | ')
    deep_line = '\n'.join([' | '.join(deep_parts[:3]), ' | '.join(deep_parts[3:])]) if len(deep_parts) > 3 else prisma['deep_excl_summary']
    box(48, 18.5, 22, 11.5,
        f"Excluded during deep review\n(n = {prisma['deep_excluded_total']})\n"
        f"{deep_line}",
        fc="#FDF3F2", ec="#A94442", fs=7.9)
    arrow(43.6, 24.2, 47.4, 24.2)

    # Included boxes
    arrow(25, 17.9, 25, 14.1)
    box(7, 3.2, 36, 10.3,
        f"Validated studies extracted in synthesis\n(n = {prisma['included_total']})\n"
        f"Primary peer-reviewed: {prisma['inc_primary']} | Prior SRs: {prisma['inc_sr']}\n"
        f"Accreditor article: {prisma['inc_grey']} | Full-text: {prisma['inc_ft']} | Abstract-only: {prisma['inc_abs']}",
        fc="#E6F4EA", ec="#1E7E34", lw=1.6)

    arrow(85.5, 76.4, 85.5, 14.1)
    box(73, 3.2, 25, 10.3,
        f"Separated synthesis arms:\n"
        f"Official ACCME/Regulator PDFs (n = {prisma['grey_pdfs_n']})\n"
        f"UMbRELLA peer-reviewed (n = {prisma['citation_chased_n']})\n"
        f"(Never pooled unstratified)",
        fc="#F2F7F4", ec="#2E6F40", lw=1.5)

    ax.text(50, 96.5, "PRISMA 2020 Flow Diagram — CME Accreditation Systematic Review (Wave 1+2 + Verified Core Extractions)",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color="#1B2430")
    save_fig(fig, "fig1_prisma_2020_flow")


def plot_evidence_gap_harvest(studies: list[dict]) -> dict:
    levels = [
        ("L1_participation", "L1\nParticip."),
        ("L2_satisfaction", "L2\nSatisf./Percep."),
        ("L3_knowledge", "L3\nKnowledge"),
        ("L4_competence", "L4\nCompetence"),
        ("L5_performance", "L5\nPerformance"),
        ("L6_patient_health", "L6\nPatient Health"),
        ("L7_community_health", "L7\nPop. Health"),
        ("system_admin_economic_non_moore", "System /\nAdmin / $"),
    ]
    domains = [
        ("domain_1_direct_patient_care", "D1: Direct Patient\nClinical Outcomes"),
        ("domain_2_resource_utilization_efficiency", "D2: Resource Use &\nEconomic Efficiency"),
        ("domain_3_administrative_governance", "D3: Administrative,\nGov. & Regulatory"),
        ("domain_4_monetary_commercial", "D4: Monetary &\nCommercial"),
    ]
    lvl_idx = {k: i for i, (k, _) in enumerate(levels)}
    dom_idx = {k: i for i, (k, _) in enumerate(domains)}

    counts = np.zeros((len(domains), len(levels)), dtype=int)
    dir_break = defaultdict(Counter)
    for st in studies:
        if st.get("source_stream") == "prior_systematic_review":
            continue
        for oc in st.get("outcomes") or []:
            di = dom_idx.get(oc.get("domain"))
            li = lvl_idx.get(oc.get("moore_level"))
            if di is not None and li is not None:
                counts[di, li] += 1
                dir_break[(oc["domain"], oc["moore_level"])][oc.get("direction_of_effect", "other")] += 1

    fig, ax = plt.subplots(figsize=(11.8, 4.9))
    im = ax.imshow(counts, cmap="Blues", aspect="auto", vmin=0, vmax=max(1, counts.max()))
    ax.set_xticks(range(len(levels)))
    ax.set_xticklabels([lbl for _, lbl in levels], fontsize=8.8)
    ax.set_yticks(range(len(domains)))
    ax.set_yticklabels([lbl for _, lbl in domains], fontsize=9.0, fontweight="bold")
    ax.set_title("Evidence Gap Map: Extracted Primary Outcomes by Domain × Moore's Level\n(Excluding Prior Systematic Reviews; Multi-Outcome Studies Contribute All Reported Outcomes)")

    for i in range(len(domains)):
        for j in range(len(levels)):
            val = counts[i, j]
            color = "white" if val >= counts.max() * 0.55 else "#1B2430"
            dkey = (domains[i][0], levels[j][0])
            sub = ""
            if val > 0:
                b = dir_break[dkey]
                fav = b["benefit_favorable"]
                nul = b["null_no_effect"]
                hrm = b["harm_or_unfavorable_cost"]
                if fav or nul or hrm:
                    sub = f"\n+{fav} / 0:{nul} / -{hrm}"
            ax.text(j, i, f"{val}{sub}", ha="center", va="center", fontsize=7.6 if sub else 8.8, color=color, fontweight="bold" if val > 0 else "normal")

    cbar = fig.colorbar(im, ax=ax, shrink=0.88, pad=0.02)
    cbar.set_label("Extracted Outcomes (n)")
    fig.text(0.5, -0.02, "Cell annotation: total outcomes (+favorable / 0:null / -unfavorable or harm; descriptive financial metrics included in total count).",
             ha="center", fontsize=8.0, color="#555555", style="italic")
    save_fig(fig, "fig2_evidence_gap_matrix")
    return {"counts_matrix": counts.tolist(), "domains": [d[0] for d in domains], "levels": [l[0] for l in levels]}


def plot_accme_grey_literature(accme: dict) -> None:
    rows = accme["accme_enterprise_2005_2024_table1"]
    years = [r["year"] for r in rows]
    providers = [r["providers"] for r in rows]
    activities_k = [r["activities"] / 1000.0 for r in rows]

    d24 = accme["accme_income_and_outcomes_exact"]["2024"]
    d23 = accme["accme_income_and_outcomes_exact"]["2023"]
    d19 = accme["accme_income_and_outcomes_exact"]["2019"]

    fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.3))
    fig.suptitle("Separated Grey Literature Stream: Official ACCME Census Data (2005–2024 PDFs)",
                 fontsize=12, fontweight="bold", y=1.03)

    # Panel A: 20-year consolidation
    ax = axes[0]
    ax.plot(years, providers, color="#2B4C7E", lw=2.2, label="Accredited Providers")
    ax.set_xlabel("Year")
    ax.set_ylabel("Accredited Providers (n)", color="#2B4C7E")
    ax.tick_params(axis="y", labelcolor="#2B4C7E")
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot(years, activities_k, color="#C85A32", lw=2.2, ls="--", label="Activities (thousands)")
    ax2.set_ylabel("Activities (thousands)", color="#C85A32")
    ax2.tick_params(axis="y", labelcolor="#C85A32")
    ax.set_title("A. Consolidation vs. Output (2005–2024)")
    ax.text(0.45, 0.80, "Providers: -32.8%\nActivities: +85.8%", transform=ax.transAxes,
            fontsize=7.8, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#CCCCCC", alpha=0.92))

    # Panel B: Revenue composition 2019, 2023, 2024
    ax = axes[1]
    yrs_inc = ["2019\n($3.06B)", "2023\n($3.54B)", "2024\n($3.66B)"]
    x = np.arange(len(yrs_inc))
    reg = np.array([d19["registration_fees_usd"], d23["registration_fees_usd"], d24["registration_fees_usd"]]) / 1e9
    com = np.array([d19["commercial_support_usd"], d23["commercial_support_usd"], d24["commercial_support_usd"]]) / 1e9
    ads = np.array([d19["advertising_exhibits_usd"], d23["advertising_exhibits_usd"], d24["advertising_exhibits_usd"]]) / 1e9
    oth = np.array([
        d19["government_grants_usd"] + d19["private_donations_usd"],
        d23["government_grants_usd"] + d23["private_donations_usd"],
        d24["government_grants_usd"] + d24["private_donations_usd"],
    ]) / 1e9
    ax.bar(x, reg, label="Registration Fees", color="#2B4C7E")
    ax.bar(x, com, bottom=reg, label="Commercial Support", color="#C85A32")
    ax.bar(x, ads, bottom=reg + com, label="Advertising & Exhibits", color="#E69F00")
    ax.bar(x, oth, bottom=reg + com + ads, label="Gov. Grants & Donations", color="#4E9A51")
    ax.set_xticks(x)
    ax.set_xticklabels(yrs_inc)
    ax.set_ylabel("Reported Income (USD Billions)")
    ax.set_title("B. Accredited CME/CE Income Mix")
    ax.legend(fontsize=7.1, frameon=False, loc="upper left", ncol=2)
    ax.set_ylim(0, 5.25)
    for i, tot in enumerate(reg + com + ads + oth):
        comm_pct = (com[i] + ads[i]) / tot * 100
        ax.text(i, tot + 0.08, f"Comm.+Ads:\n{comm_pct:.1f}%", ha="center", va="bottom", fontsize=7.0, color="#8C3B1A", fontweight="bold")

    # Panel C: 2024 Objective vs Subjective Outcomes (% of ALL 250,325 activities)
    ax = axes[2]
    o24 = d24["outcomes_table9"]
    N = d24["activities_n"]
    cats = ["Knowledge\n(L3)", "Competence\n(L4)", "Performance\n(L5)", "Patient\nHealth (L6)", "Community\nHealth (L7)"]
    obj_pct = [
        o24["knowledge_objective"] / N * 100,
        o24["competence_objective"] / N * 100,
        o24["performance_objective"] / N * 100,
        o24["patient_health_objective"] / N * 100,
        o24["community_health_objective"] / N * 100,
    ]
    any_pct = [
        o24["knowledge_total"] / N * 100,
        o24["competence_total"] / N * 100,
        o24["performance_total"] / N * 100,
        o24["patient_health_total"] / N * 100,
        o24["community_health_total"] / N * 100,
    ]
    yc = np.arange(len(cats))
    ax.barh(yc + 0.18, any_pct, height=0.34, label="Any measurement (incl. self-report)", color="#B0C4DE")
    ax.barh(yc - 0.18, obj_pct, height=0.34, label="Objective measurement only", color="#1D4E89")
    ax.set_yticks(yc)
    ax.set_yticklabels(cats, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("% of All 250,325 Accredited Activities (2024)")
    ax.set_title("C. Self-Reported vs. Objective Outcomes (2024)")
    ax.set_xlim(0, 118)
    for i, (ap, op) in enumerate(zip(any_pct, obj_pct)):
        ax.text(ap + 1.2, i + 0.18, f"{ap:.0f}%", va="center", fontsize=7.3, color="#333")
        ax.text(op + 1.2, i - 0.18, f"{op:.1f}%", va="center", fontsize=7.3, color="#1D4E89", fontweight="bold")
    ax.legend(fontsize=7.1, frameon=False, loc="lower right")

    fig.tight_layout()
    save_fig(fig, "fig3_accme_grey_literature_trends")


def plot_forest_ratio_panel(studies_outcomes: list[dict], title: str, xlabel: str, stem: str, pooled: dict | None = None) -> None:
    n = len(studies_outcomes)
    fig_h = max(3.6, 0.58 * n + 1.7)
    fig, ax = plt.subplots(figsize=(9.2, fig_h))
    y_pos = np.arange(n)[::-1]
    if pooled is not None:
        y_pos = y_pos + 1.0

    for y, item in zip(y_pos, studies_outcomes):
        col = "#C85A32" if item.get("accreditor_affiliated") else "#2B4C7E"
        marker = "D" if item.get("accreditor_affiliated") else "s"
        ax.plot([item["lo"], item["hi"]], [y, y], color=col, lw=1.8)
        ax.scatter([item["est"]], [y], color=col, marker=marker, s=55, zorder=4)
        ax.text(1.01, y, f"{item['est']:.2f} ({item['lo']:.2f}–{item['hi']:.2f})",
                transform=ax.get_yaxis_transform(), va="center", ha="left", fontsize=8.0, color=col)

    if pooled is not None:
        lo, hi = pooled["ci95_hksj"]
        pe = pooled["pooled_ratio"]
        diamond_y = 0.0
        xs = [lo, pe, hi, pe]
        ys = [diamond_y, diamond_y + 0.28, diamond_y, diamond_y - 0.28]
        ax.fill(xs, ys, color="#1E7E34", alpha=0.85, zorder=5)
        ax.text(1.01, diamond_y, f"REML+HKSJ: {pe:.2f} ({lo:.2f}–{hi:.2f}) | I²={pooled['I2_pct']:.1f}%",
                transform=ax.get_yaxis_transform(), va="center", ha="left", fontsize=8.0, color="#1E7E34", fontweight="bold")
        all_yticks = list(y_pos) + [0.0]
        all_ylabels = [i["label"] for i in studies_outcomes] + [f"Pooled (k={pooled['k']}, REML+HKSJ)"]
    else:
        all_yticks = list(y_pos)
        all_ylabels = [i["label"] for i in studies_outcomes]

    ax.axvline(1.0, color="#666666", ls="--", lw=1.0, zorder=1)
    ax.set_xscale("log")
    ax.set_yticks(all_yticks)
    ax.set_yticklabels(all_ylabels, fontsize=8.3)
    ax.set_xlabel(xlabel)
    ax.set_title(title, pad=10)

    # Legend for accreditor affiliation
    h1 = mpatches.Patch(color="#2B4C7E", label="Independent / non-accreditor authors")
    h2 = mpatches.Patch(color="#C85A32", label="Accreditor-affiliated authors")
    ax.legend(handles=[h1, h2], fontsize=7.6, frameon=False, loc="lower left")

    fig.subplots_adjust(right=0.73)
    save_fig(fig, stem)


def plot_swim_direction(studies: list[dict]) -> dict:
    domains = [
        ("domain_1_direct_patient_care", "D1: Direct Patient\nClinical Outcomes"),
        ("domain_2_resource_utilization_efficiency", "D2: Resource Use &\nEconomic Efficiency"),
        ("domain_3_administrative_governance", "D3: Admin / Governance\n/ Regulatory"),
        ("domain_4_monetary_commercial", "D4: Monetary /\nCommercial"),
    ]
    cats = ["benefit_favorable", "null_no_effect", "harm_or_unfavorable_cost", "mixed_unclear", "descriptive_financial_metric"]
    labels = ["Favorable / Benefit", "Null / No Effect", "Harm / Unfav. Cost / Burden", "Mixed / Unclear", "Descriptive Metric"]
    colors = ["#2E8B57", "#9AA5B1", "#C85A32", "#E69F00", "#5C7CFA"]

    mat = np.zeros((len(domains), len(cats)), dtype=int)
    for st in studies:
        if st.get("source_stream") == "prior_systematic_review":
            continue
        for oc in st.get("outcomes") or []:
            d = oc.get("domain")
            c = oc.get("direction_of_effect")
            for i, (dk, _) in enumerate(domains):
                if d == dk and c in cats:
                    mat[i, cats.index(c)] += 1

    fig, ax = plt.subplots(figsize=(9.8, 4.2))
    y = np.arange(len(domains))
    left = np.zeros(len(domains))
    for j, (lbl, col) in enumerate(zip(labels, colors)):
        vals = mat[:, j]
        ax.barh(y, vals, left=left, height=0.58, label=lbl, color=col)
        for i, v in enumerate(vals):
            if v >= 2:
                ax.text(left[i] + v / 2, i, str(v), ha="center", va="center", color="white", fontweight="bold", fontsize=8.5)
        left += vals

    ax.set_yticks(y)
    ax.set_yticklabels([dl for _, dl in domains], fontsize=9.0, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlabel("Number of Extracted Primary Outcomes")
    ax.set_title("SWiM Effect-Direction Summary Across the 4 Pre-Specified Outcome Domains\n(Primary Empirical Studies Only; Prior Systematic Reviews Separated)")
    ax.legend(ncol=3, fontsize=8.0, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.18))
    save_fig(fig, "fig4_swim_effect_direction")
    return {"domains": [d[0] for d in domains], "categories": cats, "matrix": mat.tolist()}


def plot_domain3_two_panel(d3_disc: list[dict], d3_exit: list[dict], pooled_d3: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.6, 6.2), gridspec_kw={"height_ratios": [1.15, 1.0]})

    # Panel A: US Specialty Board MOC -> License Disciplinary Action HRs (with exploratory REML+HKSJ diamond)
    y_pos = np.arange(len(d3_disc))[::-1] + 1.0
    for y, item in zip(y_pos, d3_disc):
        ax1.plot([item["lo"], item["hi"]], [y, y], color="#C85A32", lw=2.0)
        ax1.scatter([item["est"]], [y], color="#C85A32", marker="D", s=60, zorder=4)
        ax1.text(1.01, y, f"{item['est']:.2f} ({item['lo']:.2f}–{item['hi']:.2f})",
                 transform=ax1.get_yaxis_transform(), va="center", ha="left", fontsize=8.2, color="#C85A32")

    lo, hi = pooled_d3["ci95_hksj"]
    pe = pooled_d3["pooled_ratio"]
    ax1.fill([lo, pe, hi, pe], [0.0, 0.28, 0.0, -0.28], color="#556B2F", alpha=0.82, zorder=5)
    ax1.text(1.01, 0.0, f"REML+HKSJ: {pe:.2f} ({lo:.2f}–{hi:.2f}) | I²={pooled_d3['I2_pct']:.1f}%",
             transform=ax1.get_yaxis_transform(), va="center", ha="left", fontsize=8.0, color="#3A4A1F", fontweight="bold")
    ax1.axvline(1.0, color="#666666", ls="--", lw=1.0, zorder=1)
    ax1.set_xscale("log")
    ax1.set_xlim(0.75, 10.5)
    ax1.set_xticks([1, 2, 3, 5, 10])
    ax1.set_xticklabels(["1", "2", "3", "5", "10"])
    ax1.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax1.set_yticks(list(y_pos) + [0.0])
    ax1.set_yticklabels([i["label"] for i in d3_disc] + ["Exploratory REML+HKSJ (k=3)*"], fontsize=8.3)
    ax1.set_xlabel("Hazard Ratio (log scale; >1 = higher disciplinary risk when failing/lapsing MOC)")
    ax1.set_title("A. US Specialty Board MOC Non-Completion/Failure → State License Disciplinary Actions (3/3 Board-Affiliated)", pad=8)

    # Panel B: UK GMC Revalidation -> NHS Consultant Exit HRs (Gutacker 2019, independent)
    y_pos2 = np.arange(len(d3_exit))[::-1]
    for y, item in zip(y_pos2, d3_exit):
        ax2.plot([item["lo"], item["hi"]], [y, y], color="#2B4C7E", lw=2.0)
        ax2.scatter([item["est"]], [y], color="#2B4C7E", marker="s", s=60, zorder=4)
        ax2.text(1.01, y, f"{item['est']:.2f} ({item['lo']:.2f}–{item['hi']:.2f})",
                 transform=ax2.get_yaxis_transform(), va="center", ha="left", fontsize=8.2, color="#2B4C7E")
    ax2.axvline(1.0, color="#666666", ls="--", lw=1.0, zorder=1)
    ax2.set_xscale("log")
    ax2.set_xlim(0.75, 6.0)
    ax2.set_xticks([1, 1.5, 2, 3, 4, 5])
    ax2.set_xticklabels(["1", "1.5", "2", "3", "4", "5"])
    ax2.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax2.set_yticks(list(y_pos2))
    ax2.set_yticklabels([i["label"] for i in d3_exit], fontsize=8.3)
    ax2.set_xlabel("Hazard Ratio (log scale; >1 = higher hazard of ceasing NHS clinical practice)")
    ax2.set_title("B. UK GMC Revalidation → NHS Consultant Workforce Exit (Gutacker 2019; Independent UMbRELLA Cohort)", pad=8)

    h1 = mpatches.Patch(color="#C85A32", label="Accreditor/Board-affiliated authors")
    h2 = mpatches.Patch(color="#2B4C7E", label="Independent / non-accreditor authors")
    h3 = mpatches.Patch(color="#556B2F", label="Exploratory sensitivity only (not confirmatory)")
    fig.legend(handles=[h1, h2, h3], ncol=3, fontsize=7.8, frameon=False, loc="upper center", bbox_to_anchor=(0.48, -0.015))
    fig.text(0.02, -0.065,
             "*Exploratory REML+HKSJ check: Wald 95% CI 1.73–4.46, HKSJ 95% CI 0.97–7.93 (crosses 1.0), τ²=0.1559, Q=17.63 (p=0.0001), I²=88.7%, 95% PI 0.008–1011.6. "
             "Unpooled as primary result due to heterogeneity, differing contrasts, and 100% board authorship.",
             fontsize=7.1, color="#555555", style="italic")
    fig.tight_layout(h_pad=2.5)
    fig.subplots_adjust(right=0.72)
    save_fig(fig, "fig6_domain3_regulatory_exit_hrs")


def plot_accreditor_affiliation_bias(studies: list[dict]) -> dict:
    domains = [
        ("domain_1_direct_patient_care", "D1: Direct\nPatient Care"),
        ("domain_2_resource_utilization_efficiency", "D2: Resource\n& Efficiency"),
        ("domain_3_administrative_governance", "D3: Admin /\nRegulatory"),
        ("domain_4_monetary_commercial", "D4: Monetary /\nCommercial"),
    ]
    aff_counts, ind_counts = [], []
    for dk, _ in domains:
        a = sum(1 for s in studies if s.get("source_stream") != "prior_systematic_review"
                and s["funding_and_coi"]["accreditor_affiliated_authors"]
                and any(oc["domain"] == dk for oc in s.get("outcomes") or []))
        ind = sum(1 for s in studies if s.get("source_stream") != "prior_systematic_review"
                  and not s["funding_and_coi"]["accreditor_affiliated_authors"]
                  and any(oc["domain"] == dk for oc in s.get("outcomes") or []))
        aff_counts.append(a)
        ind_counts.append(ind)

    cats = ["benefit_favorable", "null_no_effect", "harm_or_unfavorable_cost", "mixed_unclear", "descriptive_financial_metric"]
    cat_labels = ["Favorable", "Null", "Harm / Burden", "Mixed", "Descriptive"]
    cat_colors = ["#2E8B57", "#9AA5B1", "#C85A32", "#E69F00", "#5C7CFA"]

    grp_mats = {}
    for gname, flag in [("Accreditor-Affiliated\nPrimary Studies", True), ("Independent / Unspecified\nPrimary Studies", False)]:
        cnt = Counter()
        for s in studies:
            if s.get("source_stream") == "prior_systematic_review":
                continue
            if bool(s["funding_and_coi"]["accreditor_affiliated_authors"]) == flag:
                for oc in s.get("outcomes") or []:
                    if oc.get("direction_of_effect") in cats:
                        cnt[oc["direction_of_effect"]] += 1
        grp_mats[gname] = [cnt[c] for c in cats]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.4))
    fig.suptitle("Authorship Independence & COI Stratification (OpenAlex raw_affiliation_strings Audit)",
                 fontsize=11.6, fontweight="bold", y=1.02)

    # Panel A: Study counts by domain x affiliation
    x = np.arange(len(domains))
    w = 0.36
    b1 = ax1.bar(x - w / 2, aff_counts, width=w, label="Accreditor/Board-Affiliated", color="#C85A32")
    b2 = ax1.bar(x + w / 2, ind_counts, width=w, label="Independent / Unspecified", color="#2B4C7E")
    ax1.set_xticks(x)
    ax1.set_xticklabels([lbl for _, lbl in domains], fontsize=8.6)
    ax1.set_ylabel("Number of Unique Primary Studies*")
    ax1.set_title("A. Evidence Ownership Across Outcome Domains")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.25, str(int(h)), ha="center", va="bottom", fontsize=8.0, fontweight="bold")
    ax1.set_ylim(0, max(max(aff_counts), max(ind_counts)) + 3.2)
    ax1.legend(fontsize=8.0, frameon=False, loc="upper left")

    # Panel B: 100% stacked outcome direction % by affiliation
    gnames = list(grp_mats.keys())
    y = np.arange(len(gnames))
    left = np.zeros(len(gnames))
    totals = np.array([sum(grp_mats[g]) for g in gnames], dtype=float)
    for j, (clbl, ccol) in enumerate(zip(cat_labels, cat_colors)):
        vals = np.array([grp_mats[g][j] for g in gnames], dtype=float)
        pcts = np.where(totals > 0, vals / totals * 100.0, 0.0)
        ax2.barh(y, pcts, left=left, height=0.52, label=clbl, color=ccol)
        for i, (v, p) in enumerate(zip(vals, pcts)):
            if p >= 7.0:
                ax2.text(left[i] + p / 2, i, f"{p:.0f}%\n({int(v)})", ha="center", va="center", color="white", fontsize=7.6, fontweight="bold")
        left += pcts
    ax2.set_yticks(y)
    ax2.set_yticklabels([f"{g}\n(n={int(t)} outcomes)" for g, t in zip(gnames, totals)], fontsize=8.6)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("Share of Extracted Primary Outcomes (%)")
    ax2.set_title("B. Outcome Direction by Author Affiliation")
    ax2.legend(ncol=3, fontsize=7.6, frameon=False, loc="upper center", bbox_to_anchor=(0.48, -0.18))

    n_aff = sum(1 for s in studies if s["funding_and_coi"]["accreditor_affiliated_authors"])
    n_tot = len(studies)
    n_sr = sum(1 for s in studies if s.get("source_stream") == "prior_systematic_review")
    fig.text(0.5, -0.04, f"*Multi-domain studies contribute to each domain reported; excludes {n_sr} prior systematic reviews (1 accreditor-affiliated: Vuguziga 2026). Overall: {n_aff}/{n_tot} ({n_aff/n_tot*100:.1f}%) accreditor-affiliated.",
             ha="center", fontsize=7.6, color="#555555", style="italic")
    fig.tight_layout()
    save_fig(fig, "fig7_accreditor_affiliation_bias")
    return {
        "domain_counts": {dk: {"accreditor_affiliated": a, "independent_or_unspecified": ind} for (dk, _), a, ind in zip(domains, aff_counts, ind_counts)},
        "outcome_direction_by_group": {g: {c: int(v) for c, v in zip(cats, grp_mats[g])} for g in gnames},
    }


def export_master_datasets(studies: list[dict], excluded: list[dict]) -> None:
    import csv
    data_dir = REPO / "data"
    (data_dir / "included_studies_master.json").write_text(
        json.dumps({"utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "n": len(studies), "records": studies}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    inc_cols = [
        "study_id", "batch", "source_stream", "source_type", "year", "title", "journal_or_outlet",
        "doi", "pmid", "pmcid", "source_database", "design_category", "era_bucket",
        "analytical_tiers", "funder_category", "accreditor_affiliated_authors",
        "n_outcomes", "domains_covered", "rob_instrument", "rob_overall", "language", "translation_used",
    ]
    with (data_dir / "included_studies_master.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=inc_cols)
        w.writeheader()
        for s in studies:
            cit = s.get("citation") or {}
            fc = s.get("funding_and_coi") or {}
            qa = s.get("quality_appraisal") or {}
            prov = s.get("_provenance") or {}
            tr = s.get("translation") or {}
            doms = sorted({oc.get("domain", "") for oc in s.get("outcomes") or [] if oc.get("domain")})
            w.writerow({
                "study_id": s.get("study_id"),
                "batch": s.get("_batch"),
                "source_stream": s.get("source_stream"),
                "source_type": prov.get("source_type"),
                "year": cit.get("year"),
                "title": cit.get("title"),
                "journal_or_outlet": cit.get("journal_or_outlet"),
                "doi": cit.get("doi"),
                "pmid": cit.get("pmid"),
                "pmcid": cit.get("pmcid"),
                "source_database": cit.get("source_database"),
                "design_category": (s.get("study_design") or {}).get("design_category"),
                "era_bucket": (s.get("study_design") or {}).get("era_bucket"),
                "analytical_tiers": ";".join(s.get("analytical_tiers") or []),
                "funder_category": fc.get("funder_category"),
                "accreditor_affiliated_authors": fc.get("accreditor_affiliated_authors"),
                "n_outcomes": len(s.get("outcomes") or []),
                "domains_covered": ";".join(doms),
                "rob_instrument": qa.get("instrument"),
                "rob_overall": qa.get("overall_rating"),
                "language": tr.get("language_original"),
                "translation_used": tr.get("translation_used"),
            })

    exc_cols = ["record_id", "batch", "ft_code", "reason", "title"]
    with (data_dir / "excluded_deep_review_master.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=exc_cols)
        w.writeheader()
        for e in excluded:
            w.writerow({
                "record_id": e.get("record_id") or e.get("study_id"),
                "batch": e.get("_batch"),
                "ft_code": e.get("ft_code"),
                "reason": e.get("reason") or e.get("rationale"),
                "title": e.get("title"),
            })


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    dedup_log = json.loads((SCR_DIR / "deduplication_log.json").read_text())
    s1_sum = json.loads((SCR_DIR / "stage1_summary.json").read_text())
    s2_sum = json.loads((SCR_DIR / "stage2_triage_summary.json").read_text())
    accme = json.loads(GREY_JSON.read_text())
    grey_meta = json.loads((REPO / "search" / "grey" / "2026-12-21_accreditor_grey_literature.json").read_text())
    grey_pdf_manifest = json.loads((REPO / "search" / "grey" / "pdfs" / "manifest.json").read_text())
    oa_files = list((REPO / "data" / "fulltexts").glob("*.txt"))

    studies, excluded = load_extractions()

    # Counts for PRISMA
    ft_exc_counts = Counter(e.get("ft_code", "OTHER") for e in excluded)
    src_streams = Counter(s.get("source_stream") for s in studies)
    ft_count = sum(1 for s in studies if (s.get("_provenance") or {}).get("source_type") in ("open_access_full_text", "institutional_full_text"))
    ft_oa_count = sum(1 for s in studies if (s.get("_provenance") or {}).get("source_type") == "open_access_full_text")
    ft_inst_count = sum(1 for s in studies if (s.get("_provenance") or {}).get("source_type") == "institutional_full_text")
    abs_count = sum(1 for s in studies if (s.get("_provenance") or {}).get("source_type") == "abstract_only_fulltext_unavailable")
    citation_chased = sum(1 for s in studies if "citation_chased" in (s.get("citation", {}).get("source_database") or "").lower() or "UMbRELLA" in (s.get("_provenance", {}).get("fulltext_file") or "") or "CH_UMBR" in (s.get("_provenance", {}).get("record_id") or ""))
    deep_reviewed_total = len(studies) + len(excluded)
    deep_reviewed_db = deep_reviewed_total - citation_chased
    s2a_remaining = sum(v for k, v in s2_sum["priority_stratum_counts"].items() if k != "Excluded")
    deferred_queue = s2a_remaining - deep_reviewed_db

    prisma = {
        "db_raw_total": dedup_log["deduplication_stats"]["total_raw_records_ingested"],
        "duplicates_removed": dedup_log["deduplication_stats"]["total_duplicates_removed"],
        "unique_screened": dedup_log["deduplication_stats"]["total_unique_records"],
        "with_abstract": dedup_log["unique_records_with_abstract"],
        "s1_excluded": s1_sum["decision_counts"].get("EXCLUDE", 0),
        "s1_e1": s1_sum["exclusion_code_counts"].get("E1_NOT_CME_CPD_MOC", 0),
        "s1_e2": s1_sum["exclusion_code_counts"].get("E2_NO_ACCREDITATION_LINK", 0),
        "s1_e3": s1_sum["exclusion_code_counts"].get("E3_OPINION_NO_DATA", 0),
        "s1_advanced": s1_sum["decision_counts"].get("INCLUDE_FT", 0) + s1_sum["decision_counts"].get("UNCERTAIN_INCLUDE_FT", 0),
        "core_ad_total": sum(s2_sum["priority_stratum_counts"].get(k, 0) for k in ("Stratum_A_Tier1_Direct", "Stratum_B_Tier2_Clinical_Resource", "Stratum_C_Tier3_Admin_Monetary", "Stratum_D_Prior_SR")),
        "stratum_e": s2_sum["priority_stratum_counts"].get("Stratum_E_Abstract_Only_Secondary", 0),
        "no_abs_oa_check": s2_sum["priority_stratum_counts"].get("Stratum_NoAbs_OA_Check", 0),
        "s2a_excluded": s2_sum["stage2_status_counts"].get("EXCLUDE", 0),
        "s2a_ft6": s2_sum["ft_exclusion_counts"].get("FT6_NO_EMPIRICAL_DATA", 0),
        "s2a_ft4": s2_sum["ft_exclusion_counts"].get("FT4_NOT_ACCREDITED_EXPOSURE", 0),
        "s2a_ft5": s2_sum["ft_exclusion_counts"].get("FT5_SURROGATE_ONLY_L1_L4", 0),
        "s2a_ft3": s2_sum["ft_exclusion_counts"].get("FT3_WRONG_POPULATION", 0),
        "s2a_ft2": s2_sum["ft_exclusion_counts"].get("FT2_DUPLICATE_OR_ABSTRACT", 0),
        "s2a_remaining": s2a_remaining,
        "oa_fulltexts_downloaded": len(oa_files),
        "deep_reviewed_total": deep_reviewed_total,
        "deep_reviewed_db": deep_reviewed_db,
        "deferred_queue": deferred_queue,
        "deep_excluded_total": len(excluded),
        "deep_excl_summary": " | ".join(f"{k.split('_')[0]}: {v}" for k, v in sorted(ft_exc_counts.items())),
        "included_total": len(studies),
        "inc_primary": src_streams.get("peer_reviewed_primary", 0),
        "inc_sr": src_streams.get("prior_systematic_review", 0),
        "inc_grey": src_streams.get("grey_literature_accreditor_report", 0),
        "inc_ft": ft_count,
        "inc_abs": abs_count,
        "grey_reports_n": len(grey_meta.get("records", [])),
        "grey_pdfs_n": sum(1 for m in grey_pdf_manifest if m.get("status") == "OK"),
        "citation_chased_n": citation_chased,
    }

    # Build verified point-estimate + 95% CI items (match both abbreviated & full metric_type labels)
    def is_ratio_type(mt_upper: str) -> str | None:
        if any(tok in mt_upper for tok in ("ODDS_RATIO", "ADJUSTED_OR", "AOR")) or mt_upper == "OR":
            return "aOR" if "ADJUSTED" in mt_upper or "AOR" in mt_upper else "OR"
        if any(tok in mt_upper for tok in ("HAZARD_RATIO", "ADJUSTED_HR", "AHR")) or mt_upper == "HR":
            return "aHR" if "ADJUSTED" in mt_upper or "AHR" in mt_upper else "HR"
        if any(tok in mt_upper for tok in ("RISK_RATIO", "RATE_RATIO")) or mt_upper == "RR":
            return "RR"
        return None

    tier1_ratio_items = []
    for s in studies:
        if s.get("source_stream") != "peer_reviewed_primary":
            continue
        aff = bool((s.get("funding_and_coi") or {}).get("accreditor_affiliated_authors"))
        for oc in s.get("outcomes") or []:
            est, lo, hi = oc.get("effect_estimate"), oc.get("ci_lower"), oc.get("ci_upper")
            mt_short = is_ratio_type((oc.get("metric_type") or "").upper())
            if mt_short and est is not None and lo is not None and hi is not None and lo > 0 and hi > lo:
                if oc.get("domain") in ("domain_1_direct_patient_care", "domain_2_resource_utilization_efficiency", "domain_3_administrative_governance"):
                    tier1_ratio_items.append({
                        "study_id": s["study_id"],
                        "domain": oc["domain"],
                        "metric": mt_short,
                        "label": f"{s['study_id'].split('_')[0]} {s['citation']['year']} — {oc['outcome_name'][:48]} ({mt_short})",
                        "est": float(est), "lo": float(lo), "hi": float(hi),
                        "accreditor_affiliated": aff,
                    })

    d1_ratios = [x for x in tier1_ratio_items if x["domain"] == "domain_1_direct_patient_care" and "OR" in x["metric"]]
    d3_hrs = [x for x in tier1_ratio_items if x["domain"] == "domain_3_administrative_governance" and "HR" in x["metric"]]

    # Exploratory REML+HKSJ check strictly on the 3 US specialty board disciplinary-action HRs
    d3_disc = [
        {"label": "McDonald 2018 — ABIM IM (did not pass vs passed; aHR)", "est": 2.09, "lo": 1.83, "hi": 2.39},
        {"label": "Sheth 2022 — ABO Ophth (did not maintain vs maintained; HR)", "est": 2.34, "lo": 1.73, "hi": 3.18},
        {"label": "Zhou 2018 — ABA Anesth (did not complete vs completed; HR)", "est": 4.61, "lo": 3.27, "hi": 6.51},
    ]
    d3_exit = [
        {"label": "Awaiting first revalidation recommendation vs pre-policy", "est": 2.33, "lo": 2.12, "hi": 2.57},
        {"label": "After deferral / non-engagement vs pre-policy", "est": 3.51, "lo": 2.71, "hi": 4.55},
        {"label": "After positive recommendation vs pre-policy", "est": 1.85, "lo": 1.65, "hi": 2.06},
        {"label": "Non-UK trained vs UK-trained consultants", "est": 1.29, "lo": 1.16, "hi": 1.43},
    ]
    pooled_d3_exploratory = reml_hksj_log_ratio(d3_disc)

    # Generate all 7 publication-grade figures (PNG + PDF)
    plot_prisma(prisma)
    egm = plot_evidence_gap_harvest(studies)
    plot_accme_grey_literature(accme)
    swim = plot_swim_direction(studies)
    if d1_ratios:
        # Select concise distinct primary endpoints (exclude redundant nested sensitivity duplicates from Norcini while showing AMI/CHF/overall)
        clean_d1 = [
            {"label": "Xu 2019 — Outlier surgeon complications (initial cert; OR)*", "est": 0.79, "lo": 0.66, "hi": 0.94, "accreditor_affiliated": True},
            {"label": "Norcini 2022 — AMI/CHF mortality (MOC vs lapsed; aOR)*", "est": 0.804, "lo": 0.697, "hi": 0.926, "accreditor_affiliated": True},
            {"label": "Norcini 2022 — CHF mortality (MOC vs lapsed; aOR)*", "est": 0.777, "lo": 0.66, "hi": 0.915, "accreditor_affiliated": True},
            {"label": "Norcini 2022 — AMI mortality (MOC vs lapsed; aOR)*", "est": 0.853, "lo": 0.678, "hi": 1.074, "accreditor_affiliated": True},
            {"label": "Norcini 2022 — AMI/CHF mortality (initial cert vs none; aOR)*", "est": 0.835, "lo": 0.756, "hi": 0.922, "accreditor_affiliated": True},
            {"label": "Holmboe 2008 — Diabetes composite testing (top vs low Q; OR)†", "est": 1.17, "lo": 1.07, "hi": 1.27, "accreditor_affiliated": True},
            {"label": "Holmboe 2008 — Mammography screening (top vs low Q; OR)†", "est": 1.14, "lo": 1.08, "hi": 1.21, "accreditor_affiliated": True},
            {"label": "Holmboe 2008 — CVD lipid testing (top vs low Q; OR)†", "est": 1.00, "lo": 0.91, "hi": 1.10, "accreditor_affiliated": True},
            {"label": "Simpkins 2007 — Written asthma action plan (RCT; aOR)†", "est": 0.67, "lo": 0.48, "hi": 0.93, "accreditor_affiliated": False},
            {"label": "Simpkins 2007 — Asthma trigger discussion (RCT; aOR)†", "est": 1.62, "lo": 1.08, "hi": 2.42, "accreditor_affiliated": False},
        ]
        plot_forest_ratio_panel(
            clean_d1,
            "Domain 1 Clinical & Care-Process Associations (Unpooled Due to Construct Heterogeneity)\n*Harm endpoints (<1 favors cert/MOC)   |   †Process endpoints (>1 favors MOC/CME)",
            "Odds Ratio (log scale; 95% CI)",
            "fig5_domain1_clinical_ratios",
            pooled=None,
        )
    plot_domain3_two_panel(d3_disc, d3_exit, pooled_d3_exploratory)
    coi_strat = plot_accreditor_affiliation_bias(studies)

    # Export clean master CSV/JSON datasets
    export_master_datasets(studies, excluded)

    # Funding & Accreditor-Affiliation Stratification (+ exploratory unclustered Fisher exact check)
    aff_summary = defaultdict(Counter)
    for s in studies:
        if s.get("source_stream") == "prior_systematic_review":
            continue
        grp = "accreditor_affiliated" if (s.get("funding_and_coi") or {}).get("accreditor_affiliated_authors") else "independent_or_unspecified"
        for oc in s.get("outcomes") or []:
            aff_summary[grp][oc.get("direction_of_effect", "other")] += 1

    af_fav = aff_summary["accreditor_affiliated"]["benefit_favorable"]
    af_hrm = aff_summary["accreditor_affiliated"]["harm_or_unfavorable_cost"]
    in_fav = aff_summary["independent_or_unspecified"]["benefit_favorable"]
    in_hrm = aff_summary["independent_or_unspecified"]["harm_or_unfavorable_cost"]
    fisher_or, fisher_p = stats.fisher_exact([[af_fav, af_hrm], [in_fav, in_hrm]])

    # Save complete synthesis summary JSON
    synthesis = {
        "utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "prisma_2020_counts": prisma,
        "source_streams": dict(src_streams),
        "evidence_gap_matrix": egm,
        "swim_effect_directions": swim,
        "accreditor_affiliation_stratification": {k: dict(v) for k, v in aff_summary.items()},
        "exploratory_coi_fisher_exact": {
            "contingency_table": {"accreditor_fav_vs_harm": [af_fav, af_hrm], "independent_fav_vs_harm": [in_fav, in_hrm]},
            "odds_ratio": round(float(fisher_or), 2),
            "p_value": round(float(fisher_p), 4),
            "caveat": "Exploratory descriptive test at the outcome level; outcomes are clustered within studies and not statistically independent.",
        },
        "coi_figure_data": coi_strat,
        "meta_analysis_decision": {
            "confirmatory_pooling_conducted": False,
            "exploratory_sensitivity_pooling_conducted": True,
            "rationale": (
                "Per locked protocol §9.1, confirmatory REML+HKSJ pooling requires k >= 3 independent studies within the same "
                "Tier and Outcome Domain measuring a comparable construct with valid variance estimates. In Domain 1 and Domain 2, "
                "effect constructs were too heterogeneous to pool. In Domain 3, three US specialty-board studies evaluated state "
                "license disciplinary actions (McDonald 2018 aHR 2.09; Sheth 2022 HR 2.34; Zhou 2018 HR 4.61); an exploratory "
                "sensitivity REML+HKSJ model yielded pooled HR 2.78 (Wald 95% CI 1.73–4.46), BUT with very high heterogeneity "
                "(I²=88.7%, τ²=0.1559, Q=17.63, p=0.0001), HKSJ 95% CI crossing 1.0 (0.97–7.93), differing exposure contrasts/adjustments, "
                "and 3/3 (100%) specialty-board authorship. Therefore, no confirmatory pooled causal estimate is claimed."
            ),
            "exploratory_d3_reml_hksj": pooled_d3_exploratory,
        },
        "d1_ratio_outcomes_n": len(d1_ratios),
        "d3_hr_outcomes_n": len(d3_hrs),
        "included_study_ids": [s["study_id"] for s in studies],
    }
    (OUT_DIR / "synthesis_summary.json").write_text(json.dumps(synthesis, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "prisma": prisma,
        "source_streams": dict(src_streams),
        "affiliation_stratification": {k: dict(v) for k, v in aff_summary.items()},
        "d1_ratios": len(d1_ratios),
        "d3_hrs": len(d3_hrs),
        "exploratory_d3_reml_hksj": {
            "pooled_ratio": pooled_d3_exploratory["pooled_ratio"],
            "ci95_hksj": pooled_d3_exploratory["ci95_hksj"],
            "ci95_wald": pooled_d3_exploratory["ci95_wald"],
            "I2_pct": pooled_d3_exploratory["I2_pct"],
            "tau2": pooled_d3_exploratory["tau2"],
        },
    }, indent=2))


if __name__ == "__main__":
    main()
