import time
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI
from pydantic import BaseModel, Field
from resume_chatbot.rag import ask, ask_stream, get_docs, get_sources, classifier
from resume_chatbot.routing import might_be_about_future
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi import HTTPException, Request

app = FastAPI()
session = {}
hits = {}
pool = ThreadPoolExecutor(max_workers=8)
LIMIT = 5          # questions
WINDOW = 60        # per this many seconds

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500","https://mosh1132.github.io",
    "https://oluwashina.ca",
    "https://www.oluwashina.ca",],
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
    expose_headers=["X-Sources"]
)

def check_rate_limit(ip):
    now = time.time()
    recent = [t for t in hits.get(ip, []) if now - t < WINDOW]
    if len(recent) >= LIMIT:
        raise HTTPException(status_code=429, detail="Too many questions. Please wait a minute.")
    recent.append(now)
    hits[ip] = recent

class ChatRequest(BaseModel):
    session_id : str = Field(min_length=1, max_length=64)
    question : str = Field(min_length=1, max_length=500)



@app.post("/chat")
def chat(request: ChatRequest, http_request: Request):
    check_rate_limit(http_request.client.host)
    history = session.setdefault(request.session_id, [])
    answer = ask(request.question, history)
    return {"answer": answer}

@app.post("/chat/stream")
def chat_stream(request: ChatRequest, http_request: Request):
    check_rate_limit(http_request.client.host)
    history = session.setdefault(request.session_id, [])
    # search the knowledge base while the classifier runs, instead of after it
    docs_future = pool.submit(get_docs, request.question)
    label = classifier(request.question) if might_be_about_future(request.question) else "now"
    print("LABEL:", repr(label), "| QUESTION:", request.question)
    if label == "future":
        reply = "Anticipate 🔜"
        history.append((request.question, reply))
        return StreamingResponse(iter([reply]), media_type="text/plain", headers={"X-Sources": ""})
    docs = docs_future.result()
    sources = "|".join(get_sources(docs))
    return StreamingResponse(
        ask_stream(request.question, history, docs),
        media_type="text/plain",
        headers={"X-sources": sources}
    )
