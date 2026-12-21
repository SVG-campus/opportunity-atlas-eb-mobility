# opportunity-atlas-eb-mobility

> **Harvard Opportunity Insights / Nobel Pillar N02 Flagship** | **Format:** Real Data + Empirical-Bayes Math + **NJ/PA/NY Choropleth** + **Live GitHub Pages Explorer (`/docs`)** + KaTeX Research Note | **Status:** **100% Complete (v1.1 + X14 / X15 / X16)**

Applies **Kline–Rose–Walters (2022, *QJE*) / Morris (1983) Empirical-Bayes shrinkage** to **real Opportunity Atlas tract data** (`72,007` clean U.S. tracts; `71,880` with incarceration outcomes) merged with the **Social Capital Atlas** (Chetty et al. 2022, *Nature*; `3,018` matched counties; `2,941` with full controls).

## Verified Results (Real Data, C2 Descriptive)
- **EB Shrinkage (`72,007` tracts):** `μ₀ = 0.3918`, raw SD `0.0713`, true signal **`τ = 0.0654`**, avg shrinkage `B = 0.1319`, White − Black p25 gap **`+10.2` ranks (`0.1022`)**.
- **v1.1 Controlled County OLS (`N = 2,941`, HC1 SEs):** Adding clustering, volunteering, `log(pop2018)`, `share_below_p50`, civic orgs, and support ratio raises **`R²: 0.5259 → 0.6056`** and *strengthens* **`z_ec_county`: `+0.0418 → +0.0477` (`SE = 0.00107, t = 44.63`)**.
- **X14 Incarceration Heterogeneity (`71,880` tracts):** `kfr` vs. `jail_p25` **`r = −0.4473`**, county `EC` vs. `jail` **`r = −0.3599`**, Black − White jail gap **`+3.35 pp`** (`27,797` paired tracts).
- **Princeton Backyard (`Mercer`, `Somerset`, `Middlesex` NJ):**
  - **Mercer NJ** (`76` tracts): `mean kfr = 0.4287`, **`p10 → p90 = 0.3109 → 0.5360 (+22.5 ranks)`**, **`mean jail = 3.36% (p90 = 7.71%)`**.
  - **Somerset NJ** (`68` tracts): `kfr = 0.4977`, spread `+16.4`, `jail = 1.19%`.
  - **Middlesex NJ** (`175` tracts): `kfr = 0.5025`, spread `+15.7`, `jail = 1.25%`.
- **X15 Large-CZ Bootstrap 95% Rank CIs (`104` CZs `≥ 150` tracts, `B = 500`):** `#1` Salt Lake City `[1,1]`, `#2` San Francisco `[2,4]`, `#3` San Jose `[2,6]`, **`#4` Toms River NJ `[2,7]`**, **`#5` Newark NJ `[3,7]`**, `#104` Memphis `[104,104]`.
- **X16 School-Boundary RDD Memo:** [`docs/SCHOOL_BOUNDARY_RDD_MEMO.md`](docs/SCHOOL_BOUNDARY_RDD_MEMO.md) (Princeton vs. Trenton/Ewing/Lawrence attendance boundaries).
- **Causal Boundary Memo:** [`docs/CAUSAL_BOUNDARY_MEMO.md`](docs/CAUSAL_BOUNDARY_MEMO.md).

## Interactive Explorer, Maps & Research Note
- **Live GitHub Pages Explorer:** Published from `/docs` (`docs/index.html`)
- **KaTeX Research Note PDF (v1.1 + X14/15/16, visually QA'd):** [`docs/opportunity_atlas_eb_research_note_KaTeX.pdf`](docs/opportunity_atlas_eb_research_note_KaTeX.pdf)
- **Figures:** `docs/figures/fig1_nj_pa_ny_choropleth.png`, `docs/figures/fig2_ec_mobility_scatter_and_eb.png`, `docs/figures/fig3_princeton_zoom_and_controls.png`
- **Receipts:** `results/nj_pa_ny_regional_stats.json`, `results/social_capital_merge_receipt.json`, `results/v11_controls_and_princeton_zoom.json`, `results/x14_x15_jail_and_eb_rank_cis.json`
