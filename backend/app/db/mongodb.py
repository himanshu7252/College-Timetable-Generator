"""MongoDB connection helpers."""

from typing import Any

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from bson import ObjectId

from app.core.config import get_settings


class MongoManager:
    """Small helper around the Motor client."""

    def __init__(self) -> None:
        self.client: AsyncIOMotorClient | None = None
        self.database: AsyncIOMotorDatabase | None = None

    async def connect(self) -> AsyncIOMotorDatabase:
        settings = get_settings()
        self.client = AsyncIOMotorClient(settings.mongo_uri)
        self.database = self.client[settings.mongo_db]
        await self.database.command("ping")
        return self.database

    async def close(self) -> None:
        if self.client is not None:
            self.client.close()
        self.client = None
        self.database = None

    def get_database(self) -> AsyncIOMotorDatabase:
        if self.database is None:
            raise RuntimeError("MongoDB is not connected.")
        return self.database

    async def ensure_indexes(self) -> None:
        """Create the indexes used by the app."""

        database = self.get_database()
        await database["teachers"].create_index("code", unique=True)
        await database["subjects"].create_index("code", unique=True)
        await database["rooms"].create_index("code", unique=True)
        await database["sections"].create_index("code", unique=True)
        await database["timetables"].create_index("generated_at")


mongo_manager = MongoManager()


def serialize_document(document: dict[str, Any] | None) -> dict[str, Any] | None:
    """Convert Mongo's `_id` field into the API-facing `id` field."""

    if document is None:
        return None
    payload = dict(document)
    mongo_id = payload.pop("_id")
    payload["id"] = str(mongo_id) if isinstance(mongo_id, ObjectId) else mongo_id
    return payload

