import argparse
import json
from datetime import datetime, timezone

from common import publish_files, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate markdown report from merged ETL result")
    parser.add_argument("--input-json", required=True)
    parser.add_argument("--output-markdown", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--publish-dir", required=False, default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    with open(args.input_json, "r", encoding="utf-8") as handle:
        merged = json.load(handle)

    customer_metrics = merged["ab"]["customer_metrics"]
    dominant_age_band = merged["ab"]["dominant_age_band"]
    revenue_metrics = merged["cd"]["revenue_metrics"]
    top_regions = merged["cd"]["regional_top5_by_income"]

    report_json = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_customers": customer_metrics["total_customers"],
        "dominant_age_band": dominant_age_band,
        "total_premium_amount": revenue_metrics["total_premium_amount"],
        "average_premium_amount": revenue_metrics["average_premium_amount"],
        "top_regions": top_regions,
    }

    markdown_lines = [
        "# Customer Segmentation ETL Report",
        "",
        f"Generated at (UTC): {report_json['generated_at_utc']}",
        "",
        "## Core KPIs",
        f"- Total customers: {report_json['total_customers']}",
        f"- Dominant age band: {report_json['dominant_age_band']}",
        f"- Total premium amount: {report_json['total_premium_amount']}",
        f"- Average premium amount: {report_json['average_premium_amount']}",
        "",
        "## Top Regions By Income",
    ]

    for region in top_regions:
        markdown_lines.append(
            f"- {region['geographic_information']}: avg_income={region['avg_income_level']}, "
            f"customers={region['customer_count']}"
        )

    with open(args.output_markdown, "w", encoding="utf-8") as handle:
        handle.write("\n".join(markdown_lines) + "\n")

    write_json(args.output_json, report_json)
    publish_files([args.output_markdown, args.output_json], args.publish_dir, "generate_report_flow")


if __name__ == "__main__":
    main()
