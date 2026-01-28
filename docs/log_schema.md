# LLM API Log Schema (v1)

request_id: string (uuid)
event_ts: ISO-8601 timestamp
app_id: string
user_id: string
model: string
tokens_in: int
tokens_out: int
latency_ms: int
estimated_cost_usd: float
raw_prompt: string
raw_response: string
