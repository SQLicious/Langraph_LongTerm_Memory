"""
FastAPI backend for the Long-term Memory chatbot.

What it gives you:
  - a ChatGPT-style chat endpoint backed by a LangGraph graph (read -> answer -> reflect/save)
  - multiple threads (conversations) per user
  - a long-term memory STORE you can inspect and delete from (the dashboard)
  - JSON persistence so memories and threads survive a restart

Run:  uvicorn app:app --reload --port 8000
"""
import os, json, uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import List
from dataclasses import dataclass

from dotenv import load_dotenv
# load the project's .env (two levels up) for OPENAI_API_KEY
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore
from langgraph.runtime import Runtime
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
from langchain_core.messages import SystemMessage


def now_iso():
    return datetime.now(timezone.utc).isoformat()


# ----------------------------- the LangGraph chatbot --------------------------------
llm = init_chat_model("openai:qwen-plus")
store = InMemoryStore(index={
    # check_embedding_ctx_length=False -> send raw strings, not token-id arrays
    # (Qwen/DashScope OpenAI-compat embeddings reject token-id input)
    "embed": init_embeddings("openai:text-embedding-v3", check_embedding_ctx_length=False),
    "dims": 1024,
    "fields": ["fact"],
})
checkpointer = InMemorySaver()


@dataclass
class Context:
    user_id: str


class MemoryOp(BaseModel):
    action: str = Field(description="One of ADD, UPDATE, NOOP")
    fact: str = Field(default="", description="The full, short, third-person fact text to store.")
    target_id: str = Field(default="", description="For UPDATE: the id of the existing memory to replace.")


class MemoryPlan(BaseModel):
    operations: List[MemoryOp] = Field(default_factory=list)


# One LLM call does extraction AND reconciliation against what we already know.
memory_manager = llm.with_structured_output(MemoryPlan)

RECONCILE = """You maintain a user's long-term memory as a set of short, durable facts.

Facts you ALREADY remember (each with an id):
{existing}

The latest exchange between the user and the assistant:
{exchange}

Decide how to update the memory. Return a list of operations:
- ADD: a genuinely NEW durable fact that is not already covered above. Provide `fact`.
- UPDATE: the new info changes or refines an existing fact (age changed, moved city, new job,
  new preference replacing an old one). Provide the existing `target_id` and the full new `fact`.
- For anything ALREADY known, return NO operation. Never create a duplicate of an existing fact.

Only record durable personal facts (name, age, location, job, preferences, allergies, goals).
Write each fact as ONE short third-person sentence, e.g. "Sara is 38 years old".
Prefer NOOP or UPDATE over ADD whenever the information overlaps an existing fact.
If there is nothing to record, return an empty list."""


async def call_model(state: MessagesState, runtime: Runtime[Context]):
    namespace = (runtime.context.user_id, "memories")
    last = state["messages"][-1].content
    memories = await runtime.store.asearch(namespace, query=last, limit=5)
    facts = "\n".join(f"- {m.value['fact']}" for m in memories) if memories else "(nothing saved yet)"
    system = SystemMessage(content=(
        "You are a warm, concise personal assistant.\n"
        "Here is what you remember about this user from past conversations:\n"
        f"{facts}\n"
        "Use these facts naturally when relevant. Do not list them back robotically."
    ))
    response = await llm.ainvoke([system] + state["messages"])
    return {"messages": response}


async def reflect(state: MessagesState, runtime: Runtime[Context]):
    namespace = (runtime.context.user_id, "memories")

    # 1. What do we already remember about this user?
    existing = await runtime.store.asearch(namespace, limit=200)
    existing_text = "\n".join(f"[{it.key}] {it.value.get('fact', '')}" for it in existing) or "(none yet)"
    valid_ids = {it.key for it in existing}

    # 2. The latest exchange (user message + assistant reply).
    recent = state["messages"][-2:]
    exchange = "\n".join(f"{m.type}: {m.content}" for m in recent)

    # 3. Ask the model to reconcile: ADD new, UPDATE changed, skip duplicates.
    plan = await memory_manager.ainvoke([SystemMessage(
        content=RECONCILE.format(existing=existing_text, exchange=exchange))])

    # 4. Apply the operations.
    for op in plan.operations:
        action = (op.action or "").upper()
        fact = (op.fact or "").strip()
        if action == "ADD" and fact:
            await runtime.store.aput(namespace, str(uuid.uuid4()), {"fact": fact})
        elif action == "UPDATE" and fact and op.target_id in valid_ids:
            # Reuse the existing key, so it overwrites instead of duplicating.
            await runtime.store.aput(namespace, op.target_id, {"fact": fact})
        # NOOP (or anything unexpected): do nothing
    return {}


