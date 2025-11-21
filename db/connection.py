# db/connection.py
import os
from typing import Optional

from dotenv import load_dotenv
from pymongo import MongoClient, ASCENDING
from pymongo.collection import Collection

# Ensure environment variables are loaded
load_dotenv()


def get_mongo_client() -> MongoClient:
    """
    Create and return a MongoDB client using the URI from environment variables.
    """
    mongo_uri = os.getenv("MONGODB_URI")
    if not mongo_uri:
        raise ValueError("MONGODB_URI is not set in environment (.env)")

    return MongoClient(mongo_uri)


def get_collection() -> Collection:
    """
    Return the MongoDB collection defined by environment variables.
    The database and collection will be created automatically on first use.
    """
    client = get_mongo_client()

    db_name = os.getenv("MONGODB_DB_NAME", "emc_event_db")
    collection_name = os.getenv("MONGODB_COLLECTION_NAME", "declarations")

    db = client[db_name]
    collection = db[collection_name]
    return collection


def init_collection() -> None:
    """
    Initialize the collection (e.g. create indexes).
    MongoDB will create the collection automatically on first access,
    but here we ensure indexes exist.
    """
    collection = get_collection()

    # Example indexes (tune as needed)
    collection.create_index([("numero_cpa", ASCENDING)], name="idx_numero_cpa")
    collection.create_index([("data_evento_emc", ASCENDING)], name="idx_data_evento_emc")
    collection.create_index([("expedidor_nif", ASCENDING)], name="idx_expedidor_nif")


def numero_cpa_exists(numero_cpa: str) -> bool:
    """
    Check if a NumeroCPA value already exists in the MongoDB collection.
    Returns True if exists, False otherwise.
    """
    collection = get_collection()
    return collection.count_documents({"numero_cpa": numero_cpa}, limit=1) > 0
