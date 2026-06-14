# LangGraph Long-term Memory (Stores)

A complete teaching pack for **LangGraph Stores**, the tool LangGraph gives you for **long-term
memory** (memory that survives across conversations). It includes a hands-on notebook course, a set
of architecture diagrams, a cinematic slide deck, an explainer video, and a full working
ChatGPT-style app with a memory dashboard.

Built from the official docs at https://docs.langchain.com/oss/python/langgraph/stores, broken down
for learners who are new to Python.

## A look at it

### The app

A ChatGPT-style chat with long-term memory, and a dashboard to inspect and delete what it remembers.

<p>
  <img src="docs/screenshots/chat.png" width="440" alt="Chat" />
  <img src="docs/screenshots/dashboard.png" width="440" alt="Memory dashboard" />
</p>

### How long-term memory works

A fact shared in one conversation is saved to the store, then recalled in every other conversation.

<p><img src="architecture/concepts/concept_crossconv.png" width="520" alt="A fact saved in one chat is recalled in the others" /></p>

Short-term lives in one chat; long-term is the shared store. Inside the store, each drawer is a
namespace and each note is a key and a value.

<p>
  <img src="architecture/concepts/concept_short_vs_long2.png" width="430" alt="Short-term vs long-term" />
  <img src="architecture/concepts/concept_store_structure.png" width="430" alt="Store, namespace, key, value" />
</p>

A fact is filed away while you chat, and pulled back out when a later question needs it.

<p>
  <img src="architecture/concepts/concept_write_path.png" width="430" alt="How a memory is stored" />
  <img src="architecture/concepts/concept_read_path.png" width="430" alt="How a memory is recalled" />
</p>

### Architecture

<p><img src="architecture/eraser/system_architecture.png" width="700" alt="System architecture" /></p>
<p>
  <img src="architecture/eraser/store_data_model.png" width="430" alt="The store data model" />
  <img src="architecture/eraser/memory_graph.png" width="430" alt="The chatbot graph" />
</p>
<p><img src="architecture/eraser/store_backends.png" width="430" alt="One store interface, many backends" /></p>

A ready-made slide walkthrough of these diagrams is in
`architecture/LongTermMemory_Visual_Walkthrough.pptx`.

## What is inside

```
.
├── notebooks/        the course: 6 Jupyter notebooks (run in order) + images/
├── architecture/     standalone diagrams of the store and the system
├── project/          a ChatGPT-style app: FastAPI backend + React frontend + memory dashboard
├── deck/             a slide deck (build scripts + assets; the .pptx is gitignored)
├── memory-video/     a 60-second explainer video
├── posters/          classroom posters
├── build/            scripts that generate the notebooks and the SVG diagrams
├── requirements.txt  python deps for the notebooks
└── .env.example      copy to .env and add your OpenAI key
```

## Setup (once)

```bash
# 1. clone, then create a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. install the notebook dependencies
pip install -r requirements.txt

# 3. add your OpenAI key
cp .env.example .env        # then edit .env and paste your real key
```

Notebooks 0, 1, 2 and 5 run with no key. Notebooks 3 and 4 and the app need a real key in `.env`.

## Run the course (notebooks)

```bash
source .venv/bin/activate
jupyter lab                 # or: jupyter notebook
```

Open `notebooks/` and run in order:

| Notebook | Teaches | Needs key |
| --- | --- | --- |
| `00_setup_and_python_primer` | what memory is, short vs long term, the Python you need | no |
| `01_store_basics` | put, get, search, delete, namespaces (plus a live SQLite demo) | no |
| `02_listing_filtering_pagination` | prefix matching, the limit trap, ordering, paging | no |
| `03_semantic_search` | search by meaning with embeddings | yes |
| `04_chatbot_with_long_term_memory` | the capstone: read, answer, reflect, across threads | yes |
| `05_build_a_custom_store` | implement the BaseStore contract | no |

## Run the app (the live demo)

A ChatGPT-style chat with long-term memory and a dashboard to inspect and delete memories.

```bash
# terminal 1: backend  (reads OPENAI_API_KEY from the project .env)
cd project/backend
pip install -r requirements.txt
uvicorn app:app --reload --port 8000

# terminal 2: frontend
cd project/frontend
npm install
npm run dev                 # opens http://localhost:5173
```

Demo script: say "My name is Sara and I am allergic to peanuts" → click **New chat** → ask "what is
my name and what should I avoid?" → it still knows → open the **Memory dashboard** to view and delete
facts → change the **User** to show memory is separate per person. See `project/README.md`.

## Rebuild the slide deck (optional)

The `.pptx` files are gitignored because they are large. To rebuild them from source:

```bash
cd deck/build
python deck.py              # render the slides
python assemble.py          # build the .pptx (full + compressed) into out/
```

See `deck/README.md` for details. Diagrams live in `architecture/` (see `architecture/README.md`).

## The core idea

A language model forgets everything between messages, so we store what matters and feed it back.

| | Short-term memory | Long-term memory |
| --- | --- | --- |
| Handled by | the **checkpointer** | the **store** |
| Scope | one conversation (one `thread_id`) | shared across every conversation of a user |
| Holds | the running transcript | durable facts (name, preferences, allergies) |

A memory in the store is three things: a **namespace** (a tuple like `("sara", "memories")`), a
**key** (a unique id), and a **value** (a dictionary). The right chatbot pattern is **read, answer,
reflect**: read memories in `call_model`, then save new facts in a `reflect` node that runs after the
reply.

Everything here was run and verified.
