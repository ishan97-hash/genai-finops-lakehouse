import json
import time
import uuid
import random
from faker import Faker
from datetime import datetime, timezone

fake = Faker()

MODELS = ["gpt-4o-mini", "gpt-4.1", "claude-3"]
COST_PER_1K = {
    "gpt-4o-mini": 0.00015,
    "gpt-4.1": 0.01,
    "claude-3": 0.008
}

def generate_log():
    model = random.choice(MODELS)
    tokens_in = random.randint(10, 2000)
    tokens_out = random.randint(10, 2000)
    cost = ((tokens_in + tokens_out) / 1000) * COST_PER_1K[model]

    return {
        "request_id": str(uuid.uuid4()),
        "event_ts": datetime.now(timezone.utc).isoformat(),
        "app_id": f"app_{random.randint(1,3)}",
        "user_id": fake.uuid4(),
        "model": model,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "latency_ms": random.randint(50, 3000),
        "estimated_cost_usd": round(cost, 6),
        "raw_prompt": fake.text(max_nb_chars=300),
        "raw_response": fake.text(max_nb_chars=500)
    }

if __name__ == "__main__":
    while True:
        log = generate_log()
        print(json.dumps(log))
        time.sleep(1)
