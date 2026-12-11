# Dataset Documentation

## Files

| File | Rows | Description |
| :--- | ---: | :--- |
| `raw_top5_leagues_2025_2026.csv` | `2,853` | Raw FBref / Kaggle Top 5 European Leagues 2025–2026 schema (19 core attributes, including 14 transfer duplicates, 84 missing values, 233 Goalkeepers, and 257 low-minute outfield players). |
| `clean_outfield_players_2025_2026.csv` | `2,349` | Cleaned outfield cohort (`600` FW, `882` MF, `867` DF; `Min >= 450`; `0` nulls) enriched with out-of-fold Ridge predictions (`Pred_G+A/90`), `Residual`, `IQR_Outlier`, `Z3_Outlier`, and K-Means `Archetype`. |

## Core Variables & Measurement Levels

| Variable | Role | Type | Measurement Level | Description |
| :--- | :--- | :--- | :--- | :--- |
| `G+A/90` | Target | Float | Ratio | Goals + Assists per 90 minutes played |
| `xG/90` | Input | Float | Ratio | Expected Goals per 90 (shot quality) |
| `xAG/90` | Input | Float | Ratio | Expected Assisted Goals per 90 (key-pass quality) |
| `SoT/90`, `KP/90` | Input | Float | Ratio | Shots on Target / 90 and Key Passes / 90 |
| `PrgP/90`, `PrgC/90` | Input | Float | Ratio | Progressive Passes & Progressive Carries per 90 |
| `Tkl+Int/90`, `Cmp%` | Input | Float | Ratio | Tackles + Interceptions / 90 and Pass Completion % |
| `Age`, `Min`, `90s` | Input / Filter | Int / Float | Ratio | Player age (years) and total minutes played |
| `Primary_Pos`, `Comp` | Input | Categorical | Nominal | Primary position (`FW`/`MF`/`DF`) and Top-5 League |
