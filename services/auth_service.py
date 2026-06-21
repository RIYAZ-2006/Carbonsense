import bcrypt
import jwt

from models.user import User, RefreshToken
from config.jwt_utils import (
    generate_access_token,
    generate_refresh_token,
    decode_refresh_token,
)
from schemas.auth_schemas import RegisterRequest, LoginRequest
from fastapi import HTTPException


async def register_user(payload: RegisterRequest) -> dict:
    if await User.find_one(User.email == payload.email):
        raise HTTPException(status_code=409, detail="Email already registered")

    if await User.find_one(User.name == payload.name):
        raise HTTPException(status_code=409, detail="name already taken")

    hashed = bcrypt.hashpw(payload.password.encode(), bcrypt.gensalt()).decode()
    user = User(name=payload.name, email=payload.email, password=hashed)
    await user.insert()

    return user.to_public_dict()


async def login_user(payload: LoginRequest) -> dict:
    user = await User.find_one(User.email == payload.email)

    if not user or not bcrypt.checkpw(payload.password.encode(), user.password.encode()):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_id = str(user.id)
    access_token = generate_access_token(user_id)
    refresh_token, expires_at = generate_refresh_token(user_id)

    await RefreshToken(token=refresh_token, user_id=user_id, expires_at=expires_at).insert()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,   # router sets this as httpOnly cookie
        "user": user.to_public_dict(),
    }


async def refresh_tokens(refresh_token: str) -> dict:
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token missing")

    try:
        payload = decode_refresh_token(refresh_token)
        if payload.get("type") != "refresh":
            raise jwt.InvalidTokenError("Wrong token type")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Refresh token expired")
    except jwt.InvalidTokenError as e:
        raise HTTPException(status_code=401, detail=f"Invalid refresh token: {e}")

    stored = await RefreshToken.find_one(RefreshToken.token == refresh_token)
    if not stored:
        raise HTTPException(status_code=401, detail="Refresh token not recognized or revoked")

    user_id = payload["sub"]
    await stored.delete()

    new_access_token = generate_access_token(user_id)
    new_refresh_token, expires_at = generate_refresh_token(user_id)
    await RefreshToken(token=new_refresh_token, user_id=user_id, expires_at=expires_at).insert()

    return {"access_token": new_access_token, "refresh_token": new_refresh_token}


async def logout_user(refresh_token: str) -> None:
    if refresh_token:
        stored = await RefreshToken.find_one(RefreshToken.token == refresh_token)
        if stored:
            await stored.delete()


async def logout_all_sessions(user_id: str) -> int:
    result = await RefreshToken.find(RefreshToken.user_id == user_id).delete()
    return result.deleted_count if result else 0
