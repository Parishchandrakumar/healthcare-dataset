# Healthcare Data Analysis — Final Project Report

## Project outcome

The project delivers a reproducible cleaning and analysis pipeline, aggregate
business results, and a static interactive dashboard. The results are
descriptive and based on the provided dataset only.

## Completed milestones

### Milestone 1 — Requirements and preprocessing

- Created the BRD, objectives, business problem statement, and category-wise
  business questions in [`BRD.md`](../BRD.md).
- Profiled and cleaned 55,500 source rows into 54,966 records, removing 534
  exact duplicates and replacing invalid negative billing values with missing
  values.
- Saved the separate cleaned CSV, quality report, and exploratory charts.

### Milestone 2 — Backend and business analysis

- Added reusable Python functions and a CLI under `backend/`.
- Exported 17 KPIs, grouped business-question answers, chart-ready JSON, and
  grouped CSV outputs.
- Documented data connectivity and data flow.

### Milestone 3 — Frontend and reporting

- Added a responsive HTML/CSS/JavaScript dashboard under `frontend/`.
- Connected it to the backend JSON exports with same-origin `fetch`.
- Added Chart.js visualizations, a trend-year selector, condition detail
  selector/bar interaction, and a theme toggle.
- Added functional requirements, architecture, visualization insights, and
  this final report.

## Key observed metrics

| Metric | Result |
| --- | ---: |
| Cleaned admissions | 54,966 |
| Mean age | 51.54 years |
| Mean billed amount | 25,594.63 (currency unspecified) |
| Mean length of stay | 15.50 days |
| Abnormal test-result records | 18,437 (33.54%) |
| Missing billing values after cleaning | 106 |
| Admission date coverage | 2019-05-08 to 2024-05-07 |

The four complete calendar-year admission totals are 11,172 (2020), 10,816
(2021), 10,915 (2022), and 10,936 (2023). The first and last observed years
and months are partial.

## Run instructions

From the project root:

```powershell
python -m backend.run_analysis
python -m http.server 8000
```

Open `http://localhost:8000/frontend/`. Chart.js is fetched from a pinned CDN,
so internet access is required for charts. Backend aggregate exports are
generated locally in `backend/outputs/`.

## Verification

- Backend aggregate row counts reconcile to the 54,966-row cleaned dataset.
- Frontend assets load from the local static server and are tested against the
  actual backend JSON outputs.
- Automated browser checks cover KPI values, chart creation, filter updates,
  and mobile layout.

## Limitations and safeguards

- Records represent admissions, not verified unique people.
- Currency is unspecified; billed amounts are shown without a currency symbol.
- Billing, hospital, and doctor comparisons are unadjusted descriptive
  summaries, not quality or performance ratings.
- Clinical outcomes, procedures, payment adjustments, and case-mix information
  are absent; no causal or treatment-effect conclusions are supported.
- The frontend requests aggregate JSON only and does not expose patient-level
  rows. Keep the workspace and any local static server access-controlled.
