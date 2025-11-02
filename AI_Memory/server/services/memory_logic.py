from typing import List, Tuple, Dict, Optional
import os, json
from .ollama_client import get_client, response_model
from .embeddings import embed_texts, top_k_by_embedding
from ..dbimpl import mongo as db
from .redis_cache import get_short_term, set_short_term

SHORT_TERM_N = 8
SUMMARIZE_EVERY_USER_MSGS = 3

SYSTEM_PRIMER = (
    "You are a helpful teaching assistant inside a demo app that showcases memory. "
    "Keep answers concise and friendly. If the user asks about what the app remembers, "
    "explain short-term, long-term, and episodic memory briefly."
)

def _build_context(user_key: str, session_key: str) -> Tuple[List[Dict], str, List[str]]:
    """Build memory context from short-term, long-term, and episodic memory"""
    # short-term from redis or DB
    st = get_short_term(session_key)
    if not st:
        st = db.fetch_recent_messages(session_key, limit=SHORT_TERM_N * 2)
    st = st[-SHORT_TERM_N:]
    
    # long-term summaries
    lt_session = db.latest_summary(user_key, session_key, scope="session")
    lt_user = db.latest_summary(user_key, None, scope="user")
    long_term_text = ""
    if lt_user:
        long_term_text += f"User lifetime summary:\n{lt_user}\n\n"
    if lt_session:
        long_term_text += f"This session summary:\n{lt_session}\n\n"
    
    # episodic
    episodes = db.fetch_all_episodes(user_key)
    epi_texts = [e["fact"] for e in episodes]
    
    return st, long_term_text.strip(), epi_texts

def extract_and_store_episodes(user_key: str, session_key: str, user_text: str):
    """Extract facts from user message and store as episodes"""
    client = get_client()
    model = response_model()
    
    messages = [
        {"role": "system", "content": "Extract up to three brief, factual 'episodes' (facts, preferences, commitments) from the user's message. Output JSON list of objects with keys: fact, importance (0..1). Only include high-signal facts likely useful later."},
        {"role": "user", "content": user_text}
    ]
    
    resp = client.chat(
        model=model,
        messages=messages
    )
    
    import re
    text = (resp['message']['content'] or "").strip()
    
    raw = text
    if "```" in raw:
        # Attempt to parse JSON from markdown code block
        match = re.search(r"```json\n(.*)\n```", raw, re.DOTALL)
        if match:
            raw = match.group(1)
    
    try:
        facts = json.loads(raw)
        for fact in facts:
            if "fact" in fact and "importance" in fact:
                # Embed the fact
                embedding = embed_texts([fact["fact"]])[0]
                db.save_episode(user_key, session_key, fact["fact"], fact["importance"], embedding)
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON for episodic memory: {e} - Raw text: {raw}")
    except Exception as e:
        print(f"Error processing episodic memory: {e}")

def summarize_conversation(user_key: str, session_key: str, scope: str, messages: List[Dict]):
    """Summarize recent conversation or condense existing summaries"""
    client = get_client()
    model = response_model()
    
    if scope == "session":
        # Convert MongoDB documents to JSON-serializable format
        serializable_messages = []
        for msg in messages:
            serializable_msg = {
                "role": msg.get("role", "unknown"),
                "content": msg.get("content", ""),
                "created_at": str(msg.get("created_at", ""))
            }
            serializable_messages.append(serializable_msg)
        
        prompt_messages = [
            {"role": "system", "content": "Summarize the following conversation into concise bullet points. Focus on key topics, decisions, and important information. Keep it under 200 words."},
            {"role": "user", "content": json.dumps(serializable_messages)}
        ]
    elif scope == "user":
        # Condense existing session summaries for lifetime user summary
        session_summaries = db.fetch_all_summaries(user_key, scope="session")
        if not session_summaries:
            return
        
        combined_text = "\n".join([s["text"] for s in session_summaries])
        prompt_messages = [
            {"role": "system", "content": "Condense the following session summaries into a single, concise lifetime user profile. Focus on recurring themes, long-term preferences, and overall user context. Keep it under 300 words."},
            {"role": "user", "content": combined_text}
        ]
    else:
        return

    resp = client.chat(
        model=model,
        messages=prompt_messages
    )
    summary_text = resp['message']['content']
    db.save_summary(user_key, session_key if scope == "session" else None, scope, summary_text)

def generate_reply(user_key: str, session_key: str, user_message: str) -> Tuple[str, List[Dict], Optional[str], List[str]]:
    """Generate AI reply with memory integration"""
    # Save user message
    db.save_message(user_key, session_key, "user", user_message)
    
    # Build context
    st_messages, lt_summary_text, all_epi_texts = _build_context(user_key, session_key)
    
    # Retrieve relevant episodic facts
    relevant_episodes = top_k_by_embedding(user_message, db.fetch_all_episodes(user_key), k=5)
    relevant_epi_facts = [e["fact"] for e in relevant_episodes]
    
    # Compose prompt
    prompt_messages = [{"role": "system", "content": SYSTEM_PRIMER}]
    if lt_summary_text:
        prompt_messages.append({"role": "system", "content": f"Long-term memory:\n{lt_summary_text}"})
    if relevant_epi_facts:
        prompt_messages.append({"role": "system", "content": f"Relevant facts: {'; '.join(relevant_epi_facts)}"})
    
    # Add short-term messages
    for msg in st_messages:
        prompt_messages.append({"role": msg["role"], "content": msg["content"]})
    
    # Add current user message
    prompt_messages.append({"role": "user", "content": user_message})
    
    # Call Ollama
    client = get_client()
    model = response_model()
    resp = client.chat(
        model=model,
        messages=prompt_messages
    )
    assistant_reply = resp['message']['content']
    
    # Save assistant message
    db.save_message(user_key, session_key, "assistant", assistant_reply)
    
    # Trigger summarization
    user_msg_count = db.count_user_messages(user_key)
    if user_msg_count >= SUMMARIZE_EVERY_USER_MSGS and user_msg_count % SUMMARIZE_EVERY_USER_MSGS == 0:
        # Summarize session
        recent_session_messages = db.fetch_recent_messages(session_key, limit=SHORT_TERM_N * 4) # Get more messages for summary
        summarize_conversation(user_key, session_key, "session", recent_session_messages)
        
        # Refresh lifetime summary
        summarize_conversation(user_key, None, "user", []) # Pass empty list, logic handles fetching session summaries
    
    # Extract and store episodic facts from user message
    extract_and_store_episodes(user_key, session_key, user_message)
    
    # Update short-term cache
    set_short_term(session_key, st_messages + [{"role": "user", "content": user_message}, {"role": "assistant", "content": assistant_reply}])
    
    return assistant_reply, st_messages, lt_summary_text, relevant_epi_facts