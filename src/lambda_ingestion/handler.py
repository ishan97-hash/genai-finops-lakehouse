import json
import base64
import boto3
from datetime import datetime

s3 = boto3.client("s3")

BRONZE_BUCKET = "genai-bronze-6f032509"  # <-- replace with YOUR bucket

def lambda_handler(event, context):
    for record in event["Records"]:
        payload = base64.b64decode(record["kinesis"]["data"])
        log = json.loads(payload)

        dt = datetime.fromisoformat(log["event_ts"])
        key = f"bronze/dt={dt.date()}/hour={dt.hour}/{log['request_id']}.json"
        
        #debug print
        print(f"Writing to bucket: {BRONZE_BUCKET}, key: {key}")

        s3.put_object(
            Bucket=BRONZE_BUCKET,
            Key=key,
            Body=json.dumps(log)
        )

    return {"status": "ok"}
