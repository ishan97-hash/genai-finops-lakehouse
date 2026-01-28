import boto3
import json
import time
from generator_logs import generate_log

STREAM_NAME = "genai-llm-logs"

kinesis = boto3.client("kinesis")

try:
    while True:
        log = generate_log()
        kinesis.put_record(
            StreamName=STREAM_NAME,
            Data=json.dumps(log),
            PartitionKey=log["app_id"]
        )
        print("Sent:", log["request_id"])
        time.sleep(1)
except KeyboardInterrupt:
    print("Producer stopped cleanly.")
