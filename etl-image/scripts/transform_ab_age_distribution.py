import argparse
import json
import pandas as pd

from common import publish_files, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Merge outputs from transform A and B")
    parser.add_argument("--customer-count-json", required=True)
    parser.add_argument("--age-segmentation-csv", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--publish-dir", required=False, default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    with open(args.customer_count_json, "r", encoding="utf-8") as handle:
        customer_metrics = json.load(handle)

    age_df = pd.read_csv(args.age_segmentation_csv)
    age_records = age_df.to_dict(orient="records")

    if age_df.empty:
        dominant_age_band = "N/A"
    else:
        dominant_age_band = str(
            age_df.sort_values(by="customer_count", ascending=False).iloc[0]["age_band"]
        )

    result = {
        "stage": "transform_ab_age_distribution",
        "customer_metrics": customer_metrics,
        "age_segmentation": age_records,
        "dominant_age_band": dominant_age_band,
    }

    write_json(args.output_json, result)
    publish_files([args.output_json], args.publish_dir, "transform_ab_age_distribution")


if __name__ == "__main__":
    main()
