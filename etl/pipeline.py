"""""
A summary of total daily steps in adults and reported health by household income.
"""

import argparse
import json
from pathlib import Path
from time import perf_counter

import pandas as pd


REQUIRED_COLUMNS = [
    "id",
    "age",
    "annual_household_income",
    "total_daily_steps",
    "general_health_condition",
]

# There is a overlap between income responses: under $20,000 and $20,000 and over. They are preserved as separate reponses rather than duplicates.

INCOME_ORDER = [
    "$0 to $4,999",
    "$5,000 to $9,999",
    "$10,000 to $14,999",
    "$15,000 to $19,999",
    "$20,000 to $24,999",
    "$25,000 to $34,999",
    "$35,000 to $44,999",
    "$45,000 to $54,999",
    "$55,000 to $64,999",
    "$65,000 to $74,999",
    "$75,000 to $99,999",
    "$100,000 and Over",
    "Under $20,000",
    "$20,000 and Over",
]

HEALTH_LABELS = {
    "excellent": "Excellent",
    "very good": "Very good",
    "good": "Good",
    "fair": "Fair",
    "poor": "Poor",
}


def extract(input_path: str | Path) -> pd.DataFrame:
    """Read the CSV as strings and require the columns used by the pipeline"""
    raw = pd.read_csv(input_path, dtype="string")
    missing = sorted(set(REQUIRED_COLUMNS) - set(raw.columns))
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    return raw


def transform(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """normalize values, keep valid records, and summarize"""

    cleaned = raw.loc[:, REQUIRED_COLUMNS].copy()
    for column in ["id", "age", "total_daily_steps"]:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    cleaned["annual_household_income"] = (
        cleaned["annual_household_income"]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.replace("$ ", "$", regex=False)
    )
    cleaned["general_health_condition"] = (
        cleaned["general_health_condition"]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.lower()
        .map(HEALTH_LABELS)
    )

    valid = (
        cleaned["id"].between(1, 10**12)
        & cleaned["id"].mod(1).eq(0)
        & cleaned["age"].between(18, 120)
        & cleaned["age"].mod(1).eq(0)
        & cleaned["total_daily_steps"].ge(0)
        & cleaned["total_daily_steps"].lt(float("inf"))
        & cleaned["annual_household_income"].isin(INCOME_ORDER)
        & cleaned["general_health_condition"].notna()
    ).fillna(False)
    rows_excluded = int((~valid).sum())
    cleaned = cleaned.loc[valid].copy()
    before_duplicates = len(cleaned)
    cleaned = cleaned.drop_duplicates(subset="id", keep="first").copy()
    duplicate_rows_removed = before_duplicates - len(cleaned)

    cleaned[["id", "age"]] = cleaned[["id", "age"]].astype("int64")
    cleaned["is_fair_or_poor"] = (
        cleaned["general_health_condition"].isin(["Fair", "Poor"]).astype("int64")
    )
    cleaned = cleaned.sort_values("id").reset_index(drop=True)

    summary = (
        cleaned.groupby("annual_household_income", sort=False)
        .agg(
            sample_size=("id", "nunique"),
            mean_daily_steps=("total_daily_steps", "mean"),
            median_daily_steps=("total_daily_steps", "median"),
            percent_fair_or_poor_health=("is_fair_or_poor", "mean"),
        )
        .reset_index()
    )
    summary["percent_fair_or_poor_health"] *= 100
    numeric_summary = [
        "mean_daily_steps", "median_daily_steps", "percent_fair_or_poor_health"
    ]
    summary[numeric_summary] = summary[numeric_summary].round(2)
    summary["sample_size"] = summary["sample_size"].astype("int64")
    summary["_order"] = summary["annual_household_income"].map(
        {label: index for index, label in enumerate(INCOME_ORDER)}
    )
    summary = summary.sort_values("_order").drop(columns="_order").reset_index(drop=True)

    metrics = {
        "rows_read": len(raw),
        "rows_excluded": rows_excluded,
        "duplicate_rows_removed": duplicate_rows_removed,
        "rows_written": len(cleaned),
        "summary_groups_written": len(summary),
    }
    return cleaned, summary, metrics


def load(cleaned: pd.DataFrame, summary: pd.DataFrame, output_dir: str | Path) -> None:
    """write CSV files to the requested directory, and creating it when necessary"""
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(destination / "cleaned_nhanes.csv", index=False, lineterminator="\n")
    summary.to_csv(
        destination / "income_summary.csv",
        index=False,
        float_format="%.2f",
        lineterminator="\n",
    )


def run_pipeline(input_path: str | Path, output_dir: str | Path) -> dict:
    """run all ETL stages and save them after the CSV files have been written"""
    started = perf_counter()
    raw = extract(input_path)
    cleaned, summary, metrics = transform(raw)
    load(cleaned, summary, output_dir)
    # Includes extraction, transformation and both CSV writes; the tiny metrics
    # JSON write itself is outside the measured interval.
    metrics["elapsed_seconds"] = round(perf_counter() - started, 6)
    (Path(output_dir) / "run_metrics.json").write_text(
        json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
    )
    return metrics


def main() -> None:
    """can accept personal choice of where the input or output saves"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/nhanes_data_small.csv")
    parser.add_argument("--output", default="output")
    args = parser.parse_args()
    metrics = run_pipeline(args.input, args.output)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
