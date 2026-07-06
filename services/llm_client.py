"""
Shared LLM client — OpenRouter's API is OpenAI-compatible, so we use the
`openai` SDK pointed at OpenRouter's base_url instead of the `anthropic` SDK.

Used by services/interview_agent_service.py (which now handles logging,
reading back emissions, and giving suggestions — the old advisor_service.py
was merged into it) so there's a single place to swap providers/models/keys.
"""

from openai import AsyncOpenAI
from config.settings import settings

client = AsyncOpenAI(
    api_key=settings.OPENROUTER_API_KEY,
    base_url=settings.OPENROUTER_BASE_URL,
)

MODEL = settings.OPENROUTER_MODEL