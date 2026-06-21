"""
AI Sustainability Advisor — Claude reads the user's REAL emission data via
tools (not hallucinated) and produces personalized, numbers-backed tips.

Why tool use instead of just stuffing data into the prompt:
  1. Claude only fetches what it actually needs for the question asked
  2. Tools call the SAME impact_simulator functions used elsewhere — so the
     "save 1386kg by switching to train" claim is a real calculation, not a guess
  3. Keeps the prompt small; Claude decides what's relevant

Flow:
  User asks "how can I reduce my footprint?"
       │
       ▼
  Claude calls tool: get_user_emissions(user_id)      → reads EmissionLog
       │
       ▼
  Claude calls tool: get_user_segment(user_id)         → reads KMeans result
       │
       ▼
  Claude calls tool: simulate_change(...)              → impact_simulator math
       │
       ▼
  Claude writes final answer citing the real numbers
"""

import json
from anthropic import AsyncAnthropic

from config.settings import settings
from models.emission_log import EmissionLog
from services.impact_simulator import (
    simulate_flight_swap, simulate_diet_change,
    simulate_energy_reduction, simulate_transport_swap,
)

client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """You are CarbonSense's Sustainability Advisor.

You give personalized, numbers-backed carbon reduction tips. ALWAYS use the
provided tools to fetch the user's real emission data before giving advice —
never guess or assume their footprint.

When suggesting a change, call simulate_change to get the exact kg CO2 savings
and cite that number in your answer. Keep tips concrete and specific:
"Switch your commute from car to metro to save ~1115kg CO2/year" — not vague
advice like "consider using public transport."

Give at most 3 tips, ranked by impact (highest CO2 savings first).
"""

TOOLS = [
    {
        "name": "get_user_emissions",
        "description": "Fetch the user's emission breakdown for a given month.",
        "input_schema": {
            "type": "object",
            "properties": {
                "period": {"type": "string", "description": "YYYY-MM format"},
            },
            "required": ["period"],
        },
    },
    {
        "name": "simulate_change",
        "description": "Calculate exact CO2 savings for a proposed lifestyle change.",
        "input_schema": {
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
                        "diet_change: {current_food_kg, new_food_kg}. "
                        "energy_reduction: {current_kwh, reduction_pct}. "
                        "transport_swap: {distance_km_week, from_mode, to_mode}."
                    ),
                },
            },
            "required": ["change_type", "params"],
        },
    },
]


async def _execute_tool(tool_name: str, tool_input: dict, user_id: str) -> dict:
    """Routes a tool_use block to the actual async function and returns its result."""

    if tool_name == "get_user_emissions":
        log = await EmissionLog.find_one(
            EmissionLog.user_id == user_id,
            EmissionLog.period == tool_input["period"],
        )
        if not log:
            return {"error": "No data found for this period"}
        return log.to_dict()

    if tool_name == "simulate_change":
        change_type = tool_input["change_type"]
        params = tool_input["params"]

        if change_type == "flight_swap":
            return simulate_flight_swap(**params)
        if change_type == "diet_change":
            return simulate_diet_change(**params)
        if change_type == "energy_reduction":
            return simulate_energy_reduction(**params)
        if change_type == "transport_swap":
            return simulate_transport_swap(**params)

    return {"error": f"Unknown tool: {tool_name}"}


async def get_sustainability_tips(user_id: str, user_question: str) -> str:
    """
    Runs the full agentic tool-use loop:
    Claude asks for tools -> we execute them -> feed results back -> repeat
    until Claude gives a final text answer.
    """
    messages = [{"role": "user", "content": user_question}]

    # Cap iterations so a misbehaving loop can't run forever
    for _ in range(5):
        response = await client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            # Claude gave its final answer — extract and return the text
            text_blocks = [b.text for b in response.content if b.type == "text"]
            return "\n".join(text_blocks)

        # Claude wants to call one or more tools — execute each and reply
        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                result = await _execute_tool(block.name, block.input, user_id)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })

        messages.append({"role": "user", "content": tool_results})

    return "I wasn't able to complete the analysis — please try again."
