import os
import ollama
from typing import List

def get_client():
    """Get Ollama client with connection test"""
    try:
        # Test connection to Ollama
        ollama.list()
        return ollama
    except Exception as e:
        print(f"Ollama connection error: {e}")
        raise Exception("Cannot connect to Ollama. Make sure Ollama is running on localhost:11434")

def response_model() -> str:
    """Get the chat model name"""
    return os.getenv("CHAT_MODEL", "llama3.1:8b")

def embedding_model() -> str:
    """Get the embedding model name"""
    return os.getenv("EMBED_MODEL", "llama3.1:8b")

def test_ollama_connection():
    """Test if Ollama is accessible"""
    try:
        models = ollama.list()
        print(f"Available models: {[m['name'] for m in models['models']]}")
        return True
    except Exception as e:
        print(f"Ollama test failed: {e}")
        return False
