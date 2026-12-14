from pydantic import BaseModel


class QuotaInfo(BaseModel):
    limit: int
    used: int
    remaining: int
    reset_date: str


class RateLimitInfo(BaseModel):
    limit: int
    remaining: int
    window_seconds: int
    reset_after_seconds: int


class UsageResponse(BaseModel):
    tier: str
    quota: QuotaInfo
    rate_limit: RateLimitInfo
