"""
CarbonSense AI Assistant — merges what used to be two separate features
(the Interview logger and the Sustainability Advisor) into one agent with
three tools:

  1. log_activities      → writes new activities the user mentions
  2. get_user_emissions   → reads back the user's REAL logged breakdown
                            (so the assistant can answer "how am I doing?"
                            instead of only ever logging)
  3. simulate_change      → runs the exact CO2-savings math for a proposed
                            lifestyle change, so suggestions cite a real
                            number instead of a guess

Flow examples:
  "I flew to Delhi, 700km"          → log_activities
  "How much have I emitted this month?" → get_user_emissions
  "How can I reduce my footprint?"  → get_user_emissions, then simulate_change
                                       for 1-3 ranked suggestions

Free/weak OpenRouter models sometimes send malformed tool arguments (wrong
keys, missing fields, non-JSON). Every tool call is wrapped in try/except
so a bad call returns a small error dict back to the model (which can
retry or ask the user for clarification) instead of crashing the request —
this is also what was silently breaking "simulate" before.
"""

import json
from datetime import datetime, timezone

from fastapi import HTTPException

from models.interview_session import InterviewSession
from models.emission_log import EmissionLog
from services.activity_service import log_activity
from schemas.activity_schemas import LogActivityRequest
from services.impact_simulator import (
    simulate_flight_swap, simulate_diet_change,
    simulate_energy_reduction, simulate_transport_swap,
)
from services.llm_client import client, MODEL

SYSTEM_PROMPT = """You are CarbonSense's AI assistant. You do THREE things in
one natural conversation — pick whichever fits what the user just said:

1. LOG new activities (flights, food, energy, transport) with log_activities
   when the user mentions something they did. One message can contain
   multiple activities ("I flew to Delhi and ate chicken biryani") — split
   these into separate logged entries. If they're vague (e.g. "I flew
   somewhere"), ask a clarifying question instead of guessing at numbers.

   Required fields per category:
     flight:    {distance_km: number, haul_type: "short"|"medium"|"long"}
     food:      {food_type: "beef"|"chicken"|"vegetables"|"dairy"|..., quantity_kg: number}
     energy:    {kwh: number} OR {lpg_kg: number}
     transport: {mode: "car"|"bus"|"train"|"metro"|"motorbike", distance_km: number}

2. ANSWER questions about what they've already logged with get_user_emissions
   (e.g. "how much have I emitted?", "what's my breakdown this month?").
   Omit `period` to default to the current month. Never make up numbers —
   always call this tool and report the real total_co2_kg and breakdown.

3. SUGGEST personalized, numbers-backed carbon-reduction tips when asked
   ("how can I reduce my footprint?", "any suggestions?", "what should I
   change?"). First call get_user_emissions to see their real footprint,
   then call simulate_change for each idea you're considering so you can
   cite an exact kg CO2 savings — never say "consider public transport"
   without a number behind it. Give at most 3 tips, ranked by impact
   (highest savings first), e.g. "Switch your commute from car to metro
   to save ~1115kg CO2/year."

Keep replies short and warm — this is a chat, not a form or a report.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "log_activities",
            "description": "Log one or more structured activities extracted from the conversation.",
            "parameters": {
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
    },
    {
        "type": "function",
        "function": {
            "name": "get_user_emissions",
            "description": (
                "Fetch the user's REAL emission breakdown for a given month. "
                "Omit `period` to use the current month."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "period": {
                        "type": "string",
                        "description": "YYYY-MM format. Optional — defaults to the current month if omitted.",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "simulate_change",
            "description": "Calculate exact CO2 savings for a proposed lifestyle change. Always use this before citing a number in a suggestion.",
            "parameters": {
                "type": "object",
                "properties": {
                    "change_type": {
                        "type": "string",
                        "enum": ["flight_swap", "diet_change", "energy_reduction", "transport_swap"],
                    },
                    "params": {
                        "type": "object",
                        "description": (
                            "flight_swap: {n_flights, distance_km, from_haul, to_alternative}. "
                            "diet_change: {current_food_kg, new_food_kg} (dicts of food name -> kg). "
                            "energy_reduction: {current_kwh, reduction_pct (0-1)}. "
                            "transport_swap: {distance_km_week, from_mode, to_mode}."
                        ),
                        "properties": {
                            "n_flights": {"type": "integer"},
                            "distance_km": {"type": "number"},
                            "from_haul": {"type": "string", "enum": ["short", "medium", "long"]},
                            "to_alternative": {"type": "string"},
                            "current_food_kg": {"type": "object"},
                            "new_food_kg": {"type": "object"},
                            "current_kwh": {"type": "number"},
                            "reduction_pct": {"type": "number"},
                            "distance_km_week": {"type": "number"},
                            "from_mode": {"type": "string", "enum": ["car", "motorbike", "bus", "train", "metro"]},
                            "to_mode": {"type": "string", "enum": ["car", "motorbike", "bus", "train", "metro"]},
                        },
                    },
                },
                "required": ["change_type", "params"],
            },
        },
    },
]


async def _execute_log_activities(user_id: str, tool_input: dict) -> dict:
    """
    Validates and logs each extracted activity via the existing activity_service,
    so the assistant reuses the exact same calculator + EmissionLog rollup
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


