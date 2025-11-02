#!/usr/bin/env python3
"""
Check summaries for real users from chat sessions
"""
import sys
import os

# Add server directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'server')))

def check_real_users():
    """Check summaries for real users"""
    try:
        from dbimpl.mongo import _get_db
        
        db = _get_db()
        
        print("=== CHECKING REAL USER SUMMARIES ===")
        
        # Get all unique user_ids from messages
        pipeline = [
            {"$group": {"_id": "$user_id", "message_count": {"$sum": 1}}},
            {"$sort": {"message_count": -1}}
        ]
        users = list(db.messages.aggregate(pipeline))
        
        print("Users found in messages:")
        for user in users:
            user_id = user["_id"]
            count = user["message_count"]
            print(f"  {user_id}: {count} messages")
            
            # Check if this user has summaries
            summaries = list(db.summaries.find({"user_id": user_id}))
            print(f"    Summaries found: {len(summaries)}")
            
            for summary in summaries:
                print(f"      - Scope: {summary.get('scope')}")
                print(f"        Text: {summary.get('text', '')[:50]}...")
                print(f"        Created: {summary.get('created_at')}")
            print()
        
        print("\n=== CHECKING WHY SUMMARIES AREN'T CREATED ===")
        
        # Check the trigger logic for each user
        for user in users:
            user_id = user["_id"]
            count = user["message_count"]
            
            # Check if count is divisible by 3
            if count % 3 == 0:
                print(f"{user_id}: {count} messages - SHOULD have summaries (divisible by 3)")
            else:
                print(f"{user_id}: {count} messages - WON'T have summaries (not divisible by 3)")
                
                # Show how many more messages needed
                needed = 3 - (count % 3)
                print(f"  Need {needed} more messages to trigger summary")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    check_real_users()


