#!/usr/bin/env python3
"""
Debug script to check summaries in MongoDB
"""
import sys
import os
from datetime import datetime

# Add server directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'server')))

def check_summaries():
    """Check what summaries exist in the database"""
    try:
        from dbimpl.mongo import _get_db
        
        db = _get_db()
        
        print("=== CHECKING SUMMARIES ===")
        summaries = list(db.summaries.find({}))
        print(f"Total summaries found: {len(summaries)}")
        
        for summary in summaries:
            print(f"\nSummary ID: {summary.get('_id')}")
            print(f"User ID: {summary.get('user_id')}")
            print(f"Session ID: {summary.get('session_id')}")
            print(f"Scope: {summary.get('scope')}")
            print(f"Text: {summary.get('text', '')[:100]}...")
            print(f"Created: {summary.get('created_at')}")
            print("-" * 50)
        
        print("\n=== CHECKING MESSAGES ===")
        messages = list(db.messages.find({}).sort("created_at", -1).limit(10))
        print(f"Total messages found: {len(messages)}")
        
        user_counts = {}
        for msg in messages:
            user_id = msg.get('user_id', 'unknown')
            if user_id not in user_counts:
                user_counts[user_id] = 0
            user_counts[user_id] += 1
        
        print("Messages per user:")
        for user_id, count in user_counts.items():
            print(f"  {user_id}: {count} messages")
        
        print("\n=== CHECKING EPISODES ===")
        episodes = list(db.episodes.find({}))
        print(f"Total episodes found: {len(episodes)}")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    check_summaries()


