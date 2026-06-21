from fastapi import APIRouter, Depends

from schemas.advisor_schemas import AdvisorRequest
from services.advisor_service import get_sustainability_tips
from config.jwt_utils import get_current_user

router = APIRouter(prefix="/advisor", tags=["advisor"])


@router.post("/tips")
async def get_tips(payload: AdvisorRequest, user_id: str = Depends(get_current_user)):
    """
    Sends the user's question to Claude, which calls tools to read their
    real emission data and run impact simulations before answering.
    """
    answer = await get_sustainability_tips(user_id, payload.question)
    return {"answer": answer}
