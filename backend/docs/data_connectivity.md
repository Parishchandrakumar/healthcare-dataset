# Milestone 2 — Data Connectivity

## Input contract

- **Input:** `dataset/healthcare_dataset_cleaned.csv`, produced in Milestone 1.
- **Quality context:** `dataset/data_quality_report.json`, produced in
  Milestone 1, supplies source-level duplicate, invalid-billing, and date-parse
  counts.
- **Reader:** `backend.analysis.load_cleaned_data(path)`.
- **Required columns:** age, gender, blood type, medical condition, admission and
  discharge dates, doctor, hospital, insurance provider, billing amount,
  admission type, medication, and test results.
- **Derived fields:** if absent, length of stay is calculated from the two
  dates and age group is derived with the same Milestone 1 age boundaries.
- Missing files, missing required columns, and empty datasets raise explicit
  exceptions rather than creating incomplete-looking results.

## Output contract

The CLI `python -m backend.run_analysis` reads the cleaned CSV and writes to
`backend/outputs/` by default. `--input`, `--output-dir`, and `--quality-report`
can override these paths.

- `business_analysis.json`: KPI values, answers to the BRD question groups,
  supporting grouped values, and interpretation limitations.
- `visualization_data.json`: KPI object and chart-ready series under `charts`.
- `kpis.csv`: one row per KPI (`metric`, `value`).
- Grouped CSV files: one file per grouped table, including admission trends,
  condition/demographic distributions, billing group comparisons, length of
  stay, test-result cross-tabs, medication by condition, and top hospital/
  doctor record counts.

## Consumption and privacy

Exports contain aggregate values only; patient `Name` is not included. The
hospital and doctor outputs are aggregate labels, not patient rows. Protect
outputs and the cleaned input according to the data owner's access policy.

Milestone 2 provides file-based connectivity. It does not create an HTTP API,
database, or frontend integration. Milestone 3 may read
`visualization_data.json` as a static JSON resource or introduce a service after
approval. The existing Milestone 1 dashboard data file is not overwritten by
this backend run.
