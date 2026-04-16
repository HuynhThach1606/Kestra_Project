import argparse
import pandas as pd

from common import publish_files, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compute revenue-related metrics")
    parser.add_argument("--input-csv", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--publish-dir", required=False, default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    df = pd.read_csv(args.input_csv)

    total_premium = float(df["premium_amount"].sum())
    total_coverage = float(df["coverage_amount"].sum())

    metrics = {
        "stage": "transform_c_revenue_calculation",
        "total_premium_amount": round(total_premium, 2),
        "average_premium_amount": round(float(df["premium_amount"].mean()), 2),
        "total_coverage_amount": round(total_coverage, 2),
        "average_coverage_amount": round(float(df["coverage_amount"].mean()), 2),
        "premium_to_coverage_ratio": round(total_premium / total_coverage, 6) if total_coverage else 0.0,
    }

    write_json(args.output_json, metrics)
    publish_files([args.output_json], args.publish_dir, "transform_c_revenue_calculation")


if __name__ == "__main__":
    main()
