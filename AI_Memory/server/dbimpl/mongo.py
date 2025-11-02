from __future__ import annotations
import os, json, datetime as dt
from typing import List, Optional, Tuple
from pymongo import MongoClient

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
DB_NAME = "taskmanagement"  # Reuse the same database from Part 1

_client = None
_db = None

def _get_client():
    global _client
    if _client is None:
        _client = MongoClient(MONGODB_URI)
    return _client

def _get_db():
    global _db
    if _db is None:
        client = _get_client()
        _db = client[DB_NAME]
    return _db

def init_db():
    """Initialize database collections and indexes"""
    db = _get_db()
    # Collections will be created automatically when first document is inserted
    # Create indexes for better performance
    db.messages.create_index([("user_id", 1), ("session_id", 1), ("created_at", -1)])
    db.summaries.create_index([("user_id", 1), ("scope", 1), ("created_at", -1)])
    db.episodes.create_index([("user_id", 1), ("created_at", -1)])
    db.episodes.create_index([("user_id", 1), ("importance", -1)])

def save_message(user_key: str, session_key: str, role: str, content: str):
    """Save a message to the messages collection"""
    db = _get_db()
    message = {
        "user_id": user_key,
        "session_id": session_key,
        "role": role,
        "content": content,
        "created_at": dt.datetime.utcnow()
    }
    db.messages.insert_one(message)

def fetch_recent_messages(session_key: str, limit: int = 20):
    """Fetch recent messages for a session"""
    db = _get_db()
    cursor = db.messages.find({"session_id": session_key}).sort("created_at", -1).limit(limit)
    return list(cursor)

def count_user_messages(user_key: str) -> int:
    """Count total messages for a user"""
    db = _get_db()
    return db.messages.count_documents({"user_id": user_key})

def save_summary(user_key: str, session_key: Optional[str], scope: str, text: str):
    """Save or update a summary"""
    db = _get_db()
    query = {"user_id": user_key, "scope": scope}
    if session_key:
        query["session_id"] = session_key
    else:
        query["session_id"] = None # Lifetime summary

    update = {
        "$set": {
            "text": text,
            "created_at": dt.datetime.utcnow()
        },
        "$setOnInsert": {
            "user_id": user_key,
            "session_id": session_key if session_key else None,
            "scope": scope
        }
    }
    db.summaries.update_one(query, update, upsert=True)

def latest_summary(user_key: str, session_key: Optional[str], scope: str) -> Optional[str]:
    """Get the latest summary for a user"""
    db = _get_db()
    query = {"user_id": user_key, "scope": scope}
    if session_key:
        query["session_id"] = session_key
    else:
        query["session_id"] = None
    
    doc = db.summaries.find_one(query, sort=[("created_at", -1)])
    return doc["text"] if doc else None

def save_episode(user_key: str, session_key: Optional[str], fact: str, importance: float, embedding: Optional[list]):
    """Save an episode to the episodes collection"""
    db = _get_db()
    episode = {
        "user_id": user_key,
        "session_id": session_key,
        "fact": fact,
        "importance": importance,
        "embedding": embedding,
        "created_at": dt.datetime.utcnow()
    }
    db.episodes.insert_one(episode)

def fetch_all_episodes(user_key: str):
    """Fetch all episodes for a user"""
    db = _get_db()
    cursor = db.episodes.find({"user_id": user_key}).sort("created_at", -1)
    episodes = []
    for doc in cursor:
        episodes.append(doc)
    return episodes

def aggregate_counts_by_day(user_key: str):
    """Aggregate message counts by day for a user"""
    db = _get_db()
    pipeline = [
        {"$match": {"user_id": user_key}},
        {"$group": {
            "_id": { "$dateToString": { "format": "%Y-%m-%d", "date": "$created_at" } },
            "count": { "$sum": 1 }
        }},
        {"$sort": {"_id": 1}}
    ]
    return list(db.messages.aggregate(pipeline))

def ensure_user_and_session(user_key: str, session_key: str):
    """Ensure user and session exist (no-op for now, collections are created on first insert)"""
    pass

def fetch_user_tasks(user_key: str):
    """Fetch tasks for a user from the 'tasks' collection"""
    db = _get_db()
    # Assuming 'tasks' collection has a 'user_id' field or similar to link to the AI Memory user
    # For this demo, we'll just fetch all tasks as there's no direct user_id in the Node.js tasks
    # In a real app, you'd map the AI Memory user_id to the task owner
    cursor = db.tasks.find({}) # Fetch all tasks from the 'tasks' collection
    return list(cursor)