# Football Player Performance Analytics — Europe's Top 5 Leagues (2025–2026)

**Course:** CSE431A — Data Analytics (B.Tech. Mechanical, Automotive & Robotics Engineering)  
**Institution:** M. S. Ramaiah University of Applied Sciences (RUAS), Bengaluru  
**Course Leader:** Mrs. Shaista Tarannum  
**Team Members:** Mohammed Zeeshan K S (`23ETME005011`), Athul Krishna (`23ETME005003`), Amogha B R (`23ETME005001`), Harshith M (`23ETME005007`), Harry (`23ETAE013004`)

---

## Live Interactive Dashboard — PITCH//INTEL

The interactive tactical scouting & model-audit studio is deployed live via GitHub Pages:

> **Live Dashboard:** https://muhammedzee.github.io/football-performance-analytics/     
&    
> **Live GitDiagram:** https://gitdiagram.com/MuhammedZee/football-performance-analytics        
> **Live Research Paper Link:**  https://doi.org/10.5281/zenodo.25318697        
> **Local Preview:** Open [`dashboard/index.html`](dashboard/index.html) directly in any browser (fully self-contained—works offline).

**Dashboard Highlights:**
- **01 · Executive Briefing:** Architectural telemetry strip (`0.871` CV R², `0.097` Test RMSE, `67.8%` xG+xAG weight), an **Interactive SVG Tactical Football Pitch** plotting all 4 K-Means++ archetypes in their pitch zones (click any zone to inspect centroids and jump straight to scouting), switchable Ridge Weights / Positional Profile studio, 5-stage data funnel (`2,853 → 2,349`), and clickable **Buy-Low / Clinical / U21 Gems** spotlight.
- **02 · Scouting Lab & Head-to-Head Dossier:** Interactive 2,349-player scatter (`Actual vs. Pred`, `Value Residual`, `xG vs. PrgP`), **FBref-style positional percentile bars** (1–99th pct), and a **Head-to-Head Comparator** overlaying any second player directly onto the 6-axis Radar chart.
- **03 · Model Audit & Stress Lab:** Ablation benchmark strip (Mean Baseline vs. OLS vs. Ridge `α = 15`), 5-Fold CV stability, Ridge `α` sweep (`0–100`), cohort sensitivity matrix, and Tukey IQR / 3σ outlier diagnostics.
- **04 · What-If Scouting Engine + Live Nearest Twins:** Real-time Ridge Regression sliders with tactical presets, an **animated SVG semicircular telemetry gauge**, and live **Nearest Real-World Twins** (standardized Euclidean search across all 2,349 players).
- **05 · Shortlists, `⌘K` Quick Scout & Theme Toggle:** Sortable table with inline residual divergence bars, strategy presets (*Buy-Low Gems*, *U21 Wonderkids*, *IQR Outliers*), CSV export, global **`⌘K` / `Ctrl+K` Command Palette**, and **Floodlight Obsidian / Matchday Broadsheet** light-dark themes.

---

## Project Overview

This repository contains the complete **CSE431A Data Analytics** assignment and applied team project:

- **Part A — Conceptual Analysis (`docs/`):** Role of Data Analytics in Business Intelligence (BI) and Knowledge Discovery (KDD), the six-stage Data Analytics Life Cycle, and a structured comparison of Classification vs. Regression in **Smart Manufacturing & Automotive Predictive Maintenance**.
- **Part B — Applied Case Study (`src/`, `data/`, `dashboard/`, `figures/`, `docs/`):** An end-to-end Python analytics pipeline predicting repeatable outfield **Goals + Assists per 90 (`G+A/90`)** across Europe's Top 5 football leagues (Premier League, La Liga, Bundesliga, Serie A, Ligue 1) using **L2-Regularized Ridge Regression (`α = 15`)** and segmenting players into four tactical scouting archetypes via **K-Means Clustering (`k = 4`)**.

---

## Repository Structure

