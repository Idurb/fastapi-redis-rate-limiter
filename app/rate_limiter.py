from fastapi import Request, HTTPException, status
from app.redis_client import redis_client
from app.config import RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW_SECONDS


def get_client_ip(request: Request) -> str:
    forwarded_for = request.headers.get("X-Forwarded-For")

    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    if request.client:
        return request.client.host

    return "unknown"


def check_rate_limit(request: Request):
    client_ip = get_client_ip(request)

    redis_key = f"rate_limit:{client_ip}"

    current_count = redis_client.incr(redis_key)

    if current_count == 1:
        redis_client.expire(redis_key, RATE_LIMIT_WINDOW_SECONDS)

    ttl = redis_client.ttl(redis_key)

    if current_count > RATE_LIMIT_REQUESTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "message": "Too many requests. Please try again later.",
                "limit": RATE_LIMIT_REQUESTS,
                "window_seconds": RATE_LIMIT_WINDOW_SECONDS,
                "retry_after_seconds": ttl
            },
            headers={
                "Retry-After": str(ttl)
            }
        )

    return {
        "client_ip": client_ip,
        "request_count": current_count,
        "limit": RATE_LIMIT_REQUESTS,
        "remaining_requests": RATE_LIMIT_REQUESTS - current_count,
        "reset_after_seconds": ttl
    }