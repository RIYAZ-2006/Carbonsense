from fastapi import APIRouter, Depends, HTTPException

from models.user import User
from config.jwt_utils import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
async def get_profile(user_id: str = Depends(get_current_user)):
    user = await User.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"user": user.to_public_dict()}
