import argparse
import pandas as pd

from common import publish_files, write_json

COLUMN_MAPPING = {
    "Customer ID": "customer_id",
    "Age": "age",
    "Gender": "gender",
    "Marital Status": "marital_status",
    "Education Level": "education_level",
    "Geographic Information": "geographic_information",
    "Occupation": "occupation",
    "Income Level": "income_level",
    "Behavioral Data": "behavioral_data",
    "Purchase History": "purchase_history",
    "Interactions with Customer Service": "interactions_with_customer_service",
    "Insurance Products Owned": "insurance_products_owned",
    "Coverage Amount": "coverage_amount",
    "Premium Amount": "premium_amount",
    "Policy Type": "policy_type",
    "Customer Preferences": "customer_preferences",
    "Preferred Communication Channel": "preferred_communication_channel",
    "Preferred Contact Time": "preferred_contact_time",
    "Preferred Language": "preferred_language",
    "Segmentation Group": "segmentation_group",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Clean and standardize extracted data")
    parser.add_argument("--input-csv", required=True)
    parser.add_argument("--output-csv", required=True)
    parser.add_argument("--summary-json", required=True)
    parser.add_argument("--publish-dir", required=False, default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    raw_df = pd.read_csv(args.input_csv)
    raw_rows = int(len(raw_df))

    df = raw_df.rename(columns=COLUMN_MAPPING)
    df = df.drop_duplicates(subset=["customer_id"]).copy()

    numeric_cols = ["age", "income_level", "coverage_amount", "premium_amount"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["gender"] = df["gender"].fillna("Unknown")
    df["marital_status"] = df["marital_status"].fillna("Unknown")
    df["geographic_information"] = df["geographic_information"].fillna("Unknown")
    df["segmentation_group"] = df["segmentation_group"].fillna("Unknown")

    df = df.dropna(subset=numeric_cols)
    df["age"] = df["age"].astype(int)

    cleaned_rows = int(len(df))
    dropped_rows = raw_rows - cleaned_rows

    df.to_csv(args.output_csv, index=False)

    summary = {
        "stage": "clean_data",
        "raw_rows": raw_rows,
        "clean_rows": cleaned_rows,
        "dropped_rows": dropped_rows,
    }
    write_json(args.summary_json, summary)
    publish_files([args.output_csv, args.summary_json], args.publish_dir, "clean_data")


if __name__ == "__main__":
    main()
