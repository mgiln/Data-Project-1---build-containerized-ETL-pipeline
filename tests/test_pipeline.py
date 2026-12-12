"""5 sample tests"""

import json
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal
import pytest

from etl.pipeline import extract, transform, load, run_pipeline


FIXED_CSV = '''id,age,annual_household_income,total_daily_steps,general_health_condition
1,25," $ 0 to $ 4,999 ",1000, fair
2,35,"$0 to $4,999",3000,Good
2,35,"$0 to $4,999",3000,Good
3,17,"$0 to $4,999",2000,Excellent
4,40,"$100,000 and Over",NA,Poor
5,45,"$100,000 and Over",5000,Poor
'''


@pytest.fixture
def input_csv(tmp_path):
    """Create the same six row CSV in a temporary folder for each test"""
    path = tmp_path / "input.csv"
    path.write_text(FIXED_CSV, encoding="utf-8")
    return path


def expected_summary():
    """calculated answers, separate from the pipeline"""
    return pd.DataFrame(
        [
            ["$0 to $4,999", 2, 2000.0, 2000.0, 50.0],
            ["$100,000 and Over", 1, 5000.0, 5000.0, 100.0],
        ],
        columns=[
            "annual_household_income",
            "sample_size",
            "mean_daily_steps",
            "median_daily_steps",
            "percent_fair_or_poor_health",
        ],
    )


def test_extraction_reads_known_records_and_fields(input_csv):
    raw = extract(input_csv)

    assert len(raw) == 6
    assert raw.columns.tolist() == [
        "id", "age", "annual_household_income",
        "total_daily_steps", "general_health_condition",
    ]
    assert raw.iloc[0]["id"] == "1"
    assert raw.iloc[0]["total_daily_steps"] == "1000"


def test_transformation_cleans_and_summarizes_correctly(input_csv):
    cleaned, summary, metrics = transform(extract(input_csv))

    assert cleaned["id"].tolist() == [1, 2, 5]
    assert cleaned.iloc[0]["annual_household_income"] == "$0 to $4,999"
    assert cleaned.iloc[0]["general_health_condition"] == "Fair"
    assert cleaned["is_fair_or_poor"].tolist() == [1, 0, 1]
    assert pd.api.types.is_integer_dtype(cleaned["age"])
    assert pd.api.types.is_numeric_dtype(cleaned["total_daily_steps"])
    assert metrics["duplicate_rows_removed"] == 1
    assert_frame_equal(summary, expected_summary(), check_dtype=False)


def test_missing_invalid_and_nonadult_records_are_excluded():
    raw = pd.DataFrame({
        "id": ["10", "11", "12", "13"],
        "age": ["30", "30", "17", "30"],
        "annual_household_income": ["$0 to $4,999"] * 4,
        "total_daily_steps": ["NA", "-1", "1000", "0"],
        "general_health_condition": ["Good"] * 4,
    }, dtype="string")

    cleaned, summary, metrics = transform(raw)

    # missing information and children are excluded
    assert cleaned["id"].tolist() == [13]
    assert metrics["rows_excluded"] == 3
    assert summary.iloc[0]["sample_size"] == 1
    assert summary.iloc[0]["mean_daily_steps"] == 0


def test_loading_saves_expected_fields_and_values(input_csv, tmp_path):
    cleaned, summary, _ = transform(extract(input_csv))
    destination = tmp_path / "saved_results"
    load(cleaned, summary, destination)

    saved_summary = pd.read_csv(destination / "income_summary.csv")