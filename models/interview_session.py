from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime, timezone
from typing import Annotated, Literal, Optional

MessageRole = Literal["user", "assistant"]


class InterviewSession(Document):
    """
    Stores one multi-turn conversation between a user and the AI Interview Agent.
    Each session accumulates messages until Claude has extracted enough
    structured activity data to log it, then marks itself complete.
    """
    user_id: Annotated[str, Indexed()]
    messages: list[dict] = Field(default_factory=list)   # [{"role": "user", "content": "..."}]

    status: Literal["active", "completed"] = "active"
    extracted_activities: list[dict] = Field(default_factory=list)  # logged Activity dicts

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "interview_sessions"
        indexes = [
            [("user_id", 1), ("status", 1)],
        ]

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "status": self.status,
            "messages": self.messages,
            "extracted_activities": self.extracted_activities,
            "updated_at": self.updated_at.isoformat(),
        }
