"""Command-line entry point for Milestone 2 business analysis."""

from __future__ import annotations

import argparse
from pathlib import Path

from backend.analysis import run_analysis


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze cleaned healthcare admissions and export business results."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=PROJECT_ROOT / "dataset" / "healthcare_dataset_cleaned.csv",
        help="Path to the cleaned healthcare CSV.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "backend" / "outputs",
        help="Directory for JSON and CSV outputs.",
    )
    parser.add_argument(
        "--quality-report",
        type=Path,
        default=PROJECT_ROOT / "dataset" / "data_quality_report.json",
        help="Milestone 1 data-quality report for source-level quality counts.",
    )
    args = parser.parse_args()

    results = run_analysis(args.input, args.output_dir, args.quality_report)
    print(f"Analyzed admissions: {results['kpis']['total_admissions']}")
    print(f"Output directory: {args.output_dir.resolve()}")
    print("Exports: business_analysis.json, visualization_data.json, KPI and grouped CSV files")


if __name__ == "__main__":
    main()
