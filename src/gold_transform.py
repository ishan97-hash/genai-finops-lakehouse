import boto3
import pyarrow.parquet as pq
import pandas as pd
import io

SILVER_BUCKET = "genai-silver-ishan"   # update if needed
GOLD_BUCKET = "genai-gold-ishan"       # create this bucket in S3
SILVER_PREFIX = "silver/"

s3 = boto3.client("s3")

# 1. Load all Silver parquet files
objects = s3.list_objects_v2(
    Bucket=SILVER_BUCKET,
    Prefix=SILVER_PREFIX
)

dfs = []

for obj in objects["Contents"]:
    if obj["Key"].endswith(".parquet"):
        data = s3.get_object(Bucket=SILVER_BUCKET, Key=obj["Key"])
        table = pq.read_table(io.BytesIO(data["Body"].read()))
        dfs.append(table.to_pandas())

df = pd.concat(dfs)

df["event_date"] = pd.to_datetime(df["event_ts"]).dt.date

# 2. Daily cost metrics
gold_daily = (
    df.groupby("event_date")
      .agg(
          total_cost_usd=("estimated_cost_usd", "sum"),
          avg_tokens=("tokens_out", "mean"),
          p95_cost=("estimated_cost_usd", lambda x: x.quantile(0.95))
      )
      .reset_index()
)

# --- Anomaly Detection ---
gold_daily = gold_daily.sort_values("event_date")

gold_daily["rolling_mean_7d"] = (
    gold_daily["total_cost_usd"]
    .rolling(window=7, min_periods=1)
    .mean()
)

gold_daily["cost_anomaly"] = (
    gold_daily["total_cost_usd"] > 2 * gold_daily["rolling_mean_7d"]
)

# 3. Cost per model
gold_model = (
    df.groupby(["event_date", "model"])
      .agg(total_cost_usd=("estimated_cost_usd", "sum"))
      .reset_index()
)

# 4. Write outputs
gold_daily_file = "gold_daily.parquet"
gold_model_file = "gold_model.parquet"

gold_daily.to_parquet("gold_daily.parquet", index=False)
gold_model.to_parquet(gold_model_file, index=False)

s3.upload_file(
    gold_daily_file,
    GOLD_BUCKET,
    "gold/daily_metrics.parquet"
)

s3.upload_file(
    gold_model_file,
    GOLD_BUCKET,
    "gold/model_metrics.parquet"
)

anomalies = gold_daily[gold_daily["cost_anomaly"] == True]

if not anomalies.empty:
    anomalies_file = "gold_cost_anomalies.parquet"
    anomalies.to_parquet(anomalies_file, index=False)

    s3.upload_file(
        anomalies_file,
        GOLD_BUCKET,
        "gold/cost_anomalies.parquet"
    )

print("Gold layer written successfully")


