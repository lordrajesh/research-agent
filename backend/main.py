from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import sys
import os

sys.path.append(os.path.dirname(__file__))

from graph import run_research

app = FastAPI(title="Research Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("./data/reports", exist_ok=True)

@app.get("/")
def health_check():
    return {"status": "Research Agent running"}

@app.post("/research")
async def research(payload: dict):
    """Run the research agent on a topic."""
    topic = payload.get("topic", "")
    if not topic:
        return {"error": "No topic provided"}

    result = run_research(topic)
    return result