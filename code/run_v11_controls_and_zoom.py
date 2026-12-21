#!/usr/bin/env python3
"""
Repo 2 v1.1 Upgrades (U09 + U10):
  - Checks ALL covariates already present in Opportunity Atlas + Social Capital Atlas
    (e.g., pop, num_below_p50, ec, clustering, volunteering, white-black tract counts,
    parental income / racial subgroup mobility) and runs controlled OLS regressions.
  - Builds Figure 3: Princeton Backyard Tract-Level Zoom (Mercer [Princeton+Trenton],
    Somerset, and Middlesex Counties NJ — real Opportunity Atlas tracts!).
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(r"C:\Users\svillalobosgonzalez1\.gemini\antigravity\scratch\econ-ra-replication-portfolio")
REPO2 = Path(r"C:\Users\svillalobosgonzalez1\.gemini\antigravity\scratch\princeton_flagship_repos\opportunity-atlas-eb-mobility")
FIG_DIR = REPO2 / "docs" / "figures"
RES_DIR = REPO2 / "results"

oi = pd.read_csv(BASE / "data/raw/oi/tract_outcomes_simple.csv")
sc = pd.read_csv(BASE / "data/raw/oi/social_capital_county.csv")
print("OI cols:", list(oi.columns)[:25], "... total:", len(oi.columns))
print("SC cols:", list(sc.columns))

oi = oi.dropna(subset=["kfr_pooled_pooled_p25", "kfr_pooled_pooled_p25_se"]).copy()
oi = oi[oi["kfr_pooled_pooled_p25_se"] > 0].copy()
oi["fips"] = oi["state"].astype(int).astype(str).str.zfill(2) + oi["county"].astype(int).astype(str).str.zfill(3)

# County-level OI aggregates + real demographic/pop covariates from SC
sc["fips"] = sc["county"].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(5)
cty = oi.groupby("fips").agg(
    kfr=("kfr_pooled_pooled_p25", "mean"),
    kfr_w=("kfr_white_pooled_p25", "mean"),
    kfr_b=("kfr_black_pooled_p25", "mean"),
    kfr_p75=("kfr_pooled_pooled_p75", "mean") if "kfr_pooled_pooled_p75" in oi.columns else ("kfr_pooled_pooled_p25", "mean"),
    tracts=("tract", "count"),
).reset_index()

m = cty.merge(sc, on="fips", how="inner")
m = m.dropna(subset=["kfr", "ec_county", "clustering_county", "volunteering_rate_county", "pop2018", "num_below_p50"]).copy()
m["log_pop"] = np.log(np.maximum(1.0, m["pop2018"]))
m["share_below_p50"] = np.clip(m["num_below_p50"] / np.maximum(1.0, m["pop2018"]), 0, 1)
# Standardize predictors for apples-to-apples beta comparison
for col in ["ec_county", "clustering_county", "volunteering_rate_county", "civic_organizations_county", "support_ratio_county", "log_pop", "share_below_p50"]:
    if col in m.columns:
        s = m[col].std()
        m[f"z_{col}"] = (m[col] - m[col].mean()) / (s if s > 0 else 1.0)

cols_full = ["z_ec_county", "z_clustering_county", "z_volunteering_rate_county", "z_log_pop", "z_share_below_p50"]
if "z_civic_organizations_county" in m.columns and m["z_civic_organizations_county"].notna().all():
    cols_full.append("z_civic_organizations_county")
if "z_support_ratio_county" in m.columns and m["z_support_ratio_county"].notna().all():
    cols_full.append("z_support_ratio_county")

reg_biv = sm.OLS(m["kfr"], sm.add_constant(m[["z_ec_county"]])).fit(cov_type="HC1")
reg_full = sm.OLS(m["kfr"], sm.add_constant(m[cols_full])).fit(cov_type="HC1")

# Princeton Neighborhood Tract-Level Zoom: Mercer (34021), Somerset (34035), Middlesex (34023)
p_tracts = oi[oi["fips"].isin(["34021", "34035", "34023"])].copy()
p_tracts["county_lbl"] = p_tracts["fips"].map({
    "34021": "Mercer NJ (Princeton + Trenton)",
    "34035": "Somerset NJ (North)",
    "34023": "Middlesex NJ (East / Plainsboro)"
})
# Check White-Black paired gap inside Mercer vs Somerset vs Middlesex
gap_stats = {}
for fip, lbl in [("34021", "Mercer_NJ"), ("34035", "Somerset_NJ"), ("34023", "Middlesex_NJ")]:
    d = p_tracts[p_tracts["fips"] == fip]
    paired = d.dropna(subset=["kfr_white_pooled_p25", "kfr_black_pooled_p25"])
    gap_stats[lbl] = {
        "n_tracts": int(len(d)),
        "mean_kfr_p25": round(float(d["kfr_pooled_pooled_p25"].mean()), 4),
        "p10_tract": round(float(d["kfr_pooled_pooled_p25"].quantile(0.10)), 4),
        "p90_tract": round(float(d["kfr_pooled_pooled_p25"].quantile(0.90)), 4),
        "iqr_tract": round(float(d["kfr_pooled_pooled_p25"].quantile(0.75) - d["kfr_pooled_pooled_p25"].quantile(0.25)), 4),
        "within_county_p90_minus_p10": round(float(d["kfr_pooled_pooled_p25"].quantile(0.90) - d["kfr_pooled_pooled_p25"].quantile(0.10)), 4),
        "white_minus_black_gap": round(float((paired["kfr_white_pooled_p25"] - paired["kfr_black_pooled_p25"]).mean()), 4) if len(paired) else None,
        "paired_wb_tracts": int(len(paired)),
    }

# Figure 3: Princeton Backyard Tract-Level Distribution + Standardized Controlled OLS Coefficients
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=200)
order = [("34021", "Mercer NJ\n(Princeton+Trenton)", "#c0392b"),
         ("34035", "Somerset NJ\n(North)", "#1f4e79"),
         ("34023", "Middlesex NJ\n(East)", "#2e8b57")]
bins = np.linspace(0.22, 0.72, 26)
for fip, lbl, col in order:
    vals = p_tracts[p_tracts["fips"] == fip]["kfr_pooled_pooled_p25"].values
    ax1.hist(vals, bins=bins, density=True, alpha=0.45, color=col, edgecolor=col, lw=0.9, label=f"{lbl} (n={len(vals)})")
    ax1.axvline(float(np.mean(vals)), color=col, ls="--", lw=1.4)
ax1.set_title("A. Tract-Level Mobility: Princeton's 3 Adjacent Counties", fontweight="bold", fontsize=9.4)
ax1.set_xlabel("Tract Upward Mobility (kfr_pooled_pooled_p25)")
ax1.set_ylabel("Density")
ax1.legend(fontsize=7.1, loc="upper right", frameon=True); ax1.grid(True, alpha=0.25)

# Panel B: Standardized beta coefficients (Full controlled OLS vs Bivariate EC)
nice = {
    "z_ec_county": "Economic\nConnectedness",
    "z_clustering_county": "Clustering",
    "z_volunteering_rate_county": "Volunteering",
    "z_log_pop": "Log Pop (2018)",
    "z_share_below_p50": "Low-Income Share",
    "z_civic_organizations_county": "Civic Orgs",
    "z_support_ratio_county": "Support Ratio",
}
coef_labels = [nice.get(c, c) for c in cols_full]
coef_vals = [float(reg_full.params[c]) for c in cols_full]
coef_ses = [1.96 * float(reg_full.bse[c]) for c in cols_full]
y_pos = np.arange(len(cols_full))[::-1]
cols_bar = ["#1f4e79" if v >= 0 else "#c0392b" for v in coef_vals]
ax2.barh(y_pos, coef_vals, color=cols_bar, alpha=0.86, height=0.6)
ax2.errorbar(coef_vals, y_pos, xerr=coef_ses, fmt="none", ecolor="#111", capsize=2.8, lw=1.1)
ax2.axvline(0, color="#111", lw=0.9)
ax2.set_yticks(y_pos); ax2.set_yticklabels(coef_labels, fontsize=7.9)
ax2.set_xlabel("Std. Effect on County kfr (Δ rank per 1-SD, 95% HC1 CI)")
ax2.set_title(f"B. Controlled County OLS (N={len(m):,}, R²={reg_full.rsquared:.3f})", fontweight="bold", fontsize=9.5)
ax2.grid(True, axis="x", alpha=0.25)
fig.tight_layout(pad=1.6)
fig.savefig(FIG_DIR / "fig3_princeton_zoom_and_controls.png", dpi=200)
plt.close(fig)

out = {
    "n_counties_controlled": int(len(m)),
    "bivariate_z_ec_coef": round(float(reg_biv.params["z_ec_county"]), 5),
    "bivariate_r2": round(float(reg_biv.rsquared), 4),
    "controlled_r2": round(float(reg_full.rsquared), 4),
    "controlled_params": {k: {"coef": round(float(reg_full.params[k]), 5), "se_hc1": round(float(reg_full.bse[k]), 5), "t": round(float(reg_full.tvalues[k]), 2)} for k in cols_full},
    "princeton_adjacent_counties_tracts": gap_stats,
}
(RES_DIR / "v11_controls_and_princeton_zoom.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
print("SUCCESS: Repo 2 v1.1 upgrades complete!")
