# Healthcare Dataset Analysis — Business Requirements Document

## 1. Purpose

Define the business need, objectives, questions, scope, and acceptance criteria
for an exploratory analysis of the supplied healthcare admissions dataset. This
is a descriptive analytics milestone, not a clinical decision-support or
performance-evaluation system.

## 2. Business problem

The source is a flat file of admission-level records. Without a consistent
cleaning and reporting process, stakeholders cannot reliably compare admission
volume, patient mix, length of stay, or billed amounts across the categories
provided. Duplicate rows and negative billing amounts can also distort those
summaries.

The dataset does not contain clinical outcomes, procedures, readmissions,
quality indicators, or payment/adjustment detail. Therefore, this analysis
cannot establish treatment effectiveness, care quality, avoidable utilization,
or the cause of billing differences.

## 3. Objectives

1. Profile the source data and report data-quality issues.
2. Produce a reproducible Pandas cleaning and exploratory-analysis workflow.
3. Create a separate cleaned CSV while preserving the original source.
4. Summarize admissions, demographics, conditions, billing, and length of stay.
5. Provide category-based business questions to guide a later, approved phase.

## 4. Stakeholders and intended use

- **Business / operations stakeholders:** understand descriptive admission
  volumes and patient mix.
- **Finance stakeholders:** explore billed-amount distributions and differences
  by condition or insurance provider.
- **Data analysts:** reproduce cleaning decisions and use the cleaned
  admission-level dataset for approved follow-on analysis.

All reported comparisons are exploratory and descriptive. They must not be used
to make patient-level clinical decisions or to rank providers without further
validation and appropriate context.

## 5. Scope and requirements

### In scope

- Read and validate the expected 15 source columns.
- Trim whitespace in string fields; parse dates and numeric fields.
- Remove exact duplicate rows; preserve the original CSV.
- Treat negative billing amounts as invalid/missing.
- Derive length of stay, age group, admission year, and admission month.
- Generate a data-quality report, dashboard aggregates, and static charts.
- Save the cleaned dataset as a separate CSV.

### Out of scope

- Patient-level recommendations, diagnosis, treatment, or risk scoring.
- Claims about causality, quality of care, treatment effectiveness, or
  provider performance.
- Forecasting, inferential testing, external data enrichment, or production
  dashboard deployment.
- Name/entity standardization, linkage, or de-identification.

### Functional requirements

| ID | Requirement |
| --- | --- |
| FR-1 | Fail explicitly if the source file or any expected source column is missing. |
| FR-2 | Record source and cleaned row counts, source missing values, exact duplicates, date parse failures, invalid negative billing values, and cleaned missing values. |
| FR-3 | Write the cleaned records to `dataset/healthcare_dataset_cleaned.csv`; do not overwrite the source. |
| FR-4 | Generate aggregate dashboard data and charts for the available demographic, clinical, admission, time, and billing fields. |
| FR-5 | Make the analysis reproducible by running `python healthcare_analysis.py`. |

### Non-functional and governance requirements

- Preserve traceability to the supplied source and document every transformation.
- Do not publish or expose row-level patient names or other identifiable
  information through aggregate reporting.
- Validate the intended use and data authorization before sharing the cleaned
  row-level file; this analysis does not determine whether the input is
  de-identified or authorized for use.
- Clearly disclose missing data and analytical limitations.

## 6. Category-wise business questions

These are questions the available fields can support descriptively; they do not
presume a desired outcome.

### Admission volume and time

- How many admissions occur by month and year?
- Do admission counts vary across the observed months or years?
- Are the first and last observed months partial periods that should be excluded
  from like-for-like comparisons?

### Patient demographics

- What is the distribution of age and age group?
- How do admission counts vary by recorded gender and blood type?
- Do age or gender distributions differ across recorded medical conditions?

### Medical condition, medication, and test results

- Which medical conditions and medications are most frequently recorded?
- How are Normal, Abnormal, and Inconclusive test results distributed?
- How do recorded test-result categories vary by condition or age group?
- Are medication frequencies different across conditions?
- What additional clinical context is required before interpreting any of
  these associations?

### Admission type and length of stay

- How do Emergency, Urgent, and Elective admissions compare in volume?
- What are the average, median, and range of length of stay by admission type
  and medical condition?
- Are there zero or negative stays, or dates requiring review?

### Billing and insurance

- What are the mean, median, and spread of billed amounts by condition,
  admission type, and insurance provider?
- How much billing data is missing or invalid?
- Are observed billing differences affected by patient mix, service intensity,
  contract terms, or other factors not present in this dataset?

### Hospital and doctor

- Which hospital and doctor labels have the most records?
- How do admission volumes and billed amounts vary across these labels?
- What denominator, case-mix, and data-quality checks would be required before
  comparing entities?

### Data quality

- Are key fields missing, malformed, or outside expected ranges?
- How many exact duplicate rows exist, and what records are affected by
  invalid billing values?
- Do category labels require further normalization before comparison?

## 7. Data and cleaning decisions

The source has 15 fields: patient name, age, gender, blood type, medical
condition, admission date, doctor, hospital, insurance provider, billing amount,
room number, admission type, discharge date, medication, and test results.

- Exact duplicate rows are removed; this does not assert that repeated
  non-identical records for a person are duplicates.
- Negative billing amounts are retained as missing values rather than
  interpreted as valid charges.
- Dates are parsed with invalid values coerced to missing; numeric fields are
  converted similarly.
- Length of stay is calculated as discharge date minus admission date in days.
- Age groups are 13–25, 26–40, 41–60, and 61–89.
- String whitespace is trimmed. Other label/name normalization is not performed.

## 8. Milestone 1 findings and execution output

The following values were produced by running the supplied
`healthcare_analysis.py` and independently profiling its cleaned CSV with
Pandas:

| Measure | Observed result |
| --- | ---: |
| Source rows / columns | 55,500 / 15 |
| Source missing values | 0 across source columns |
| Exact duplicate source rows | 534 |
| Date parsing failures | 0 admission; 0 discharge |
| Negative billing values in source | 108 |
| Cleaned rows / columns | 54,966 / 19 |
| Missing billing values after cleaning | 106 |
| Negative length-of-stay records | 0 |
| Admission date range | 2019-05-08 to 2024-05-07 |
| Age range / mean | 13–89 / 51.54 years |
| Mean billed amount (non-missing) | 25,594.63 |
| Mean length of stay | 15.50 days |

The difference between 108 negative source billing rows and 106 cleaned missing
billing values is consistent with exact duplicate removal before invalid
amounts are set to missing. The cleaned stay values range from 1 to 30 days.
The medical-condition category counts range from 9,095 (Asthma) to 9,218
(Arthritis). Average billed amounts by condition range from 25,205.92 (Cancer)
to 25,859.22 (Obesity); this is descriptive and is not an adjusted cost
comparison.

The admission dates start and end mid-year, so the first and last calendar
periods are partial. No seasonality conclusion should be drawn without
like-for-like period treatment. The source values also do not define currency,
so billed-amount figures have no currency label here.

## 9. Deliverables

- Cleaned dataset: `dataset/healthcare_dataset_cleaned.csv`
- Data-quality report: `dataset/data_quality_report.json`
- Dashboard aggregates: `dashboard/dashboard_data.json`
- Static charts: `dashboard/charts/`
- Reproducible analysis and cleaning code: `healthcare_analysis.py`

## 10. Acceptance criteria

- The analysis runs from the project root using `python healthcare_analysis.py`.
- The original dataset remains unchanged and the cleaned dataset is written
  separately.
- The cleaned output has no exact duplicate rows, negative billing values, or
  negative length-of-stay values.
- The report and dashboard aggregates are generated and the expected charts
  are written.
- Counts and cleaning decisions in the report are reproducible from the
  source and cleaned files.

## 11. Approval gate

Milestone 1 is limited to analysis, requirements, EDA, cleaning, and saving the
cleaned dataset. No later milestone or additional product functionality is
included pending user approval.
