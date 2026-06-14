from nbbuild import md, code, save

NB = "/Users/datasense/Desktop/longterm/notebooks/03_semantic_search.ipynb"

cells = [

md(r'''
# Notebook 3 - Semantic search: finding memories by meaning

So far, search has matched memories by namespace and by exact field values. But humans do not remember in exact words. If a user once said "I love Italian cuisine" and later asks "what food do I enjoy?", an exact-text match finds nothing, because the words are different even though the meaning is the same.

**Semantic search** fixes this. It finds memories by **meaning** rather than by exact words. This notebook shows how to turn it on for a store, how it works under the hood, and how to control exactly what gets searched.

> This notebook calls OpenAI to turn text into numbers (embeddings), so it needs your `OPENAI_API_KEY` in the `.env` file. If you have not added it yet, open `.env`, paste your key, save, and restart the notebook.
'''),

md(r'''
## 1. What is an embedding? (the core idea)

A computer cannot compare the *meaning* of two sentences directly. So we convert each piece of text into a long list of numbers called an **embedding** (also called a **vector**). The trick is that the conversion is done by a model trained so that **texts with similar meaning get similar numbers**.

An analogy. Imagine a giant map where every possible sentence is a pin. The model places pins so that sentences about food cluster in one region, sentences about sport cluster in another, and so on. "I love Italian cuisine" and "I enjoy pasta and pizza" land close together, even though they share almost no words. "I love Italian cuisine" and "I fixed my bicycle" land far apart.

To search, the store does three things:

1. Convert your **query** ("what food do I enjoy?") into a pin on the same map.
2. Measure the distance from the query pin to every memory pin.
3. Return the memories whose pins are **closest**, because closest means "most similar in meaning".

The list of numbers is long. The OpenAI model `text-embedding-3-small` produces **1536** numbers per text. That count is called the number of **dimensions**, and we have to tell the store about it.
'''),

md(r'''
![Semantic search: query and memories become vectors, then the closest are returned](images/03_semantic_search.png)

The query and each stored memory go through the same embedding model to become vectors. The store measures the distance between them and returns the closest memories first.
'''),

md(r'''
## 2. Load the key and confirm it is present

Run this first. If it stops you, your key is missing and the rest of the notebook cannot run.
'''),

code(r'''
from dotenv import load_dotenv
import os

load_dotenv("../.env")
key = os.getenv("OPENAI_API_KEY")

assert key and not key.startswith("sk-paste"), (
    "No real OpenAI key found. Open ../.env, paste your key, save, and restart."
)
print("Key loaded:", key[:7], "...", key[-4:])
'''),

md(r'''
## 3. Turn on semantic search when creating the store

To make a store searchable by meaning, pass an `index` configuration when you create it. The `index` is a small dictionary with three parts:

- `embed`: the embedding model that converts text to numbers. We build it with `init_embeddings("openai:text-embedding-3-small")`.
- `dims`: how many numbers each embedding has. For this model it is `1536`. This must match the model.
- `fields`: which parts of each memory to embed. `["food_preference", "$"]` means "embed the `food_preference` field, and `$` means embed the whole value too". We explain `fields` in detail in section 6.
'''),

code(r'''
from langchain.embeddings import init_embeddings
from langgraph.store.memory import InMemoryStore

store = InMemoryStore(
    index={
        "embed": init_embeddings("openai:text-embedding-3-small"),  # the model
        "dims": 1536,                                               # its size
        "fields": ["food_preference", "$"],                        # what to embed
    }
)
print("Created a store with semantic search enabled.")
'''),

md(r'''
## 4. Put some memories in (same put as before)

Saving memories does not change. The store quietly creates and stores an embedding for each one in the background, using the `fields` rule you configured.
'''),

code(r'''
import uuid

namespace = ("user_1", "memories")

store.put(namespace, str(uuid.uuid4()), {"food_preference": "I love Italian cuisine"})
store.put(namespace, str(uuid.uuid4()), {"food_preference": "Spicy Thai curry is my favourite"})
store.put(namespace, str(uuid.uuid4()), {"food_preference": "I am allergic to peanuts"})
store.put(namespace, str(uuid.uuid4()), {"food_preference": "I go cycling every weekend"})

print("Saved 4 memories.")
'''),

md(r'''
## 5. Search by natural language with the query argument

Now the payoff. Pass a `query` written in plain English. The store embeds the query, compares it to every memory, and returns the closest ones first. `limit=3` keeps the top 3 matches.

Notice the query words ("what does the user like to eat") do not literally appear in any memory, yet the food memories come back and the cycling one ranks lower.
'''),

code(r'''
memories = store.search(
    namespace,
    query="What does the user like to eat?",
    limit=3,
)

print("Top matches for 'What does the user like to eat?':")
for m in memories:
    print("   ", m.value["food_preference"])
'''),

code(r'''
# Try a different meaning. Now the allergy memory should rise to the top.
memories = store.search(
    namespace,
    query="Are there any foods this person must avoid?",
    limit=3,
)
print("Top matches for an avoidance question:")
for m in memories:
    print("   ", m.value["food_preference"])
'''),

md(r'''
### The score field

When you search with a `query`, each returned `Item` carries a `score`, a number that says how close that memory was to the query. Higher means more similar. This lets you, for example, ignore weak matches below some threshold.
'''),

code(r'''
memories = store.search(namespace, query="something to eat", limit=4)
for m in memories:
    print(f"score={m.score:.3f}   {m.value['food_preference']}")
'''),

md(r'''
## 6. Controlling exactly what gets embedded

You often do not want to embed the entire memory. Maybe a memory has a chatty `context` field that would pollute the meaning. There are two levels of control.

**Level 1 - per store, with `fields` in the index config.** This sets the default for every `put`. `fields=["food_preference"]` means only that field is embedded.

**Level 2 - per memory, with the `index` argument on `put`.** This overrides the default for one specific memory:

- `index=["food_preference"]` embeds only that field for this memory.
- `index=False` stores the memory but does **not** embed it at all. The memory is still retrievable by `get` and still shows up in a plain (no-query) `search`, but it will never appear in a semantic query result.

Here is the per-memory control from the docs.
'''),

code(r'''
# Embed only the food_preference field for THIS memory, ignore the context field.
store.put(
    namespace,
    str(uuid.uuid4()),
    {
        "food_preference": "I love Italian cuisine",
        "context": "Discussing dinner plans",
    },
    index=["food_preference"],   # only embed this field
)

# Store this one WITHOUT embedding. Still retrievable, just not semantically searchable.
store.put(
    namespace,
    str(uuid.uuid4()),
    {"system_info": "Last updated: 2024-01-01"},
    index=False,                 # do not embed at all
)

print("Saved one field-limited memory and one non-embedded memory.")
'''),

code(r'''
# Prove the non-embedded item is still there with a plain search (no query).
everything = store.search(namespace)
print("Plain search sees all", len(everything), "memories, including the non-embedded one.")

# But a semantic query will never surface the system_info memory,
# because it has no embedding to compare against.
sem = store.search(namespace, query="when was the system updated?", limit=10)
texts = [m.value for m in sem]
print("Did the non-embedded system_info appear in semantic results?",
      any("system_info" in v for v in texts))
'''),

md(r'''
## 7. A note for deployment (langgraph.json)

When you run on LangGraph Platform or in Studio, a base store is provided for you automatically, so you do not pass `store=...` when compiling the graph. But semantic search is **not** on by default there. To enable it, you add an `index` block to your `langgraph.json` configuration file, which mirrors the `index` dictionary you used in code:

```json
{
    "store": {
        "index": {
            "embed": "openai:text-embedding-3-small",
            "dims": 1536,
            "fields": ["$"]
        }
    }
}
```

Here `"fields": ["$"]` means "embed the whole value of every memory". You only need this file-based config in a deployed setting. For local notebooks like this one, configuring the store in code (section 3) is enough.
'''),

md(r'''
## Recap

- An **embedding** turns text into a list of numbers so that similar meanings land near each other.
- Turn on semantic search by passing `index={embed, dims, fields}` when creating the store.
- Search by meaning by adding a `query="..."` to `store.search`.
- Each query result carries a `score` (higher is more similar).
- Control what gets embedded with the store-level `fields` and the per-`put` `index` argument. `index=False` stores a memory without making it semantically searchable.
- In deployment, enable semantic search through the `index` block in `langgraph.json`.

Next: **Notebook 4**, the capstone. We build a real LangGraph chatbot that writes facts to a store and reads them back, and we prove the memory survives across separate conversations.
'''),

]

save(NB, cells)
