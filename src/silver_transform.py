import json
import boto3
from datetime import datetime
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import os

BRONZE_BUCKET = "genai-bronze-6f032509"   # your real bucket
SILVER_BUCKET = "genai-silver-ishan"      # your silver bucket
PREFIX = "bronze/"

s3 = boto3.client("s3")

def list_bronze_files():
    response = s3.list_objects_v2(
        Bucket=BRONZE_BUCKET,
        Prefix=PREFIX
    )
    return [obj["Key"] for obj in response.get("Contents", []) if obj["Key"].endswith(".json")]

def read_json(key):
    obj = s3.get_object(Bucket=BRONZE_BUCKET, Key=key)
    return json.loads(obj["Body"].read())

def main():
    rows = []

    for key in list_bronze_files():
        log = read_json(key)

        rows.append({
            "request_id": log["request_id"],
            "event_ts": log["event_ts"],
            "app_id": log["app_id"],
            "model": log["model"],
            "tokens_in": log["tokens_in"],
            "tokens_out": log["tokens_out"],
            "estimated_cost_usd": log["estimated_cost_usd"]
        })

    df = pd.DataFrame(rows)
    df["event_date"] = pd.to_datetime(df["event_ts"]).dt.date

    table = pa.Table.from_pandas(df)

    local_file = "silver.parquet"
    pq.write_table(table, local_file)

    s3.upload_file(
        local_file,
        SILVER_BUCKET,
        f"silver/event_date={df['event_date'].iloc[0]}/data.parquet"
    )

    print("Silver layer written successfully")

if __name__ == "__main__":
    main()
