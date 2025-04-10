from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from openapi_server.cfg.config import ServerSettings
from openapi_server.impl.odm_models import document_models

settings = ServerSettings()

async def init_db():
    client = AsyncIOMotorClient(
        host = settings.main_db_host,
        port = settings.main_db_port,
        username = settings.main_db_username,
        password = settings.main_db_password,
        connect = settings.main_db_connect
    )

    await init_beanie(database=client[settings.main_db_name], document_models=document_models)