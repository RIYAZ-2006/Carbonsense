"""
AI Interview Agent — has a natural conversation with the user to collect
activity data, then extracts structured fields and logs them via the
SAME activity_service used by the manual /activities form.

Why a separate agent instead of just a form:
  - Users don't always know category boundaries ("does my scooter count as
    motorbike or car?") — conversation handles ambiguity a form can't
  - One message can contain multiple activities ("I flew to Delhi and ate
    chicken biryani") — the agent splits these into separate logged entries
  - Lower friction than filling structured fields for casual daily logging

Flow:
  User: "I took 2 flights to Mumbai last month, about 700km each"
       │
       ▼
  Claude extracts structured JSON via the log_activities tool
       │
       ▼
  We validate + call the EXISTING log_activity() from activity_service
       │
       ▼
  Claude confirms back to the user with what was logged
"""

import json
from anthropic import AsyncAnthropic

from config.settings import settings
from models.interview_session import InterviewSession
from services.activity_service import log_activity
from schemas.activity_schemas import LogActivityRequest
from fastapi import HTTPException

client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """You are CarbonSense's Interview Agent. You have a friendly,
natural conversation with the user to learn about their flights, food, energy
use, and transport habits.

When the user mentions a specific activity with enough detail to log it,
call the log_activities tool with structured data. You can log MULTIPLE
activities from one message if the user mentions several.

Required fields per category:
  flight:    {distance_km: number, haul_type: "short"|"medium"|"long"}
  food:      {food_type: "beef"|"chicken"|"vegetables"|"dairy"|..., quantity_kg: number}
  energy:    {kwh: number} OR {lpg_kg: number}
  transport: {mode: "car"|"bus"|"train"|"metro"|"motorbike", distance_km: number}

If the user is vague (e.g. "I flew somewhere"), ask a clarifying question
instead of guessing. Don't call the tool until you have real numbers.

Keep your conversational replies short and warm — this is a chat, not a form.
"""

TOOLS = [
    {
        "name": "log_activities",
        "description": "Log one or more structured activities extracted from the conversation.",
        "input_schema": {
            "type": "object",
            "properties": {
                "activities": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "category": {
                                "type": "string",
                                "enum": ["flight", "food", "energy", "transport"],
                            },
                            "details": {
                                "type": "object",
                                "description": "Category-specific fields, see system prompt for schema per category.",
                            },
                        },
                        "required": ["category", "details"],
                    },
                },
            },
            "required": ["activities"],
        },
    },
]


async def _execute_log_activities(user_id: str, tool_input: dict) -> dict:
    """
    Validates and logs each extracted activity via the existing activity_service,
    so the Interview Agent reuses the exact same calculator + EmissionLog rollup
    logic as the manual /activities endpoint — no duplicated business logic.
    """
    logged = []
    errors = []

    for raw_activity in tool_input.get("activities", []):
        try:
            payload = LogActivityRequest(
                category=raw_activity["category"],
                details=raw_activity["details"],
            )
            result = await log_activity(user_id, payload)
            logged.append(result)
        except HTTPException as e:
            errors.append({"activity": raw_activity, "error": e.detail})
        except Exception as e:
            errors.append({"activity": raw_activity, "error": str(e)})

    return {"logged": logged, "errors": errors}


async def continue_interview(user_id: str, session_id: str | None, user_message: str) -> dict:
    """
    Continues (or starts) an interview session.
    Returns {"session_id": ..., "reply": ..., "logged_activities": [...]}
    """
    if session_id:
        session = await InterviewSession.get(session_id)
        if not session or session.user_id != user_id:
            raise HTTPException(status_code=404, detail="Interview session not found")
    else:
        session = InterviewSession(user_id=user_id)
        await session.insert()

    session.messages.append({"role": "user", "content": user_message})

    # Claude needs plain role/content dicts — session.messages already matches this shape
    messages = list(session.messages)

    newly_logged = []

    # Agentic loop — same pattern as the advisor: call tools until Claude
    # gives a final text reply instead of another tool_use request
    for _ in range(5):
        response = await client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            text_blocks = [b.text for b in response.content if b.type == "text"]
            reply = "\n".join(text_blocks)

            session.messages.append({"role": "assistant", "content": reply})
            session.extracted_activities.extend(newly_logged)
            await session.save()

            return {
                "session_id": str(session.id),
                "reply": reply,
                "logged_activities": newly_logged,
            }

        # Claude wants to log activities — execute and feed results back
        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type == "tool_use" and block.name == "log_activities":
                result = await _execute_log_activities(user_id, block.input)
                newly_logged.extend(result["logged"])
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })

        messages.append({"role": "user", "content": tool_results})

    # Safety fallback if the loop cap is hit
    fallback = "I had trouble processing that — could you try rephrasing?"
    session.messages.append({"role": "assistant", "content": fallback})
    await session.save()
    return {"session_id": str(session.id), "reply": fallback, "logged_activities": newly_logged}
