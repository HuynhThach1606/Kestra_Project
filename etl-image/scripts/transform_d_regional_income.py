import argparse
import pandas as pd

from common import publish_files


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build regional income and premium metrics")
    parser.add_argument("--input-csv", required=True)
    parser.add_argument("--output-csv", required=True)
    parser.add_argument("--publish-dir", required=False, default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    df = pd.read_csv(args.input_csv)

    regional = (
        df.groupby("geographic_information")
        .agg(
            customer_count=("customer_id", "count"),
            avg_income_level=("income_level", "mean"),
            avg_premium_amount=("premium_amount", "mean"),
            total_coverage_amount=("coverage_amount", "sum"),
        )
        .sort_values(by="avg_income_level", ascending=False)
        .reset_index()
    )
    regional["avg_income_level"] = regional["avg_income_level"].round(2)
    regional["avg_premium_amount"] = regional["avg_premium_amount"].round(2)
    regional["total_coverage_amount"] = regional["total_coverage_amount"].round(2)

    regional.to_csv(args.output_csv, index=False)
    publish_files([args.output_csv], args.publish_dir, "transform_d_regional_income")


if __name__ == "__main__":
    main()
