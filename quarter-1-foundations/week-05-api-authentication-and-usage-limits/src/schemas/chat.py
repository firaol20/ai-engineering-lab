from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000,
        description="The message sent to the AI",
    )


class ChatResponse(BaseModel):
    response: str = Field(description="The AI-generated response")
