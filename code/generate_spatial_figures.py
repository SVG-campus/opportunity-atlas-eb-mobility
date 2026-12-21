#!/usr/bin/env python3
"""
Generate real NJ/PA/NY (Princeton neighborhood) county choropleth map +
U.S. county EC x Upward Mobility scatter & regression figure for Repo 2
(opportunity-atlas-eb-mobility). Uses real Opportunity Atlas (72,007 tracts)
x Social Capital Atlas (3,018 matched counties) + Plotly FIPS GeoJSON.
"""
import json, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection
import matplotlib.cm as cm
import matplotlib.colors as mcolors

BASE = Path(r"C:\Users\svillalobosgonzalez1\.gemini\antigravity\scratch\econ-ra-replication-portfolio")
REPO2 = Path(r"C:\Users\svillalobosgonzalez1\.gemini\antigravity\scratch\princeton_flagship_repos\opportunity-atlas-eb-mobility")
FIG_DIR = REPO2 / "docs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
RES_DIR = REPO2 / "results"
RES_DIR.mkdir(parents=True, exist_ok=True)

# 1. Load OI tracts & aggregate to county
print("Loading OI tracts...")
oi = pd.read_csv(BASE / "data/raw/oi/tract_outcomes_simple.csv",
                 usecols=["state", "county", "tract", "kfr_pooled_pooled_p25", "kfr_pooled_pooled_p25_se",
                          "kfr_white_pooled_p25", "kfr_black_pooled_p25", "czname"])
oi = oi.dropna(subset=["kfr_pooled_pooled_p25", "kfr_pooled_pooled_p25_se"]).copy()
oi = oi[oi["kfr_pooled_pooled_p25_se"] > 0].copy()
oi["fips"] = oi["state"].astype(int).astype(str).str.zfill(2) + oi["county"].astype(int).astype(str).str.zfill(3)

# Empirical-Bayes shrinkage at tract level (Morris 1983 / Kline-Rose-Walters 2022)
se2 = oi["kfr_pooled_pooled_p25_se"].values ** 2
w_raw = 1.0 / se2
mu0 = float(np.sum(w_raw * oi["kfr_pooled_pooled_p25"].values) / np.sum(w_raw))
raw_var = float(np.var(oi["kfr_pooled_pooled_p25"].values, ddof=1))
tau2 = max(1e-8, raw_var - float(np.mean(se2)))
oi["B"] = se2 / (se2 + tau2)
oi["kfr_eb"] = (1 - oi["B"]) * oi["kfr_pooled_pooled_p25"] + oi["B"] * mu0

cty = oi.groupby("fips").agg(
    kfr=("kfr_eb", "mean"),
    kfr_raw=("kfr_pooled_pooled_p25", "mean"),
    avg_B=("B", "mean"),
    tracts=("tract", "count")
).reset_index()

# 2. Load Social Capital county atlas
sc = pd.read_csv(BASE / "data/raw/oi/social_capital_county.csv")
print("SC cols:", list(sc.columns)[:12])
fips_col = [c for c in sc.columns if "county" in c.lower()][0]
name_col = [c for c in sc.columns if "name" in c.lower()][0]
ec_col = "ec_county" if "ec_county" in sc.columns else [c for c in sc.columns if c.startswith("ec_")][0]
sc["fips"] = sc[fips_col].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(5)
merged = cty.merge(sc[["fips", name_col, ec_col, "clustering_county", "volunteering_rate_county"]], on="fips", how="inner")
merged = merged.dropna(subset=[ec_col, "kfr"]).copy()
merged["st_fips"] = merged["fips"].str[:2]
print(f"Merged counties: {len(merged):,}")

# 3. Extract Mercer County NJ (Princeton!), Somerset, Middlesex, Bucks PA, Philadelphia PA, NYC
highlights = {
    "34021": "Mercer, NJ\n(Princeton)",
    "34023": "Middlesex, NJ",
    "34035": "Somerset, NJ",
    "42101": "Philadelphia, PA",
    "36061": "New York, NY",
    "34013": "Essex, NJ\n(Newark)",
    "34029": "Ocean, NJ\n(Toms River)",
}
nj_pa_ny = merged[merged["st_fips"].isin(["34", "42", "36"])].copy()
print(f"NJ/PA/NY counties matched: {len(nj_pa_ny)}")
nj_summary = nj_pa_ny[nj_pa_ny["fips"].isin(highlights.keys())][["fips", name_col, ec_col, "kfr", "tracts"]].sort_values("kfr", ascending=False)
print(nj_summary.to_string(index=False))

