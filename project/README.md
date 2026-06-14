# Memory Chat — a ChatGPT-style app with long-term memory

A small, full project for the class: a React (ChatGPT-style) front end talking to a FastAPI back
end that runs the LangGraph long-term-memory chatbot. It has multiple conversations, **memory that
persists across them**, and a **dashboard** to inspect and delete what the assistant has stored.

```
project/
├── backend/        FastAPI + the LangGraph graph (read -> answer -> reflect/save)
│   ├── app.py
│   ├── requirements.txt
│   └── data/       threads.json + memories.json (auto-created, persists across restarts)
└── frontend/       React + Vite, ChatGPT-style UI with a memory dashboard
```

## What to show in class (the live demo)
1. Type: **"My name is Sara and I am allergic to peanuts. I love Italian food."**
2. Click **New chat** (a brand new conversation).
3. Ask: **"What is my name and what should I avoid eating?"** — it still knows, because the fact
   lives in the long-term store, not in the conversation.
4. Open **Memory dashboard** (bottom-left) to show the saved facts. **Delete** one and watch the
   assistant forget it.
5. Change the **User** box (top-left) to a different name and show that their memory is empty —
   memory is separate per user.

## Run it (two terminals)

### 1. Backend  (needs your OpenAI key in the project root `.env`)
```
cd project/backend
python3 -m venv .venv && source .venv/bin/activate     # or reuse the repo's ../../.venv
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```
The backend reads `OPENAI_API_KEY` from `longterm/.env` automatically.

### 2. Frontend
```
cd project/frontend
npm install
npm run dev        # opens http://localhost:5173
```
The UI calls the backend at `http://localhost:8000` by default. To point elsewhere, set
`VITE_API` (for example `VITE_API=http://localhost:9000 npm run dev`).

## How it works
- **`backend/app.py`** builds the same graph as Notebook 4: `call_model` reads the user's memories
  and answers, then `reflect` extracts new facts and saves them. The store has semantic search on.
- Each conversation is a `thread_id`; long-term facts are stored under `(user_id, "memories")`.
- Memories and threads are snapshotted to `backend/data/*.json`, so they survive a restart. The
  per-conversation transcript (short-term memory) is in-process and resets when the server restarts,
  which is itself a nice illustration of short-term vs long-term.

## API (FastAPI, all under `/api`)
| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/chat` | send a message `{user_id, thread_id, message}` -> `{reply}` |
| GET | `/api/threads?user_id=` | list a user's conversations |
| POST | `/api/threads` | start a new conversation |
| GET | `/api/threads/{id}/messages?user_id=` | a conversation's messages |
| DELETE | `/api/threads/{id}?user_id=` | delete a conversation |
| GET | `/api/memories?user_id=` | list the long-term memories (the dashboard) |
| DELETE | `/api/memories?user_id=&key=` | delete one memory |

Verified working: cross-thread recall, the dashboard, and per-user separation.
