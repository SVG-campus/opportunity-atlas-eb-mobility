# opportunity-atlas-eb-mobility

> **Harvard Opportunity Insights Flagship** | **Format:** Real Data + Empirical-Bayes Math + **Interactive Static HTML Explorer (`docs/index.html`, GitHub Pages ready)** | **Status:** **~85% Complete**

Applies **Kline–Rose–Walters (2022, *QJE*) / Morris (1983) Empirical-Bayes shrinkage** to **real Opportunity Atlas tract-level upward mobility data** (`73,278` raw / `72,007` clean U.S. Census tracts; `opportunityinsights.org/data`).

## Verified Results (Real Data, C2 Observed)
- Precision-weighted mean upward mobility (`kfr_pooled_pooled_p25`): **`0.3918`**
- Raw SD: **`0.0713`** → True between-tract signal **`τ = 0.0654`** (`τ/σ_raw = 0.917` — strong real place variance!)
- Average shrinkage weight `B = SE²/(SE² + τ²)`: **`0.1319`**
- **White − Black p25 mobility gap** (`31,000` paired tracts): **`+10.2` income percentile ranks (`0.1022`)**
- **Top Large CZs (≥150 tracts, EB-shrunk):** Salt Lake City (`0.464`), San Francisco (`0.458`), San Jose (`0.457`), **Toms River NJ (`0.456`)**, **Newark NJ (`0.455`, 1,333 tracts)**
- **Lowest Large CZs:** Memphis (`0.354`), Florence (`0.367`), Columbia (`0.369`), Greensboro (`0.371`), Greenville (`0.374`)

## Pre-Registered Go / Pivot / Kill Gate
- **GO (PASSED!):** `τ / raw_sd > 0.60` (`0.917` achieved!) and meaningful group gap across paired tracts.
- **PIVOT:** Pair with **Social Capital Atlas** (`socialcapital.org` Economic Connectedness) if you want a causal/IV mechanism thesis instead of descriptive EB mapping.

## Steps to Reach 100%
1. Enable **GitHub Pages** (`Settings → Pages → /docs`) to host the interactive explorer live!
2. Merge `socialcapital.org` Economic Connectedness + ZIP/county covariates for heterogeneity regressions.
3. Add a `geopandas` / `sf` choropleth map of NJ/PA/NY tracts (right around Princeton!).
