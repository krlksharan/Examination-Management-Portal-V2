import os
import json
import redis

redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

try:
    r = redis.Redis.from_url(redis_url, decode_responses=True)
except Exception:
    r = None


def get_cache(key):
    if not r:
        return None
    try:
        data = r.get(key)
        return json.loads(data) if data else None
    except Exception:
        return None


def set_cache(key, value, ttl=60):
    if not r:
        return
    try:
        r.setex(key, ttl, json.dumps(value))
    except Exception:
        pass


def clear_cache_prefix(prefix):
    if not r:
        return
    try:
        for k in r.scan_iter(f"{prefix}*"):
            r.delete(k)
    except Exception:
        pass
