#!/usr/bin/env python3
"""
Test script to manually create summaries
"""
import sys
import os

# Add server directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'server')))

def test_summary_creation():
    """Test creating summaries manually"""
    try:
        from dbimpl.mongo import _get_db, save_summary
        
        db = _get_db()
        
        # Test saving a summary
        user_id = "test_user"
        session_id = "test_session"
        scope = "session"
        text = "This is a test session summary. The user discussed various topics about task management and AI memory systems."
        
        print(f"Creating summary for user: {user_id}")
        save_summary(user_id, session_id, scope, text)
        
        # Check if it was saved
        summary = db.summaries.find_one({"user_id": user_id, "scope": scope})
        if summary:
            print("SUCCESS: Summary created successfully!")
            print(f"Summary ID: {summary['_id']}")
            print(f"Text: {summary['text']}")
        else:
            print("FAILED: Summary not found")
            
        # Create a lifetime summary
        scope_user = "user"
        text_user = "This is a test lifetime user summary. The user is interested in AI systems and task management."
        
        print(f"\nCreating lifetime summary for user: {user_id}")
        save_summary(user_id, None, scope_user, text_user)
        
        # Check if it was saved
        summary_user = db.summaries.find_one({"user_id": user_id, "scope": scope_user})
        if summary_user:
            print("SUCCESS: Lifetime summary created successfully!")
            print(f"Summary ID: {summary_user['_id']}")
            print(f"Text: {summary_user['text']}")
        else:
            print("FAILED: Lifetime summary not found")
            
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    test_summary_creation()
