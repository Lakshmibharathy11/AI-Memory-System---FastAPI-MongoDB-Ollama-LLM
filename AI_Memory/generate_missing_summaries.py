#!/usr/bin/env python3
"""
Generate missing summaries for existing users
"""
import sys
import os

# Add server directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'server')))

def generate_missing_summaries():
    """Generate summaries for users who should have them"""
    try:
        from dbimpl.mongo import _get_db
        from server.services.memory_logic import summarize_conversation
        
        db = _get_db()
        
        print("=== GENERATING MISSING SUMMARIES ===")
        
        # Users who should have summaries based on message count
        users_to_process = [
            ("Bharathy_123", 20),  # Should have summaries at 3, 6, 9, 12, 15, 18
            ("Lakshmi_25", 10),    # Should have summaries at 3, 6, 9
            ("task_manager_001", 4),  # Should have summary at 3
            ("Annabelle_26", 4),   # Should have summary at 3
            ("A1", 3),             # Should have summary at 3
            ("Id3", 3)             # Should have summary at 3
        ]
        
        for user_id, message_count in users_to_process:
            print(f"\nProcessing user: {user_id} ({message_count} messages)")
            
            # Get recent messages for this user
            messages = list(db.messages.find({"user_id": user_id}).sort("created_at", -1).limit(20))
            
            if not messages:
                print(f"  No messages found for {user_id}")
                continue
                
            print(f"  Found {len(messages)} messages")
            
            # Use the user_id as session_id for simplicity
            session_id = user_id
            
            # Generate session summary
            try:
                print(f"  Creating session summary...")
                summarize_conversation(user_id, session_id, "session", messages)
                print(f"  SUCCESS: Session summary created")
            except Exception as e:
                print(f"  ERROR creating session summary: {e}")
            
            # Generate lifetime user summary
            try:
                print(f"  Creating lifetime user summary...")
                summarize_conversation(user_id, None, "user", [])
                print(f"  SUCCESS: Lifetime summary created")
            except Exception as e:
                print(f"  ERROR creating lifetime summary: {e}")
        
        print("\n=== CHECKING RESULTS ===")
        
        # Check what summaries were created
        for user_id, _ in users_to_process:
            summaries = list(db.summaries.find({"user_id": user_id}))
            print(f"{user_id}: {len(summaries)} summaries created")
            for summary in summaries:
                print(f"  - {summary.get('scope')}: {summary.get('text', '')[:50]}...")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    generate_missing_summaries()
