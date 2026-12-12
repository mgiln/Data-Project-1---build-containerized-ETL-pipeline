# NHANES adult activity and income ETL

This pipeline reads NHANES CSV, cleans the fields needed for an
adult analysis, and saves daily steps and reported health summaries by annual household income. It uses one Docker container and needs no application account, API key, database, environment variables, or host Python installation.


## Data

- `data/nhanes_data_small.csv`: the supplied 19,931-record, 14-column dataset,
  included unchanged.


Only `id`, `age`, `annual_household_income`, `total_daily_steps`, and
`general_health_condition` are required. Other columns are remained the same in the data but are not used.

## Transformations

1. Convert ID, age, and daily steps to numeric values and requrie whole number IDs
   nonnegative daily steps, a valid income label, and a valid health
   label. Missing required data values are excluded instead of being replaced by 0.
2. Trim and remove whitespace, normalize dollar sign spacing in income labels,
   and normalize health labels: `$ 0 to $ 4,999` becomes
   `$0 to $4,999`, and ` fair ` becomes `Fair`.
3. Validate first, then keep the first valid record for each participant ID.
4. Sort `is_fair_or_poor`: 1 for fair/poor and 0 for excellent/very good/good.
5. Group by income response and calculate the unique participant count, mean  and
   median daily steps, and percentage reporting fair/poor health. Round the
   summary's numeric results to two decimal places. Sort specific
   brackets from low to high.


Children are excluded because this project's scope is adults.
Age ranges from 0 to 80
`rows_excluded` includes both out of scope records and in valid or missing values.
Income responses `Under $20,000` and `$20,000 and Over` are separate.

## Architecture

![Architecture showing CSV input, the Docker container and persistent output](architecture/architecture.jpeg)

The picture describes the general workflow of the pipelines. The host date is the NHANES csv and the host output directory is at app/output. Extract passes the data frame to transform which is cleaned and loaded to be written out to a saved output.

## Build
pwd
ls Dockerfile

docker build -t nhanes-etl:1.0 

## Run the full supplied dataset

```bash
mkdir -p output-full
docker run --rm --mount "type=bind,source=$(pwd)/data,target=/app/data,readonly" --mount \
  "type=bind,source=$(pwd)/output,target=/app/output" nhanes-etl:1.0
```

## Run all automated tests inside the container

```bash
docker run --rm Data-Project-1---build-containerized-ETL-pipeline:1.0 python -m pytest -q
```

This command runs tests instead of the default pipeline. All 20 tests pass, covering each ETL stage, missing or invalid data, and the complete pipeline using fixed inputs and known results. Failed tests return a nonzero exit code. No output mount is needed because test files are temporary.

## Outputs and expected results

__output/cleaned_nhanes.csv__ : Retained participant records, selected normalized fields
__output/income_summary.csv__ : one summary row per income response
__output/run-metrics.json__ : The rows read, excluded, written, and the amount of the time elapsed.


completed results are in: 
`expected/income_summary_sample.csv` and `expected/income_summary_full.csv`.
The tests compare the sample to its expected result. 


## Data source

Original survey: CDC, National Center for Health Statistics, NHANES. Prepared

