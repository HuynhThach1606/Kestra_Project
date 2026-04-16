import argparse
import json
import pandas as pd

from common import publish_files, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Merge outputs from transform C and D")
    parser.add_argument("--revenue-json", required=True)
    parser.add_argument("--regional-csv", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--publish-dir", required=False, default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    with open(args.revenue_json, "r", encoding="utf-8") as handle:
        revenue_metrics = json.load(handle)

    regional_df = pd.read_csv(args.regional_csv)
    top_regions = regional_df.head(5).to_dict(orient="records")

    result = {
        "stage": "transform_cd_regional_metrics",
        "revenue_metrics": revenue_metrics,
        "regional_top5_by_income": top_regions,
        "regional_count": int(len(regional_df)),
    }

    write_json(args.output_json, result)
    publish_files([args.output_json], args.publish_dir, "transform_cd_regional_metrics")


if __name__ == "__main__":
    main()
