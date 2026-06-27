from fastapi import APIRouter, Response, Request, Depends

from schemas.auth_schemas import RegisterRequest, LoginRequest
from services.auth_service import (
    register_user,
    login_user,
    refresh_tokens,
    logout_user,
    logout_all_sessions,
)
from config.jwt_utils import get_current_user
from config.settings import settings

router = APIRouter(prefix="/auth", tags=["auth"])

REFRESH_COOKIE_MAX_AGE = settings.REFRESH_TOKEN_EXPIRY_DAYS * 24 * 3600


@router.post("/register", status_code=201)
async def register(payload: RegisterRequest):
    user = await register_user(payload)
    return {"message": "User registered successfully", "user": user}


@router.post("/login")
async def login(payload: LoginRequest, response: Response):
    result = await login_user(payload)

    response.set_cookie(
        "refresh_token",
        result["refresh_token"],
        httponly=True,
        secure=True,         # set False for local http dev
        samesite="strict",
        max_age=REFRESH_COOKIE_MAX_AGE,
    )

    return {
        "message": "Login successful",
        "access_token": result["access_token"],
        "user": result["user"],
    } 


@router.post("/refresh")
async def refresh(request: Request, response: Response):
    refresh_token = request.cookies.get("refresh_token")
    result = await refresh_tokens(refresh_token)

    response.set_cookie(
        "refresh_token",
        result["refresh_token"],
        httponly=True,
        secure=True,
        samesite="strict",
        max_age=REFRESH_COOKIE_MAX_AGE,
    )

    return {"message": "Token refreshed", "access_token": result["access_token"]}


@router.post("/logout")
async def logout(request: Request, response: Response):
    refresh_token = request.cookies.get("refresh_token")
    await logout_user(refresh_token)
    response.delete_cookie("refresh_token")
    return {"message": "Logged out successfully"}


@router.post("/logout-all")
async def logout_all(response: Response, user_id: str = Depends(get_current_user)):
    count = await logout_all_sessions(user_id)
    response.delete_cookie("refresh_token")
    return {"message": "Logged out from all devices", "sessions_ended": count}
