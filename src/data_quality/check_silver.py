import boto3
import pyarrow.parquet as pq
import pandas as pd
import io

SILVER_BUCKET = "genai-silver-ishan"   # update if needed
SILVER_PREFIX = "silver/"

s3 = boto3.client("s3")

# 1. Find a parquet file in Silver
objects = s3.list_objects_v2(
    Bucket=SILVER_BUCKET,
    Prefix=SILVER_PREFIX
)

parquet_key = next(
    obj["Key"]
    for obj in objects["Contents"]
    if obj["Key"].endswith(".parquet")
)

# 2. Load parquet into pandas
obj = s3.get_object(Bucket=SILVER_BUCKET, Key=parquet_key)
table = pq.read_table(io.BytesIO(obj["Body"].read()))
df = table.to_pandas()

# ---------------------------
# DATA QUALITY CHECKS
# (GE-style expectations)
# ---------------------------

errors = []

if df["request_id"].isnull().any():
    errors.append("request_id contains nulls")

if df["event_ts"].isnull().any():
    errors.append("event_ts contains nulls")

if not ((df["tokens_in"] >= 0) & (df["tokens_in"] <= 100000)).all():
    errors.append("tokens_in out of bounds")

if not ((df["estimated_cost_usd"] >= 0) & (df["estimated_cost_usd"] <= 100)).all():
    errors.append("estimated_cost_usd out of bounds")

# ---------------------------
# HANDLE RESULTS
# ---------------------------

if errors:
    print("DATA QUALITY FAILED")
    for e in errors:
        print("-", e)

    # Quarantine pattern
    df.to_csv("quarantine.csv", index=False)
    s3.upload_file(
        "quarantine.csv",
        SILVER_BUCKET,
        "quarantine/failed_records.csv"
    )

    raise RuntimeError("Silver data failed quality checks")

print("DATA QUALITY PASSED")
