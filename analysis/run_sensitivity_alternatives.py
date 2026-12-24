#!/usr/bin/env python3
"""Post-lock exploratory sensitivity analyses (Amendment 3).

1. Cluster-adjusted tests for accreditor-affiliation vs outcome direction
   (non-review empirical studies, benefit_favorable vs harm_or_unfavorable_cost):
   - Reproduces unadjusted outcome-level Fisher exact test (sanity check)
   - Study-level dominant-direction Fisher exact test (ties excluded, as harm, as fav)
   - Study-level proportion-favorable Mann-Whitney U + permutation test
   - Outcome-level cluster-permutation test (20,000 permutations of study labels)
   - Outcome-level cluster-bootstrap 95% CI (20,000 study-level resamples)
   - GEE logistic regression (exchangeable working correlation, sandwich SE)
   - Cluster-robust logistic regression (Huber-White sandwich SE by study_id)
   - Leave-one-study-out (LOSO) influence diagnostics

2. Exact quasi-analytical Bayesian random-effects meta-analysis (NNHM; Röver 2020
   bayesmeta formulation) for k=3 US specialty-board disciplinary hazard ratios:
   - Marginalizes directly over log-scale tau with zero MCMC sampling error
   - Four proper heterogeneity priors: HN(0.5), HN(1.0), Half-Cauchy(0.5), Uniform(0, 2.0)
   - Prior on mu: Normal(0, 4^2) (weakly informative on log-HR scale)
   - Leave-one-study-out (k=2) sensitivity under HN(0.5) and HN(1.0)
   - Reports exact HKSJ / mKH scaling factor q_hksj alongside frequentist REML

3. Illustrative arithmetic break-even QALY threshold grounded in Sandhu 2015
   ($2,692 per physician-year) and ACCME 2024 ($3.66B/year) for discussion context.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

REPO = Path(__file__).resolve().parents[1]
MASTER_PATH = REPO / "data" / "included_studies_master.json"
SYNTH_PATH = REPO / "analysis" / "synthesis_summary.json"
OUT_JSON = REPO / "analysis" / "sensitivity_alternatives_20261224.json"

SEED = 20261224
N_BOOT = 20000
N_PERM = 20000


def haldane_or(a: float, b: float, c: float, d: float) -> float:
    if min(a, b, c, d) == 0:
        a, b, c, d = a + 0.5, b + 0.5, c + 0.5, d + 0.5
    return (a * d) / (b * c)


def run_cluster_coi_analyses(studies: list[dict], synth: dict) -> dict:
    # Build outcome-level binary dataset matching run_synthesis.py
    rows = []
    study_meta = []
    for s in studies:
        if s.get("source_stream") == "prior_systematic_review":
            continue
        aff = int(bool((s.get("funding_and_coi") or {}).get("accreditor_affiliated_authors")))
        sid = s["study_id"]
        n_fav = 0
        n_harm = 0
        for oc in s.get("outcomes") or []:
            d = oc.get("direction_of_effect")
            if d == "benefit_favorable":
                rows.append({"study_id": sid, "aff": aff, "fav": 1, "domain": oc.get("domain", "")})
                n_fav += 1
            elif d == "harm_or_unfavorable_cost":
                rows.append({"study_id": sid, "aff": aff, "fav": 0, "domain": oc.get("domain", "")})
                n_harm += 1
        if (n_fav + n_harm) > 0:
            study_meta.append({
                "study_id": sid,
                "aff": aff,
                "n_fav": n_fav,
                "n_harm": n_harm,
                "n_total": n_fav + n_harm,
                "prop_fav": n_fav / (n_fav + n_harm),
                "source_stream": s.get("source_stream"),
            })

    df = pd.DataFrame(rows)
    sdf = pd.DataFrame(study_meta).sort_values("study_id").reset_index(drop=True)

    # Sanity check: reproduce exact unadjusted 2x2 table from synthesis_summary.json
    a = int(((df["aff"] == 1) & (df["fav"] == 1)).sum())
    b = int(((df["aff"] == 1) & (df["fav"] == 0)).sum())
    c = int(((df["aff"] == 0) & (df["fav"] == 1)).sum())
    d = int(((df["aff"] == 0) & (df["fav"] == 0)).sum())
    unadj_or, unadj_p = stats.fisher_exact([[a, b], [c, d]], alternative="two-sided")

    expected = synth["exploratory_coi_fisher_exact"]["contingency_table"]
    assert [a, b] == expected["accreditor_fav_vs_harm"], f"Mismatch aff: {[a,b]} vs {expected['accreditor_fav_vs_harm']}"
    assert [c, d] == expected["independent_fav_vs_harm"], f"Mismatch ind: {[c,d]} vs {expected['independent_fav_vs_harm']}"

    # Study-level cluster stats
    n_studies = len(sdf)
    n_aff_st = int((sdf["aff"] == 1).sum())
    n_ind_st = int((sdf["aff"] == 0).sum())
    cluster_sizes = sdf["n_total"].to_numpy()

    # (a) Study-level dominant direction Fisher exact tests
    def dominant_fisher(tie_mode: str) -> dict:
        if tie_mode == "exclude":
            sub = sdf[sdf["n_fav"] != sdf["n_harm"]].copy()
            sub["dom_fav"] = (sub["n_fav"] > sub["n_harm"]).astype(int)
        elif tie_mode == "as_harm":
            sub = sdf.copy()
            sub["dom_fav"] = (sub["n_fav"] > sub["n_harm"]).astype(int)
        elif tie_mode == "as_fav":
            sub = sdf.copy()
            sub["dom_fav"] = (sub["n_fav"] >= sub["n_harm"]).astype(int)
        else:
            raise ValueError(tie_mode)
        sa = int(((sub["aff"] == 1) & (sub["dom_fav"] == 1)).sum())
        sb = int(((sub["aff"] == 1) & (sub["dom_fav"] == 0)).sum())
        sc = int(((sub["aff"] == 0) & (sub["dom_fav"] == 1)).sum())
        sd = int(((sub["aff"] == 0) & (sub["dom_fav"] == 0)).sum())
        or_val, p_val = stats.fisher_exact([[sa, sb], [sc, sd]], alternative="two-sided")
        return {
            "n_studies_included": int(len(sub)),
            "table_aff_fav_harm": [sa, sb],
            "table_ind_fav_harm": [sc, sd],
            "odds_ratio": round(float(or_val), 3) if math.isfinite(or_val) else None,
            "p_value": round(float(p_val), 4),
        }

    # (b) Study-level proportion favorable: Mann-Whitney U + exact-style Monte Carlo perm
    prop_aff = sdf.loc[sdf["aff"] == 1, "prop_fav"].to_numpy()
    prop_ind = sdf.loc[sdf["aff"] == 0, "prop_fav"].to_numpy()
    mwu_stat, mwu_p = stats.mannwhitneyu(prop_aff, prop_ind, alternative="two-sided")
    obs_mean_diff = float(prop_aff.mean() - prop_ind.mean())

    rng = np.random.default_rng(SEED)
    all_props = sdf["prop_fav"].to_numpy()
    all_favs = sdf["n_fav"].to_numpy()
    all_harms = sdf["n_harm"].to_numpy()
    aff_vec = sdf["aff"].to_numpy()
    obs_log_or = math.log(haldane_or(a, b, c, d))

    # (c) Cluster-level permutation test (shuffle aff label at study level)
    perm_abs_log_or = 0
    perm_abs_mean_diff = 0
    perm_idx = np.arange(n_studies)
    for _ in range(N_PERM):
        p_aff = rng.permutation(aff_vec)
        pa = int(all_favs[p_aff == 1].sum())
        pb = int(all_harms[p_aff == 1].sum())
        pc = int(all_favs[p_aff == 0].sum())
        pd_ = int(all_harms[p_aff == 0].sum())
        if abs(math.log(haldane_or(pa, pb, pc, pd_))) >= abs(obs_log_or) - 1e-12:
            perm_abs_log_or += 1
        p_diff = float(all_props[p_aff == 1].mean() - all_props[p_aff == 0].mean())
        if abs(p_diff) >= abs(obs_mean_diff) - 1e-12:
            perm_abs_mean_diff += 1

    # Add-1 Monte Carlo p-value correction (Phipson & Smyth 2010)
    perm_p_or = (perm_abs_log_or + 1) / (N_PERM + 1)
    perm_p_prop = (perm_abs_mean_diff + 1) / (N_PERM + 1)

    # (d) Cluster bootstrap 95% CI (resample whole studies with replacement)
    boot_log_ors = np.empty(N_BOOT, dtype=float)
    boot_mean_diffs = np.empty(N_BOOT, dtype=float)
    for i in range(N_BOOT):
        idx = rng.integers(0, n_studies, size=n_studies)
        b_aff = aff_vec[idx]
        # Guard against rare resample containing only 1 affiliation group
        while b_aff.sum() == 0 or b_aff.sum() == n_studies:
            idx = rng.integers(0, n_studies, size=n_studies)
            b_aff = aff_vec[idx]
        ba = float(all_favs[idx][b_aff == 1].sum())
        bb = float(all_harms[idx][b_aff == 1].sum())
        bc = float(all_favs[idx][b_aff == 0].sum())
        bd = float(all_harms[idx][b_aff == 0].sum())
        boot_log_ors[i] = math.log(haldane_or(ba, bb, bc, bd))
        boot_mean_diffs[i] = float(all_props[idx][b_aff == 1].mean() - all_props[idx][b_aff == 0].mean())

    boot_or_lo, boot_or_hi = np.exp(np.quantile(boot_log_ors, [0.025, 0.975]))
    boot_diff_lo, boot_diff_hi = np.quantile(boot_mean_diffs, [0.025, 0.975])
    # Two-sided bootstrap Wald check using bootstrap SE of log-OR
    boot_se_log_or = float(np.std(boot_log_ors, ddof=1))
    boot_wald_p = float(2 * (1 - stats.norm.cdf(abs(obs_log_or / boot_se_log_or))))

    # (e) GEE logistic regression (exchangeable correlation, robust sandwich SE)
    gee_model = smf.gee(
        "fav ~ aff",
        groups="study_id",
        data=df,
        family=sm.families.Binomial(),
        cov_struct=sm.cov_struct.Exchangeable(),
    )
    gee_res = gee_model.fit()
    gee_beta = float(gee_res.params["aff"])
    gee_se = float(gee_res.bse["aff"])
    gee_ci = gee_res.conf_int().loc["aff"].to_numpy()
    gee_p = float(gee_res.pvalues["aff"])
    gee_alpha = float(gee_res.cov_struct.dep_params)

    # (f) Cluster-robust logistic regression (independence working corr, sandwich SE)
    glm_cl = smf.glm("fav ~ aff", data=df, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": df["study_id"], "use_correction": True}
    )
    cl_beta = float(glm_cl.params["aff"])
    cl_se = float(glm_cl.bse["aff"])
    cl_ci = glm_cl.conf_int().loc["aff"].to_numpy()
    cl_p = float(glm_cl.pvalues["aff"])

    # (g) Leave-one-study-out (LOSO) influence on outcome-level OR
    loso = []
    for _, row in sdf.iterrows():
        sid = row["study_id"]
        sub = df[df["study_id"] != sid]
        la = int(((sub["aff"] == 1) & (sub["fav"] == 1)).sum())
        lb = int(((sub["aff"] == 1) & (sub["fav"] == 0)).sum())
        lc = int(((sub["aff"] == 0) & (sub["fav"] == 1)).sum())
        ld = int(((sub["aff"] == 0) & (sub["fav"] == 0)).sum())
        lor, lp = stats.fisher_exact([[la, lb], [lc, ld]], alternative="two-sided")
        loso.append({
            "omitted_study": sid,
            "aff": int(row["aff"]),
            "n_fav": int(row["n_fav"]),
            "n_harm": int(row["n_harm"]),
            "or_without": round(float(lor), 3),
            "p_unadj_without": round(float(lp), 4),
            "delta_or": round(float(lor - unadj_or), 3),
        })
    loso_sorted = sorted(loso, key=lambda x: abs(x["delta_or"]), reverse=True)

    # (h) Exclude non-peer-reviewed grey overview (McMahon 2025) sensitivity
    df_nogrey = df[df["study_id"] != "McMahon_2025_JCME"]
    sdf_nogrey = sdf[sdf["study_id"] != "McMahon_2025_JCME"]
    ga = int(((df_nogrey["aff"] == 1) & (df_nogrey["fav"] == 1)).sum())
    gb = int(((df_nogrey["aff"] == 1) & (df_nogrey["fav"] == 0)).sum())
    gc = int(((df_nogrey["aff"] == 0) & (df_nogrey["fav"] == 1)).sum())
    gd = int(((df_nogrey["aff"] == 0) & (df_nogrey["fav"] == 0)).sum())
    gor, gp = stats.fisher_exact([[ga, gb], [gc, gd]], alternative="two-sided")
    gee_ng = smf.gee(
        "fav ~ aff", groups="study_id", data=df_nogrey,
        family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()
    ).fit()

    return {
        "n_outcomes_binary": int(len(df)),
        "n_studies_with_fav_or_harm": n_studies,
        "n_studies_affiliated": n_aff_st,
        "n_studies_independent": n_ind_st,
        "cluster_size_summary": {
            "min": int(cluster_sizes.min()),
            "median": float(np.median(cluster_sizes)),
            "mean": round(float(cluster_sizes.mean()), 2),
            "max": int(cluster_sizes.max()),
        },
        "study_table": sdf.to_dict(orient="records"),
        "unadjusted_outcome_level_fisher": {
            "table_aff_fav_harm": [a, b],
            "table_ind_fav_harm": [c, d],
            "odds_ratio": round(float(unadj_or), 3),
            "p_value": round(float(unadj_p), 4),
        },
        "study_level_dominant_fisher": {
            "ties_excluded": dominant_fisher("exclude"),
            "ties_coded_harm": dominant_fisher("as_harm"),
            "ties_coded_fav": dominant_fisher("as_fav"),
        },
        "study_level_proportion_favorable": {
            "mean_affiliated": round(float(prop_aff.mean()), 4),
            "median_affiliated": round(float(np.median(prop_aff)), 4),
            "mean_independent": round(float(prop_ind.mean()), 4),
            "median_independent": round(float(np.median(prop_ind)), 4),
            "mean_difference": round(obs_mean_diff, 4),
            "cluster_bootstrap_95ci_diff": [round(float(boot_diff_lo), 4), round(float(boot_diff_hi), 4)],
            "mann_whitney_U": round(float(mwu_stat), 2),
            "mann_whitney_p": round(float(mwu_p), 4),
            "study_permutation_p_two_sided": round(float(perm_p_prop), 4),
        },
        "outcome_level_cluster_permutation": {
            "n_permutations": N_PERM,
            "seed": SEED,
            "two_sided_p": round(float(perm_p_or), 4),
        },
        "outcome_level_cluster_bootstrap": {
            "n_bootstraps": N_BOOT,
            "seed": SEED,
            "odds_ratio": round(float(unadj_or), 3),
            "percentile_95ci_or": [round(float(boot_or_lo), 3), round(float(boot_or_hi), 3)],
            "bootstrap_se_log_or": round(boot_se_log_or, 4),
            "bootstrap_wald_p": round(boot_wald_p, 4),
        },
        "gee_exchangeable_logistic": {
            "odds_ratio": round(math.exp(gee_beta), 3),
            "ci95_or": [round(math.exp(float(gee_ci[0])), 3), round(math.exp(float(gee_ci[1])), 3)],
            "robust_se_log_or": round(gee_se, 4),
            "p_value": round(gee_p, 4),
            "working_intracluster_corr_alpha": round(gee_alpha, 4),
            "note": "Sandwich SEs can be mildly anti-conservative with moderate cluster counts (~25 clusters).",
        },
        "cluster_robust_glm_logistic": {
            "odds_ratio": round(math.exp(cl_beta), 3),
            "ci95_or": [round(math.exp(float(cl_ci[0])), 3), round(math.exp(float(cl_ci[1])), 3)],
            "robust_se_log_or": round(cl_se, 4),
            "p_value": round(cl_p, 4),
            "note": "Independence working correlation with finite-sample corrected Huber-White cluster SEs.",
        },
        "sensitivity_excluding_mcmahon_2025_grey": {
            "n_studies": int(len(sdf_nogrey)),
            "table_aff_fav_harm": [ga, gb],
            "table_ind_fav_harm": [gc, gd],
            "unadj_or": round(float(gor), 3),
            "unadj_p": round(float(gp), 4),
            "gee_or": round(math.exp(float(gee_ng.params["aff"])), 3),
            "gee_ci95_or": [
                round(math.exp(float(gee_ng.conf_int().loc["aff"].iloc[0])), 3),
                round(math.exp(float(gee_ng.conf_int().loc["aff"].iloc[1])), 3),
            ],
            "gee_p": round(float(gee_ng.pvalues["aff"]), 4),
        },
        "leave_one_study_out_top5_influential": loso_sorted[:5],
        "leave_one_study_out_or_range": [
            round(min(x["or_without"] for x in loso), 3),
            round(max(x["or_without"] for x in loso), 3),
        ],
        "leave_one_study_out_p_range": [
            round(min(x["p_unadj_without"] for x in loso), 4),
            round(max(x["p_unadj_without"] for x in loso), 4),
        ],
    }


def bayesmeta_nnhm(yi: np.ndarray, vi: np.ndarray, prior_name: str, mu_sd: float = 4.0) -> dict:
    """Exact quasi-analytical NNHM Bayesian random-effects meta-analysis (Röver 2020).

    Integrates over tau in (0, tau_max] on a dense stretched grid with normal prior
    mu ~ N(0, mu_sd^2). Marginal likelihood p(y | tau) is exact analytically.
    """
    tau_max = 6.0 if "cauchy" in prior_name else (2.0 if "uniform" in prior_name else 4.0)
    # Dense grid concentrating resolution near 0 where posterior density varies sharply
    u = np.linspace(1e-6, 1.0, 6000)
    tau = tau_max * (u ** 1.5)
    dtau = np.gradient(tau)

    # Prior density p(tau)
    if prior_name == "half_normal_0.5":
        log_ptau = stats.halfnorm.logpdf(tau, scale=0.5)
        prior_label = "Half-Normal(0.5)"
    elif prior_name == "half_normal_1.0":
        log_ptau = stats.halfnorm.logpdf(tau, scale=1.0)
        prior_label = "Half-Normal(1.0)"
    elif prior_name == "half_cauchy_0.5":
        log_ptau = stats.halfcauchy.logpdf(tau, scale=0.5)
        prior_label = "Half-Cauchy(0.5)"
    elif prior_name == "uniform_0_2.0":
        log_ptau = np.where(tau <= 2.0, -math.log(2.0), -np.inf)
        prior_label = "Uniform(0, 2.0)"
    else:
        raise ValueError(prior_name)

    v_tot = vi[None, :] + (tau[:, None] ** 2)
    prec = 1.0 / v_tot
    S0 = np.sum(prec, axis=1)
    mu_hat = np.sum(prec * yi[None, :], axis=1) / S0

    # Exact marginal log-likelihood p(y | tau) integrating out mu ~ N(0, mu_sd^2)
    mu_var0 = mu_sd ** 2
    post_var = 1.0 / (S0 + 1.0 / mu_var0)
    post_mean = post_var * (S0 * mu_hat)
    quad_y = np.sum(prec * ((yi[None, :] - mu_hat[:, None]) ** 2), axis=1)
    log_marg = (
        -0.5 * np.sum(np.log(v_tot), axis=1)
        - 0.5 * np.log(S0 * mu_var0 + 1.0)
        - 0.5 * quad_y
        - 0.5 * (S0 * (mu_hat ** 2)) / (S0 * mu_var0 + 1.0)
    )

    log_unnorm = log_marg + log_ptau + np.log(dtau)
    log_unnorm -= np.max(log_unnorm)
    w_tau = np.exp(log_unnorm)
    w_tau /= np.sum(w_tau)

    # Tau posterior quantiles via weighted CDF
    cdf_tau = np.cumsum(w_tau)
    def q_tau(p: float) -> float:
        return float(np.interp(p, cdf_tau, tau))

    # Marginal CDF of mu (and predictive theta_new) as normal mixture over tau
    post_sd = np.sqrt(post_var)
    pred_sd = np.sqrt(post_var + tau ** 2)

    def mix_cdf(x: float, sds: np.ndarray) -> float:
        return float(np.sum(w_tau * stats.norm.cdf((x - post_mean) / sds)))

    def mix_quantile(p: float, sds: np.ndarray) -> float:
        lo, hi = -8.0, 8.0
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if mix_cdf(mid, sds) < p:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    mu_q025, mu_q50, mu_q975 = [mix_quantile(p, post_sd) for p in (0.025, 0.5, 0.975)]
    pi_q025, pi_q50, pi_q975 = [mix_quantile(p, pred_sd) for p in (0.025, 0.5, 0.975)]

    return {
        "prior": prior_label,
        "hr_median": round(math.exp(mu_q50), 3),
        "hr_95cri": [round(math.exp(mu_q025), 3), round(math.exp(mu_q975), 3)],
        "tau_median": round(q_tau(0.5), 4),
        "tau_95cri": [round(q_tau(0.025), 4), round(q_tau(0.975), 4)],
        "pr_hr_gt_1": round(1.0 - mix_cdf(0.0, post_sd), 4),
        "pr_hr_gt_1_5": round(1.0 - mix_cdf(math.log(1.5), post_sd), 4),
        "pr_hr_gt_2": round(1.0 - mix_cdf(math.log(2.0), post_sd), 4),
        "predictive_hr_95pi": [round(math.exp(pi_q025), 3), round(math.exp(pi_q975), 3)],
        "pr_new_board_hr_gt_1": round(1.0 - mix_cdf(0.0, pred_sd), 4),
    }


def run_bayesian_d3_analyses(synth: dict) -> dict:
    d3 = synth["meta_analysis_decision"]["exploratory_d3_reml_hksj"]
    studies = d3["studies"]
    yi = np.array([math.log(s["est"]) for s in studies], dtype=float)
    sei = np.array([(math.log(s["hi"]) - math.log(s["lo"])) / (2 * 1.95996398454) for s in studies], dtype=float)
    vi = sei ** 2

    # Check exact HKSJ scaling factor q_hksj
    tau2 = d3["tau2"]
    w = 1.0 / (vi + tau2)
    mu = float(np.sum(w * yi) / np.sum(w))
    df = len(yi) - 1
    q_hksj = float(np.sum(w * (yi - mu) ** 2) / df)

    priors = ["half_normal_0.5", "half_normal_1.0", "half_cauchy_0.5", "uniform_0_2.0"]
    results = [bayesmeta_nnhm(yi, vi, p) for p in priors]

    # Leave-one-study-out (k=2) under HN(0.5) and HN(1.0)
    loso = []
    for i, st in enumerate(studies):
        mask = np.ones(len(studies), dtype=bool)
        mask[i] = False
        loso.append({
            "omitted": st["label"],
            "hn_0.5": bayesmeta_nnhm(yi[mask], vi[mask], "half_normal_0.5"),
            "hn_1.0": bayesmeta_nnhm(yi[mask], vi[mask], "half_normal_1.0"),
        })

    return {
        "k": len(studies),
        "input_studies": studies,
        "mu_prior": "Normal(0, 4^2) on log-HR scale",
        "frequentist_reml_reference": {
            "pooled_hr": d3["pooled_ratio"],
            "ci95_wald": d3["ci95_wald"],
            "ci95_hksj_and_mkh": d3["ci95_hksj"],
            "q_hksj_scaling_factor": round(q_hksj, 4),
            "mkh_equals_hk": bool(q_hksj >= 1.0),
            "tau2": d3["tau2"],
            "I2_pct": d3["I2_pct"],
            "prediction_interval_95": d3["prediction_interval_95"],
        },
        "bayesian_prior_sensitivity": results,
        "leave_one_out_k2": loso,
    }


def main() -> None:
    master = json.loads(MASTER_PATH.read_text(encoding="utf-8"))["records"]
    synth = json.loads(SYNTH_PATH.read_text(encoding="utf-8"))

    coi = run_cluster_coi_analyses(master, synth)
    bayes = run_bayesian_d3_analyses(synth)

    # Arithmetic break-even threshold illustration (explicitly labeled non-empirical)
    cost_per_phys_yr = 2692.0  # Sandhu 2015 break-even (2015 USD)
    accme_2024_usd = 3.66e9    # ACCME 2024 Data Report total income (nominal USD)
    breakeven = {
        "sandhu_2015_usd_per_phys_yr": cost_per_phys_yr,
        "qalys_needed_per_phys_yr_at_50k_wtp": round(cost_per_phys_yr / 50000.0, 4),
        "qalys_needed_per_phys_yr_at_100k_wtp": round(cost_per_phys_yr / 100000.0, 4),
        "accme_2024_income_usd": accme_2024_usd,
        "qalys_equivalent_at_50k_wtp_annual": round(accme_2024_usd / 50000.0, 0),
        "qalys_equivalent_at_100k_wtp_annual": round(accme_2024_usd / 100000.0, 0),
        "note": "Illustrative arithmetic threshold only (not a cost-effectiveness evaluation or empirical finding).",
    }

    out = {
        "utc_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "amendment": "Amendment 3 (post-lock exploratory sensitivity analyses)",
        "cluster_adjusted_coi_analysis": coi,
        "bayesian_d3_disciplinary_meta_analysis": bayes,
        "illustrative_breakeven_thresholds": breakeven,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"WROTE {OUT_JSON}")

    # Print crisp audit summary
    print("\n=== 1. CLUSTER-ADJUSTED ACCREDITOR-AFFILIATION ANALYSIS ===")
    print(f"Studies with fav/harm outcomes: {coi['n_studies_with_fav_or_harm']} ({coi['n_studies_affiliated']} aff vs {coi['n_studies_independent']} ind); binary outcomes: {coi['n_outcomes_binary']}")
    print(f"Cluster size min/median/mean/max: {coi['cluster_size_summary']}")
    print(f"Unadjusted outcome Fisher: OR={coi['unadjusted_outcome_level_fisher']['odds_ratio']}, p={coi['unadjusted_outcome_level_fisher']['p_value']}")
    print(f"Study-level dominant Fisher (ties excl): {coi['study_level_dominant_fisher']['ties_excluded']}")
    print(f"Study-level dominant Fisher (ties=harm): {coi['study_level_dominant_fisher']['ties_coded_harm']}")
    print(f"Study-level dominant Fisher (ties=fav):  {coi['study_level_dominant_fisher']['ties_coded_fav']}")
    print(f"Study-level prop fav: {coi['study_level_proportion_favorable']}")
    print(f"Cluster permutation p (20k): {coi['outcome_level_cluster_permutation']['two_sided_p']}")
    print(f"Cluster bootstrap OR 95% CI (20k): {coi['outcome_level_cluster_bootstrap']['percentile_95ci_or']} (wald p={coi['outcome_level_cluster_bootstrap']['bootstrap_wald_p']})")
    print(f"GEE exchangeable: OR={coi['gee_exchangeable_logistic']['odds_ratio']} ({coi['gee_exchangeable_logistic']['ci95_or']}), p={coi['gee_exchangeable_logistic']['p_value']}, alpha={coi['gee_exchangeable_logistic']['working_intracluster_corr_alpha']}")
    print(f"Cluster-robust GLM: OR={coi['cluster_robust_glm_logistic']['odds_ratio']} ({coi['cluster_robust_glm_logistic']['ci95_or']}), p={coi['cluster_robust_glm_logistic']['p_value']}")
    print(f"Excl McMahon 2025: {coi['sensitivity_excluding_mcmahon_2025_grey']}")
    print(f"LOSO OR range: {coi['leave_one_study_out_or_range']} | p range: {coi['leave_one_study_out_p_range']}")
    for row in coi["leave_one_study_out_top5_influential"]:
        print("  LOSO:", row)

    print("\n=== 2. BAYESIAN NNHM (bayesmeta-equivalent) FOR D3 DISCIPLINARY HRs (k=3) ===")
    print(f"Frequentist q_hksj={bayes['frequentist_reml_reference']['q_hksj_scaling_factor']} (mKH==HK: {bayes['frequentist_reml_reference']['mkh_equals_hk']})")
    for r in bayes["bayesian_prior_sensitivity"]:
        print(f"  {r['prior']:16s} | HR {r['hr_median']:.3f} {r['hr_95cri']} | tau {r['tau_median']:.3f} {r['tau_95cri']} | Pr(HR>1)={r['pr_hr_gt_1']:.4f} | PI {r['predictive_hr_95pi']}")
    print("  LOSO (k=2) under HN(0.5):")
    for l in bayes["leave_one_out_k2"]:
        h = l["hn_0.5"]
        print(f"    omit {l['omitted'][:22]:22s} -> HR {h['hr_median']:.3f} {h['hr_95cri']} | tau {h['tau_median']:.3f} | PI {h['predictive_hr_95pi']}")

    print("\n=== 3. ILLUSTRATIVE BREAK-EVEN ===")
    print(breakeven)


if __name__ == "__main__":
    main()
