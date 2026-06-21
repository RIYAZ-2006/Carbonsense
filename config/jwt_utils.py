import jwt
from datetime import datetime, timedelta, timezone
from fastapi import Header, HTTPException, status

from config.settings import settings


# ─── Token Generation ────────────────────────────────────────────────────────

def generate_access_token(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "type": "access",
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRY_MINUTES
        ),
    }
    return jwt.encode(payload, settings.ACCESS_TOKEN_SECRET, algorithm="HS256")


def generate_refresh_token(user_id: str) -> tuple[str, datetime]:
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRY_DAYS
    )
    payload = {
        "sub": user_id,
        "type": "refresh",
        "iat": datetime.now(timezone.utc),
        "exp": expires_at,
    }
    token = jwt.encode(payload, settings.REFRESH_TOKEN_SECRET, algorithm="HS256")
    return token, expires_at


# ─── Token Decoding ───────────────────────────────────────────────────────────

def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.ACCESS_TOKEN_SECRET, algorithms=["HS256"])


def decode_refresh_token(token: str) -> dict:
    return jwt.decode(token, settings.REFRESH_TOKEN_SECRET, algorithms=["HS256"])


# ─── FastAPI Dependency — protects routes ─────────────────────────────────────
# Usage in a route:
#
#   @router.get("/me")
#   async def get_me(user_id: str = Depends(get_current_user)):
#       ...

async def get_current_user(authorization: str = Header(None)) -> str:
    """
    Reads the Authorization: Bearer <token> header, validates it,
    and returns the user_id. Raises 401 on any failure.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or malformed Authorization header",
        )

    token = authorization.split(" ", 1)[1]

    try:
        payload = decode_access_token(token)
        if payload.get("type") != "access":
            raise jwt.InvalidTokenError("Wrong token type")
        return payload["sub"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Access token expired")
    except jwt.InvalidTokenError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")