```text
football-performance-analytics/
├── README.md                                  # Project documentation & setup guide
├── requirements.txt                           # Python dependencies (numpy, pandas, scipy, matplotlib)
├── index.html                                 # GitHub Pages root redirect to dashboard/index.html
├── src/
│   ├── generate_dataset.py                    # Reproducible Top-5 Leagues dataset generator (2,853 rows)
│   ├── pipeline.py                            # 4-module pipeline: Cleaner, Ridge Engine, CV Auditor, K-Means
│   ├── build_dashboard.py                     # Builds standalone interactive HTML dashboard
│   └── run_all.py                             # Single entry-point to reproduce all outputs
├── data/
│   ├── README.md                              # Data dictionary & cleaning audit
│   ├── raw_top5_leagues_2025_2026.csv         # 2,853 raw player-season records (19 core attributes)
│   └── clean_outfield_players_2025_2026.csv   # 2,349 cleaned players + Ridge predictions, residuals & clusters
├── dashboard/
│   ├── index.html                             # Interactive scouting & model-audit dashboard
│   └── dashboard_data.json                    # Structured metrics & player payload powering the dashboard
├── figures/
│   ├── fig1_positional_boxplot.png            # Positional G+A/90 distribution & IQR upper fence
│   ├── fig2_actual_vs_predicted.png           # Stratified test-set Actual vs. Predicted scatter
│   ├── fig3_feature_drivers.png               # Top 6 standardized Ridge regression feature weights
│   ├── fig4_residual_diagnostics.png          # Residual diagnostics (clinical vs. undervalued players)
│   └── fig5_kmeans_and_ablation.png           # K-Means tactical archetypes (k=4) & CV ablation chart
└── docs/
    ├── README.md                                                         # Documentation index
    ├── 23ETME005011_BeyondtheScoreboard_ResearchPaper.pdf                # Academic Book Chapter (13-page IEEE PDF)  
    ├── 23ETME005011_BeyondtheScoreboard_ResearchPaper.docx               # Academic Book Chapter (Word source)
    ├── 23ETME005011_AnalysisOfFootballPlayerPerformance_Report.pdf       # Finalized Assignment Report (Parts A & B)
    ├── 23ETME005011_AnalysisOfFootballPlayerPerformance_TeamReport.pdf   # Finalized Assignment Team Report (Parts A & B)
    ├── 23ETME005011_AnalysisOfFootballPlayerPerformance_PPT.pdf          # Finalized Part B Presentation (PDF)
    └── 23ETME005011_AnalysisOfFootballPlayerPerformance_PPT.pptx         # Finalized Part B Presentation (PowerPoint)
```

---

## Key Analytical Findings

| Stage / Metric | Result | Takeaway |
| :--- | :--- | :--- |
| **Data Cleaning** | `2,853` raw → `2,349` clean outfield (`600` FW, `882` MF, `867` DF) | Dropped `14` transfer duplicates, imputed `84` nulls via positional median, excluded `233` GKs & `257` players with `< 450` mins |
| **Ridge Regression (`α = 15`)** | 5-Fold CV `R² = 0.871 ± 0.017`, Test `RMSE = 0.097`, `MAE = 0.078` | Cuts RMSE by **62.1%** vs. Mean Baseline (`0.257`) with tight train/test parity |
| **Top Feature Drivers** | `xG/90` (`41.6%`) + `xAG/90` (`26.2%`) = **`67.8%`** combined weight | Underlying chance quality dominates repeatable attacking output; `Age` shows a mild negative slope |
| **Feature Ablation** | Dropping `xG/90` & `xAG/90` cuts CV `R²` from `0.871` → `0.770` | Proves shot and key-pass quality metrics are essential, not redundant |
| **K-Means Clustering (`k = 4`)** | 4 archetypes (*Primary Attackers*, *Progressive Playmakers*, *Balanced Two-Way*, *Defensive Anchors*) | Replaces coarse DF/MF/FW labels with actionable tactical scouting profiles |

### Diagnostic Charts Preview

| Positional Distribution & IQR Fence | Actual vs. Predicted (`G+A/90`) |
| :---: | :---: |
| ![Positional Boxplot](figures/fig1_positional_boxplot.png) | ![Actual vs Predicted](figures/fig2_actual_vs_predicted.png) |

| Standardized Feature Drivers | K-Means Archetypes & CV Ablation |
| :---: | :---: |
| ![Feature Drivers](figures/fig3_feature_drivers.png) | ![K-Means and Ablation](figures/fig5_kmeans_and_ablation.png) |

---

## How to Run Locally

```bash
# 1. Clone the repository
git clone https://github.com/MuhammedZee/football-performance-analytics.git
cd football-performance-analytics

# 2. Install dependencies
pip install -r requirements.txt

# 3. Reproduce dataset, Ridge & K-Means models, figures, and interactive dashboard
python3 src/run_all.py

# 4. Open dashboard/index.html in your browser
open dashboard/index.html
```

---

## References

1. H. Sidorowicz, *"Football Players Stats (2025–2026) — Top 5 European Leagues (FBref),"* Kaggle, 2025. https://www.kaggle.com/datasets/hubertsidorowicz/football-players-stats-2025-2026
2. A. Khafagy, *"Football Players Stats — Top 5 European Leagues EDA,"* GitHub, 2025. https://github.com/adhamkhafagy/Football-Players-Stats-Top-5-Leagues-2025
3. MDPI Machine Learning and Knowledge Extraction, *"Machine Learning Applied to Professional Football: A Systematic Review,"* vol. 7, no. 3, Art. 85, Aug. 2025. https://www.mdpi.com/2504-4990/7/3/85
4. *"Interpretable Machine Learning for Football Performance Analysis,"* arXiv:2605.10796v1, May 2026. https://arxiv.org/html/2605.10796v1
5. Python Software Foundation, *NumPy, Pandas, SciPy, and Matplotlib Documentation*, 2025. https://pandas.pydata.org/
6. Mohammed Zeeshan K S. (2026). Beyond the Scoreboard: Predicting Repeatable Attacking Output and Tactical Player Archetypes in Europe's Top Five Football Leagues. Zenodo. https://doi.org/10.5281/zenodo.25318697 
