# Healthcare Data Analysis

This project inspects the original healthcare dataset, creates a separate cleaned
dataset, performs exploratory analysis, exports dashboard-ready aggregates, and
generates static charts.

See [BRD.md](BRD.md) for Milestone 1 business requirements, category-wise
questions, EDA findings, cleaning decisions, and limitations.

## Run the analysis

```powershell
python healthcare_analysis.py
```

Outputs:

- `dataset/healthcare_dataset_cleaned.csv`
- `dataset/data_quality_report.json`
- `dashboard/dashboard_data.json`
- `dashboard/charts/*.png`

## Run the dashboard

```powershell
python -m backend.run_analysis
python -m http.server 8000
```

Open the Milestone 3 dashboard at `http://localhost:8000/frontend/`.
Chart.js is loaded from a pinned CDN, so internet access is required for charts.
The earlier Milestone 1 visualization remains available at
`http://localhost:8000/dashboard/`.

## Cleaning decisions

- Original data is never overwritten.
- String fields are trimmed.
- Admission and discharge dates are converted to datetime values.
- Numeric fields are converted with invalid values treated as missing.
- Exact duplicate rows are removed.
- Negative billing amounts are replaced with missing values.
- `Length of Stay`, `Age Group`, `Admission Year`, and `Admission Month` are derived.

## Run the Milestone 2 backend

```powershell
python -m backend.run_analysis
```

By default, the backend reads `dataset/healthcare_dataset_cleaned.csv` and
writes reusable KPI, business-analysis, visualization JSON, and grouped CSV
outputs to `backend/outputs/`. Use `--input` and `--output-dir` to override the
paths. See [data connectivity](backend/docs/data_connectivity.md) and
[data flow](backend/docs/data_flow.md) for the input/output contract and flow.

## Milestone 3 documentation

See the frontend [functional requirements](frontend/docs/functional_requirements.md),
[technical architecture](frontend/docs/technical_architecture.md), [visualization
insights](reports/visualization_insights.md), and [final project report](reports/final_project_report.md).
