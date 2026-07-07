## Overview

This project implements a minimal MLOps-style batch processing pipeline in Python.

The application:

- Loads configuration from a YAML file
- Reads an OHLCV CSV dataset
- Computes a rolling mean on the `close` column
- Generates binary trading signals
- Produces structured metrics in JSON format
- Generates detailed execution logs
- Runs both locally and inside Docker

---

## Project Structure

```
mlops-task/
│── run.py
│── config.yaml
│── data.csv
│── requirements.txt
│── Dockerfile
│── README.md
│── metrics.json
│── run.log
```

---

## Configuration

`config.yaml`

```yaml
seed: 42
window: 5
version: "v1"
```

---

## Requirements

- Python 3.9+
- pip

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Local Run

Run the application using:

```bash
python run.py \
--input data.csv \
--config config.yaml \
--output metrics.json \
--log-file run.log
```

---

## Docker Build

Build the Docker image:

```bash
docker build -t mlops-task .
```

---

## Docker Run

Run the container:

```bash
docker run --rm mlops-task
```

The container automatically:

- Loads `data.csv`
- Loads `config.yaml`
- Generates `metrics.json`
- Generates `run.log`
- Prints the final metrics JSON to stdout

---

## Output

### metrics.json

Example:

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4989,
    "latency_ms": 16,
    "seed": 42,
    "status": "success"
}
```

---

### run.log

The log file records:

- Job start timestamp
- Configuration loaded
- Dataset validation
- Rows processed
- Rolling mean computation
- Signal generation
- Metrics summary
- Job completion status
- Error details (if any)

---

## Processing Workflow

1. Parse CLI arguments.
2. Load and validate YAML configuration.
3. Set NumPy random seed.
4. Load and validate CSV dataset.
5. Compute rolling mean using the configured window.
6. Generate binary signals:

```
signal = 1 if close > rolling_mean
signal = 0 otherwise
```

7. Measure execution latency.
8. Write metrics to `metrics.json`.
9. Log execution details to `run.log`.

---

## Error Handling

The application handles:

- Missing configuration file
- Invalid YAML configuration
- Missing dataset
- Invalid CSV format
- Empty CSV file
- Missing `close` column

If an error occurs:

- `metrics.json` is still generated.
- Error information is written to the log file.
- The application exits with a non-zero status code.

---

## Determinism

The application ensures reproducibility by:

- Loading configuration from YAML
- Setting the NumPy random seed from the configuration
- Using deterministic rolling mean calculations