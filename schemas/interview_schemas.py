from pydantic import BaseModel, Field
from typing import Optional


class InterviewMessageRequest(BaseModel):
    session_id: Optional[str] = Field(
        default=None,
        description="Omit to start a new interview session.",
    )
    message: str = Field(min_length=1, max_length=1000)
