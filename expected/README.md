# Fixed expected output

`income_summary_sample.csv` is the expected summary for the first 200 data rows
of the supplied `nhanes_data_small.csv`. The sample is fixed, not a live download
or a random sample. `income_summary_full.csv` is the corresponding full-file
summary. Both were independently checked using Python's standard-library CSV and
statistics tools, separate from the pandas pipeline. The tests also use a tiny
hand-calculated example, so correctness is not based only on a saved snapshot.

The sample reads 200 records, excludes 113 records, removes zero duplicate valid
IDs, keeps 87 records, and writes 14 income groups. The full input reads 19,931
records, excludes 11,029, removes zero duplicate valid IDs, keeps 8,902 records,
and writes 14 income groups.

`rows_excluded` includes people outside the adult age range and records missing
or failing validation of the selected fields. It does not mean every excluded
record is an error in NHANES. Broad income responses are retained as their own
groups. No population survey weighting is performed.
