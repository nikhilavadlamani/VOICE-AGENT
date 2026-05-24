#!/usr/bin/env python3
"""
Upload healthcare_dataset.csv to BigQuery.

Target: {GCP_PROJECT_ID}.{BIGQUERY_DATASET}.healthcare_data

Usage (from project root):
    pip install -r requirements.txt
    python scripts/upload_healthcare_to_bigquery.py

Optional flags:
    --csv path/to/file.csv
    --table table_name
    --write-append   Replace default WRITE_TRUNCATE (overwrite table)
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.api_core import exceptions as gexc
from google.cloud import bigquery
from google.cloud.bigquery import SchemaField, TableReference, DatasetReference


PROJECT_ROOT = Path(__file__).resolve().parent.parent

HEALTHCARE_SCHEMA = [
    SchemaField("Name", "STRING", mode="NULLABLE"),
    SchemaField("Age", "INTEGER", mode="NULLABLE"),
    SchemaField("Gender", "STRING", mode="NULLABLE"),
    SchemaField("Blood Type", "STRING", mode="NULLABLE"),
    SchemaField("Medical Condition", "STRING", mode="NULLABLE"),
    SchemaField("Date of Admission", "DATE", mode="NULLABLE"),
    SchemaField("Doctor", "STRING", mode="NULLABLE"),
    SchemaField("Hospital", "STRING", mode="NULLABLE"),
    SchemaField("Insurance Provider", "STRING", mode="NULLABLE"),
    SchemaField("Billing Amount", "FLOAT", mode="NULLABLE"),
    SchemaField("Room Number", "INTEGER", mode="NULLABLE"),
    SchemaField("Admission Type", "STRING", mode="NULLABLE"),
    SchemaField("Discharge Date", "DATE", mode="NULLABLE"),
    SchemaField("Medication", "STRING", mode="NULLABLE"),
    SchemaField("Test Results", "STRING", mode="NULLABLE"),
]


def load_env() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    creds = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "").strip()
    if creds and not Path(creds).is_absolute():
        resolved = PROJECT_ROOT / creds
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(resolved)


def fq_table(project: str, dataset: str, table: str) -> str:
    return f"{project}.{dataset}.{table}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Upload healthcare CSV to BigQuery")
    parser.add_argument(
        "--csv",
        default=os.getenv("LOCAL_DATASET_PATH", "./healthcare_dataset.csv"),
        help="Path to healthcare_dataset.csv",
    )
    parser.add_argument(
        "--table",
        default=os.getenv("BIGQUERY_TABLE", "healthcare_data"),
        help="BigQuery table name (default: healthcare_data)",
    )
    parser.add_argument(
        "--write-append",
        action="store_true",
        help="Append rows instead of replacing the table",
    )
    return parser.parse_args()


def main() -> int:
    load_env()
    args = parse_args()

    project_id = os.getenv("GCP_PROJECT_ID", os.getenv("GOOGLE_CLOUD_PROJECT", "")).strip()
    dataset_id = os.getenv("BIGQUERY_DATASET", "Voice_Agent").strip()
    bq_location = (os.getenv("BIGQUERY_LOCATION") or "").strip() or None

    if not project_id:
        print("ERROR: GCP_PROJECT_ID is not set in .env", file=sys.stderr)
        return 1

    csv_path = Path(args.csv)
    if not csv_path.is_absolute():
        csv_path = PROJECT_ROOT / csv_path

    if not csv_path.is_file():
        print(f"ERROR: CSV not found: {csv_path}", file=sys.stderr)
        return 1

    creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "")
    if not creds_path or not Path(creds_path).is_file():
        print(f"ERROR: Service account key not found: {creds_path}", file=sys.stderr)
        return 1

    table_id = args.table.strip()
    table_ref = TableReference(DatasetReference(project_id, dataset_id), table_id)
    full_name = fq_table(project_id, dataset_id, table_id)

    print("=" * 60)
    print("Healthcare dataset → BigQuery upload")
    print("=" * 60)
    print(f"Project:   {project_id}")
    print(f"Dataset:   {dataset_id}")
    print(f"Table:     {table_id}")
    print(f"CSV:       {csv_path}")
    print(f"Creds:     {creds_path}")
    print(f"Target:    {full_name}")
    print("=" * 60)

    client_kwargs: dict = {"project": project_id}
    if bq_location:
        client_kwargs["location"] = bq_location
    client = bigquery.Client(**client_kwargs)

    try:
        dataset = client.get_dataset(dataset_id)
    except gexc.NotFound:
        print(
            f"ERROR: BigQuery dataset '{dataset_id}' not found in project '{project_id}'.\n"
            "Create it in the GCP console, then re-run this script.",
            file=sys.stderr,
        )
        return 1

    job_location = bq_location or dataset.location
    print(f"Dataset location: {dataset.location}")
    print(f"Load job location: {job_location}")

    write_disposition = (
        bigquery.WriteDisposition.WRITE_APPEND
        if args.write_append
        else bigquery.WriteDisposition.WRITE_TRUNCATE
    )

    job_config = bigquery.LoadJobConfig(
        schema=HEALTHCARE_SCHEMA,
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        write_disposition=write_disposition,
        create_disposition=bigquery.CreateDisposition.CREATE_IF_NEEDED,
        allow_quoted_newlines=True,
        allow_jagged_rows=False,
        ignore_unknown_values=False,
    )

    csv_size_mb = csv_path.stat().st_size / (1024 * 1024)
    print(f"CSV size: {csv_size_mb:.2f} MB")
    print("Starting load job...")

    with csv_path.open("rb") as source_file:
        load_job = client.load_table_from_file(
            source_file,
            table_ref,
            job_config=job_config,
            location=job_location,
        )

    load_job.result()

    table = client.get_table(table_ref)
    print()
    print("Upload complete.")
    print(f"  Rows loaded:  {table.num_rows:,}")
    print(f"  Columns:      {len(table.schema)}")
    print(f"  Table size:   {table.num_bytes / (1024 * 1024):.2f} MB")
    print(f"  Full name:    {full_name}")
    print()
    print("Sample query:")
    print(f"  SELECT * FROM `{full_name}` LIMIT 10;")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
