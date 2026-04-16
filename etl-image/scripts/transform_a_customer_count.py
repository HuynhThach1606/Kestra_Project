import argparse
import pandas as pd

from common import publish_files, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compute customer count metrics")
    parser.add_argument("--input-csv", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--publish-dir", required=False, default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    df = pd.read_csv(args.input_csv)

    metrics = {
        "stage": "transform_a_customer_count",
        "total_customers": int(df["customer_id"].nunique()),
        "gender_distribution": {k: int(v) for k, v in df["gender"].value_counts().to_dict().items()},
        "marital_status_distribution": {
            k: int(v) for k, v in df["marital_status"].value_counts().to_dict().items()
        },
        "segment_distribution": {
            k: int(v) for k, v in df["segmentation_group"].value_counts().to_dict().items()
        },
    }

    write_json(args.output_json, metrics)
    publish_files([args.output_json], args.publish_dir, "transform_a_customer_count")


if __name__ == "__main__":
    main()
