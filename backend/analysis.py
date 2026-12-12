"""Reusable descriptive analysis functions for cleaned healthcare admissions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


REQUIRED_COLUMNS = {
    "Age",
    "Gender",
    "Blood Type",
    "Medical Condition",
    "Date of Admission",
    "Discharge Date",
    "Doctor",
    "Hospital",
    "Insurance Provider",
    "Billing Amount",
    "Admission Type",
    "Medication",
    "Test Results",
}


def load_cleaned_data(path: Path | str) -> pd.DataFrame:
    """Load a cleaned CSV, validate its required fields, and derive date fields."""
    csv_path = Path(path)
    if not csv_path.is_file():
        raise FileNotFoundError(f"Cleaned dataset not found: {csv_path}")

    df = pd.read_csv(csv_path)
    missing_columns = sorted(REQUIRED_COLUMNS.difference(df.columns))
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {missing_columns}")
    if df.empty:
        raise ValueError(f"Cleaned dataset has no records: {csv_path}")

    for column in ("Date of Admission", "Discharge Date"):
        df[column] = pd.to_datetime(df[column], errors="coerce")
    for column in ("Age", "Billing Amount"):
        df[column] = pd.to_numeric(df[column], errors="coerce")

    if "Length of Stay" not in df.columns:
        df["Length of Stay"] = (
            df["Discharge Date"] - df["Date of Admission"]
        ).dt.days
    else:
        df["Length of Stay"] = pd.to_numeric(
            df["Length of Stay"], errors="coerce"
        )

    if "Age Group" not in df.columns:
        df["Age Group"] = pd.cut(
            df["Age"],
            bins=[12, 25, 40, 60, 90],
            labels=["13-25", "26-40", "41-60", "61-89"],
        )
    return df


def _round_metric(value: Any, digits: int = 2) -> float | None:
    if pd.isna(value):
        return None
    return round(float(value), digits)


def _category_counts(df: pd.DataFrame, column: str) -> list[dict[str, Any]]:
    counts = df[column].fillna("(Missing)").astype("string").value_counts()
    total = int(counts.sum())
    return [
        {
            "label": str(label),
            "count": int(count),
            "share_pct": _round_metric(count / total * 100),
        }
        for label, count in counts.items()
    ]


def calculate_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Calculate dataset-level operational and data-quality KPIs."""
    admission_dates = df["Date of Admission"].dropna()
    billing = df["Billing Amount"].dropna()
    stays = df["Length of Stay"].dropna()
    abnormal_count = int(df["Test Results"].eq("Abnormal").sum())
    admission_count = int(len(df))

    return {
        "total_admissions": admission_count,
        "average_age_years": _round_metric(df["Age"].mean()),
        "median_age_years": _round_metric(df["Age"].median()),
        "average_billing_amount": _round_metric(billing.mean()),
        "median_billing_amount": _round_metric(billing.median()),
        "billing_amount_missing_records": int(df["Billing Amount"].isna().sum()),
        "billing_amount_missing_pct": _round_metric(
            df["Billing Amount"].isna().mean() * 100
        ),
        "average_length_of_stay_days": _round_metric(stays.mean()),
        "median_length_of_stay_days": _round_metric(stays.median()),
        "abnormal_test_result_records": abnormal_count,
        "abnormal_test_result_pct": _round_metric(
            abnormal_count / admission_count * 100 if admission_count else 0
        ),
        "admission_date_missing_records": int(
            df["Date of Admission"].isna().sum()
        ),
        "admission_date_start": (
            admission_dates.min().date().isoformat()
            if not admission_dates.empty
            else None
        ),
        "admission_date_end": (
            admission_dates.max().date().isoformat()
            if not admission_dates.empty
            else None
        ),
        "unique_hospitals": int(df["Hospital"].nunique(dropna=True)),
        "unique_doctors": int(df["Doctor"].nunique(dropna=True)),
        "unique_insurance_providers": int(
            df["Insurance Provider"].nunique(dropna=True)
        ),
    }


