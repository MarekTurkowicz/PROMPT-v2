import os
from functools import cache
from typing import Any

from pymongo import MongoClient
from pymongo.database import Database

DEFAULT_MONGO_URL = "mongodb://localhost:27017/?replicaSet=rs0&directConnection=true"


@cache
def _client(url: str) -> MongoClient[dict[str, Any]]:
    return MongoClient(url)


def get_database() -> Database[dict[str, Any]]:
    client = _client(os.environ.get("MONGO_URL", DEFAULT_MONGO_URL))
    return client[os.environ.get("MONGO_DB", "promt")]
