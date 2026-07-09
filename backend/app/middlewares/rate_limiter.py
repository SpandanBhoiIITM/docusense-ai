"""
Simple fixed-window rate limiter backed by Redis.

Why Redis and not an in-memory counter: the API will run as multiple
replicas behind a load balancer (Railway/Render scale horizontally under
load) — an in-memory counter is per-process and would let a client get
N requests through EACH replica, defeating the limit entirely.

Fixed-window (not sliding/token-bucket) is a deliberate simplicity choice
for the MVP: it allows brief bursts at window boundaries but is trivial to
reason about and cheap (one INCR + one EXPIRE per request). Documented as
a known limitation, upgradeable to a token bucket later if abuse patterns
require it.
"""
import time

import redis
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware

from app.config.settings import settings

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Rate limit by client IP; if behind a proxy, X-Forwarded-For is set
        # by Railway/Render/Vercel and should be preferred over request.client.host.
        client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
        window = int(time.time() // 60)  # 1-minute fixed window
        key = f"ratelimit:{client_ip}:{window}"

        try:
            current = redis_client.incr(key)
            if current == 1:
                redis_client.expire(key, 60)
        except redis.RedisError:
            # Fail open: if Redis is briefly unavailable, don't take the whole
            # API down over a rate-limiter outage — availability > strict limiting.
            return await call_next(request)

        if current > settings.RATE_LIMIT_PER_MINUTE:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please slow down and try again shortly.",
            )

        return await call_next(request)
