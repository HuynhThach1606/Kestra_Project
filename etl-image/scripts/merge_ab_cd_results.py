import argparse
import json

from common import publish_files, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Merge AB and CD intermediate results")
    parser.add_argument("--ab-json", required=True)
    parser.add_argument("--cd-json", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--publish-dir", required=False, default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    with open(args.ab_json, "r", encoding="utf-8") as handle:
        ab_data = json.load(handle)

    with open(args.cd_json, "r", encoding="utf-8") as handle:
        cd_data = json.load(handle)

    result = {
        "stage": "merge_ab_cd_results",
        "ab": ab_data,
        "cd": cd_data,
    }

    write_json(args.output_json, result)
    publish_files([args.output_json], args.publish_dir, "merge_ab_cd_results")


if __name__ == "__main__":
    main()
