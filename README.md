# opportunity-atlas-eb-mobility

> **Harvard Opportunity Insights / Nobel Pillar N02 Flagship** | **Format:** Real Data + Empirical-Bayes Math + **NJ/PA/NY Spatial Choropleth** + **Live GitHub Pages Explorer (`/docs`)** + KaTeX Research Note | **Status:** **100% Complete (v1.0)**

Applies **Kline–Rose–Walters (2022, *QJE*) / Morris (1983) Empirical-Bayes shrinkage** to **real Opportunity Atlas tract-level upward mobility data** (`73,278` raw / `72,007` clean U.S. Census tracts) merged with the **Social Capital Atlas** (Chetty et al. 2022, *Nature*) across **`3,018` matched U.S. counties**.

## Verified Results (Real Data, C2 Observed)
- Precision-weighted mean upward mobility (`kfr_pooled_pooled_p25`): **`0.3918`**
- Raw SD: **`0.0713`** → True between-tract signal **`τ = 0.0654`** (`τ / σ_raw = 0.917`, avg shrinkage `B = 0.1319`)
- **White − Black p25 mobility gap** (`31,000` paired tracts): **`+10.2` income percentile ranks (`0.1022`)**
- **Social Capital Merge (`3,018` counties):**
  - Economic Connectedness (`EC`) vs. mobility: **`r = 0.7220`**, **`R² = 0.5213`**, bivariate HC1 slope **`+0.2519` (`SE=0.0048, t=52.25`)** on raw county `kfr` (`+0.206` on unweighted EB-shrunk county means).
  - Multivariate (`EC + clustering + volunteering`): **`R² = 0.5483`**.
- **Princeton Backyard (`150` NJ/PA/NY counties):** Mercer County NJ (`EC = 0.567, kfr_eb = 0.415`) vs. neighboring Somerset NJ (`EC = 1.005, kfr_eb = 0.465`) and Middlesex NJ (`EC = 0.853, kfr_eb = 0.477`), Philadelphia PA (`EC = 0.721, kfr_eb = 0.380`), New York NY (`EC = 0.827, kfr_eb = 0.413`).

## Interactive Explorer, Maps & Research Note
- **Live GitHub Pages Explorer:** Published from `/docs` (`docs/index.html`)
- **NJ/PA/NY Choropleth Map:** `docs/figures/fig1_nj_pa_ny_choropleth.png`
- **National EC × Mobility Scatter & EB Density:** `docs/figures/fig2_ec_mobility_scatter_and_eb.png`
- **KaTeX Research Note PDF:** [`docs/opportunity_atlas_eb_research_note_KaTeX.pdf`](docs/opportunity_atlas_eb_research_note_KaTeX.pdf)
- **Code:** `code/generate_spatial_figures.py` | **Data receipt:** `results/nj_pa_ny_regional_stats.json`, `results/social_capital_merge_receipt.json`

*Causal boundary:* Social Capital Atlas estimates are descriptive C2 associations, not causal treatment effects.
