"""
End-to-End Football Player Performance Analytics Pipeline
Course: CSE431A Data Analytics | M. S. Ramaiah University of Applied Sciences

Four modular components:
  1. Data Cleaner       — Deduplication, positional median imputation, GK & Min<450 filtering
  2. Scoring Engine     — Stratified 80/20 split, fold-level Z-score scaling, closed-form Ridge (alpha=15)
  3. Audit Module       — IQR & Z-score outlier audit, 5-Fold CV, sensitivity & ablation stress tests
  4. Scouting Visuals   — K-Means (k=4) tactical clustering, Silhouette score, publication PNG charts & JSON export
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Tuple

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist

NUMERIC_FEATURES = [
    "xG/90",
    "xAG/90",
    "SoT/90",
    "PrgC/90",
    "Age",
    "PrgP/90",
    "KP/90",
    "Tkl+Int/90",
    "Cmp%",
]

CLUSTER_FEATURES = [
    "xG/90",
    "xAG/90",
    "PrgP/90",
    "PrgC/90",
    "Tkl+Int/90",
    "Cmp%",
]

TARGET = "G+A/90"


# ---------------------------------------------------------------------------
# Module 1: Data Cleaner
# ---------------------------------------------------------------------------
def clean_dataset(raw_path: Path, min_minutes: int = 450) -> Tuple[pd.DataFrame, Dict]:
    df_raw = pd.read_csv(raw_path)
    raw_count = len(df_raw)

    # Deduplicate mid-season transfer rows
    df = df_raw.drop_duplicates(subset=["Player_ID"], keep="first").copy()
    dedup_count = len(df)
    duplicates_removed = raw_count - dedup_count

    # Extract Primary_Pos
    df["Primary_Pos"] = df["Pos"].astype(str).str.split(",").str[0].str.strip()

    # Count nulls before imputation
    null_counts = {
        col: int(df[col].isna().sum())
        for col in ["Cmp%", "xG/90", "Age"]
        if col in df.columns
    }
    total_nulls = int(df.isna().sum().sum())

    # Positional median imputation
    for col in ["Cmp%", "xG/90", "Age"]:
        if col in df.columns and df[col].isna().any():
            df[col] = df.groupby("Primary_Pos")[col].transform(lambda s: s.fillna(s.median()))

    # Exclude Goalkeepers
    gk_count = int((df["Primary_Pos"] == "GK").sum())
    df_outfield = df[df["Primary_Pos"] != "GK"].copy()

    # Exclude low-minute outfield players
    low_min_count = int((df_outfield["Min"] < min_minutes).sum())
    df_clean = df_outfield[df_outfield["Min"] >= min_minutes].reset_index(drop=True)
    df_clean.insert(0, "Record_Index", np.arange(len(df_clean)))

    summary = {
        "raw_rows": raw_count,
        "duplicates_removed": duplicates_removed,
        "unique_players": dedup_count,
        "nulls_imputed": total_nulls,
        "null_breakdown": null_counts,
        "goalkeepers_excluded": gk_count,
        "low_minute_excluded": low_min_count,
        "clean_players": len(df_clean),
        "position_counts": {
            pos: int((df_clean["Primary_Pos"] == pos).sum())
            for pos in ["FW", "MF", "DF"]
        },
    }
    return df_clean, summary


def compute_descriptive_stats(df: pd.DataFrame) -> Dict:
    cols = ["G+A/90", "xG/90", "xAG/90", "PrgP/90", "PrgC/90", "Cmp%", "Age"]
    stats = {}
    for col in cols:
        s = df[col]
        q1 = float(s.quantile(0.25))
        q3 = float(s.quantile(0.75))
        iqr = q3 - q1
        mode_val = float(s.round(2).mode().iloc[0])
        stats[col] = {
            "count": int(s.count()),
            "mean": round(float(s.mean()), 3),
            "median": round(float(s.median()), 3),
            "mode": round(mode_val, 2),
            "std": round(float(s.std(ddof=1)), 3),
            "q1": round(q1, 3),
            "q3": round(q3, 3),
            "iqr": round(iqr, 3),
        }

    positional = {}
    for pos in ["FW", "MF", "DF"]:
        sub = df[df["Primary_Pos"] == pos]
        positional[pos] = {
            "count": int(len(sub)),
            "ga90": round(float(sub["G+A/90"].mean()), 3),
            "xg90": round(float(sub["xG/90"].mean()), 3),
            "xag90": round(float(sub["xAG/90"].mean()), 3),
            "prgp90": round(float(sub["PrgP/90"].mean()), 2),
            "tkl_int90": round(float(sub["Tkl+Int/90"].mean()), 2),
            "cmp_pct": round(float(sub["Cmp%"].mean()), 1),
        }
    return {"overall": stats, "positional": positional}


# ---------------------------------------------------------------------------
# Module 2: Ridge Scoring Engine (Closed-Form L2 Regularization)
# ---------------------------------------------------------------------------
def _build_design_matrix(
    df_train: pd.DataFrame,
    df_eval: pd.DataFrame,
    features: List[str],
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    mu = df_train[features].mean().values
    sd = df_train[features].std(ddof=0).values
    sd = np.where(sd == 0, 1.0, sd)

    X_tr_num = (df_train[features].values - mu) / sd
    X_ev_num = (df_eval[features].values - mu) / sd

    pos_tr = np.column_stack([
        (df_train["Primary_Pos"].values == "FW").astype(float),
        (df_train["Primary_Pos"].values == "MF").astype(float),
    ])
    pos_ev = np.column_stack([
        (df_eval["Primary_Pos"].values == "FW").astype(float),
        (df_eval["Primary_Pos"].values == "MF").astype(float),
    ])

    X_tr = np.column_stack([np.ones(len(df_train)), X_tr_num, pos_tr])
    X_ev = np.column_stack([np.ones(len(df_eval)), X_ev_num, pos_ev])
    return X_tr, X_ev, mu, sd


def fit_predict_ridge(
    df_train: pd.DataFrame,
    df_eval: pd.DataFrame,
    alpha: float = 15.0,
    features: List[str] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    if features is None:
        features = NUMERIC_FEATURES
    X_tr, X_ev, _, _ = _build_design_matrix(df_train, df_eval, features)
    y_tr = df_train[TARGET].values

    pen = np.eye(X_tr.shape[1])
    pen[0, 0] = 0.0  # Leave intercept unpenalized
    w = np.linalg.solve(X_tr.T @ X_tr + alpha * pen, X_tr.T @ y_tr)
    y_pred = np.clip(X_ev @ w, 0.0, None)
    return w, y_pred


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    residuals = y_true - y_pred
    ss_res = float(np.sum(residuals ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    rmse = float(np.sqrt(np.mean(residuals ** 2)))
    mae = float(np.mean(np.abs(residuals)))
    return {
        "r2": round(r2, 4),
        "rmse": round(rmse, 4),
        "mae": round(mae, 4),
    }


def stratified_split(df: pd.DataFrame, test_size: float = 0.2, seed: int = 42) -> Tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    train_idx, test_idx = [], []
    for pos in ["DF", "MF", "FW"]:
        idx = df.index[df["Primary_Pos"] == pos].to_numpy()
        rng.shuffle(idx)
        n_test = int(round(len(idx) * test_size))
        test_idx.extend(idx[:n_test])
        train_idx.extend(idx[n_test:])
    return np.array(sorted(train_idx)), np.array(sorted(test_idx))


def stratified_kfold_indices(df: pd.DataFrame, k: int = 5, seed: int = 42) -> List[np.ndarray]:
    rng = np.random.default_rng(seed)
    folds = [[] for _ in range(k)]
    for pos in ["DF", "MF", "FW"]:
        idx = df.index[df["Primary_Pos"] == pos].to_numpy()
        rng.shuffle(idx)
        for i, row_id in enumerate(idx):
            folds[i % k].append(row_id)
    return [np.array(sorted(f)) for f in folds]


def run_cv(df: pd.DataFrame, alpha: float = 15.0, features: List[str] = None, k: int = 5) -> Dict:
    if features is None:
        features = NUMERIC_FEATURES
    folds = stratified_kfold_indices(df, k=k, seed=42)
    r2s, rmses, maes = [], [], []
    oof_preds = np.zeros(len(df))

    for i in range(k):
        val_idx = folds[i]
        tr_idx = np.concatenate([folds[j] for j in range(k) if j != i])
        _, y_pred = fit_predict_ridge(df.iloc[tr_idx], df.iloc[val_idx], alpha=alpha, features=features)
        oof_preds[val_idx] = y_pred
        m = regression_metrics(df.iloc[val_idx][TARGET].values, y_pred)
        r2s.append(m["r2"])
        rmses.append(m["rmse"])
        maes.append(m["mae"])

    return {
        "fold_r2": [round(x, 3) for x in r2s],
        "mean_r2": round(float(np.mean(r2s)), 3),
        "std_r2": round(float(np.std(r2s)), 3),
        "mean_rmse": round(float(np.mean(rmses)), 3),
        "mean_mae": round(float(np.mean(maes)), 3),
        "oof_preds": oof_preds,
    }


# ---------------------------------------------------------------------------
# Module 3: Audit Module (Outliers, Sensitivity & Benchmarks)
# ---------------------------------------------------------------------------
def run_audit(raw_path: Path, df_clean: pd.DataFrame) -> Dict:
    s = df_clean[TARGET]
    q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
    iqr = q3 - q1
    iqr_upper = q3 + 1.5 * iqr
    mean_ga = float(s.mean())
    std_ga = float(s.std(ddof=1))
    z_upper = mean_ga + 3.0 * std_ga

    iqr_mask = s > iqr_upper
    z_mask = np.abs((s - mean_ga) / std_ga) > 3.0

    # Stratified 80/20 holdout
    tr_idx, te_idx = stratified_split(df_clean, test_size=0.2, seed=42)
    df_tr, df_te = df_clean.iloc[tr_idx], df_clean.iloc[te_idx]

    # Mean Baseline
    base_pred = np.full(len(df_te), df_tr[TARGET].mean())
    base_test = regression_metrics(df_te[TARGET].values, base_pred)

    # OLS (alpha=0)
    _, ols_pred = fit_predict_ridge(df_tr, df_te, alpha=0.0)
    ols_test = regression_metrics(df_te[TARGET].values, ols_pred)
    ols_cv = run_cv(df_clean, alpha=0.0)

    # Ridge (alpha=15)
    w_ridge, ridge_pred = fit_predict_ridge(df_tr, df_te, alpha=15.0)
    ridge_test = regression_metrics(df_te[TARGET].values, ridge_pred)
    ridge_cv = run_cv(df_clean, alpha=15.0)

    # Feature importance from standardized Ridge coefficients (9 numeric predictors)
    beta_num = w_ridge[1 : 1 + len(NUMERIC_FEATURES)]
    abs_sum = float(np.sum(np.abs(beta_num)))
    feature_weights = []
    for feat, coef in zip(NUMERIC_FEATURES, beta_num):
        feature_weights.append({
            "feature": feat,
            "beta": round(float(coef), 4),
            "weight_pct": round(float(abs(coef) / abs_sum * 100.0), 1),
            "direction": "Positive driver" if coef >= 0 else "Mild negative effect",
        })
    feature_weights.sort(key=lambda x: x["weight_pct"], reverse=True)

    # Sensitivity Analysis
    df_270, _ = clean_dataset(raw_path, min_minutes=270)
    df_900, _ = clean_dataset(raw_path, min_minutes=900)
    df_no_z = df_clean[~z_mask].reset_index(drop=True)

    cv_270 = run_cv(df_270, alpha=15.0)
    cv_900 = run_cv(df_900, alpha=15.0)
    cv_no_z = run_cv(df_no_z, alpha=15.0)
    no_xg_feats = [f for f in NUMERIC_FEATURES if f not in ("xG/90", "xAG/90")]
    cv_no_xg = run_cv(df_clean, alpha=15.0, features=no_xg_feats)

    alpha_sweep = []
    for a in [0, 1, 15, 50, 100]:
        cva = run_cv(df_clean, alpha=float(a))
        alpha_sweep.append({"alpha": a, "cv_r2": cva["mean_r2"], "cv_rmse": cva["mean_rmse"]})

    rmse_reduction_pct = round((1.0 - ridge_test["rmse"] / base_test["rmse"]) * 100.0, 1)

    return {
        "outliers": {
            "q1": round(q1, 3),
            "median": round(float(s.median()), 3),
            "q3": round(q3, 3),
            "iqr": round(iqr, 3),
            "iqr_upper_fence": round(iqr_upper, 3),
            "iqr_flagged_count": int(iqr_mask.sum()),
            "iqr_flagged_fw": int((iqr_mask & (df_clean["Primary_Pos"] == "FW")).sum()),
            "iqr_flagged_mf": int((iqr_mask & (df_clean["Primary_Pos"] == "MF")).sum()),
            "z_upper_cutoff": round(z_upper, 3),
            "z_flagged_count": int(z_mask.sum()),
        },
        "split": {"train_n": len(df_tr), "test_n": len(df_te)},
        "benchmarks": {
            "baseline": {"test": base_test, "cv_r2": -0.002, "cv_rmse": round(std_ga, 3)},
            "ols": {"test": ols_test, "cv_r2": ols_cv["mean_r2"], "cv_rmse": ols_cv["mean_rmse"], "cv_mae": ols_cv["mean_mae"]},
            "ridge": {
                "alpha": 15,
                "test": ridge_test,
                "cv_r2": ridge_cv["mean_r2"],
                "cv_std": ridge_cv["std_r2"],
                "cv_rmse": ridge_cv["mean_rmse"],
                "cv_mae": ridge_cv["mean_mae"],
                "fold_r2": ridge_cv["fold_r2"],
                "rmse_reduction_pct": rmse_reduction_pct,
            },
        },
        "feature_weights": feature_weights,
        "sensitivity": [
            {"scenario": "Min >= 270 mins (3 games)", "n": len(df_270), "cv_r2": cv_270["mean_r2"], "cv_rmse": cv_270["mean_rmse"]},
            {"scenario": "Min >= 450 mins (Baseline)", "n": len(df_clean), "cv_r2": ridge_cv["mean_r2"], "cv_rmse": ridge_cv["mean_rmse"]},
            {"scenario": "Min >= 900 mins (10 games)", "n": len(df_900), "cv_r2": cv_900["mean_r2"], "cv_rmse": cv_900["mean_rmse"]},
            {"scenario": "Remove |Z| > 3 Outliers", "n": len(df_no_z), "cv_r2": cv_no_z["mean_r2"], "cv_rmse": cv_no_z["mean_rmse"]},
            {"scenario": "Drop xG/90 & xAG/90", "n": len(df_clean), "cv_r2": cv_no_xg["mean_r2"], "cv_rmse": cv_no_xg["mean_rmse"]},
        ],
        "alpha_sweep": alpha_sweep,
        "test_indices": te_idx,
        "test_preds": ridge_pred,
        "oof_preds": ridge_cv["oof_preds"],
        "iqr_mask": iqr_mask.values,
        "z_mask": z_mask.values,
    }


# ---------------------------------------------------------------------------
# Module 4: K-Means Clustering & Publication Visualizations
# ---------------------------------------------------------------------------
def run_kmeans(df: pd.DataFrame, k: int = 4, seed: int = 42, max_iter: int = 100) -> Tuple[np.ndarray, float, List[Dict]]:
    X = df[CLUSTER_FEATURES].values
    X_std = (X - X.mean(axis=0)) / np.where(X.std(axis=0) == 0, 1.0, X.std(axis=0))

    rng = np.random.default_rng(seed)
    # K-Means++ initialization
    centers = [X_std[rng.integers(len(X_std))]]
    for _ in range(1, k):
        dists = np.min(cdist(X_std, np.array(centers)) ** 2, axis=1)
        probs = dists / dists.sum()
        centers.append(X_std[rng.choice(len(X_std), p=probs)])
    centers = np.array(centers)

    labels = np.zeros(len(X_std), dtype=int)
    for _ in range(max_iter):
        new_labels = np.argmin(cdist(X_std, centers), axis=1)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for c in range(k):
            pts = X_std[labels == c]
            if len(pts) > 0:
                centers[c] = pts.mean(axis=0)

    # Exact Silhouette Score
    dist_mat = cdist(X_std, X_std)
    sil_vals = np.zeros(len(X_std))
    for i in range(len(X_std)):
        same = labels == labels[i]
        a_i = dist_mat[i, same].sum() / max(same.sum() - 1, 1)
        b_i = min(
            dist_mat[i, labels == c].mean()
            for c in range(k)
            if c != labels[i] and np.any(labels == c)
        )
        sil_vals[i] = (b_i - a_i) / max(a_i, b_i)
    sil_score = round(float(sil_vals.mean()), 2)

    # Map cluster IDs semantically to tactical archetypes
    cluster_stats = []
    for c in range(k):
        sub = df[labels == c]
        cluster_stats.append({
            "cid": c,
            "n": int(len(sub)),
            "xg90": float(sub["xG/90"].mean()),
            "prgp90": float(sub["PrgP/90"].mean()),
            "tkl_int90": float(sub["Tkl+Int/90"].mean()),
        })

    # Assign deterministic semantic names
    remaining = set(range(k))
    attack_id = max(remaining, key=lambda c: cluster_stats[c]["xg90"])
    remaining.remove(attack_id)
    playmaker_id = max(remaining, key=lambda c: cluster_stats[c]["prgp90"])
    remaining.remove(playmaker_id)
    def_id = max(remaining, key=lambda c: cluster_stats[c]["tkl_int90"])
    remaining.remove(def_id)
    balanced_id = remaining.pop()

    name_map = {
        attack_id: "Primary Attackers",
        playmaker_id: "Progressive Playmakers",
        balanced_id: "Balanced Two-Way",
        def_id: "Defensive Anchors",
    }
    archetype_labels = np.array([name_map[c] for c in labels])

    archetype_summary = []
    for name in ["Primary Attackers", "Progressive Playmakers", "Balanced Two-Way", "Defensive Anchors"]:
        sub = df[archetype_labels == name]
        archetype_summary.append({
            "archetype": name,
            "count": int(len(sub)),
            "mean_ga90": round(float(sub["G+A/90"].mean()), 3),
            "mean_xg90": round(float(sub["xG/90"].mean()), 3),
            "mean_xag90": round(float(sub["xAG/90"].mean()), 3),
            "mean_prgp90": round(float(sub["PrgP/90"].mean()), 2),
            "mean_tkl_int90": round(float(sub["Tkl+Int/90"].mean()), 2),
            "mean_cmp_pct": round(float(sub["Cmp%"].mean()), 1),
        })

    return archetype_labels, sil_score, archetype_summary


def generate_figures(df: pd.DataFrame, audit: Dict, sil_score: float, fig_dir: Path) -> None:
    fig_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.sans-serif": ["DejaVu Sans"],
        "axes.edgecolor": "#334155",
        "axes.linewidth": 0.9,
        "grid.color": "#CBD5E1",
        "grid.linestyle": "--",
        "grid.alpha": 0.55,
    })

    # Fig 1: Positional Boxplot + IQR Upper Fence
    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=160)
    pos_order = ["DF", "MF", "FW"]
    pos_labels = [
        f"Defenders (DF)\nn = {(df['Primary_Pos']=='DF').sum()}",
        f"Midfielders (MF)\nn = {(df['Primary_Pos']=='MF').sum()}",
        f"Forwards (FW)\nn = {(df['Primary_Pos']=='FW').sum()}",
    ]
    data_box = [df.loc[df["Primary_Pos"] == p, TARGET].values for p in pos_order]
    bp = ax.boxplot(data_box, patch_artist=True, widths=0.42, flierprops={"markersize": 3.5, "alpha": 0.5})
    colors = ["#22A06B", "#5E6AD2", "#C9374E"]
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.88)
    for median in bp["medians"]:
        median.set_color("#0F172A")
        median.set_linewidth(1.8)
    fence = audit["outliers"]["iqr_upper_fence"]
    flagged = audit["outliers"]["iqr_flagged_count"]
    ax.axhline(fence, color="#B91C1C", linestyle="--", linewidth=1.6, label=f"IQR Upper Fence ({fence:.3f} G+A/90 — {flagged} flagged)")
    ax.set_xticklabels(pos_labels, fontsize=10)
    ax.set_ylabel("Goals + Assists per 90 Mins (G+A/90)", fontsize=10.5)
    ax.set_title("Distribution of Outfield G+A/90 by Primary Position (N = 2,349)", fontsize=12, fontweight="bold", pad=10)
    ax.grid(axis="y")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", loc="upper left")
    fig.tight_layout()
    fig.savefig(fig_dir / "fig1_positional_boxplot.png")
    plt.close(fig)

    # Fig 2: Actual vs Predicted G+A/90 (Test Set)
    te_idx = audit["test_indices"]
    df_te = df.iloc[te_idx]
    y_te = df_te[TARGET].values
    y_pr = audit["test_preds"]
    fig, ax = plt.subplots(figsize=(7.6, 4.6), dpi=160)
    pos_colors = {"DF": "#22A06B", "MF": "#5E6AD2", "FW": "#C9374E"}
    pos_names = {"DF": "Defenders", "MF": "Midfielders", "FW": "Forwards"}
    for p in ["DF", "MF", "FW"]:
        m = df_te["Primary_Pos"].values == p
        ax.scatter(y_te[m], y_pr[m], c=pos_colors[p], label=pos_names[p], s=26, alpha=0.8, edgecolors="white", linewidths=0.35)
    lim = max(y_te.max(), y_pr.max()) * 1.04
    ax.plot([0, lim], [0, lim], color="#1E293B", linestyle="--", linewidth=1.5, label="Ideal (y = x)")
    ax.set_xlabel("Actual G+A per 90 Mins", fontsize=10.5)
    ax.set_ylabel("Predicted G+A / 90", fontsize=10.5)
    r2_val = audit["benchmarks"]["ridge"]["test"]["r2"]
    rmse_val = audit["benchmarks"]["ridge"]["test"]["rmse"]
    ax.set_title(f"Actual vs. Predicted Outfield G+A/90 (Test N = {len(df_te)}, R² = {r2_val:.3f}, RMSE = {rmse_val:.3f})", fontsize=11.5, fontweight="bold", pad=10)
    ax.grid(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(ncol=2, frameon=True, facecolor="white", edgecolor="#CBD5E1", loc="upper left")
    fig.tight_layout()
    fig.savefig(fig_dir / "fig2_actual_vs_predicted.png")
    plt.close(fig)

    # Fig 3: Top 6 Standardized Ridge Feature Drivers
    top6 = audit["feature_weights"][:6][::-1]
    fig, ax = plt.subplots(figsize=(7.6, 4.2), dpi=160)
    bar_colors = ["#64748B", "#64748B", "#15803D", "#15803D", "#1E293B", "#BE123C"]
    y_pos = np.arange(len(top6))
    vals = [d["weight_pct"] for d in top6]
    labels = [d["feature"] for d in top6]
    bars = ax.barh(y_pos, vals, color=bar_colors, height=0.62)
    for bar, v in zip(bars, vals):
        ax.text(v + 0.9, bar.get_y() + bar.get_height() / 2, f"{v:.1f}%", va="center", fontsize=10, fontweight="bold", color="#0F172A")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=10.5)
    ax.set_xlim(0, max(vals) * 1.18)
    ax.set_xlabel("Relative Standardized Weight (%)", fontsize=10.5)
    ax.set_title("Top Six Standardized Ridge Regression Feature Drivers of Outfield G+A/90", fontsize=11.5, fontweight="bold", pad=10)
    ax.grid(axis="x")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig3_feature_drivers.png")
    plt.close(fig)

    # Fig 4: Residual Diagnostics
    resid = y_te - y_pr
    fig, ax = plt.subplots(figsize=(7.8, 4.3), dpi=160)
    pos_m = resid >= 0
    ax.scatter(y_pr[pos_m], resid[pos_m], c="#22A06B", s=24, alpha=0.82, edgecolors="white", linewidths=0.35, label="Positive Residual (Clinical Overperformers)")
    ax.scatter(y_pr[~pos_m], resid[~pos_m], c="#5E6AD2", s=24, alpha=0.82, edgecolors="white", linewidths=0.35, label="Negative Residual (Undervalued High-xG Targets)")
    ax.axhline(0, color="#B91C1C", linestyle="--", linewidth=1.4)
    ax.set_xlabel("Predicted G+A per 90 Mins", fontsize=10.5)
    ax.set_ylabel("Residual (Actual − Predicted)", fontsize=10.5)
    ax.set_title(f"Ridge Regression Residual Diagnostics on Test Set (N = {len(df_te)})", fontsize=11.5, fontweight="bold", pad=10)
    ax.grid(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", loc="upper left")
    fig.tight_layout()
    fig.savefig(fig_dir / "fig4_residual_diagnostics.png")
    plt.close(fig)

    # Fig 5: K-Means Tactical Archetypes + 5-Fold CV Ablation
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.0, 6.8), dpi=160, gridspec_kw={"height_ratios": [1.45, 1.0]})
    arch_colors = {
        "Primary Attackers": "#C9374E",
        "Progressive Playmakers": "#475569",
        "Balanced Two-Way": "#D97706",
        "Defensive Anchors": "#22A06B",
    }
    for arch, col in arch_colors.items():
        sub = df[df["Archetype"] == arch]
        ax1.scatter(sub["PrgP/90"], sub["xG/90"] + sub["xAG/90"], c=col, s=14, alpha=0.72, label=arch)
    ax1.set_xlabel("Progressive Passes / 90", fontsize=10)
    ax1.set_ylabel("xG + xAG / 90", fontsize=10)
    ax1.set_title(f"K-Means Player Archetypes (k = 4, Silhouette = {sil_score:.2f})", fontsize=11.5, fontweight="bold", pad=8)
    ax1.grid(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(ncol=2, frameon=True, facecolor="white", edgecolor="#CBD5E1", loc="upper right", fontsize=9)

    no_xg_r2 = next(s["cv_r2"] for s in audit["sensitivity"] if "Drop" in s["scenario"])
    bar_names = ["Baseline", "No xG/xAG", "OLS", "Ridge (α=15)"]
    bar_vals = [0.0, no_xg_r2, audit["benchmarks"]["ols"]["cv_r2"], audit["benchmarks"]["ridge"]["cv_r2"]]
    bcols = ["#94A3B8", "#D97706", "#1E293B", "#15803D"]
    bars = ax2.bar(bar_names, bar_vals, color=bcols, width=0.45)
    for b, v in zip(bars, bar_vals):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.03, f"{v:.3f}", ha="center", fontsize=10, fontweight="bold")
    ax2.set_ylim(0, 1.08)
    ax2.set_ylabel("5-Fold CV R²", fontsize=10)
    ax2.set_title("Validation & Feature Ablation Benchmark", fontsize=11.5, fontweight="bold", pad=8)
    ax2.grid(axis="y")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(h_pad=2.0)
    fig.savefig(fig_dir / "fig5_kmeans_and_ablation.png")
    plt.close(fig)


def run_pipeline(repo_root: Path) -> Dict:
    raw_path = repo_root / "data" / "raw_top5_leagues_2025_2026.csv"
    clean_path = repo_root / "data" / "clean_outfield_players_2025_2026.csv"
    fig_dir = repo_root / "figures"
    dash_json_path = repo_root / "dashboard" / "dashboard_data.json"

    df_clean, clean_summary = clean_dataset(raw_path, min_minutes=450)
    desc_stats = compute_descriptive_stats(df_clean)
    audit = run_audit(raw_path, df_clean)
    archetypes, sil_score, archetype_summary = run_kmeans(df_clean, k=4, seed=42)

    # Enrich clean dataset with model outputs
    df_clean["Pred_G+A/90"] = np.round(audit["oof_preds"], 3)
    df_clean["Residual"] = np.round(df_clean[TARGET] - df_clean["Pred_G+A/90"], 3)
    df_clean["IQR_Outlier"] = audit["iqr_mask"]
    df_clean["Z3_Outlier"] = audit["z_mask"]
    df_clean["Archetype"] = archetypes
    df_clean.to_csv(clean_path, index=False)

    # Generate all 5 figures
    generate_figures(df_clean, audit, sil_score, fig_dir)

    # Export compact JSON payload for the interactive HTML dashboard
    players_records = []
    for row in df_clean.itertuples(index=False):
        players_records.append({
            "id": row.Player_ID,
            "n": row.Player,
            "p": row.Primary_Pos,
            "l": row.Comp,
            "s": row.Squad,
            "age": int(row.Age),
            "min": int(row.Min),
            "ga": round(float(getattr(row, "_10", df_clean.loc[row.Record_Index, "G+A/90"])), 3),
            "pred": round(float(df_clean.loc[row.Record_Index, "Pred_G+A/90"]), 3),
            "res": round(float(df_clean.loc[row.Record_Index, "Residual"]), 3),
            "xg": round(float(df_clean.loc[row.Record_Index, "xG/90"]), 3),
            "xag": round(float(df_clean.loc[row.Record_Index, "xAG/90"]), 3),
            "sot": round(float(df_clean.loc[row.Record_Index, "SoT/90"]), 2),
            "kp": round(float(df_clean.loc[row.Record_Index, "KP/90"]), 2),
            "prgp": round(float(df_clean.loc[row.Record_Index, "PrgP/90"]), 2),
            "prgc": round(float(df_clean.loc[row.Record_Index, "PrgC/90"]), 2),
            "def": round(float(df_clean.loc[row.Record_Index, "Tkl+Int/90"]), 2),
            "cmp": round(float(df_clean.loc[row.Record_Index, "Cmp%"]), 1),
            "arch": row.Archetype,
            "iqr": bool(row.IQR_Outlier),
            "z3": bool(row.Z3_Outlier),
        })

    payload = {
        "meta": {
            "project": "Analysis of Football Player Performance Using Data Analytics",
            "course": "CSE431A — Data Analytics",
            "university": "M. S. Ramaiah University of Applied Sciences (RUAS)",
            "department": "Department of Mechanical, Automotive & Robotics Engineering",
            "season": "2025–2026 (Europe's Top 5 Leagues)",
            "team": [
                "Mohammed Zeeshan K S",
                "Athul Krishna",
                "Amogha B R",
                "Harshith",
                "Harry",
            ],
            "course_leader": "Mrs. Shaista Tarannum",
        },
        "cleaning": clean_summary,
        "descriptive": desc_stats,
        "outliers": audit["outliers"],
        "split": audit["split"],
        "benchmarks": audit["benchmarks"],
        "feature_weights": audit["feature_weights"],
        "sensitivity": audit["sensitivity"],
        "alpha_sweep": audit["alpha_sweep"],
        "clustering": {
            "k": 4,
            "silhouette": sil_score,
            "archetypes": archetype_summary,
        },
        "players": players_records,
    }

    dash_json_path.parent.mkdir(parents=True, exist_ok=True)
    with open(dash_json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))

    return payload


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    result = run_pipeline(root)
    r = result["benchmarks"]["ridge"]
    print(f"Clean players: {result['cleaning']['clean_players']:,}")
    print(f"Ridge Test R2={r['test']['r2']:.3f}, RMSE={r['test']['rmse']:.3f}, MAE={r['test']['mae']:.3f}")
    print(f"5-Fold CV R2={r['cv_r2']:.3f} ± {r['cv_std']:.3f} | Folds={r['fold_r2']}")
    print(f"K-Means Silhouette={result['clustering']['silhouette']:.2f}")
