import argparse

import pandas as pd

from common import ensure_dir, publish_files, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract source dataset into pipeline working format")
    parser.add_argument("--source-csv", required=True)
    parser.add_argument("--output-csv", required=True)
    parser.add_argument("--summary-json", required=True)
    parser.add_argument("--publish-dir", required=False, default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    df = pd.read_csv(args.source_csv)
    df = df.dropna(how="all")
    df.columns = [column.strip() for column in df.columns]

    ensure_dir(".")
    df.to_csv(args.output_csv, index=False)

    summary = {
        "stage": "extract_data",
        "source_csv": args.source_csv,
        "rows_extracted": int(len(df)),
        "columns": list(df.columns),
    }
    write_json(args.summary_json, summary)
    publish_files([args.output_csv, args.summary_json], args.publish_dir, "extract_data")


if __name__ == "__main__":
    main()
