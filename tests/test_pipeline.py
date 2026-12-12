from pathlib import Path
import pandas as pd
from pandas.testing import assert_frame_equal

from etl.pipeline import run_pipeline

def test_full_dataset_matches_fixed_expected_output(tmp_path):
    root = Path(__file__).resolve().parents[1]

    metrics = run_pipeline(
        root / "data/nhanes_data_small.csv",
        tmp_path
    )

    actual = pd.read_csv(tmp_path / "income_summary.csv")
    expected = pd.read_csv(
        root / "expected/income_summary_full.csv"
    )

    assert_frame_equal(actual, expected, check_dtype=False)

    assert metrics["rows_read"] == 19931
    assert metrics["rows_written"] == 8902
    assert metrics["summary_groups_written"] == 14