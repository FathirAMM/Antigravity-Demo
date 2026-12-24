"""FastAPI backend for the AI chatbot. Run with:  uvicorn main:app --reload"""

import os
from typing import List, Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

load_dotenv()

from chat_logic import allowed_origins, build_messages  # noqa: E402  (after load_dotenv)

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

app = FastAPI(title="AI Chatbot API")

# allow_origins=["*"] together with allow_credentials=True is rejected by browsers,
# so list the frontend origins explicitly (set ALLOWED_ORIGINS in production).
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins(),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

_client = None


def get_client():
    """Create the OpenAI client on first use, so the app starts even without a key."""
    global _client
    if _client is None:
        if not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(status_code=503, detail="OPENAI_API_KEY is not set on the server.")
        from openai import OpenAI

        _client = OpenAI()
    return _client


class Message(BaseModel):
    role: Literal["user", "assistant", "ai"]
    content: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: List[Message] = []


class ChatResponse(BaseModel):
    reply: str
    model: str


@app.get("/health")
def health_check():
    return {"status": "ok", "model": MODEL, "key_configured": bool(os.getenv("OPENAI_API_KEY"))}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    client = get_client()
    messages = build_messages([m.model_dump() for m in request.history], request.message)
    try:
        completion = client.chat.completions.create(model=MODEL, messages=messages)
    except Exception as exc:  # show the reason (rate limit, bad key...) to the UI
        raise HTTPException(status_code=502, detail=f"OpenAI error: {exc}") from exc
    return ChatResponse(reply=completion.choices[0].message.content or "", model=MODEL)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