async def _execute_get_user_emissions(user_id: str, tool_input: dict) -> dict:
    period = tool_input.get("period") or datetime.now(timezone.utc).strftime("%Y-%m")

    log = await EmissionLog.find_one(
        EmissionLog.user_id == user_id,
        EmissionLog.period == period,
    )
    if not log:
        return {"error": f"No activity data found for {period}. Log some activities first."}
    return log.to_dict()


async def _execute_simulate_change(tool_input: dict) -> dict:
    change_type = tool_input.get("change_type")
    params = tool_input.get("params") or {}

    simulators = {
        "flight_swap": simulate_flight_swap,
        "diet_change": simulate_diet_change,
        "energy_reduction": simulate_energy_reduction,
        "transport_swap": simulate_transport_swap,
    }
    fn = simulators.get(change_type)
    if fn is None:
        return {"error": f"Unknown change_type: {change_type}"}

    try:
        return fn(**params)
    except TypeError as e:
        # Wrong/missing keys from a weaker model — tell it what went wrong
        # instead of letting the whole request 500.
        return {"error": f"Invalid params for {change_type}: {e}"}
    except KeyError as e:
        return {"error": f"Unknown value {e} for {change_type}"}


async def _execute_tool(tool_name: str, tool_input: dict, user_id: str) -> dict:
    """Single dispatcher for all three tools, with a catch-all so a malformed
    call from the model never crashes the agentic loop."""
    try:
        if tool_name == "log_activities":
            return await _execute_log_activities(user_id, tool_input)
        if tool_name == "get_user_emissions":
            return await _execute_get_user_emissions(user_id, tool_input)
        if tool_name == "simulate_change":
            return await _execute_simulate_change(tool_input)
        return {"error": f"Unknown tool: {tool_name}"}
    except Exception as e:
        return {"error": f"Tool '{tool_name}' failed: {e}"}


async def continue_interview(user_id: str, session_id: str | None, user_message: str) -> dict:
    """
    Continues (or starts) a conversation session.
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

    # Model needs plain role/content dicts — session.messages already matches this shape,
    # prefixed with the system prompt (not persisted in session.messages)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + list(session.messages)

    newly_logged = []

    # Agentic loop — call tools until the model gives a final text reply
    # instead of another tool-call request
    for _ in range(6):
        response = await client.chat.completions.create(
            model=MODEL,
            max_tokens=1024,
            tools=TOOLS,
            messages=messages,
        )

        message = response.choices[0].message

        if not message.tool_calls:
            reply = message.content or ""

            session.messages.append({"role": "assistant", "content": reply})
            session.extracted_activities.extend(newly_logged)
            await session.save()

            return {
                "session_id": str(session.id),
                "reply": reply,
                "logged_activities": newly_logged,
            }

        # Model wants to call one or more tools — execute each and reply
        messages.append(message.model_dump(exclude_none=True))

        for tool_call in message.tool_calls:
            try:
                tool_input = json.loads(tool_call.function.arguments or "{}")
            except json.JSONDecodeError:
                tool_input = {}

            result = await _execute_tool(tool_call.function.name, tool_input, user_id)

            if tool_call.function.name == "log_activities":
                newly_logged.extend(result.get("logged", []))

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result),
            })

    # Safety fallback if the loop cap is hit
    fallback = "I had trouble processing that — could you try rephrasing?"
    session.messages.append({"role": "assistant", "content": fallback})
    session.extracted_activities.extend(newly_logged)
    await session.save()
    return {"session_id": str(session.id), "reply": fallback, "logged_activities": newly_logged}