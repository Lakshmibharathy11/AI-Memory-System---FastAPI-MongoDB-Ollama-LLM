import os
import json
from typing import List, Dict, Optional
import redis

# Initialize Redis client
try:
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    redis_client = redis.StrictRedis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)
    redis_client.ping()
    print("Redis connected successfully!")
except redis.exceptions.ConnectionError as e:
    print(f"Redis connection error: {e}. Running without Redis cache.")
    redis_client = None

def get_short_term(session_key: str) -> List[Dict]:
    """Retrieve short-term messages from Redis cache"""
    if redis_client:
        cached_data = redis_client.get(f"st_memory:{session_key}")
        if cached_data:
            return json.loads(cached_data)
    return []

def set_short_term(session_key: str, messages: List[Dict], expiry: int = 3600):
    """Store short-term messages in Redis cache with expiry"""
    if redis_client:
        redis_client.setex(f"st_memory:{session_key}", expiry, json.dumps(messages))