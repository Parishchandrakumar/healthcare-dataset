# Healthcare Dashboard — Technical Architecture

## Components

1. **Source and cleaning:** `dataset/healthcare_dataset.csv` is cleaned by
   `healthcare_analysis.py` into `dataset/healthcare_dataset_cleaned.csv`.
2. **Business analysis:** `backend/analysis.py`, run through
   `backend/run_analysis.py`, produces aggregate JSON/CSV outputs in
   `backend/outputs/`.
3. **Static web client:** `frontend/index.html`, `styles.css`, and `app.js`
   render KPIs, insights, filters, and Chart.js visualizations.
4. **Static transport:** Python's built-in HTTP server serves the project root.
   The browser fetches
   `backend/outputs/visualization_data.json` and
   `backend/outputs/business_analysis.json` over the same origin.
5. **Charting dependency:** Chart.js 4.4.7 is loaded from jsDelivr. The source
   data and aggregate JSON remain local; Chart.js itself requires internet
   access.

## Data flow

```text
Raw CSV
  -> Milestone 1 cleaning and quality report
  -> cleaned CSV + quality report
  -> Milestone 2 reusable analysis
  -> aggregate visualization_data.json + business_analysis.json
  -> same-origin fetch by frontend/app.js
  -> KPI cards, summaries, interactive Chart.js charts
```

The year selector filters only the monthly trend series; it does not imply that
the other KPI values are year-filtered. The condition selector filters the
condition detail tables and test-result cross-tab. Selecting a condition bar
also synchronizes that selector.

## Interfaces and deployment

- **Input data contract:** see
  [Milestone 2 data connectivity](../../backend/docs/data_connectivity.md).
- **Frontend data interface:** `visualization_data.json` contains `kpis` and a
  `charts` object; `business_analysis.json` contains the grouped answers and
  interpretation notes. Property names are consumed directly by `app.js`.
- **Local run:** from the project root, run `python -m backend.run_analysis`,
  then `python -m http.server 8000`, and visit
  `http://localhost:8000/frontend/`.
- **No API or database:** this is a static local analysis application. It has
  no authentication, write operations, or server-side request handler.

## Security and privacy

The frontend requests aggregate JSON only and does not request the cleaned
admission-level CSV. No patient name is rendered. The project still contains a
row-level cleaned file; protect the workspace and served files according to
the data owner's authorization and access-control requirements. Do not expose
the static server to an untrusted network.

## Limitations

Static hosting requires an HTTP server because browsers restrict `fetch` from
`file://` URLs. The pinned Chart.js CDN dependency can make charts unavailable
when the client has no internet connection. Backend JSON must be regenerated
after changes to the cleaned dataset.
