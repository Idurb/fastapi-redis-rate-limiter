from pydantic import BaseModel


class MessageResponse(BaseModel):
    message: str


class RateLimitResponse(BaseModel):
    detail: str
    limit: int
    window_seconds: int
    retry_after_seconds: int