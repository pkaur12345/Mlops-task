import argparse
import pandas as pd
import numpy as np
import yaml
import json
import logging
import time
import sys


def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    setup_logger(args.log_file)

    start_time = time.time()

    try:
        logging.info("Job started")

        # =========================
        # Load and validate config
        # =========================
        with open(args.config, "r") as f:
            config = yaml.safe_load(f)

        required_keys = ["seed", "window", "version"]
        for key in required_keys:
            if key not in config:
                raise ValueError(f"Missing config key: {key}")

        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        np.random.seed(seed)

        logging.info(f"Config loaded: seed={seed}, window={window}, version={version}")

        # =========================
        # Load dataset (robust)
        # =========================
        df = pd.read_csv(args.input)

        # If broken CSV (single column), fix it
        if len(df.columns) == 1:
            df = pd.read_csv(args.input, header=None)
            df = df[0].str.split(",", expand=True)

            df.columns = [
                "timestamp",
                "open",
                "high",
                "low",
                "close",
                "volume_btc",
                "volume_usd"
            ]

        # Normalize column names
        df.columns = [col.strip().lower() for col in df.columns]

        logging.info(f"Columns found: {df.columns.tolist()}")

        if df.empty:
            raise ValueError("Input file is empty")

        if "close" not in df.columns:
            raise ValueError(f"Missing 'close' column. Found columns: {df.columns.tolist()}")

        logging.info(f"Rows loaded: {len(df)}")

        # =========================
        # Convert numeric columns
        # =========================
        numeric_cols = ["open", "high", "low", "close", "volume_btc", "volume_usd"]

        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # Drop invalid rows
        df = df.dropna(subset=["close"])

        # =========================
        # Processing
        # =========================
        logging.info("Computing rolling mean")
        df["rolling_mean"] = df["close"].rolling(window=window).mean()

        # Drop NaN from rolling
        df = df.dropna()

        logging.info("Generating signal")
        df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

        # =========================
        # Metrics
        # =========================
        rows_processed = len(df)
        signal_rate = df["signal"].mean()

        latency_ms = int((time.time() - start_time) * 1000)

        result = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(float(signal_rate), 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }

        logging.info(f"Metrics: {result}")
        logging.info("Job completed successfully")

    except Exception as e:
        result = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }
        logging.error(str(e))

    # =========================
    # Write output
    # =========================
    with open(args.output, "w") as f:
        json.dump(result, f, indent=2)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()