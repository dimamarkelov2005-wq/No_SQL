from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure, DuplicateKeyError
from .config import MONGO_URI, DB_NAME, COLLECTION_NAME

_client = None

def get_client() -> MongoClient:
    global _client
    if _client is None:
        _client = MongoClient(
            MONGO_URI,
            serverSelectionTimeoutMS=3000
        )
        # проверка соединения
        _client.admin.command("ping")
    return _client

def get_collection():
    client = get_client()
    return client[DB_NAME][COLLECTION_NAME]

def ensure_indexes():
    coll = get_collection()
    coll.create_index(
        [("studentId", ASCENDING), ("courseId", ASCENDING), ("semester", ASCENDING)],
        unique=True,
        name="unique_enrollment"
    )
    print("Индекс unique_enrollment создан (или уже существует).")

def close_client():
    global _client
    if _client is not None:
        _client.close()
        _client = None
