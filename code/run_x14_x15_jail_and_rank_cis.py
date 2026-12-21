#!/usr/bin/env python3
"""
X14 + X15: Opportunity Atlas Incarceration (jail_pooled_pooled_p25) Heterogeneity
& Kline-Rose-Walters (2022 QJE) Bootstrap Confidence Intervals for EB-Shrunk Large-CZ Ranks.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(r"C:\Users\svillalobosgonzalez1\.gemini\antigravity\scratch\econ-ra-replication-portfolio")
REPO2 = Path(r"C:\Users\svillalobosgonzalez1\.gemini\antigravity\scratch\princeton_flagship_repos\opportunity-atlas-eb-mobility")

oi = pd.read_csv(BASE / "data/raw/oi/tract_outcomes_simple.csv",
                 usecols=["state", "county", "tract", "cz", "czname",
                          "kfr_pooled_pooled_p25", "kfr_pooled_pooled_p25_se",
                          "jail_pooled_pooled_p25", "jail_pooled_pooled_p25_se",
                          "jail_white_pooled_p25", "jail_black_pooled_p25",
                          "kfr_white_pooled_p25", "kfr_black_pooled_p25"])
sc = pd.read_csv(BASE / "data/raw/oi/social_capital_county.csv", usecols=["county", "ec_county"])
sc["fips"] = sc["county"].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(5)

# X14: Incarceration (jail_pooled_pooled_p25) x Upward Mobility x EC
j = oi.dropna(subset=["kfr_pooled_pooled_p25", "jail_pooled_pooled_p25"]).copy()
j["fips"] = j["state"].astype(int).astype(str).str.zfill(2) + j["county"].astype(int).astype(str).str.zfill(3)
jb = j.dropna(subset=["jail_white_pooled_p25", "jail_black_pooled_p25"])
r_kfr_jail = float(np.corrcoef(j["kfr_pooled_pooled_p25"], j["jail_pooled_pooled_p25"])[0, 1])

# County-level EC vs jail rate
cj = j.groupby("fips").agg(kfr=("kfr_pooled_pooled_p25", "mean"), jail=("jail_pooled_pooled_p25", "mean")).reset_index().merge(sc[["fips", "ec_county"]], on="fips").dropna()
r_ec_jail = float(np.corrcoef(cj["ec_county"], cj["jail"])[0, 1])

# Princeton neighborhood Mercer vs Somerset vs Middlesex jail rates
pj = {}
for fip, lbl in [("34021", "Mercer_NJ"), ("34035", "Somerset_NJ"), ("34023", "Middlesex_NJ")]:
    d = j[j["fips"] == fip]
    pj[lbl] = {
        "n_tracts": int(len(d)),
        "mean_jail_p25": round(float(d["jail_pooled_pooled_p25"].mean()), 4),
        "p90_jail_tract": round(float(d["jail_pooled_pooled_p25"].quantile(0.90)), 4),
    }

# X15: Kline-Rose-Walters parametric bootstrap 95% CIs for EB-shrunk large-CZ ranks (>=150 tracts)
clean = oi.dropna(subset=["kfr_pooled_pooled_p25", "kfr_pooled_pooled_p25_se", "czname"]).copy()
clean = clean[clean["kfr_pooled_pooled_p25_se"] > 0].copy()
se2 = clean["kfr_pooled_pooled_p25_se"].values ** 2
w = 1.0 / se2
mu0 = float(np.sum(w * clean["kfr_pooled_pooled_p25"].values) / np.sum(w))
tau2 = max(1e-8, float(np.var(clean["kfr_pooled_pooled_p25"].values, ddof=1) - np.mean(se2)))
clean["B"] = se2 / (se2 + tau2)
clean["kfr_eb"] = (1 - clean["B"]) * clean["kfr_pooled_pooled_p25"] + clean["B"] * mu0
# Posterior variance of tract EB estimate: (1 - B) * SE^2
clean["post_var"] = (1 - clean["B"]) * se2

cz = clean.groupby("czname").agg(
    tracts=("tract", "count"),
    mean_eb=("kfr_eb", "mean"),
    sum_post_var=("post_var", "sum"),
).reset_index()
cz = cz[cz["tracts"] >= 150].copy()
cz["se_eb_mean"] = np.sqrt(cz["sum_post_var"]) / cz["tracts"]

# Parametric posterior draw (B=500) to get 95% rank intervals across all large CZs!
rng = np.random.default_rng(42)
draws = cz["mean_eb"].values[:, None] + cz["se_eb_mean"].values[:, None] * rng.standard_normal((len(cz), 500))
# Rank 1 = highest mobility
ranks = np.argsort(np.argsort(-draws, axis=0), axis=0) + 1
cz["point_rank"] = np.argsort(np.argsort(-cz["mean_eb"].values)) + 1
cz["rank_ci_lo"] = np.percentile(ranks, 2.5, axis=1).round(0).astype(int)
cz["rank_ci_hi"] = np.percentile(ranks, 97.5, axis=1).round(0).astype(int)
cz_top = cz.sort_values("point_rank").head(12)
cz_bot = cz.sort_values("point_rank").tail(5)

out = {
    "x14_incarceration_heterogeneity": {
        "n_tracts": int(len(j)),
        "tract_corr_kfr_vs_jail_p25": round(r_kfr_jail, 4),
        "county_corr_ec_vs_jail_p25": round(r_ec_jail, 4),
        "mean_jail_p25_pooled": round(float(j["jail_pooled_pooled_p25"].mean()), 4),
        "black_minus_white_jail_gap_pp": round(float((jb["jail_black_pooled_p25"] - jb["jail_white_pooled_p25"]).mean() * 100), 2),
        "paired_wb_jail_tracts": int(len(jb)),
        "princeton_adjacent_counties": pj,
    },
    "x15_large_cz_eb_rank_cis_B500": {
        "n_large_czs_ge150_tracts": int(len(cz)),
        "top_12": [
            {"cz": r["czname"], "tracts": int(r["tracts"]), "mean_eb": round(float(r["mean_eb"]), 4),
             "rank": int(r["point_rank"]), "rank_95ci": [int(r["rank_ci_lo"]), int(r["rank_ci_hi"])]}
            for _, r in cz_top.iterrows()
        ],
        "bottom_5": [
            {"cz": r["czname"], "tracts": int(r["tracts"]), "mean_eb": round(float(r["mean_eb"]), 4),
             "rank": int(r["point_rank"]), "rank_95ci": [int(r["rank_ci_lo"]), int(r["rank_ci_hi"])]}
            for _, r in cz_bot.iterrows()
        ],
    },
}
(REPO2 / "results" / "x14_x15_jail_and_eb_rank_cis.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
