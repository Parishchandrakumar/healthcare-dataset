from pathlib import Path
import json

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "dataset"
ORIGINAL_PATH = DATA_DIR / "healthcare_dataset.csv"
CLEANED_PATH = DATA_DIR / "healthcare_dataset_cleaned.csv"
REPORT_PATH = DATA_DIR / "data_quality_report.json"
DASHBOARD_DATA_PATH = BASE_DIR / "dashboard" / "dashboard_data.json"
CHART_DIR = BASE_DIR / "dashboard" / "charts"

EXPECTED_COLUMNS = [
    "Name", "Age", "Gender", "Blood Type", "Medical Condition",
    "Date of Admission", "Doctor", "Hospital", "Insurance Provider",
    "Billing Amount", "Room Number", "Admission Type", "Discharge Date",
    "Medication", "Test Results",
]


def clean_healthcare_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    report = {
        "source_rows": int(len(df)),
        "source_columns": int(len(df.columns)),
        "source_missing_values": {c: int(v) for c, v in df.isna().sum().items()},
        "exact_duplicate_rows": int(df.duplicated().sum()),
    }

    cleaned = df.copy()
    for column in cleaned.select_dtypes(include=["object", "string"]).columns:
        cleaned[column] = cleaned[column].astype("string").str.strip()

    cleaned["Date of Admission"] = pd.to_datetime(
        cleaned["Date of Admission"], errors="coerce"
    )
    cleaned["Discharge Date"] = pd.to_datetime(
        cleaned["Discharge Date"], errors="coerce"
    )
    cleaned["Age"] = pd.to_numeric(cleaned["Age"], errors="coerce")
    cleaned["Billing Amount"] = pd.to_numeric(
        cleaned["Billing Amount"], errors="coerce"
    )
    cleaned["Room Number"] = pd.to_numeric(
        cleaned["Room Number"], errors="coerce"
    )

    report["admission_date_parse_failures"] = int(
        cleaned["Date of Admission"].isna().sum()
    )
    report["discharge_date_parse_failures"] = int(
        cleaned["Discharge Date"].isna().sum()
    )
    report["negative_billing_values"] = int(
        (cleaned["Billing Amount"] < 0).sum()
    )

    cleaned = cleaned.drop_duplicates().copy()
    cleaned.loc[cleaned["Billing Amount"] < 0, "Billing Amount"] = pd.NA

    cleaned["Length of Stay"] = (
        cleaned["Discharge Date"] - cleaned["Date of Admission"]
    ).dt.days
    cleaned["Age Group"] = pd.cut(
        cleaned["Age"],
        bins=[12, 25, 40, 60, 90],
        right=True,
        labels=["13-25", "26-40", "41-60", "61-89"],
    )
    cleaned["Admission Year"] = cleaned["Date of Admission"].dt.year
    cleaned["Admission Month"] = cleaned["Date of Admission"].dt.to_period("M").astype("string")

    report["cleaned_rows"] = int(len(cleaned))
    report["cleaned_missing_values"] = {
        c: int(v) for c, v in cleaned.isna().sum().items()
    }
    report["negative_stay_values"] = int(
        (cleaned["Length of Stay"] < 0).sum()
    )
    return cleaned, report


def count_values(df: pd.DataFrame, column: str) -> dict:
    return (
        df[column]
        .dropna()
        .value_counts()
        .sort_index()
        .rename_axis("label")
        .reset_index(name="count")
        .to_dict(orient="records")
    )


def save_dashboard_data(df: pd.DataFrame) -> dict:
    billing = df["Billing Amount"].dropna()
    length_of_stay = df["Length of Stay"].dropna()

    monthly = (
        df.groupby("Admission Month", observed=False)
        .size()
        .reset_index(name="count")
        .sort_values("Admission Month")
    )

    top_hospitals = (
        df["Hospital"].dropna()
        .value_counts()
        .head(10)
        .rename_axis("label")
        .reset_index(name="count")
        .to_dict(orient="records")
    )

    billing_by_condition = (
        df.groupby("Medical Condition", observed=False)["Billing Amount"]
        .mean()
        .dropna()
        .sort_values(ascending=False)
        .rename_axis("label")
        .reset_index(name="value")
        .to_dict(orient="records")
    )

    dashboard = {
        "kpis": {
            "total_patients": int(len(df)),
            "average_age": round(float(df["Age"].mean()), 1),
            "average_billing": round(float(billing.mean()), 2),
            "average_stay": round(float(length_of_stay.mean()), 1),
        },
        "gender": count_values(df, "Gender"),
        "medical_conditions": count_values(df, "Medical Condition"),
        "admission_types": count_values(df, "Admission Type"),
        "test_results": count_values(df, "Test Results"),
        "insurance": count_values(df, "Insurance Provider"),
        "blood_types": count_values(df, "Blood Type"),
        "age_groups": count_values(df, "Age Group"),
        "monthly_admissions": monthly.to_dict(orient="records"),
        "top_hospitals": top_hospitals,
        "billing_by_condition": billing_by_condition,
    }

    DASHBOARD_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DASHBOARD_DATA_PATH.write_text(
        json.dumps(dashboard, indent=2),
        encoding="utf-8",
    )
    return dashboard


def save_static_charts(df: pd.DataFrame) -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(df["Age"], bins=20, kde=True, ax=ax)
    ax.set(title="Age Distribution", xlabel="Age", ylabel="Patients")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "age_distribution.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    df["Medical Condition"].value_counts().sort_values().plot(
        kind="barh", ax=ax, color="#4f46e5"
    )
    ax.set(title="Patients by Medical Condition", xlabel="Patients", ylabel="")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "medical_conditions.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    (
        df.dropna(subset=["Billing Amount"])
        .groupby("Medical Condition", observed=False)["Billing Amount"]
        .mean()
        .sort_values()
        .plot(kind="barh", ax=ax, color="#0891b2")
    )
    ax.set(title="Average Billing by Medical Condition", xlabel="Average Billing Amount", ylabel="")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "billing_by_condition.png", dpi=150)
    plt.close(fig)

    monthly = df.groupby("Admission Month", observed=False).size()
    fig, ax = plt.subplots(figsize=(12, 5))
    monthly.sort_index().plot(ax=ax, marker="o", color="#0f766e")
    ax.set(title="Monthly Admission Trend", xlabel="Month", ylabel="Admissions")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "monthly_admissions.png", dpi=150)
    plt.close(fig)


def main() -> None:
    if not ORIGINAL_PATH.exists():
        raise FileNotFoundError(f"Original dataset not found: {ORIGINAL_PATH}")

    original = pd.read_csv(ORIGINAL_PATH)
    missing_columns = [c for c in EXPECTED_COLUMNS if c not in original.columns]
    if missing_columns:
        raise ValueError(f"Missing expected columns: {missing_columns}")

    cleaned, report = clean_healthcare_data(original)
    cleaned.to_csv(CLEANED_PATH, index=False)
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    save_dashboard_data(cleaned)
    save_static_charts(cleaned)

    print(f"Original rows: {report['source_rows']}")
    print(f"Cleaned rows: {report['cleaned_rows']}")
    print(f"Exact duplicate rows removed: {report['exact_duplicate_rows']}")
    print(f"Negative billing values replaced with missing: {report['negative_billing_values']}")
    print(f"Cleaned dataset: {CLEANED_PATH}")
    print(f"Dashboard data: {DASHBOARD_DATA_PATH}")


if __name__ == "__main__":
    main()
