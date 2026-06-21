from fastapi import APIRouter, Depends

from schemas.interview_schemas import InterviewMessageRequest
from services.interview_agent_service import continue_interview
from config.jwt_utils import get_current_user

router = APIRouter(prefix="/interview", tags=["interview"])


@router.post("/message")
async def send_message(payload: InterviewMessageRequest, user_id: str = Depends(get_current_user)):
    """
    Sends one message in a conversational activity-logging session.
    Omit session_id on the first call to start a new session; pass it back
    on subsequent calls to continue the same conversation.
    """
    result = await continue_interview(user_id, payload.session_id, payload.message)
    return result