def build_analysis_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Build reusable grouped tables for business analysis and visualization."""
    dated = df.loc[df["Date of Admission"].notna()].copy()
    dated["Admission Year"] = dated["Date of Admission"].dt.year
    dated["Admission Month"] = dated["Date of Admission"].dt.strftime("%Y-%m")

    admissions_by_year = (
        dated.groupby("Admission Year").size().rename("admissions").reset_index()
    )
    admissions_by_month = (
        dated.groupby("Admission Month")
        .size()
        .rename("admissions")
        .reset_index()
        .sort_values("Admission Month")
    )

    condition_counts = (
        df.groupby("Medical Condition", dropna=False)
        .size()
        .rename("admissions")
        .reset_index()
        .sort_values("admissions", ascending=False)
    )
    condition_counts["share_pct"] = (
        condition_counts["admissions"] / len(df) * 100
    ).round(2)

    billing_by_condition = _billing_summary(df, "Medical Condition")
    billing_by_insurance = _billing_summary(df, "Insurance Provider")
    billing_by_admission_type = _billing_summary(df, "Admission Type")

    los_by_admission_type = (
        df.groupby("Admission Type", dropna=False)
        .agg(
            admissions=("Admission Type", "size"),
            mean_stay_days=("Length of Stay", "mean"),
            median_stay_days=("Length of Stay", "median"),
            minimum_stay_days=("Length of Stay", "min"),
            maximum_stay_days=("Length of Stay", "max"),
        )
        .reset_index()
    )
    for column in ("mean_stay_days", "median_stay_days"):
        los_by_admission_type[column] = los_by_admission_type[column].round(2)

    test_results_by_condition = (
        df.groupby(["Medical Condition", "Test Results"], dropna=False)
        .size()
        .rename("admissions")
        .reset_index()
    )
    condition_totals = test_results_by_condition.groupby(
        "Medical Condition"
    )["admissions"].transform("sum")
    test_results_by_condition["condition_share_pct"] = (
        test_results_by_condition["admissions"] / condition_totals * 100
    ).round(2)

    age_group_by_condition = _cross_tab(
        df, "Medical Condition", "Age Group"
    )
    gender_by_condition = _cross_tab(
        df, "Medical Condition", "Gender"
    )
    length_of_stay_by_condition = (
        df.groupby("Medical Condition", dropna=False)
        .agg(
            admissions=("Medical Condition", "size"),
            mean_stay_days=("Length of Stay", "mean"),
            median_stay_days=("Length of Stay", "median"),
            minimum_stay_days=("Length of Stay", "min"),
            maximum_stay_days=("Length of Stay", "max"),
        )
        .reset_index()
    )
    length_of_stay_by_condition[
        ["mean_stay_days", "median_stay_days"]
    ] = length_of_stay_by_condition[
        ["mean_stay_days", "median_stay_days"]
    ].round(2)

    medication_by_condition = (
        df.groupby(["Medical Condition", "Medication"], dropna=False)
        .size()
        .rename("admissions")
        .reset_index()
        .sort_values(["Medical Condition", "admissions"], ascending=[True, False])
    )

    hospital_volume = _entity_volume(df, "Hospital")
    doctor_volume = _entity_volume(df, "Doctor")
    billing_by_hospital_top10 = (
        _billing_summary(df, "Hospital")
        .sort_values("admissions", ascending=False)
        .head(10)
    )
    billing_by_doctor_top10 = (
        _billing_summary(df, "Doctor")
        .sort_values("admissions", ascending=False)
        .head(10)
    )

    admissions_by_age_group = _category_counts(df, "Age Group")
    admissions_by_gender = _category_counts(df, "Gender")
    admissions_by_blood_type = _category_counts(df, "Blood Type")
    admissions_by_medication = _category_counts(df, "Medication")
    admissions_by_test_result = _category_counts(df, "Test Results")
    admissions_by_type = _category_counts(df, "Admission Type")

    return {
        "admissions_by_year": admissions_by_year,
        "admissions_by_month": admissions_by_month,
        "admissions_by_condition": condition_counts,
        "admissions_by_age_group": pd.DataFrame(admissions_by_age_group),
        "admissions_by_gender": pd.DataFrame(admissions_by_gender),
        "admissions_by_blood_type": pd.DataFrame(admissions_by_blood_type),
        "admissions_by_medication": pd.DataFrame(admissions_by_medication),
        "admissions_by_test_result": pd.DataFrame(admissions_by_test_result),
        "admissions_by_type": pd.DataFrame(admissions_by_type),
        "billing_by_condition": billing_by_condition,
        "billing_by_insurance": billing_by_insurance,
        "billing_by_admission_type": billing_by_admission_type,
        "length_of_stay_by_admission_type": los_by_admission_type,
        "length_of_stay_by_condition": length_of_stay_by_condition,
        "test_results_by_condition": test_results_by_condition,
        "age_group_by_condition": age_group_by_condition,
        "gender_by_condition": gender_by_condition,
        "medication_by_condition": medication_by_condition,
        "hospital_volume_top10": hospital_volume,
        "doctor_volume_top10": doctor_volume,
        "billing_by_hospital_top10": billing_by_hospital_top10,
        "billing_by_doctor_top10": billing_by_doctor_top10,
    }


def _cross_tab(
    df: pd.DataFrame, group_column: str, category_column: str
) -> pd.DataFrame:
    cross_tab = (
        df.groupby([group_column, category_column], dropna=False)
        .size()
        .rename("admissions")
        .reset_index()
    )
    group_totals = cross_tab.groupby(group_column)["admissions"].transform("sum")
    cross_tab["group_share_pct"] = (
        cross_tab["admissions"] / group_totals * 100
    ).round(2)
    return cross_tab


def _billing_summary(df: pd.DataFrame, group_column: str) -> pd.DataFrame:
    summary = (
        df.groupby(group_column, dropna=False)
        .agg(
            admissions=(group_column, "size"),
            billable_records=("Billing Amount", "count"),
            missing_billing_records=("Billing Amount", lambda values: int(values.isna().sum())),
            mean_billing_amount=("Billing Amount", "mean"),
            median_billing_amount=("Billing Amount", "median"),
        )
        .reset_index()
        .sort_values("mean_billing_amount", ascending=False, na_position="last")
    )
    summary[["mean_billing_amount", "median_billing_amount"]] = summary[
        ["mean_billing_amount", "median_billing_amount"]
    ].round(2)
    return summary


def _entity_volume(df: pd.DataFrame, column: str) -> pd.DataFrame:
    return (
        df.groupby(column, dropna=False)
        .size()
        .rename("admissions")
        .reset_index()
        .sort_values("admissions", ascending=False)
        .head(10)
    )


def answer_business_questions(
    df: pd.DataFrame,
    kpis: dict[str, Any],
    tables: dict[str, pd.DataFrame],
    source_quality: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Summarize supported BRD questions using values calculated from the data."""
    condition_counts = tables["admissions_by_condition"]
    age_groups = tables["admissions_by_age_group"]
    genders = tables["admissions_by_gender"]
    medications = tables["admissions_by_medication"]
    test_results = tables["admissions_by_test_result"]
    admission_types = tables["admissions_by_type"]
    years = tables["admissions_by_year"]
    months = tables["admissions_by_month"]

    valid_admission_dates = df["Date of Admission"].dropna()
    if valid_admission_dates.empty:
        complete_years = years.iloc[0:0]
    else:
        year_starts = pd.to_datetime(
            years["Admission Year"].astype(str) + "-01-01"
        )
        year_ends = pd.to_datetime(
            years["Admission Year"].astype(str) + "-12-31"
        )
        is_complete_year = (
            (year_starts >= valid_admission_dates.min())
            & (year_ends <= valid_admission_dates.max())
        )
        complete_years = years.loc[is_complete_year]

    most_common_condition = condition_counts.iloc[0]
    least_common_condition = condition_counts.iloc[-1]
    most_common_age_group = age_groups.sort_values("count", ascending=False).iloc[0]
    most_common_medication = medications.sort_values("count", ascending=False).iloc[0]
    most_common_admission_type = admission_types.sort_values(
        "count", ascending=False
    ).iloc[0]
    abnormal = test_results.loc[test_results["label"].eq("Abnormal")]
    abnormal_count = int(abnormal["count"].sum()) if not abnormal.empty else 0

    return {
        "admission_volume_and_time": {
            "answer": (
                f"{kpis['total_admissions']:,} cleaned admission records span "
                f"{kpis['admission_date_start']} through {kpis['admission_date_end']}."
            ),
            "annual_counts": _records(complete_years),
            "note": (
                "The first and last observed calendar years are partial; "
                "annual comparison excludes them. The first and last months "
                "are also partial periods."
            ),
        },
        "patient_demographics": {
            "most_common_age_group": _record(most_common_age_group),
            "age_group_counts": _records(age_groups),
            "gender_counts": _records(genders),
            "blood_type_counts": _records(tables["admissions_by_blood_type"]),
            "age_group_by_condition": _records(
                tables["age_group_by_condition"]
            ),
            "gender_by_condition": _records(tables["gender_by_condition"]),
            "answer": (
                f"The largest recorded age group is {most_common_age_group['label']} "
                f"({int(most_common_age_group['count']):,}); gender totals are "
                "nearly even. Condition-level age and gender distributions are "
                "available in the attached cross-tabs."
            ),
        },
        "condition_medication_and_test_results": {
            "most_common_condition": _record(most_common_condition),
            "least_common_condition": _record(least_common_condition),
            "most_common_medication": _record(most_common_medication),
            "medication_counts": _records(medications),
            "test_result_counts": _records(test_results),
            "abnormal_test_result_records": abnormal_count,
            "abnormal_test_result_pct": kpis["abnormal_test_result_pct"],
            "test_results_by_condition": _records(
                tables["test_results_by_condition"]
            ),
            "medication_by_condition": _records(
                tables["medication_by_condition"]
            ),
            "note": (
                "Counts and co-occurrences are descriptive; they do not show "
                "treatment effectiveness or explain test outcomes."
            ),
        },
        "admission_type_and_length_of_stay": {
            "admission_type_counts": _records(admission_types),
            "length_of_stay_by_admission_type": _records(
                tables["length_of_stay_by_admission_type"]
            ),
            "length_of_stay_by_condition": _records(
                tables["length_of_stay_by_condition"]
            ),
            "average_length_of_stay_days": kpis[
                "average_length_of_stay_days"
            ],
            "negative_stay_records": int((df["Length of Stay"] < 0).sum()),
            "zero_stay_records": int((df["Length of Stay"] == 0).sum()),
        },
        "billing_and_insurance": {
            "average_billing_amount": kpis["average_billing_amount"],
            "median_billing_amount": kpis["median_billing_amount"],
            "missing_billing_records": kpis["billing_amount_missing_records"],
            "billing_by_condition": _records(tables["billing_by_condition"]),
            "billing_by_insurance": _records(tables["billing_by_insurance"]),
            "billing_by_admission_type": _records(
                tables["billing_by_admission_type"]
            ),
            "billing_by_top_hospitals": _records(
                tables["billing_by_hospital_top10"]
            ),
            "billing_by_top_doctors": _records(
                tables["billing_by_doctor_top10"]
            ),
            "note": (
                "The dataset does not identify a currency or provide case-mix, "
                "service, contract, or payment-adjustment details. Differences "
                "are unadjusted descriptive comparisons."
            ),
        },
        "hospital_and_doctor": {
            "unique_hospital_labels": kpis["unique_hospitals"],
            "unique_doctor_labels": kpis["unique_doctors"],
            "top_hospitals_by_record_count": _records(
                tables["hospital_volume_top10"]
            ),
            "top_doctors_by_record_count": _records(tables["doctor_volume_top10"]),
            "top_hospitals_billing_summary": _records(
                tables["billing_by_hospital_top10"]
            ),
            "top_doctors_billing_summary": _records(
                tables["billing_by_doctor_top10"]
            ),
            "note": (
                "Record counts are not quality or performance measures and "
                "are not adjusted for volume, case mix, or reporting practices."
            ),
        },
        "data_quality": {
            "source_rows": (
                source_quality.get("source_rows") if source_quality else None
            ),
            "exact_duplicate_source_rows": (
                source_quality.get("exact_duplicate_rows")
                if source_quality
                else None
            ),
            "negative_billing_source_rows": (
                source_quality.get("negative_billing_values")
                if source_quality
                else None
            ),
            "admission_date_parse_failures": (
                source_quality.get("admission_date_parse_failures")
                if source_quality
                else None
            ),
            "discharge_date_parse_failures": (
                source_quality.get("discharge_date_parse_failures")
                if source_quality
                else None
            ),
            "admission_date_missing_records": kpis[
                "admission_date_missing_records"
            ],
            "billing_amount_missing_records": kpis[
                "billing_amount_missing_records"
            ],
            "negative_stay_records": int((df["Length of Stay"] < 0).sum()),
            "zero_stay_records": int((df["Length of Stay"] == 0).sum()),
            "annual_counts_including_partial_years": _records(years),
            "monthly_counts": _records(months),
        },
    }


