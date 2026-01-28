import json
import base64
import boto3
from datetime import datetime

s3 = boto3.client("s3")
BUCKET = "<YOUR_BRONZE_BUCKET>"

def lambda_handler(event, context):
    for record in event["Records"]:
        payload = base64.b64decode(record["kinesis"]["data"])
        log = json.loads(payload)

        dt = datetime.fromisoformat(log["event_ts"])
        key = (
            f"bronze/dt={dt.date()}/hour={dt.hour}/"
            f"{log['request_id']}.json"
        )

        s3.put_object(
            Bucket=BUCKET,
            Key=key,
            Body=json.dumps(log)
        )

    return {"status": "ok"}
