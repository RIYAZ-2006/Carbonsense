from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie

from config.settings import settings
from models.user import User, RefreshToken
from models.activity import Activity
from models.emission_log import EmissionLog
from models.interview_session import InterviewSession


async def init_db():
    """
    Called once at FastAPI startup (see main.py lifespan).
    Connects Motor (async MongoDB driver) and registers all Beanie Documents.
    """
    client = AsyncIOMotorClient(settings.MONGO_URI)

    await init_beanie(
        database=client[settings.MONGO_DB_NAME],
        document_models=[
            User,
            RefreshToken,
            Activity,
            EmissionLog,
            InterviewSession,
        ],
    )

    return client