def _record(row: pd.Series) -> dict[str, Any]:
    return {str(key): _native(value) for key, value in row.to_dict().items()}


def _records(frame: pd.DataFrame) -> list[dict[str, Any]]:
    return [_record(row) for _, row in frame.iterrows()]


def _native(value: Any) -> Any:
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    return value


def build_visualization_data(
    kpis: dict[str, Any], tables: dict[str, pd.DataFrame]
) -> dict[str, Any]:
    """Return chart-ready labels and series without patient-level records."""
    series_keys = (
        "admissions_by_year",
        "admissions_by_month",
        "admissions_by_condition",
        "admissions_by_age_group",
        "admissions_by_gender",
        "admissions_by_test_result",
        "admissions_by_type",
        "billing_by_condition",
        "billing_by_insurance",
        "billing_by_hospital_top10",
        "billing_by_doctor_top10",
        "length_of_stay_by_admission_type",
        "length_of_stay_by_condition",
        "test_results_by_condition",
        "age_group_by_condition",
        "gender_by_condition",
    )
    return {
        "kpis": kpis,
        "charts": {
            key: _records(tables[key])
            for key in series_keys
        },
    }


def run_analysis(
    input_path: Path | str,
    output_dir: Path | str,
    quality_report_path: Path | str | None = None,
) -> dict[str, Any]:
    """Run analysis and export reusable business and visualization outputs."""
    df = load_cleaned_data(input_path)
    kpis = calculate_kpis(df)
    tables = build_analysis_tables(df)
    source_quality = _load_quality_report(quality_report_path)
    source_quality_summary = (
        {
            key: source_quality.get(key)
            for key in (
                "source_rows",
                "source_columns",
                "exact_duplicate_rows",
                "admission_date_parse_failures",
                "discharge_date_parse_failures",
                "negative_billing_values",
                "cleaned_rows",
            )
        }
        if source_quality is not None
        else None
    )
    results = {
        "source_file": Path(input_path).name,
        "kpis": kpis,
        "business_question_answers": answer_business_questions(
            df, kpis, tables, source_quality
        ),
        "source_data_quality": source_quality_summary,
        "limitations": [
            "The dataset contains admission records, not a verified unique-patient identifier.",
            "The observed first and last calendar years and months are partial periods.",
            "Billing currency and payment adjustments are not specified.",
            "The data does not support causal, clinical-outcome, or quality-of-care conclusions.",
            "Hospital and doctor comparisons are unadjusted record counts, not performance ratings.",
        ],
    }
    visualization_data = build_visualization_data(kpis, tables)
    export_results(results, visualization_data, tables, Path(output_dir))
    return results


def _load_quality_report(path: Path | str | None) -> dict[str, Any] | None:
    if path is None:
        return None
    report_path = Path(path)
    if not report_path.is_file():
        raise FileNotFoundError(f"Data-quality report not found: {report_path}")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if not isinstance(report, dict):
        raise ValueError(f"Data-quality report must contain a JSON object: {report_path}")
    return report


def export_results(
    results: dict[str, Any],
    visualization_data: dict[str, Any],
    tables: dict[str, pd.DataFrame],
    output_dir: Path,
) -> None:
    """Write JSON and CSV outputs, creating the destination folder as needed."""
    output_dir.mkdir(parents=True, exist_ok=True)
    _write_json(output_dir / "business_analysis.json", results)
    _write_json(output_dir / "visualization_data.json", visualization_data)

    kpi_rows = [
        {"metric": name, "value": value}
        for name, value in results["kpis"].items()
    ]
    pd.DataFrame(kpi_rows).to_csv(output_dir / "kpis.csv", index=False)
    for name, table in tables.items():
        table.to_csv(output_dir / f"{name}.csv", index=False)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )
