# Milestone 2 — Data Flow

```text
dataset/healthcare_dataset.csv
        |
        | Milestone 1 cleaning (healthcare_analysis.py)
        v
dataset/healthcare_dataset_cleaned.csv
        |
        | backend.analysis.load_cleaned_data
        | dataset/data_quality_report.json (source-quality context)
        | calculate_kpis / build_analysis_tables
        | answer_business_questions
        v
backend/outputs/
  business_analysis.json
  visualization_data.json
  kpis.csv
  admissions_by_*.csv
  billing_by_*.csv
  test_results_by_condition.csv
  medication_by_condition.csv
  length_of_stay_by_admission_type.csv
  hospital_volume_top10.csv
  doctor_volume_top10.csv
        |
        | Future approved consumer (Milestone 3)
        v
Dashboard charts and KPI cards
```

The analysis reads the cleaned file and never modifies either dataset CSV.
Aggregate group tables are produced from the same in-memory frame, then exported
to the JSON/CSV interfaces. `business_analysis.json` is intended for
human-readable insights and evidence; `visualization_data.json` is intended for
chart consumers. The exports do not contain patient names or other
row-level records.

The flow is batch/file-based. No database or API transport is implemented in
this milestone.
