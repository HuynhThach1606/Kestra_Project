import argparse
import pandas as pd

from common import publish_files


AGE_BINS = [0, 25, 35, 45, 55, 65, 200]
AGE_LABELS = ["18-25", "26-35", "36-45", "46-55", "56-65", "66+"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create age segmentation table")
    parser.add_argument("--input-csv", required=True)
    parser.add_argument("--output-csv", required=True)
    parser.add_argument("--publish-dir", required=False, default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    df = pd.read_csv(args.input_csv)
    df["age_band"] = pd.cut(df["age"], bins=AGE_BINS, labels=AGE_LABELS, right=True)

    grouped = (
        df.groupby("age_band", observed=False)
        .agg(
            customer_count=("customer_id", "count"),
            avg_income_level=("income_level", "mean"),
            avg_premium_amount=("premium_amount", "mean"),
        )
        .reset_index()
    )
    grouped["avg_income_level"] = grouped["avg_income_level"].round(2)
    grouped["avg_premium_amount"] = grouped["avg_premium_amount"].round(2)

    grouped.to_csv(args.output_csv, index=False)
    publish_files([args.output_csv], args.publish_dir, "transform_b_age_segmentation")


if __name__ == "__main__":
    main()
