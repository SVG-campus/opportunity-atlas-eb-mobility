# Causal Boundary & Identification Memo — Opportunity Atlas × Social Capital Atlas

> **Purpose:** Keep descriptive **C2 observed associations** sharply separated from causal claims (Nobel Pillar `N02` scientific discipline).

## 1. What Our Data Establishes (C2 Descriptive Facts)
- Across `72,007` clean U.S. Census tracts, latent between-tract mobility variance is large (`τ = 0.0654`, `τ / σ_raw = 0.917`), and the paired White–Black p25 mobility gap spans `+10.2` income percentile ranks (`0.1022`).
- Across `3,018` matched counties, **Economic Connectedness (`EC`)** alone correlates at **`r = 0.722` (`R² = 0.521`)** with upward mobility and survives controls for clustering, volunteering, civic organizations, support ratio, log population, and low-income population share (see `results/v11_controls_and_princeton_zoom.json`).
- Inside Princeton's own **Mercer County, NJ** (`76` tracts), within-county p90–p10 tract mobility spread spans roughly Princeton-versus-Trenton neighborhoods — highlighting **sharp micro-geographic inequality** right outside campus.

## 2. Why This Is **NOT** Yet Causal
Even after controlling for observable county covariates, **three classic endogeneity threats** remain:
1. **Residential sorting:** High-mobility families select into counties with strong schools, lower crime, and wealthier social networks.
2. **Omitted institutional quality:** Local tax bases, school spending, zoning, and labor-market density move both `EC` and `kfr` simultaneously.
3. **Reverse causality / measurement timing:** Social Capital Atlas measures contemporary Facebook friendships (2022) while Opportunity Atlas tracks adult incomes of the 1978–1983 birth cohorts.

## 3. Credible Quasi-Experimental Designs for Thesis / PhD Extension
| Design | Source of Exogenous Variation | Landmark Reference |
| --- | --- | --- |
| **Housing-Voucher RCT (MTO / CMTO)** | Random assignment to low-poverty neighborhood counseling & vouchers | Chetty, Hendren & Katz (2016, *AER*); Bergman et al. (2024, *AER*) |
| **Sibling-Mover Exposure Design** | Age-at-move variation among children of families moving between identical origin/destination CZs | Chetty & Hendren (2018, *QJE*) |
| **Random Roommate / Peer Cohort IV** | Exogenous high-school cohort / college dorm cross-SES exposure shocks | Chetty et al. (2022, *Nature* II) |
| **Zoning / Border Discontinuity (RDD)** | School-attendance boundary discontinuities separating adjacent tracts inside Mercer/Somerset/Middlesex NJ | Black (1999, *QJE*); Bayer et al. (2007, *JPE*) |

*Bottom line for RA interviews:* Framing `EC → mobility` as a **strong stylized fact motivating causal housing/school-boundary designs** is exactly how top-5 empirical economists evaluate Opportunity Insights projects.
