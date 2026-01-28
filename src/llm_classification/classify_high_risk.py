import boto3
import pyarrow.parquet as pq
import pandas as pd
import io
import re
import json
import os

# -------- CONFIG --------
SILVER_BUCKET = "genai-silver-ishan"
GOLD_BUCKET = "genai-gold-ishan"
SILVER_PREFIX = "silver/"
DRY_RUN = True

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # set locally
MODEL = "gpt-4o-mini"  # low-cost, fast

# ------------------------
s3 = boto3.client("s3")

# 1. Load Silver data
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

# 2. Cost-based gating (P95)
p95_cost = df["estimated_cost_usd"].quantile(0.95)

# 3. Regex-based risk detection
def looks_sensitive(text):
    if not isinstance(text, str):
        return False
    patterns = [
        r"\b\d{12,}\b",           # long numbers
        r"api[_-]?key",           # api key hint
        r"@",                     # email
    ]
    return any(re.search(p, text.lower()) for p in patterns)

candidates = df[
    (df["estimated_cost_usd"] > p95_cost) |
    (df["raw_prompt"].apply(looks_sensitive))
].copy()

if candidates.empty:
    print("No high-risk records found. Skipping LLM calls.")
    exit(0)

# 4. LLM call (batch, capped)
from openai import OpenAI
client = OpenAI(api_key=OPENAI_API_KEY)

results = []

for _, row in candidates.head(20).iterrows():  # HARD CAP = 20
    prompt = f"""
You are a security classifier for LLM prompts.

Classify the following prompt into exactly ONE category:
- SAFE
- PII_RISK
- SECRET_LEAK
- PROMPT_ABUSE

Prompt:
{row['raw_prompt']}

Return ONLY valid JSON:
{{"label": "<label>", "confidence": 0.0}}
"""

    if DRY_RUN:
     parsed = {
        "label": "SAFE",
        "confidence": 0.50
    }
else:
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        parsed = json.loads(response.choices[0].message.content)

    except Exception as e:
        # Graceful degradation
        parsed = {
            "label": "UNKNOWN",
            "confidence": 0.0
        }


    results.append({
        "request_id": row["request_id"],
        "event_date": row["event_ts"],
        "estimated_cost_usd": row["estimated_cost_usd"],
        "label": parsed["label"],
        "confidence": parsed["confidence"]
    })

# 5. Write Gold output
out_df = pd.DataFrame(results)
out_file = "llm_risk_labels.parquet"

out_df.to_parquet(out_file, index=False)

s3.upload_file(
    out_file,
    GOLD_BUCKET,
    "gold/llm_risk_labels.parquet"
)

print("LLM classification completed")
