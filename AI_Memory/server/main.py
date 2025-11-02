import os, uuid
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

from .routers import chat, introspect
from .dbimpl import mongo as db

load_dotenv(".env")

app = FastAPI(title="AI Memory Demo")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Init DB
db.init_db()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Routers
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(introspect.router, prefix="/api", tags=["introspect"])

@app.get("/")
def root():
    return {
        "message": "AI Memory System is running",
        "docs": "/docs",
        "chat_interface": "/static/index.html"
    }

@app.get("/health")
def health():
    return {"status": "healthy", "message": "AI Memory System is running"}
