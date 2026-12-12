# Healthcare Dashboard — Functional Requirements

## Purpose and users

The dashboard presents descriptive, aggregate results from the cleaned
healthcare admissions dataset for operations, finance, and analyst review. It is
not a clinical decision-support, provider-rating, or patient-level tool.

## Functional requirements

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| FR-01 | Load `visualization_data.json` and `business_analysis.json` from the backend output directory. | The dashboard displays actual backend values and reports a clear error if exports are unavailable. |
| FR-02 | Display total admissions, average age, average billed amount, average length of stay, abnormal test-result share, and the admission-date range. | KPI cards match values in the generated JSON exports. |
| FR-03 | Visualize monthly admissions, condition counts, age and gender distributions, test results, admission types, billing by condition and payer, average stay by admission type, and test-result mix by condition. | Chart.js charts render from backend aggregate arrays. |
| FR-04 | Allow the user to focus the monthly admissions trend on one calendar year or all years. | The trend chart updates when the period selector changes; other all-record KPI cards remain clearly dataset-wide. |
| FR-05 | Allow the user to focus condition detail by selecting a condition or clicking its condition-count bar. | Condition detail shows its counts, test-result mix, age-group mix, gender mix, billing summary, and length-of-stay statistics. |
| FR-06 | Provide light/dark theme switching and responsive navigation/layout. | Theme control and mobile navigation work at desktop and narrow viewport widths. |
| FR-07 | Explain data limitations and distinguish admission records from unique patients. | The UI labels counts as admission records and discloses partial periods, unspecified billing currency, and unadjusted comparisons. |
| FR-08 | Do not render patient-level records or patient names. | The browser consumes aggregate JSON only; no row-level CSV is fetched. |

## Non-functional requirements

- Use semantic HTML, accessible labels, keyboard-operable controls, and
  responsive layouts.
- Keep all project-specific JSON requests same-origin and fail visibly if the
  backend exports cannot be read.
- Avoid placing patient-level data in the UI or browser requests.
- Use Chart.js 4.4.7 from the pinned jsDelivr URL; an internet connection is
  required to retrieve the charting library.
- Rebuild chart instances when the filters or theme change so old canvases are
  not leaked or drawn over.

## Run and refresh

From the project root, regenerate data and start the static server:

```powershell
python -m backend.run_analysis
python -m http.server 8000
```

Open `http://localhost:8000/frontend/`. The dashboard reads the JSON files
written under `backend/outputs/`. No API server or frontend build step is
required.