# Download public US county GeoJSON (Plotly open dataset)
geojson_cache = BASE / "data/raw/oi/geojson-counties-fips.json"
if not geojson_cache.exists():
    print("Downloading county GeoJSON...")
    req = urllib.request.Request(
        "https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json",
        headers={"User-Agent": "python-urllib"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        geojson_cache.write_bytes(r.read())
geo = json.loads(geojson_cache.read_text(encoding="utf-8"))

# Build Figure 1: Dual Choropleth for NJ/PA/NY (Upward Mobility EB vs Economic Connectedness)
kfr_map = dict(zip(nj_pa_ny["fips"], nj_pa_ny["kfr"]))
ec_map = dict(zip(nj_pa_ny["fips"], nj_pa_ny[ec_col]))

def plot_region_choropleth(ax, val_map, cmap_name, vmin, vmax, title, cb_label):
    patches = []
    vals = []
    label_pts = {}
    for feat in geo["features"]:
        fid = str(feat.get("id", "")).zfill(5)
        if fid[:2] not in ("34", "42", "36"):
            continue
        if fid not in val_map:
            continue
        geom = feat["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        all_pts = []
        for poly in polys:
            ring = poly[0]
            arr = np.asarray(ring, dtype=float)
            patches.append(Polygon(arr, closed=True))
            vals.append(val_map[fid])
            all_pts.append(arr)
        if fid in ("34021", "42101", "36061"):
            cat = np.vstack(all_pts)
            label_pts[fid] = (float(cat[:,0].mean()), float(cat[:,1].mean()))
    pc = PatchCollection(patches, cmap=cmap_name, edgecolor="#ffffff", linewidth=0.35)
    pc.set_array(np.array(vals))
    pc.set_clim(vmin, vmax)
    ax.add_collection(pc)
    ax.set_xlim(-80.7, -71.5)
    ax.set_ylim(38.6, 45.2)
    ax.set_aspect(1.0 / np.cos(np.radians(41.8)))
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title(title, fontweight="bold", fontsize=10)
    cb = plt.colorbar(pc, ax=ax, fraction=0.036, pad=0.03, shrink=0.80)
    cb.set_label(cb_label, fontsize=8)
    cb.ax.tick_params(labelsize=7.5)
    # Mark Princeton / Mercer NJ, Philadelphia, Manhattan (clear of colorbar!)
    markers = {"34021": ("Princeton\n(Mercer)", (-74.66, 40.35), (0.85, -0.95)),
               "42101": ("Philadelphia", (-75.16, 39.95), (-2.15, -0.70)),
               "36061": ("NYC", (-73.97, 40.78), (0.65, 0.35))}
    for fid, (lbl, (lon, lat), (dx, dy)) in markers.items():
        ax.plot(lon, lat, marker="*", color="#111", ms=6.5, zorder=6)
        ax.annotate(lbl, xy=(lon, lat), xytext=(lon+dx, lat+dy),
                    fontsize=7.3, fontweight="bold", color="#111",
                    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#444", alpha=0.88, lw=0.6),
                    arrowprops=dict(arrowstyle="-", lw=0.7, color="#222"), zorder=7)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.4), dpi=200)
plot_region_choropleth(ax1, kfr_map, "viridis", 0.34, 0.52,
                       "A. Upward Mobility — NJ, PA & NY Counties (EB)",
                       "EB-shrunk p25 household income rank (kfr)")
plot_region_choropleth(ax2, ec_map, "plasma", 0.55, 1.15,
                       "B. Economic Connectedness — Social Capital Atlas",
                       "Cross-class friendship index (EC)")
fig.tight_layout(pad=1.2)
fig.savefig(FIG_DIR / "fig1_nj_pa_ny_choropleth.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# Build Figure 2: National 3,018-County EC x Mobility Scatter + Princeton/NJ/PA Highlight + EB Shrinkage Histogram
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.1), dpi=200)
other = merged[~merged["st_fips"].isin(["34", "42", "36"])]
ax1.scatter(other[ec_col], other["kfr"], s=np.clip(other["tracts"] * 0.28, 5, 65),
            alpha=0.22, color="#4c78a8", edgecolors="none", label=f"Other U.S. counties (n={len(other):,})")
