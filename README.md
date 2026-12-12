# NHANES ETL Pipeline

This Docker pipeline reads NHANES data, cleans and filters adult records, removes duplicate IDs, and summarizes daily steps and reported health by household income.

## Data Source

The project uses the provided `nhanes_data_small.csv`, containing 19,931 records derived from CDC/NCHS NHANES data.

## Setup

Install and start Docker. Run the commands below from the repository root using Ubuntu/WSL or Bash.

Place the dataset at `data/nhanes_data_small.csv`. No API keys or environment variables are required.

## Build

```bash
docker build -t nhanes-etl:1.0 .
```

## Run

```bash
mkdir -p output
docker run --rm \
  --mount "type=bind,source=$(pwd)/data,target=/app/data,readonly" \
  --mount "type=bind,source=$(pwd)/output,target=/app/output" \
  nhanes-etl:1.0 \
  python -m etl.pipeline \
  --input /app/data/nhanes_data_small.csv \
  --output /app/output
```

## Test

```bash
docker run --rm nhanes-etl:1.0 python -m pytest -q
```

## Output

Results are saved in the local `output/` folder and remain available after the container exits:

- `cleaned_nhanes.csv`: cleaned participant records.
- `income_summary.csv`: summaries by household income.
- `run_metrics.json`: record counts and execution time.

Expected full-dataset results are included in `expected/income_summary_full.csv`. Summaries are unweighted descriptions of the retained records.

## Architecture

![Pipeline architecture](assets/architecture.jpeg)

## License and Credits

Project code uses the MIT license; see `LICENSE`.

Original survey: CDC/NCHS NHANES. 