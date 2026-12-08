"""
Option 2 — live/runtime connection.

A small FastAPI server wrapping the crew so Unity (via UnityWebRequest)
can request content during play. Run with:

    uvicorn game_dev_crew.server:app --reload --port 8000

Note: a full crew kickoff can take several seconds to tens of seconds
(more with multiple agents + RAG lookups), so call this from a
coroutine/async flow in Unity, not a blocking frame-by-frame call.
"""
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

from game_dev_crew.crew import GameDevCrew

load_dotenv()

app = FastAPI(title="GameDevCrew API")

# Build the crew (and its shared RAG knowledge base) once at startup,
# not per-request — re-embedding the knowledge dir on every call is slow.
_crew = GameDevCrew()


class DialogueRequest(BaseModel):
    character_a: str
    character_b: str
    topic: str


class DialogueResponse(BaseModel):
    text: str


@app.post("/generate_dialogue", response_model=DialogueResponse)
def generate_dialogue(req: DialogueRequest) -> DialogueResponse:
    result = _crew.crew().kickoff(
        inputs={
            "character_a": req.character_a,
            "character_b": req.character_b,
            "topic": req.topic,
        }
    )
    return DialogueResponse(text=str(result))


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