builder = StateGraph(MessagesState, context_schema=Context)
builder.add_node("call_model", call_model)
builder.add_node("reflect", reflect)
builder.add_edge(START, "call_model")
builder.add_edge("call_model", "reflect")
builder.add_edge("reflect", END)
graph = builder.compile(checkpointer=checkpointer, store=store)


# ----------------------------- tiny JSON persistence --------------------------------
DATA = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA, exist_ok=True)
THREADS_FILE = os.path.join(DATA, "threads.json")
MEM_FILE = os.path.join(DATA, "memories.json")


def _load(path, default):
    if os.path.exists(path):
        try:
            return json.load(open(path))
        except Exception:
            return default
    return default


threads = _load(THREADS_FILE, {})   # user_id -> [ {id, title, created_at, messages:[{role,content}]} ]


def save_threads():
    json.dump(threads, open(THREADS_FILE, "w"), indent=1, ensure_ascii=False)


def known_users():
    return set(threads.keys()) | {"sara"}


async def snapshot_memories():
    out = []
    for u in known_users():
        for it in store.search((u, "memories"), limit=1000):
            out.append({"namespace": list(it.namespace), "key": it.key, "value": it.value})
    json.dump(out, open(MEM_FILE, "w"), indent=1, ensure_ascii=False)


async def load_memories():
    for rec in _load(MEM_FILE, []):
        await store.aput(tuple(rec["namespace"]), rec["key"], rec["value"])


@asynccontextmanager
async def lifespan(app):
    await load_memories()   # restore saved long-term memories on startup
    yield


# ----------------------------- the API ----------------------------------------------
app = FastAPI(title="Long-term Memory Chatbot", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class ChatIn(BaseModel):
    user_id: str = "sara"
    thread_id: str
    message: str


class ThreadIn(BaseModel):
    user_id: str = "sara"


def get_thread(user_id, thread_id):
    for t in threads.get(user_id, []):
        if t["id"] == thread_id:
            return t
    return None


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/users")
def users():
    return sorted(known_users())


@app.post("/api/threads")
def new_thread(inp: ThreadIn):
    t = {"id": str(uuid.uuid4()), "title": "New chat", "created_at": now_iso(), "messages": []}
    threads.setdefault(inp.user_id, []).insert(0, t)
    save_threads()
    return t


@app.get("/api/threads")
def list_threads(user_id: str = "sara"):
    # return without the heavy messages payload
    return [{"id": t["id"], "title": t["title"], "created_at": t["created_at"],
             "count": len(t["messages"])} for t in threads.get(user_id, [])]


@app.get("/api/threads/{thread_id}/messages")
def get_messages(thread_id: str, user_id: str = "sara"):
    t = get_thread(user_id, thread_id)
    if not t:
        raise HTTPException(404, "thread not found")
    return t["messages"]


@app.delete("/api/threads/{thread_id}")
def delete_thread(thread_id: str, user_id: str = "sara"):
    threads[user_id] = [t for t in threads.get(user_id, []) if t["id"] != thread_id]
    save_threads()
    return {"ok": True}


@app.post("/api/chat")
async def chat(inp: ChatIn):
    t = get_thread(inp.user_id, inp.thread_id)
    if not t:
        raise HTTPException(404, "thread not found, create one first")
    t["messages"].append({"role": "user", "content": inp.message})
    if t["title"] == "New chat":
        t["title"] = inp.message[:42]
    result = await graph.ainvoke(
        {"messages": [{"role": "user", "content": inp.message}]},
        {"configurable": {"thread_id": inp.thread_id}},
        context=Context(user_id=inp.user_id),
    )
    reply = result["messages"][-1].content
    t["messages"].append({"role": "assistant", "content": reply})
    save_threads()
    await snapshot_memories()
    return {"reply": reply}


@app.get("/api/memories")
def list_memories(user_id: str = "sara"):
    items = store.search((user_id, "memories"), limit=1000)
    items = sorted(items, key=lambda it: it.updated_at, reverse=True)
    return [{"key": it.key, "fact": it.value.get("fact", ""),
             "created_at": it.created_at, "updated_at": it.updated_at} for it in items]


@app.delete("/api/memories")
async def delete_memory(user_id: str, key: str):
    store.delete((user_id, "memories"), key)
    await snapshot_memories()
    return {"ok": True}