ax1.scatter(nj_pa_ny[ec_col], nj_pa_ny["kfr"], s=np.clip(nj_pa_ny["tracts"] * 0.4, 9, 85),
            alpha=0.78, color="#d95f02", edgecolors="#fff", lw=0.35, label=f"NJ / PA / NY counties (n={len(nj_pa_ny):,})")
# OLS line
x_all = merged[ec_col].values; y_all = merged["kfr"].values
m, b = np.polyfit(x_all, y_all, 1)
r_val = float(np.corrcoef(x_all, y_all)[0, 1])
xs = np.linspace(x_all.min(), x_all.max(), 100)
ax1.plot(xs, m * xs + b, color="#111", lw=1.7, ls="--", label=f"OLS: slope=+{m:.3f} (R²={r_val**2:.3f})")
# Annotate Mercer NJ & Philadelphia
for fid, txt, off in [("34021", "Mercer NJ", (-0.18, 0.045)), ("42101", "Phila PA", (-0.18, -0.055))]:
    row = merged[merged["fips"] == fid]
    if len(row):
        rx, ry = float(row[ec_col].iloc[0]), float(row["kfr"].iloc[0])
        ax1.annotate(txt, xy=(rx, ry), xytext=(rx+off[0], ry+off[1]),
                     fontsize=7.3, fontweight="bold",
                     bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#333", lw=0.6),
                     arrowprops=dict(arrowstyle="->", lw=0.7, color="#222"))
ax1.set_title("A. Economic Connectedness vs. Mobility (3,018 Counties)", fontweight="bold", fontsize=9.8)
ax1.set_xlabel("Economic Connectedness (EC)")
ax1.set_ylabel("EB-Shrunk Mean p25 Mobility (kfr)")
ax1.legend(fontsize=7.2, loc="upper left", frameon=True)
ax1.grid(True, alpha=0.25)

# Panel B: Raw vs EB-shrunk tract distribution (variance attenuation)
bins = np.linspace(0.20, 0.65, 55)
ax2.hist(oi["kfr_pooled_pooled_p25"], bins=bins, density=True, alpha=0.38, color="#7f8c8d", label=f"Raw tracts (SD={oi['kfr_pooled_pooled_p25'].std():.3f})")
ax2.hist(oi["kfr_eb"], bins=bins, density=True, alpha=0.62, color="#1f4e79", label=f"EB-shrunk (τ={np.sqrt(tau2):.3f}, avg B={oi['B'].mean():.3f})")
ax2.axvline(mu0, color="#c0392b", ls="--", lw=1.3, label=f"Precision mean μ₀={mu0:.3f}")
ax2.set_title("B. Tract Mobility: Raw vs. EB-Shrunk (n=72,007)", fontweight="bold", fontsize=9.8)
ax2.set_xlabel("Predicted Adult Income Rank (p25 Parents)")
ax2.set_ylabel("Density")
ax2.legend(fontsize=7.4, loc="upper right", frameon=True)
ax2.grid(True, alpha=0.25)

fig.tight_layout(pad=1.6)
fig.savefig(FIG_DIR / "fig2_ec_mobility_scatter_and_eb.png", dpi=200)
plt.close(fig)

# Save regional benchmark JSON
reg_stats = {
    "n_matched_total": int(len(merged)),
    "n_nj_pa_ny": int(len(nj_pa_ny)),
    "nj_pa_ny_mean_kfr": round(float(nj_pa_ny["kfr"].mean()), 4),
    "nj_pa_ny_mean_ec": round(float(nj_pa_ny[ec_col].mean()), 4),
    "highlights": [
        {
            "fips": r["fips"],
            "name": str(r[name_col]),
            "ec": round(float(r[ec_col]), 4),
            "kfr_eb": round(float(r["kfr"]), 4),
            "tracts": int(r["tracts"]),
        }
        for _, r in nj_summary.iterrows()
    ],
}
(RES_DIR / "nj_pa_ny_regional_stats.json").write_text(json.dumps(reg_stats, indent=2), encoding="utf-8")
print("SUCCESS: Repo 2 NJ/PA/NY choropleth + scatter + regional stats generated!")
