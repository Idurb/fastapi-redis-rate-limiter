from fastapi import FastAPI, Depends
from app.rate_limiter import check_rate_limit

app = FastAPI(
    title="FastAPI Redis Rate Limiter",
    version="1.0.0",
    description="Rate limiting API using FastAPI and Redis"
)


@app.get("/")
def home():
    return {
        "message": "FastAPI Redis Rate Limiter API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/public")
def public_endpoint():
    return {
        "message": "This is a public endpoint without rate limiting"
    }


@app.get("/protected")
def protected_endpoint(rate_limit: dict = Depends(check_rate_limit)):
    return {
        "message": "This is a protected rate-limited endpoint",
        "rate_limit": rate_limit
    }


@app.get("/premium")
def premium_endpoint(rate_limit: dict = Depends(check_rate_limit)):
    return {
        "message": "Premium endpoint also uses rate limiting",
        "rate_limit": rate_limit
    }