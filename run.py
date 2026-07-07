import argparse
import json
import logging
import os
import sys
import time

import numpy as np
import pandas as pd
import yaml


def parse_arguments():
    parser = argparse.ArgumentParser(description="Minimal MLOps Batch Job")

    parser.add_argument("--input", required=True, help="Input CSV file")
    parser.add_argument("--config", required=True, help="YAML configuration")
    parser.add_argument("--output", required=True, help="Output metrics JSON")
    parser.add_argument("--log-file", required=True, help="Log file")

    return parser.parse_args()


def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        force=True,
    )


def load_config(config_path):
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file '{config_path}' not found.")

    try:
        with open(config_path, "r") as file:
            config = yaml.safe_load(file)
    except yaml.YAMLError:
        raise ValueError("Invalid YAML configuration.")

    if not isinstance(config, dict):
        raise ValueError("Invalid config structure.")

    required = ["seed", "window", "version"]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing required config field: {key}")

    np.random.seed(config["seed"])

    return config


def load_dataset(input_path):
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input file '{input_path}' not found.")

    try:
        df = pd.read_csv(input_path)
    except Exception:
        raise ValueError("Invalid CSV format.")

    if df.empty:
        raise ValueError("Input CSV is empty.")

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    return df


def compute_rolling_mean(df, window):
    df["rolling_mean"] = df["close"].rolling(window=window).mean()
    return df


def generate_signal(df):
    df["signal"] = (df["close"] > df["rolling_mean"]).fillna(False).astype(int)
    return df


def create_metrics(df, config, latency_ms):
    return {
        "version": config["version"],
        "rows_processed": int(len(df)),
        "metric": "signal_rate",
        "value": round(float(df["signal"].mean()), 4),
        "latency_ms": int(latency_ms),
        "seed": config["seed"],
        "status": "success",
    }


def write_metrics(metrics, output_path):
    with open(output_path, "w") as file:
        json.dump(metrics, file, indent=4)


def main():
    start_time = time.time()

    args = parse_arguments()

    setup_logger(args.log_file)

    logging.info("========== JOB STARTED ==========")

    config = {"version": "v1"}

    try:
        config = load_config(args.config)

        logging.info(
            f"Configuration loaded | Seed={config['seed']} Window={config['window']} Version={config['version']}"
        )

        df = load_dataset(args.input)

        logging.info(f"Rows loaded: {len(df)}")

        logging.info("Computing rolling mean...")
        df = compute_rolling_mean(df, config["window"])

        logging.info("Generating signals...")
        df = generate_signal(df)

        latency_ms = (time.time() - start_time) * 1000

        metrics = create_metrics(df, config, latency_ms)

        write_metrics(metrics, args.output)

        logging.info("Metrics summary:")
        logging.info(metrics)

        logging.info("========== JOB COMPLETED SUCCESSFULLY ==========")

        print(json.dumps(metrics, indent=4))

        sys.exit(0)

    except Exception as e:

        logging.exception("Job failed")

        error_metrics = {
            "version": config.get("version", "v1"),
            "status": "error",
            "error_message": str(e),
        }

        write_metrics(error_metrics, args.output)

        print(json.dumps(error_metrics, indent=4))

        sys.exit(1)


if __name__ == "__main__":
    main()