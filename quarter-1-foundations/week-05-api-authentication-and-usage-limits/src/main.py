from fastapi import Depends, FastAPI, HTTPException, Response, status

from src.schemas.chat import ChatRequest, ChatResponse
from src.schemas.usage import QuotaInfo, RateLimitInfo, UsageResponse
from src.services.api_key_service import APIKeyInfo, verify_api_key
from src.services.llm_service import generate_response
from src.services.quota_service import QuotaTracker, get_quota_tracker
from src.services.rate_limit_service import SlidingWindowRateLimiter, get_rate_limiter

app = FastAPI(
    title="AI Engineering API",
    description="Week 5 AI Engineering REST API with API Key Authentication, Quotas, and Rate Limiting",
    version="1.0.0",
)


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "message": "AI backend is running",
    }


@app.get("/api/usage", response_model=UsageResponse)
def get_usage(
    key_info: APIKeyInfo = Depends(verify_api_key),
    rate_limiter: SlidingWindowRateLimiter = Depends(get_rate_limiter),
    quota_tracker: QuotaTracker = Depends(get_quota_tracker),
):
    quota_status = quota_tracker.get_status(key_info.key, key_info.tier)
    rate_status = rate_limiter.get_status(key_info.key, key_info.tier)

    return UsageResponse(
        tier=key_info.tier,
        quota=QuotaInfo(
            limit=quota_status.limit,
            used=quota_status.used,
            remaining=quota_status.remaining,
            reset_date=quota_status.reset_date,
        ),
        rate_limit=RateLimitInfo(
            limit=rate_status.limit,
            remaining=rate_status.remaining,
            window_seconds=rate_limiter.window_seconds,
            reset_after_seconds=rate_status.reset_after_seconds,
        ),
    )


@app.post("/api/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    response: Response,
    key_info: APIKeyInfo = Depends(verify_api_key),
    rate_limiter: SlidingWindowRateLimiter = Depends(get_rate_limiter),
    quota_tracker: QuotaTracker = Depends(get_quota_tracker),
):
    current_quota = quota_tracker.get_status(key_info.key, key_info.tier)
    if not current_quota.allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Daily usage quota exceeded.",
            headers=current_quota.to_headers(),
        )

    rate_status = rate_limiter.check_and_record(key_info.key, key_info.tier)
    if not rate_status.allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please retry later.",
            headers=rate_status.to_headers(),
        )

    updated_quota = quota_tracker.consume(key_info.key, key_info.tier)

    for header_name, header_value in {
        **rate_status.to_headers(),
        **updated_quota.to_headers(),
    }.items():
        response.headers[header_name] = header_value

    ai_response = generate_response(request.message)
    return ChatResponse(response=ai_response)
