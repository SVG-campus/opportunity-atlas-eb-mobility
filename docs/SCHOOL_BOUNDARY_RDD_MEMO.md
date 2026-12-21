# School-Attendance Boundary RDD Design Memo — Mercer County NJ (Princeton vs. Trenton)

> **Item `X16` — Causal Identification Blueprint (`N02` Senior-Thesis Candidate)**

## Research Question
Across the **76 Opportunity Atlas tracts in Mercer County, NJ**, predicted adult income rank for children from p25 parents spans **`0.311` (p10) to `0.536` (p90)** — a **`+22.5` percentile-rank gap inside a single county** (compared to `16.4` in neighboring Somerset NJ and `15.7` in Middlesex NJ). How much of this sharp local divergence reflects **causal neighborhood/school effects** rather than **family sorting**?

## Proposed Boundary-Discontinuity (RDD) Design (Black 1999 *QJE*; Bayer et al. 2007 *JPE*)
- **Running variable $d_i$:** Signed perpendicular distance (meters) from Census block / parcel centroid $i$ to the nearest public school-attendance boundary (e.g., Princeton Regional vs. Lawrence/West Windsor-Plainsboro/Ewing/Trenton lines).
- **Local-linear specification:**
  $$Y_i = \alpha_b + \tau \cdot \mathbf{1}[d_i \ge 0] + f(d_i) + X_i'\gamma + \varepsilon_i, \qquad |d_i| \le h$$
  with boundary-pair fixed effects $\alpha_b$ and Cattaneo–Idrobo–Titiunik (2020) MSE-optimal bandwidth $h$.
- **Balance & Falsification Checks:** Test smoothness across $d_i = 0$ in parcel lot size, building age, baseline demographics, and housing turnover (McCrary/Cattaneo density test).
- **Data Needed at Princeton:** NJMODIV tax-parcel assessment rolls (public NJ state data), NCES EDGE school-attendance boundaries (public), and restricted Census/IRS linkages via Princeton DDSS / Opportunity Insights once IRB is active.
