from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date

spark = SparkSession.builder.appName("GenAI Silver Transform").getOrCreate()

BRONZE_PATH = "s3://genai-bronze-6f032509/bronze/"
SILVER_PATH = "s3://genai-silver-ishan/silver/"

df = spark.read.json(BRONZE_PATH)

# Schema projection (critical senior practice)
df = df.select(
    col("request_id"),
    col("event_ts"),
    col("app_id"),
    col("user_id"),
    col("model"),
    col("tokens_in").cast("int"),
    col("tokens_out").cast("int"),
    col("latency_ms").cast("int"),
    col("estimated_cost_usd").cast("double"),
    col("raw_prompt"),
    col("raw_response")
)

df = df.withColumn("event_date", to_date(col("event_ts")))

df.write \
  .mode("overwrite") \
  .partitionBy("event_date") \
  .parquet(SILVER_PATH)

spark.stop()
