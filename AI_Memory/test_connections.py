#!/usr/bin/env python3
"""
Test script to debug AI Memory system connections
"""
import sys
import os

# Add server directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'server')))

def test_mongodb():
    """Test MongoDB connection"""
    try:
        from dbimpl.mongo import _get_db
        db = _get_db()
        # Test connection
        db.command('ping')
        print("OK - MongoDB connection successful")
        
        # Test collections
        collections = db.list_collection_names()
        print(f"Available collections: {collections}")
        return True
    except Exception as e:
        print(f"FAILED - MongoDB connection failed: {e}")
        return False

def test_ollama():
    """Test Ollama connection"""
    try:
        from services.ollama_client import get_client, test_ollama_connection
        if test_ollama_connection():
            print("OK - Ollama connection successful")
            return True
        else:
            print("FAILED - Ollama connection failed")
            return False
    except Exception as e:
        print(f"FAILED - Ollama connection failed: {e}")
        return False

def test_imports():
    """Test all imports"""
    try:
        from server.models import ChatRequest, ChatResponse
        from server.dbimpl import mongo as db
        from server.services import memory_logic
        from server.services import ollama_client
        from server.services import embeddings
        print("OK - All imports successful")
        return True
    except Exception as e:
        print(f"FAILED - Import failed: {e}")
        return False

def test_chat_endpoint():
    """Test chat endpoint logic"""
    try:
        from server.services.memory_logic import generate_reply
        print("OK - Memory logic import successful")
        return True
    except Exception as e:
        print(f"FAILED - Memory logic import failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing AI Memory System Connections...")
    print("=" * 50)
    
    # Test imports
    print("\n1. Testing imports...")
    imports_ok = test_imports()
    
    # Test MongoDB
    print("\n2. Testing MongoDB...")
    mongo_ok = test_mongodb()
    
    # Test Ollama
    print("\n3. Testing Ollama...")
    ollama_ok = test_ollama()
    
    # Test memory logic
    print("\n4. Testing memory logic...")
    memory_ok = test_chat_endpoint()
    
    print("\n" + "=" * 50)
    print("Test Results:")
    print(f"Imports: {'OK' if imports_ok else 'FAILED'}")
    print(f"MongoDB: {'OK' if mongo_ok else 'FAILED'}")
    print(f"Ollama:  {'OK' if ollama_ok else 'FAILED'}")
    print(f"Memory:  {'OK' if memory_ok else 'FAILED'}")
    
    if all([imports_ok, mongo_ok, ollama_ok, memory_ok]):
        print("\nAll tests passed! The system should work.")
    else:
        print("\nSome tests failed. Check the errors above.")
