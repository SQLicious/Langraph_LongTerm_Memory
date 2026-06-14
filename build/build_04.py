from nbbuild import md, code, save

NB = "/Users/datasense/Desktop/longterm/notebooks/04_chatbot_with_long_term_memory.ipynb"

cells = [

md(r'''
# Notebook 4 - A chatbot that remembers you, the right way

This is the capstone of the course. We build a small but complete LangGraph chatbot whose memory
**survives across separate conversations**, and we build it with the correct pattern that real
memory agents use, not a shortcut.

Up to now you have learned the store on its own: `put`, `get`, `search`, `delete`, namespaces, and
semantic search. In this notebook we finally wire the store into a working chatbot, alongside the
**checkpointer** (the short-term, per-conversation memory you taught earlier).

### The one idea to hold in your head

A chatbot turn is not just "answer the user". With long-term memory, every turn does three things,
in this exact order:

1. **Read.** Before answering, look up what we already know about this user in the store, and use it.
2. **Answer.** Reply to the user, using those memories.
3. **Reflect.** *After* the reply, look back at the exchange, pull out any new durable facts, and
   save them to the store for next time.

Reading happens inside the model node, so every reply can use what we know. Saving happens in a
separate step that runs **after** the answer, so it can learn from the whole exchange and never
makes the user wait. We will build exactly this.

> This notebook calls OpenAI for the chat replies, for fact extraction, and for embeddings, so it
> needs your `OPENAI_API_KEY` in the `.env` file.
'''),

md(r'''
## 0. The graph at a glance

A LangGraph app is a small flowchart of **nodes**. Each turn of the conversation flows through the
nodes in order. Ours has two nodes, `call_model` and `reflect`, and it talks to two memories.

![Read memories, answer, then reflect and save](images/04_chatbot_flow.png)

Read the picture once before any code:

- **`call_model`** reads the user's memories from the store (the green `asearch` arrow), uses them to
  answer, and appends the reply to the checkpointer.
- **`reflect`** runs next. It pulls new facts out of the exchange and saves them to the store (the
  blue `aput` arrow).
- The **checkpointer** (amber) keeps the running transcript of *this* conversation only.
- The **store** (blue) keeps durable facts, shared across *every* conversation of the user.
'''),

md(r'''
## 1. Load your OpenAI key

We keep the key in the `.env` file so it is never pasted into the notebook. `load_dotenv` reads that
file and puts the key into the environment, where the OpenAI libraries look for it automatically.
'''),

code(r'''
from dotenv import load_dotenv
import os

# The .env file sits one folder up from this notebook, hence "../".
load_dotenv("../.env")
key = os.getenv("OPENAI_API_KEY")

assert key and not key.startswith("sk-paste"), (
    "No real OpenAI key found. Open ../.env, paste your key, save, and restart the kernel."
)
print("Key loaded. It starts with:", key[:7])
'''),

md(r'''
## 2. The imports, explained

Most of these you have seen. Three are new and worth understanding before we use them.

- **`StateGraph`, `MessagesState`, `START`, `END`** build the graph. `MessagesState` is a ready-made
  state that just holds a growing list of chat messages under the key `"messages"`.
- **`InMemorySaver`** is the **checkpointer**: short-term memory, one transcript per `thread_id`.
- **`InMemoryStore`** is the **store**: long-term memory, shared across threads.
- **`Runtime`** is the type of the helper object LangGraph passes into each node. This is the
  official LangGraph pattern, and we explain it in detail in the next section.
- **`init_chat_model` / `init_embeddings`** build the chat model and the embedding model from a short
  string name.
- **`pydantic`** lets us ask the model to return a clean, typed **list** of facts. This single
  feature is the fix for the classic "the bot only remembered one thing" bug.
'''),

code(r'''
import uuid
from dataclasses import dataclass
from typing import List
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore
from langgraph.runtime import Runtime
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
from langchain_core.messages import SystemMessage

print("All imports ready.")
'''),

md(r'''
## 2b. What a Runtime is, and why every node gets one

Before we write the nodes, understand the one object every node receives: the **Runtime**.

When LangGraph runs your graph, each node can ask for a second parameter named `runtime`, typed
`Runtime[Context]`. You never build this object yourself. LangGraph creates it for each call and
hands it in. Through it, your node reaches two things it could not otherwise see:

- **`runtime.store`** - the long-term memory store. This is where `asearch()` (read) and `aput()`
  (save) live.
- **`runtime.context`** - the per-call data you passed in, so `runtime.context.user_id` tells the
  node which person it is serving.

This is the official LangGraph pattern, and it is how a node knows *which* user's drawer to open.

![What Runtime is: LangGraph injects it into each node, giving access to the store and the context](images/runtime_explained.png)

So when you see `runtime: Runtime[Context]` in the node signatures below, read it as: "give me the
toolbox, so I can reach the store and know who the user is."
'''),

md(r'''
## 3. The context: whose memory is this?

A conversation has two different ids, and it is important not to confuse them:

- **`thread_id`** says *which conversation* we are in. The checkpointer uses it to keep each chat's
  transcript separate.
- **`user_id`** says *which person* we are talking to. The store uses it to keep each person's
  long-term memory separate.

`thread_id` is passed in the normal config. `user_id` is a value we choose to carry ourselves, so we
put it in a tiny **context** object. `@dataclass` is just a short way to declare a class that holds
data; here it holds one field, `user_id`.
'''),

code(r'''
@dataclass
class Context:
    user_id: str

# Example of making one. We pass these in when we call the graph.
print(Context(user_id="sara"))
'''),

md(r'''
## 4. Build the model, the store, and the checkpointer

Three objects power the whole chatbot:

- the **chat model** that writes replies (`gpt-4o-mini`, small and fast),
- the **store** with semantic search turned on, so `call_model` can find relevant facts by meaning
  (this is the `index=...` block you learned in Notebook 3; each memory is `{"fact": "..."}`, so we
  embed the `fact` field),
- the **checkpointer** that remembers each conversation's transcript.
'''),

code(r'''
llm = init_chat_model("openai:gpt-4o-mini")

store = InMemoryStore(
    index={
        "embed": init_embeddings("openai:text-embedding-3-small"),  # the embedding model
        "dims": 1536,                                               # its vector size
        "fields": ["fact"],                                        # embed the "fact" field
    }
)

checkpointer = InMemorySaver()
print("Model, store, and checkpointer are ready.")
'''),

md(r'''
## 5. A fact extractor that returns a LIST

This is the single most important fix in this notebook, so read it carefully.

The naive approach is to ask the model "what is the one fact in this message?". But a sentence like
"My name is Sara and I am allergic to peanuts" contains **two** facts. Ask for one, and you lose the
other. That is exactly the bug that made an earlier version forget the user's name.

The fix is **structured output**. We declare a small `Facts` model that holds a `list` of strings,
then call `llm.with_structured_output(Facts)`. This forces the model to return a real `Facts` object
with every fact it found, and we never have to parse free text.
'''),

code(r'''
class Facts(BaseModel):
    facts: List[str] = Field(
        default_factory=list,
        description="Every durable personal fact about the user, written in the third person. "
                    "Empty list if the message contains none.",
    )

# with_structured_output wraps the model so its answer is always a Facts object.
extractor = llm.with_structured_output(Facts)
print("Fact extractor ready. It always returns a list of facts.")
'''),

md(r'''
## 6. Node 1 - call_model: read memories, then answer

This node is where **reading** happens, on every single turn. Line by line:

1. The `runtime` parameter (injected by LangGraph) gives us `runtime.context.user_id` and `runtime.store`.
2. We build the namespace `(user_id, "memories")`, which is this user's drawer.
3. We take the newest user message and use it as a **semantic query** into the store, so we fetch the
   facts most relevant to what they just said.
4. We fold those facts into a `SystemMessage` (an instruction to the model).
5. We call the model with that system message plus the whole conversation, and return its reply.

Returning the reply under the `"messages"` key is how a node appends to the transcript in
`MessagesState`.
'''),

code(r'''
async def call_model(state: MessagesState, runtime: Runtime[Context]):
    user_id = runtime.context.user_id
    namespace = (user_id, "memories")

    # Use the newest message as the query, so we fetch RELEVANT facts (semantic search).
    last_user_message = state["messages"][-1].content
    memories = await runtime.store.asearch(namespace, query=last_user_message, limit=5)

    if memories:
        facts = "\n".join(f"- {m.value['fact']}" for m in memories)
    else:
        facts = "(nothing saved about this user yet)"

    system = SystemMessage(content=(
        "You are a warm, concise personal assistant.\n"
        "Here is what you remember about the user from past conversations:\n"
        f"{facts}\n"
        "Use these facts naturally when they are relevant. Do not list them back robotically."
    ))

    # Hand the model the system message plus the whole conversation so far.
    response = await llm.ainvoke([system] + state["messages"])
    return {"messages": response}

print("call_model defined.")
'''),

md(r'''
## 7. Node 2 - reflect: save new facts, AFTER the reply

This node runs *after* `call_model`. That ordering is deliberate and is the heart of the correct
pattern. Two reasons it comes second:

1. The user's reply does not have to wait for fact extraction. The answer is already on its way.
2. The extractor gets to see the **full exchange**, the user's message and the assistant's reply
   together, which gives it more context for what is worth remembering.

What it does, step by step:

1. Take the last two messages (the user's input and the assistant's reply) as the exchange.
2. Run the structured `extractor` to pull out **every** durable fact.
3. For each fact, do a quick **de-duplication**: search the store for a near-identical fact, and if
   one already exists (a semantic `score` above 0.92), skip it so we do not store the same thing
   twice.
4. Save each genuinely new fact with a fresh `uuid` key (the "append, do not overwrite" rule from
   Notebook 1).

This node changes nothing in the conversation itself, so it returns an empty update.
'''),

code(r'''
async def reflect(state: MessagesState, runtime: Runtime[Context]):
    user_id = runtime.context.user_id
    namespace = (user_id, "memories")

    # The last two messages are the user's input and the assistant's reply.
    recent = state["messages"][-2:]
    exchange = "\n".join(f"{m.type}: {m.content}" for m in recent)

    # Pull out EVERY durable fact as a clean list.
    result = await extractor.ainvoke([
        SystemMessage(content=(
            "Extract every durable personal fact about the user from this exchange "
            "(name, location, job, preferences, allergies). Write each in the third person. "
            "If there are none, return an empty list."
        )),
        SystemMessage(content=exchange),
    ])

    for fact in result.facts:
        # Skip if we already have a near-identical fact (semantic de-duplication).
        existing = await runtime.store.asearch(namespace, query=fact, limit=1)
        if existing and existing[0].score and existing[0].score > 0.92:
            continue
        # New fact: save it under a fresh key so nothing gets overwritten.
        await runtime.store.aput(namespace, str(uuid.uuid4()), {"fact": fact})

    return {}

print("reflect defined.")
'''),

md(r'''
## 8. Assemble and compile the graph

Now we wire the two nodes into the flowchart from section 0 and **compile** it.

- `add_node` registers each node function under a name.
- `add_edge(START, "call_model")` and the rest define the order: `START -> call_model -> reflect -> END`.
- `compile(checkpointer=..., store=...)` turns the description into a runnable graph. The two
  arguments are what give every node access to short-term memory (the checkpointer, keyed by
  `thread_id`) and long-term memory (the store, reachable through `runtime.store`).
'''),

code(r'''
builder = StateGraph(MessagesState, context_schema=Context)

builder.add_node("call_model", call_model)
builder.add_node("reflect", reflect)

builder.add_edge(START, "call_model")
builder.add_edge("call_model", "reflect")
builder.add_edge("reflect", END)

graph = builder.compile(checkpointer=checkpointer, store=store)
print("Graph compiled and ready to chat.")
'''),

md(r'''
## 9. A small helper to talk to the bot

`chat(message, thread_id, user_id)` sends one message and prints the reply.

- `config = {"configurable": {"thread_id": thread_id}}` tells the checkpointer which conversation
  this is.
- `context=Context(user_id=user_id)` tells the store whose long-term memory to use.
- `await graph.ainvoke(...)` runs one full turn (both nodes) and returns the final state; the bot's
  reply is the last message in it.
'''),

code(r'''
async def chat(message, thread_id, user_id):
    config = {"configurable": {"thread_id": thread_id}}
    result = await graph.ainvoke(
        {"messages": [{"role": "user", "content": message}]},
        config,
        context=Context(user_id=user_id),
    )
    reply = result["messages"][-1].content
    print(f"You  ({user_id} / {thread_id}): {message}")
    print(f"Bot  ({user_id} / {thread_id}): {reply}")
    print("-" * 76)
    return reply

print("Helper ready.")
'''),

md(r'''
## 10. Conversation 1: teach the bot a few things

We open the thread `conversation-1` for the user `sara` and share three facts across two turns: a
name, an allergy, and a food preference. Watch the bot answer normally; the saving happens quietly in
the `reflect` node after each reply.
'''),

code(r'''
_ = await chat("Hi! My name is Sara and I am allergic to peanuts.",
               thread_id="conversation-1", user_id="sara")
'''),

code(r'''
_ = await chat("I also love Italian food.",
               thread_id="conversation-1", user_id="sara")
'''),

md(r'''
Now look at what actually landed in the store. All of the facts should be here, including the name.
This is the part the old single-fact version got wrong: it stored only the allergy and dropped the
name, so it could never answer "what is my name?".
'''),

code(r'''
saved = store.search(("sara", "memories"))
print(f"Sara now has {len(saved)} saved fact(s):")
for m in saved:
    print("   -", m.value["fact"])
'''),

md(r'''
## 11. The proof: a brand new conversation still remembers

This is the test that matters, and the whole reason long-term memory exists.

We open a **different** thread, `conversation-2`, for the **same** user `sara`. This new thread has
an empty transcript and never saw the earlier chat. If the bot still recalls her name, her allergy,
and her taste, that knowledge can only have come from the shared store.
'''),

code(r'''
_ = await chat("What's my name, and what should I avoid eating tonight?",
               thread_id="conversation-2", user_id="sara")
'''),

md(r'''
It recalled the name, the allergy, and the food preference in a conversation that never heard any of
them. That is long-term memory working across threads, and it is the single most important
demonstration in the course.
'''),

md(r'''
## 12. Memory is per user: a different user gets a clean slate

Same store, same code, but a different `user_id`. Raj has his own empty drawer, so none of Sara's
facts leak across to him. The `(user_id, "memories")` namespace is what guarantees this separation.
'''),

code(r'''
_ = await chat("Hi, do you know anything about me?",
               thread_id="conversation-3", user_id="raj")
'''),

md(r'''
## 13. Look directly at the store

Finally, bypass the bot and inspect each user's drawer with the plain methods from Notebook 1. This
is the raw long-term memory the bot was reading from.
'''),

code(r'''
for user in ("sara", "raj"):
    facts = store.search((user, "memories"))
    print(f"{user}: {len(facts)} fact(s)")
    for m in facts:
        print("   -", m.value["fact"])
    print()
'''),

md(r'''
## 14. Where to take this next

Everything above is the smallest version that works. Real systems make a few upgrades, and each is a
small change to the two nodes you just wrote, never a change to the store API:

- **Reflect at the end of a conversation**, not on every turn, to save tokens. You would trigger
  `reflect` when a session closes instead of after each message.
- **Update, do not duplicate.** When a fact changes ("I moved to Mumbai"), find the old memory and
  overwrite its key, rather than adding a contradicting one.
- **Forget on request.** "Forget my address" becomes a `store.delete` on the matching memory.
- **Separate drawers** for different kinds of memory: `(user_id, "profile")`, `(user_id, "tasks")`,
  `(user_id, "preferences")`, so they can be searched and managed independently.
'''),

md(r'''
## Recap

- A memory chatbot runs **read, answer, reflect**: read memories in `call_model`, then save new facts
  in a `reflect` node that runs *after* the reply.
- Extract facts as a **list** with structured output, so a single message can produce several
  memories. This was the fix for "it only remembered one thing".
- De-duplicate with the semantic `score` so the same fact is not stored twice.
- A fact taught in one conversation was recalled in a brand new one, and users stay cleanly separated
  by the `(user_id, "memories")` namespace.

Next: **Notebook 5**, where we open the hood and build a custom store from scratch.
'''),

]

save(NB, cells)
