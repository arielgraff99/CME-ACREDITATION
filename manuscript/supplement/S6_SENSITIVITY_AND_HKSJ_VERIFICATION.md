# Supplement S6: Reproducible Statistical Verification — Exploratory Disciplinary HR Pooling & Cluster-Adjusted COI Sensitivity Suite

## 1. Exact Mathematical Verification of the Exploratory `k = 3` US Disciplinary HR Model

Per the locked protocol, confirmatory meta-analysis was **withheld** because the three US specialty-board disciplinary cohorts (`McDonald 2018` aHR `2.09 [1.83–2.39]`, `Sheth 2023` HR `2.34 [1.73–3.18]`, `Zhou 2018` aHR `4.61 [3.27–6.51]`) exhibited `I² = 88.7%`, heterogeneous exposure definitions and covariate adjustments, and `3/3 (100%)` board authorship. All equations are reproduced explicitly below from `analysis/run_synthesis.py` and `analysis/run_sensitivity_alternatives.py`:

- **Inputs (log scale):** $y = [0.7372,\; 0.8502,\; 1.5282]$; $\text{SE} = [0.0681,\; 0.1553,\; 0.1757]$; $v_i = \text{SE}_i^2 = [0.00464,\; 0.02411,\; 0.03087]$.
- **Fixed-effect Cochran's $Q$ (heterogeneity test only):** $Q_{\text{FE}} = \sum w_i (y_i - \hat{\mu}_{\text{FE}})^2 = 17.6345$ ($df = 2$, $p = 0.0001$, $I^2 = 88.7\%$).
- **REML between-study variance:** $\hat{\tau}^2_{\text{REML}} = 0.1559$ ($\hat{\tau} = 0.3948$).
- **Random-effects weights:** $w_i^* = 1/(v_i + \hat{\tau}^2) = [6.229,\; 5.555,\; 5.354]$; $\hat{\mu}_{\text{RE}} = 1.0209$ ($\text{HR} = 2.776$); $\text{SE}_{\text{RE}} = 1/\sqrt{\sum w_i^*} = 0.2416$ (Wald 95% CI `1.73 to 4.46`).
- **Exact Hartung–Knapp–Sidik–Jonkman (HKSJ) scaling factor $q_{\text{HKSJ}}$:** Computed with **random-effects weights** $w_i^*$ (NOT fixed-effect $Q_{\text{FE}}$):
  $$q_{\text{HKSJ}} = \frac{1}{k - 1} \sum_{i=1}^{k} w_i^* (y_i - \hat{\mu}_{\text{RE}})^2 = \mathbf{1.0208}$$
  Because $q_{\text{HKSJ}} = 1.0208 > 1$, modified Knapp–Hartung truncation ($\max(1, q)$) leaves $q$ unchanged. Therefore $\text{SE}_{\text{HKSJ}} = \sqrt{1.0208} \times 0.2416 = 0.2441$. With $t_{0.975,\; df = k-1 = 2} = 4.3027$:
  $$\text{HKSJ 95\% CI} = \exp(1.0209 \pm 4.3027 \times 0.2441) = \mathbf{0.971\;\text{to}\;7.933}$$
  *(Verification note: Substituting fixed-effect $Q_{\text{FE}} = 17.63$ into $Q_{\text{FE}}/(k-1) = 8.82$ mixes fixed-effect and random-effects weights and yields `0.13 to 60.9`, which is not the HKSJ estimator; both intervals cross 1.0.)*
- **Frequentist 95% Prediction Interval sensitivity to degrees of freedom ($k = 3$):**
  - **Higgins 2009 / IntHout 2016 standard ($df = k - 2 = 1$, $t_{1} = 12.706$):** `0.008 to 1,011.6` (reflecting extreme $df = 1$ instability at $k = 3$).
  - **Alternative $df = k - 1 = 2$ ($t_{2} = 4.303$):** `0.38 to 20.34`.

### Exact Quasi-Analytical Bayesian NNHM Sensitivity (`bayesmeta` formulation; $\mu \sim N(0, 4^2)$)

| Heterogeneity Prior on $\tau$ | Posterior Median HR | 95% Credible Interval | Posterior Median $\tau$ | 95% Predictive Interval (New Board) |
| :--- | :---: | :---: | :---: | :---: |
| `Half-Normal(0.5)` | 2.73 | 1.48 to 5.20 | 0.423 | **0.80 to 9.55** |
| `Half-Cauchy(0.5)` | 2.73 | 1.26 to 5.96 | 0.444 | **0.58 to 12.88** |
| `Half-Normal(1.0)` | 2.74 | 1.12 to 6.68 | 0.539 | **0.46 to 16.32** |
| `Uniform(0, 2.0)` | 2.74 | 0.91 to 8.06 | 0.645 | **0.30 to 24.34** |

- **Leave-one-study-out (`k = 2`, Half-Normal(0.5)):** Omitting `Zhou 2018` halves $\tau$ (`0.423 → 0.180`), yielding HR `2.16` (95% CrI `1.28 to 3.73`; 95% predictive interval `0.88 to 5.42`, still crossing `1.0`).

## 2. Reconciled Cluster-Adjusted COI Sensitivity Suite (`29` Study Clusters, `83` Binary Outcomes, Exchangeable $\alpha = 0.859$)

Per **Amendment #4**, the **study-level proportion-favourable permutation test** is pre-specified as the **single primary** cluster-aware test because each study receives equal weight rather than letting multi-endpoint studies dominate; the **outcome-weighted cluster permutation** (`p = 0.125`) is reported explicitly as a **conservative secondary test**.

| Analysis Specification | Role | Effect Estimate | 95% CI | Two-Sided *p*-value |
| :--- | :--- | :--- | :--- | :---: |
| Study-level mean proportion favourable (affiliated vs independent) | **Primary (study-level)** | **70.2% vs 32.9%** (+37.4 pp) | +5.0 to +68.0 pp (bootstrap) | **0.035** (perm) / **0.034** (Mann–Whitney) |
| Exchangeable GEE logistic regression (working $\alpha = 0.859$) | Secondary (regression check) | **OR 4.68** | 1.11 to 19.83 | **0.036** |
| Outcome-level cluster permutation (20,000 draws, outcome-weighted) | Secondary (conservative) | OR 3.95 | — | **0.125** |
| Outcome-level cluster bootstrap (20,000 draws, outcome-weighted) | Secondary (conservative) | OR 3.95 | 0.78 to 36.64 | **0.158** |
| Cluster-robust GLM logistic regression (sandwich SE) | Secondary (conservative) | OR 3.96 | 0.72 to 21.70 | **0.114** |
| Study-level dominant-direction Fisher exact (ties excluded, $n=28$) | Secondary (binary collapse) | OR 4.50 | — | **0.128** (`0.066` ties=fav; `0.143` ties=harm) |
| Unadjusted outcome-level Fisher exact (ignores clustering) | Exploratory baseline only | OR 3.95 | — | **0.0063** |

- **Leave-one-study-out range (unadjusted OR):** `2.73` (*p* = `0.056`, omitting `Norcini 2022`) to `6.69` (*p* < `0.001`, omitting `Sapir 2015`).
- **Excluding grey overview (`McMahon 2025`):** Leaves all binary favourable/harm estimates unchanged.