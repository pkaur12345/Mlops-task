# MLOps Task - Batch Signal Pipeline

## Overview
This project implements a minimal MLOps-style batch pipeline that processes financial OHLCV data and generates trading signals.
The pipeline demonstrates:
* Reproducibility using configuration and seed
* Observability through logs and structured metrics
* Deployment readiness via Docker

## What the Pipeline Does
1. Loads configuration from YAML file
2. Reads OHLCV dataset (`data.csv`)
3. Computes rolling mean on `close` price
4. Generates binary signal:
   * `1` if close > rolling mean
   * `0` otherwise
5. Outputs:

   * `metrics.json` (machine-readable metrics)
   * `run.log` (detailed logs)
## Project Structure
mlops-task/
├── run.py
├── config.yaml
├── data.csv
├── requirements.txt
├── Dockerfile
├── metrics.json
├── run.log

## Local Run

### Install dependencies

pip install -r requirements.txt

### Run the pipeline

python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

## Docker Run

### Build Docker image

docker build -t mlops-task

### Run container

docker run --rm mlops-task

## Sample Output (metrics.json)

json
{
  "version": "v1",
  "rows_processed": 9996,
  "metric": "signal_rate",
  "value": 0.4991,
  "latency_ms": 53,
  "seed": 42,
  "status": "success"
}

## Sample Log (run.log)

2026-04-22 01:58:29,462 - INFO - Job started
2026-04-22 01:58:29,462 - INFO - Config loaded: seed=42, window=5, version=v1
2026-04-22 01:58:29,496 - INFO - Columns found: ['timestamp', 'open', 'high', 'low', 'close', 'volume_btc', 'volume_usd']
2026-04-22 01:58:29,972 - INFO - Rows loaded: 10001
2026-04-22 01:58:29,990 - INFO - Computing rolling mean
2026-04-22 01:58:29,994 - INFO - Generating signal
2026-04-22 01:58:29,995 - INFO - Metrics: {'version': 'v1', 'rows_processed': 9996, 'metric': 'signal_rate', 'value': 0.4991, 'latency_ms': 53, 'seed': 42, 'status': 'success'}
2026-04-22 01:58:29,995 - INFO - Job completed successfully


## Features Implemented

* Config-driven pipeline (YAML-based)
* Deterministic execution using random seed
* Robust CSV handling (handles malformed input)
* Input validation (missing file, empty data, missing columns)
* Rolling mean computation
* Binary signal generation
* Structured metrics output (JSON)
* Detailed logging for observability
* Dockerized execution
* 
## Notes

* Rolling mean is computed using the window defined in config
* Initial rows without sufficient window size are dropped
* Metrics are generated in both success and error scenarios
* No hardcoded paths are used (CLI-based execution)
