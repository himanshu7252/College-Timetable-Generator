"""Generic repository helpers for MongoDB collections."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Generic, Iterable, TypeVar, cast

from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel
from pymongo import ReturnDocument

from app.db.mongodb import serialize_document

ModelT = TypeVar("ModelT", bound=BaseModel)


class BaseRepository(Generic[ModelT]):
    """Tiny typed repository around a MongoDB collection."""

    def __init__(self, database: AsyncIOMotorDatabase, collection_name: str, model_cls: type[ModelT]) -> None:
        self.collection = database[collection_name]
        self.model_cls = model_cls

    def _document_to_model(self, document: dict[str, Any] | None) -> ModelT | None:
        payload = serialize_document(document)
        if payload is None:
            return None
        return self.model_cls(**cast(dict[str, Any], payload))

    def _prepare_document(self, payload: BaseModel | dict[str, Any]) -> dict[str, Any]:
        document = payload.model_dump(mode="python") if isinstance(payload, BaseModel) else dict(payload)
        if "id" in document:
            document["_id"] = document.pop("id")
        document["updated_at"] = datetime.now(timezone.utc)
        document.setdefault("created_at", document["updated_at"])
        return document

    async def list(self, sort: list[tuple[str, int]] | None = None) -> list[ModelT]:
        cursor = self.collection.find()
        if sort:
            cursor = cursor.sort(sort)
        documents = await cursor.to_list(length=None)
        models: list[ModelT] = []
        for document in documents:
            model = self._document_to_model(document)
            if model is not None:
                models.append(model)
        return models

    async def get(self, item_id: str) -> ModelT | None:
        document = await self.collection.find_one({"_id": item_id})
        return self._document_to_model(document)

    async def get_by_field(self, field: str, value: Any) -> ModelT | None:
        document = await self.collection.find_one({field: value})
        return self._document_to_model(document)

    async def find_many(self, ids: Iterable[str]) -> list[ModelT]:
        documents = await self.collection.find({"_id": {"$in": list(ids)}}).to_list(length=None)
        models: list[ModelT] = []
        for document in documents:
            model = self._document_to_model(document)
            if model is not None:
                models.append(model)
        return models

    async def create(self, payload: BaseModel | dict[str, Any]) -> ModelT:
        document = self._prepare_document(payload)
        await self.collection.insert_one(document)
        model = self._document_to_model(document)
        assert model is not None
        return model

    async def create_many(self, payloads: Iterable[BaseModel | dict[str, Any]]) -> list[ModelT]:
        documents = [self._prepare_document(item) for item in payloads]
        if documents:
            await self.collection.insert_many(documents)
        models: list[ModelT] = []
        for document in documents:
            model = self._document_to_model(document)
            if model is not None:
                models.append(model)
        return models

    async def replace(self, item_id: str, payload: BaseModel | dict[str, Any]) -> ModelT | None:
        document = self._prepare_document(payload)
        document["_id"] = item_id
        result = await self.collection.replace_one({"_id": item_id}, document)
        if result.matched_count == 0:
            return None
        model = self._document_to_model(document)
        assert model is not None
        return model

    async def update(self, item_id: str, updates: dict[str, Any]) -> ModelT | None:
        updates["updated_at"] = datetime.now(timezone.utc)
        document = await self.collection.find_one_and_update(
            {"_id": item_id},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return self._document_to_model(document)

    async def delete(self, item_id: str) -> bool:
        result = await self.collection.delete_one({"_id": item_id})
        return result.deleted_count > 0

    async def clear(self) -> None:
        await self.collection.delete_many({})
