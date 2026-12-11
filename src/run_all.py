"""
Single Entry-Point Runner — Reproduces Dataset, Models, Charts & Interactive Dashboard
Usage:
    python3 src/run_all.py
"""

from pathlib import Path
from generate_dataset import generate_raw_dataset
from pipeline import run_pipeline
from build_dashboard import build_dashboard


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    raw_csv = repo_root / "data" / "raw_top5_leagues_2025_2026.csv"

    print("[1/3] Generating raw Top-5 Leagues dataset (2,853 rows)...")
    generate_raw_dataset(raw_csv, seed=42)

    print("[2/3] Running end-to-end analytics pipeline, 5-Fold CV, K-Means & figures...")
    summary = run_pipeline(repo_root)

    print("[3/3] Building standalone interactive HTML dashboard...")
    build_dashboard(repo_root)

    ridge = summary["benchmarks"]["ridge"]
    print("\nPipeline completed successfully:")
    print(f"  - Clean outfield sample : {summary['cleaning']['clean_players']:,} players")
    print(f"  - Ridge Test R² / RMSE  : {ridge['test']['r2']:.3f} / {ridge['test']['rmse']:.3f} G+A/90")
    print(f"  - 5-Fold CV R²          : {ridge['cv_r2']:.3f} ± {ridge['cv_std']:.3f} {ridge['fold_r2']}")
    print(f"  - K-Means (k=4) Sil.    : {summary['clustering']['silhouette']:.2f}")
    print("  - Outputs written to    : data/, figures/, dashboard/index.html")


if __name__ == "__main__":
    main()
