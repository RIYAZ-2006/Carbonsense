from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime, timezone
from typing import Annotated


class User(Document):
    email: Annotated[str, Indexed(unique=True)]
    name: Annotated[str, Indexed(unique=True)]
    password: str  # bcrypt hash

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "users"

    def to_public_dict(self) -> dict:
        return {
            "id": str(self.id),
            "email": self.email,
            "name": self.name,
            "created_at": self.created_at.isoformat(),
        }


class RefreshToken(Document):
    """Allowlist of active refresh tokens. Delete = instant revoke."""
    token: Annotated[str, Indexed(unique=True)]
    user_id: str
    expires_at: datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "refresh_tokens"
        indexes = [
            [("expires_at", 1)],  # TTL index, set expireAfterSeconds=0 in Mongo
        ]
