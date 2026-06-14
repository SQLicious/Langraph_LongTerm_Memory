from nbbuild import md, code, save

NB = "/Users/datasense/Desktop/longterm/notebooks/05_build_a_custom_store.ipynb"

cells = [

md(r'''
# Notebook 5 - Build your own store from scratch

Every store you have used (`InMemoryStore`, and in production `PostgresStore`, `RedisStore`, `MongoDBStore`) is just a class that follows one shared contract called **BaseStore**. Once you understand that contract, you can plug **any** backend into LangGraph: a database your company already runs, a file on disk, even a spreadsheet.

This notebook does three things:

1. Spells out the BaseStore contract, method by method.
2. Builds a small but real custom store you can run and test here in the notebook.
3. Covers the production concerns the docs call out: namespace design, serialization, semantic search support, and testing.

No API key is needed.
'''),

md(r'''
## 1. The contract: five async methods

To make a custom store, you subclass `BaseStore` and implement its required methods. The docs list five **async** methods as the core contract. The async versions (the ones that start with `a`) are required; the plain synchronous versions (`put`, `get`, `delete`, `search`, `list_namespaces`) are optional but recommended so your store also works in synchronous graph runs.

| Method | What it must do |
| --- | --- |
| `aput(namespace, key, value, index=None)` | Store or overwrite a single item |
| `aget(namespace, key)` | Return one item by key, or `None` if it is missing |
| `adelete(namespace, key)` | Delete a single item |
| `asearch(namespace_prefix, *, query=None, filter=None, limit=10, offset=0)` | Return items under a namespace **prefix**, optionally ranked by a semantic `query` |
| `alist_namespaces(*, prefix=None, suffix=None, max_depth=None, limit=100, offset=0)` | List namespaces matching a prefix or suffix pattern |

Because the exact method signatures can change between LangGraph versions, the docs give you a way to read the real contract for the version you have installed:

```python
import inspect
from langgraph.store.base import BaseStore
print(inspect.getsource(BaseStore))
```

Run that in your own environment any time you are about to implement a store, so you match your installed version exactly.
'''),

md(r'''
## 2. Namespace design

Your store must support two access patterns, and the whole design follows from them:

- **Prefix matching.** `asearch(("alice",))` must return items under `("alice",)`, `("alice", "memories")`, and every other sub-namespace. This is the behaviour we explored in Notebook 2. A namespace is a tuple of strings, and "prefix" means "the first N elements match".
- **Exact key lookup.** `aget(("alice", "memories"), "some-key")` must be fast, ideally close to O(1) (constant time, no scanning). That means you should key your storage by `(namespace, key)` directly, not search through a list every time.

We honour both in the implementation below: a dictionary keyed by `(namespace, key)` gives O(1) `get`, and a small loop over keys gives prefix `search`.
'''),

md(r'''
## 3. Build it: a working DictStore

Below is a complete custom store backed by an ordinary Python dictionary. It is essentially a hand-written `InMemoryStore`, so you can see exactly what a store does inside.

To keep this notebook runnable on any LangGraph version, `DictStore` is a standalone class that mirrors the BaseStore method names rather than subclassing it (subclassing requires matching your installed version's exact abstract methods, which you would check with the `inspect` snippet above). The logic, the method names, and the return shapes are the real thing. To wire a store into LangGraph for real, you would change `class DictStore:` to `class DictStore(BaseStore):` and confirm the signatures with `inspect`.

First, a tiny record type that plays the role of the `Item` object LangGraph returns. It carries the same fields you saw in Notebook 1: `value`, `key`, `namespace`, `created_at`, `updated_at`, plus a `.dict()` helper.
'''),

code(r'''
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Optional

def _now():
    return datetime.now(timezone.utc).isoformat()

@dataclass
class Record:
    """Stands in for LangGraph's Item type, with the same visible fields."""
    namespace: tuple
    key: str
    value: dict
    created_at: str
    updated_at: str
    score: Optional[float] = None   # set only when a semantic query is used

    def dict(self):
        return asdict(self)

print("Record type defined.")
'''),

code(r'''
class DictStore:
    """A minimal store backed by a plain dictionary.

    Storage layout: self._data maps (namespace, key) -> Record.
    Keying by (namespace, key) gives O(1) get and delete.
    """

    def __init__(self):
        self._data = {}

    # ---- write / read / delete -------------------------------------------

    async def aput(self, namespace, key, value, index=None):
        existing = self._data.get((namespace, key))
        created = existing.created_at if existing else _now()
        self._data[(namespace, key)] = Record(
            namespace=namespace,
            key=key,
            value=value,
            created_at=created,     # keep original creation time on overwrite
            updated_at=_now(),      # always refresh the update time
        )

    async def aget(self, namespace, key):
        return self._data.get((namespace, key))   # None if missing, as required

    async def adelete(self, namespace, key):
        self._data.pop((namespace, key), None)     # no error if already gone

    # ---- search by prefix -------------------------------------------------

    async def asearch(self, namespace_prefix, *, query=None, filter=None,
                      limit=10, offset=0):
        results = []
        for (ns, key), record in self._data.items():
            # Prefix match: the first len(prefix) elements of ns must match.
            if ns[: len(namespace_prefix)] != namespace_prefix:
                continue
            # Optional exact-match filter on the value dict.
            if filter and not all(record.value.get(k) == v
                                  for k, v in filter.items()):
                continue
            results.append(record)

        if query is not None:
            # This simple backend has no vector search. The docs say: raise
            # NotImplementedError when query is passed and you cannot support it.
            raise NotImplementedError("DictStore does not support semantic query")

        # Apply offset then limit (pagination), exactly like the real stores.
        return results[offset: offset + limit]

    # ---- list namespaces --------------------------------------------------

    async def alist_namespaces(self, *, prefix=None, suffix=None,
                               max_depth=None, limit=100, offset=0):
        seen = []
        for (ns, key) in self._data.keys():
            if prefix and ns[: len(prefix)] != prefix:
                continue
            if suffix and ns[-len(suffix):] != suffix:
                continue
            trimmed = ns[:max_depth] if max_depth else ns
            if trimmed not in seen:
                seen.append(trimmed)
        return seen[offset: offset + limit]


print("DictStore defined.")
'''),

md(r'''
### A note on async vs sync, and why we use await here

Our `DictStore` only defines the **async** methods (`aput`, `aget`, and so on). The docs also recommend adding plain synchronous versions (`put`, `get`, `delete`, `search`, `list_namespaces`) for stores used in synchronous graph runs. In a normal Python script you would write them by running the async version to completion, like this (do not run this cell, it is just to show the shape):

```python
import asyncio

class DictStore(...):
    ...
    def put(self, namespace, key, value, index=None):
        return asyncio.get_event_loop().run_until_complete(
            self.aput(namespace, key, value, index)
        )
```

There is a catch that matters right now: a Jupyter notebook is **already running an event loop**, so calling `run_until_complete` inside it raises "this event loop is already running". That is exactly why, all through this notebook, we call the async methods directly with `await` (which Jupyter does support at the top level). So below we use `await ds.aput(...)`, `await ds.asearch(...)`, and so on.
'''),

md(r'''
## 4. Drive it like any other store

Our `DictStore` answers to the same method names you have used all course, just with the `a` prefix and an `await` in front. Let us put, get, search by prefix, and list namespaces.
'''),

code(r'''
import uuid

ds = DictStore()

await ds.aput(("alice", "memories"),    str(uuid.uuid4()), {"text": "likes pizza"})
await ds.aput(("alice", "memories"),    str(uuid.uuid4()), {"text": "lives in Pune"})
await ds.aput(("alice", "preferences"), str(uuid.uuid4()), {"text": "dark mode"})
await ds.aput(("bob", "memories"),      str(uuid.uuid4()), {"text": "plays guitar"})

# Prefix search: ("alice",) returns BOTH of Alice's sub-drawers.
alice_all = await ds.asearch(("alice",))
print("Everything under alice:", [r.value["text"] for r in alice_all])

# Exact namespace search.
alice_mem = await ds.asearch(("alice", "memories"))
print("Only alice/memories  :", [r.value["text"] for r in alice_mem])

# Discover namespaces.
print("Namespaces (depth 2) :", await ds.alist_namespaces(max_depth=2))
'''),

code(r'''
# get and delete behave like the real store too.
ns = ("carol", "memories")
await ds.aput(ns, "k1", {"text": "first"})
print("get existing :", (await ds.aget(ns, "k1")).value)
print("get missing  :", await ds.aget(ns, "does-not-exist"))

await ds.adelete(ns, "k1")
print("after delete :", await ds.aget(ns, "k1"))
'''),

md(r'''
## 5. Serialization: keep values JSON-friendly

The docs are firm on this: store values are plain Python dictionaries, and you should be able to serialize them with `json.dumps` / `json.loads` (or store them in a JSONB database column). **Do not store raw Python objects that are not JSON-serializable**, such as a custom class instance, a `datetime`, or a file handle. If you put something un-serializable in the value, a database-backed store will fail when it tries to write it.

A quick way to sanity-check a value before storing it:
'''),

code(r'''
import json

good_value = {"fact": "likes pizza", "confidence": 0.9, "tags": ["food"]}
print("Good value serializes fine:", json.dumps(good_value))

# A datetime object is NOT JSON-serializable by default.
from datetime import datetime
bad_value = {"when": datetime.now()}
try:
    json.dumps(bad_value)
except TypeError as e:
    print("Bad value fails:", e)
    print("Fix: store a string instead, e.g. {'when': datetime.now().isoformat()}")
'''),

md(r'''
## 6. A SQL schema for a database-backed store

If you back your store with a SQL database, the docs suggest this shape. The primary key is `(namespace, key)`, which is what makes exact `get` fast, and a GIN index on `namespace` supports efficient prefix search.

```sql
CREATE TABLE store_items (
    namespace   TEXT[] NOT NULL,
    key         TEXT NOT NULL,
    value       JSONB NOT NULL,
    created_at  TIMESTAMPTZ DEFAULT now(),
    updated_at  TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (namespace, key)
);

CREATE INDEX ON store_items USING gin(namespace);
```

Notice how the table mirrors our `Record`: a namespace array, a key, a JSONB value, and the two timestamps. Our in-memory dictionary keyed by `(namespace, key)` is the same idea as the SQL primary key, just held in memory.
'''),

md(r'''
## 7. Semantic search support

If your backend can do vector search (Postgres with pgvector, a dedicated vector database, and so on), the docs say to implement the `query` parameter on `asearch` like this:

- Accept a `query: str | None` argument.
- When `query` is not `None`, embed it and rank the results by **cosine similarity**.
- Put a `score` field on each returned item when a `query` was provided (we left room for this on our `Record`).

If your backend cannot do vector search, do exactly what our `DictStore` does: **raise `NotImplementedError` when a `query` is passed**, so callers get a clear signal instead of silently wrong results.
'''),

code(r'''
# Our DictStore is honest about not supporting semantic search.
try:
    await ds.asearch(("alice",), query="what food does she like?")
except NotImplementedError as e:
    print("As designed:", e)
'''),

md(r'''
## 8. Testing your store against the reference

There is no official conformance suite for custom stores, so the docs recommend testing your store side by side with `InMemoryStore` as the reference: run the same operations on both and assert they agree. Here is the pytest style from the docs.

```python
import pytest
from langgraph.store.memory import InMemoryStore
from your_module import YourStore

@pytest.fixture
async def store():
    async with YourStore.create() as s:
        yield s

@pytest.fixture
def reference():
    return InMemoryStore()

async def test_put_and_get(store, reference):
    ns = ("test", "ns")
    for s in [store, reference]:
        await s.aput(ns, "k1", {"val": 1})
        item = await s.aget(ns, "k1")
        assert item is not None
        assert item.value == {"val": 1}

async def test_delete(store, reference):
    ns = ("test", "ns")
    for s in [store, reference]:
        await s.aput(ns, "k1", {"val": 1})
        await s.adelete(ns, "k1")
        assert await s.aget(ns, "k1") is None

async def test_search_prefix(store, reference):
    for s in [store, reference]:
        await s.aput(("user", "memories"), "m1", {"text": "likes pizza"})
        results = await s.asearch(("user",))
        assert any(r.key == "m1" for r in results)
```

Running pytest needs a little async setup (the `pytest-asyncio` plugin). So that you can see the idea working right now without extra installs, here is the same set of checks written as plain asserts that compare our `DictStore` against the real `InMemoryStore`.
'''),

code(r'''
from langgraph.store.memory import InMemoryStore

async def run_conformance_checks():
    mine = DictStore()
    reference = InMemoryStore()

    # 1. put then get returns the same value on both.
    ns = ("test", "ns")
    for s in (mine, reference):
        await s.aput(ns, "k1", {"val": 1})
        item = await s.aget(ns, "k1")
        assert item is not None
        assert item.value == {"val": 1}

    # 2. delete really removes on both.
    for s in (mine, reference):
        await s.aput(ns, "k2", {"val": 2})
        await s.adelete(ns, "k2")
        assert await s.aget(ns, "k2") is None

    # 3. prefix search finds the item on both.
    for s in (mine, reference):
        await s.aput(("user", "memories"), "m1", {"text": "likes pizza"})
        results = await s.asearch(("user",))
        assert any(r.key == "m1" for r in results)

    print("All conformance checks passed on both DictStore and InMemoryStore.")

await run_conformance_checks()
'''),

md(r'''
## Recap

- A store is any class that follows the **BaseStore** contract: the five async methods `aput`, `aget`, `adelete`, `asearch`, `alist_namespaces`, plus optional sync versions.
- **Namespace design** drives the storage layout: key by `(namespace, key)` for O(1) `get`, and match by prefix for `search`.
- Keep values **JSON-serializable**. No raw datetimes or custom objects.
- For **semantic search**, embed the `query` and rank by cosine similarity with a `score`; if you cannot, raise `NotImplementedError`.
- **Test** your store by running the same operations against `InMemoryStore` and asserting they agree.

That completes the course. You can now use stores, search them simply and semantically, build a chatbot whose memory survives across conversations, and even write your own store backend.
'''),

]

save(NB, cells)
