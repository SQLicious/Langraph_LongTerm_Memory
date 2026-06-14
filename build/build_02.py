from nbbuild import md, code, save

NB = "/Users/datasense/Desktop/longterm/notebooks/02_listing_filtering_pagination.ipynb"

cells = [

md(r'''
# Notebook 2 - Listing, prefix matching, limits, ordering, and pagination

In Notebook 1 we used `search` in its simplest form: hand it a namespace, get back the memories. That is enough for a few facts per user. But once a user has hundreds of memories, or once you organise namespaces into levels, four sharp edges show up that surprise people:

1. **Prefix matching**: `search` matches a namespace by its *prefix*, not exactly. This is powerful and also a common source of "why am I getting extra results?".
2. **The limit trap**: results past `limit` are dropped silently, with no warning.
3. **Ordering**: the order of results depends on which store backend you use. Code that assumes an order can break when you move to production.
4. **Pagination**: how to page through a very large drawer without loading everything at once.

We also meet `list_namespaces`, which lets you discover which drawers exist in the first place. None of this needs an API key.
'''),

md(r'''
## 0. Set up some sample data

We build a store with several namespaces so the behaviours below are visible. Read the namespaces carefully: Alice has two different sub-drawers, `memories` and `preferences`.
'''),

code(r'''
import uuid
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()

# Alice has two sub-drawers under her name.
store.put(("alice", "memories"),    str(uuid.uuid4()), {"text": "likes pizza"})
store.put(("alice", "memories"),    str(uuid.uuid4()), {"text": "lives in Pune"})
store.put(("alice", "preferences"), str(uuid.uuid4()), {"text": "prefers dark mode"})

# Bob has one drawer.
store.put(("bob", "memories"),      str(uuid.uuid4()), {"text": "plays guitar"})

print("Sample data is loaded.")
'''),

md(r'''
## 1. Listing everything in one drawer

The plain form from Notebook 1: pass the full namespace, get that drawer's items. The docs note you can also pass a `limit`. Here we ask for up to 100 items from Alice's `memories` drawer.
'''),

code(r'''
# Return up to 100 items stored exactly under ("alice", "memories").
items = store.search(("alice", "memories"), limit=100)

print("Found", len(items), "items in (alice, memories):")
for it in items:
    print("   ", it.value)
'''),

md(r'''
## 2. Prefix matching: the big one

Here is the behaviour that trips everyone up. When you pass a namespace to `search`, it is treated as a **prefix**, not an exact match. So `("alice",)` does not mean "the drawer literally named alice". It means **"every drawer whose path starts with alice"**.

That includes `("alice", "memories")` and `("alice", "preferences")` and any other sub-drawer under Alice. Watch:
'''),

code(r'''
# Search with just ("alice",) as a one-item tuple.
# This matches BOTH ("alice","memories") AND ("alice","preferences").
all_alice = store.search(("alice",))

print("Searching the prefix (alice,) returned", len(all_alice), "items:")
for it in all_alice:
    print("    namespace =", it.namespace, "| value =", it.value)
'''),

md(r'''
Notice the results span two different namespaces. That is prefix matching at work, and it is genuinely useful: it lets you grab everything about Alice in one call regardless of how you sub-divided her data.

But sometimes you want **only** one exact drawer. The docs give two ways to restrict:

1. Pass the **full** namespace (as we did in section 1), or
2. Filter the returned items yourself, client-side, on `item.namespace`.

Here is the client-side filter approach, useful when you searched a broad prefix but only want one level back.
'''),

code(r'''
all_alice = store.search(("alice",))

# Keep only the items whose namespace is EXACTLY ("alice", "memories").
only_memories = [it for it in all_alice if it.namespace == ("alice", "memories")]

print("After client-side filtering to exactly (alice, memories):")
for it in only_memories:
    print("   ", it.value)
'''),

md(r'''
> Mental model: a namespace search is like searching a folder path. Searching "alice/" returns everything beneath alice, including "alice/memories/" and "alice/preferences/". To get just one sub-folder, name it fully or filter the results.
'''),

md(r'''
## 3. The limit trap: silent truncation

`search` has a `limit` argument that defaults to **10**. If a drawer holds more items than `limit`, the extra ones are simply **not returned**, and there is **no warning or error** telling you that happened. The docs are blunt about this: "Results past `limit` are silently truncated. There is no overflow signal."

Let us make the trap visible. We add 25 memories and then search with the default limit.
'''),

code(r'''
big = InMemoryStore()
ns = ("carol", "memories")

# Save 25 memories.
for i in range(25):
    big.put(ns, str(uuid.uuid4()), {"text": f"memory number {i}"})

# Search with the DEFAULT limit (which is 10).
default_results = big.search(ns)
print("We saved 25 memories.")
print("Default search returned only:", len(default_results), "(the other 15 are hidden!)")

# Now raise the limit above the expected maximum.
all_results = big.search(ns, limit=1000)
print("With limit=1000 we get all:", len(all_results))
'''),

md(r'''
The practical rule from the docs: **set `limit` comfortably above your expected maximum**, or page through the results (section 5). Never assume a bare `search` gave you everything.
'''),

md(r'''
## 4. Ordering depends on the backend (do not rely on it)

In what order do results come back? It depends on which store you use, and the docs warn you not to depend on any specific order across implementations:

- **`InMemoryStore`** returns items in **insertion order**, so the most recently inserted item is **last**.
- **`PostgresStore`** and **`AsyncPostgresStore`** return items ordered by `updated_at` **descending**, so the most recently updated item is **first**.

If you move your code from the in-memory store in development to Postgres in production, "the latest item" can flip from the end of the list to the front. Code that hard-codes `results[-1]` or `results[0]` to mean "latest" will quietly break.

The safe habit the docs recommend: **sort client-side on `item.updated_at`** whenever order actually matters to you.
'''),

code(r'''
import time

s = InMemoryStore()
ns = ("dave", "memories")

s.put(ns, "k1", {"text": "first saved"})
time.sleep(0.01)
s.put(ns, "k2", {"text": "second saved"})
time.sleep(0.01)
s.put(ns, "k3", {"text": "third saved"})

results = s.search(ns)
print("Raw order from InMemoryStore (insertion order):")
for it in results:
    print("   ", it.value["text"])

# The portable way to get newest-first, no matter the backend:
newest_first = sorted(results, key=lambda it: it.updated_at, reverse=True)
print()
print("After sorting by updated_at descending (works on any backend):")
for it in newest_first:
    print("   ", it.value["text"])
'''),

md(r'''
## 5. Pagination: walking through a huge drawer

When a drawer could hold thousands of items, you do not want to pull them all at once. You pull them in **pages**. Two arguments work together:

- `limit` = how many items per page
- `offset` = how many items to skip before this page starts

Page 1 is `offset=0`, page 2 is `offset=page_size`, and so on. You stop when a page comes back empty. This is the exact loop from the docs.
'''),

code(r'''
# Reuse the 25-memory store from section 3.
page_size = 50
offset = 0
collected = []

while True:
    page = big.search(("carol", "memories"), limit=page_size, offset=offset)
    if not page:           # an empty page means we have walked off the end
        break
    for item in page:
        collected.append(item)   # in real code, do your real work here
    offset += page_size

print("Paged through everything and collected", len(collected), "items total.")
'''),

code(r'''
# Smaller page size so you can SEE the pages. 25 items, 10 per page -> 3 pages.
offset = 0
page_number = 1
while True:
    page = big.search(("carol", "memories"), limit=10, offset=offset)
    if not page:
        break
    print(f"Page {page_number}: {len(page)} items (offset was {offset})")
    offset += 10
    page_number += 1
'''),

md(r'''
## 6. Discovering which namespaces exist with list_namespaces

So far we always knew the namespace we wanted. But imagine you want to loop over **every user** and list their memories. How do you find out which drawers exist? That is what `store.list_namespaces` is for (its async twin is `store.alist_namespaces`).

It returns the list of namespaces that match a `prefix` and / or `suffix` pattern. The `max_depth` argument truncates how many levels deep each returned namespace goes.
'''),

code(r'''
# Go back to our first multi-user store.
store2 = InMemoryStore()
store2.put(("alice", "memories"),    str(uuid.uuid4()), {"text": "a1"})
store2.put(("alice", "preferences"), str(uuid.uuid4()), {"text": "a2"})
store2.put(("bob", "memories"),      str(uuid.uuid4()), {"text": "b1"})

# Every namespace that starts with ("alice",), cut to at most two levels deep.
alice_namespaces = store2.list_namespaces(prefix=("alice",), max_depth=2)
print("Namespaces under alice:")
for n in alice_namespaces:
    print("   ", n)

# With no prefix, you discover ALL namespaces in the store.
print()
print("All namespaces in the store:")
for n in store2.list_namespaces():
    print("   ", n)
'''),

md(r'''
A typical real use: list every user's namespace, then loop and search each one. This is the pattern behind "run a nightly job over every user's memories".
'''),

code(r'''
# Find every top-level user drawer, then list each user's memories.
all_ns = store2.list_namespaces(max_depth=2)

for n in all_ns:
    items = store2.search(n)
    print(f"{n} has {len(items)} item(s)")
'''),

md(r'''
## 7. Filtering by content with the filter argument

`search` also accepts a `filter` dictionary. It keeps only the items whose `value` matches the fields you name. This is an exact-match filter on the stored dictionary, and it does not need any embeddings or AI. It is handy when your memories carry a category or a flag.
'''),

code(r'''
s = InMemoryStore()
ns = ("emma", "memories")

s.put(ns, str(uuid.uuid4()), {"text": "loves tea",     "kind": "food"})
s.put(ns, str(uuid.uuid4()), {"text": "loves coffee",  "kind": "food"})
s.put(ns, str(uuid.uuid4()), {"text": "works at a bank","kind": "work"})

# Keep only memories where kind == "food".
food_only = s.search(ns, filter={"kind": "food"})
print("Memories with kind == food:")
for it in food_only:
    print("   ", it.value["text"])
'''),

md(r'''
## Recap

| Concept            | What to remember                                                            |
| ------------------ | -------------------------------------------------------------------------- |
| Prefix matching    | `search(("alice",))` returns every sub-drawer under alice, not just one     |
| Restrict to one    | Pass the full namespace, or filter results on `item.namespace`             |
| Limit trap         | Default `limit` is 10 and overflow is silent. Set it high or paginate       |
| Ordering           | Backend dependent. Sort on `item.updated_at` if order matters               |
| Pagination         | Combine `limit` and `offset`, stop when a page comes back empty            |
| list_namespaces    | Discover which drawers exist; supports `prefix`, `suffix`, `max_depth`     |
| filter             | Exact-match filter on the value dictionary, no AI required                  |

Next: **Notebook 3**, where search learns to understand *meaning*. We give the store an embedding model and search by natural language instead of exact words. This is the first notebook that needs your OpenAI key.
'''),

]

save(NB, cells)
