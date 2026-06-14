from nbbuild import md, code, save

NB = "/Users/datasense/Desktop/longterm/notebooks/01_store_basics.ipynb"

cells = [

md(r'''
# Notebook 1 - Store basics: save a memory, read it back

This notebook is the heart of the course. By the end you will be able to save a memory, list memories, fetch one by id, update it, and delete it. Everything here uses the `InMemoryStore`, which keeps data in your computer's memory while the notebook is running. It needs **no API key** and no internet.

> `InMemoryStore` is for learning and testing. In a real product you would swap it for a store backed by a real database, such as `PostgresStore`, `MongoDBStore`, or `RedisStore`. The good news: they all share the same methods, so everything you learn here transfers directly.

We will follow the official LangGraph store documentation step by step, but we slow down and explain every single line.
'''),

md(r'''
## 1. The mental model: a records room with one cabinet per person

Before any code, picture how a tidy office keeps records about people. This single picture explains the whole notebook, so spend a minute on it.

Imagine a **records room**:

- The whole **room** is the **store**. There is just one room, and it holds what the assistant remembers about everybody.
- Inside the room there is **one cabinet per person**. Sara has a cabinet, Raj has a different cabinet. One person's cabinet never mixes with another's.
- Each cabinet has a few **drawers**, one per topic: "About Sara", "Food likes", "Past orders", "Chat notes". A drawer is a **section** of that person's memory.
- Inside a drawer you keep **notes**. Each note has a small **tab** you write an id on, and a **sheet of paper** with the actual information.

Here is that picture, in plain language first.
'''),

md(r'''
![A records room with one cabinet per person, each cabinet holding four labelled drawers of notes](images/05_memory_room_plain.png)

Read it from the outside in: the grey room holds people's cabinets, Sara's blue cabinet holds four yellow drawers, and each drawer holds green notes. Raj has his own cabinet, completely separate from Sara's.
'''),

md(r'''
Now the **same picture**, with the real technical words written next to each part. This is the bridge between the everyday idea and the code you will type.
'''),

md(r'''
![The same room labelled with the technical terms: store, namespace, key, value](images/06_memory_room_technical.png)

So every memory is really three things bundled together, and you can point to each one in the picture:

1. **namespace** - which cabinet and which drawer, written as a tuple like `("sara", "food_preferences")`. The first item is the person (the cabinet), the second is the section (the drawer).
2. **key** - the little tab on one note, a unique id (usually a `uuid`).
3. **value** - the sheet of paper, the actual content, always a dictionary like `{"text": "Allergic to peanuts"}`.

Keep returning to this picture. Room, cabinet, drawer, note. Store, user, namespace, key and value.
'''),

md(r'''
## 2. Create a store

This is the same two lines as the official docs. We make a store object and hold it in a variable called `store`.
'''),

code(r'''
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()
print("Created an empty store:", store)
'''),

md(r'''
## 3. Build a namespace (choose the drawer)

The namespace says *where* a memory lives. It is a tuple of strings. A very common pattern is `(user_id, "memories")`, so that each user gets their own drawer and memories never leak between users.

Important point from the docs: the namespace can be **any length** and can represent **anything**. It does not have to be about users. You could use `("user_42", "preferences")`, or `("team_7", "project_x", "decisions")`. It is just a label you design.
'''),

code(r'''
# We pick a user id. In a real app this comes from your login system.
user_id = "1"

# The namespace is a tuple. Think of it as the full path to one drawer.
namespace_for_memory = (user_id, "memories")

print("This user's drawer is:", namespace_for_memory)
'''),

md(r'''
## 4. Save a memory with store.put

`store.put` writes one memory into the store. It takes three things, in this order:

```
store.put(namespace, key, value)
```

- **namespace**: the drawer (our tuple from above)
- **key**: a unique id for this one memory. We generate it with `uuid`.
- **value**: the memory content, always a dictionary.

Let us save the fact "I like pizza".
'''),

code(r'''
import uuid

# 1. Invent a unique id for this memory (the folder tab label).
memory_id = str(uuid.uuid4())

# 2. The memory content is a dictionary (the sheet of paper).
memory = {"food_preference": "I like pizza"}

# 3. Put it in the store.
store.put(namespace_for_memory, memory_id, memory)

print("Saved memory with id:", memory_id)
print("Content saved:", memory)
'''),

md(r'''
That is it. One fact about user "1" now lives in long-term memory. Notice that `put` returns nothing. It just does the saving. To see what we saved, we have to read it back, which is the next step.
'''),

md(r'''
### Where did that memory just go?

Our namespace was `("1", "memories")`. Reading the tuple left to right tells you the exact spot, using the records-room picture from section 1:

- the **first** item `"1"` chose the **cabinet** (user 1's cabinet),
- the **second** item `"memories"` chose the **drawer** inside that cabinet,
- the `memory_id` became the **tab** on the note,
- and the dictionary became the **paper** inside it.

Let us print the parts so there is no mystery.
'''),

code(r'''
print("Full namespace  :", namespace_for_memory)      # ('1', 'memories')
print("Cabinet (user)  :", namespace_for_memory[0])   # 1
print("Drawer (section):", namespace_for_memory[1])   # memories
print("Tab    (key)    :", memory_id)
print("Paper  (value)  :", memory)

print()
print("So this memory lives at:")
print("  STORE")
print("   └─", namespace_for_memory[0], " (cabinet for user 1)")
print("       └─", namespace_for_memory[1], " (drawer)")
print("           └─ note, tab =", memory_id[:8], "...  paper =", memory)
'''),

md(r'''
### Bonus: watch the same memory land in a real database, live

`InMemoryStore` keeps everything in your computer's memory, so it disappears the moment the kernel restarts. That is fine for learning, but real apps need a store that survives, backed by a real database. The methods are the same (`put`, `get`, `search`), only the storage behind them changes.

To make this concrete you can literally watch a memory become a **row in a database table**. Below is a tiny store backed by SQLite (a real database that lives in a single file, and Python has it built in, so there is nothing to install). We save the *same* memory into it, then run a raw SQL query to see the row sitting on disk.

This is a teaching simplification. In production you would use the official `PostgresStore`, `RedisStore`, or `MongoDBStore`, which follow this same idea with more features. Notebook 5 builds a custom store properly.
'''),

code(r'''
import sqlite3, json, os
from datetime import datetime, timezone

# Start fresh each run so the demo output is predictable.
DB_PATH = "bonus_memories.db"
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

class SQLiteStore:
    """A minimal store backed by a real SQLite database file."""

    def __init__(self, path):
        self.conn = sqlite3.connect(path)
        # One table. The primary key (namespace, key) is what makes get fast,
        # exactly like the schema we discuss in Notebook 5.
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS store_items (
                namespace  TEXT NOT NULL,
                key        TEXT NOT NULL,
                value      TEXT NOT NULL,
                created_at TEXT,
                updated_at TEXT,
                PRIMARY KEY (namespace, key)
            )
        """)
        self.conn.commit()

    def _ns(self, namespace):
        # Store the tuple ("1","memories") as the text "1/memories".
        return "/".join(namespace)

    def put(self, namespace, key, value):
        now = datetime.now(timezone.utc).isoformat()
        ns = self._ns(namespace)
        # Keep the original created_at if this key already exists.
        row = self.conn.execute(
            "SELECT created_at FROM store_items WHERE namespace=? AND key=?",
            (ns, key)).fetchone()
        created = row[0] if row else now
        self.conn.execute(
            "INSERT OR REPLACE INTO store_items VALUES (?, ?, ?, ?, ?)",
            (ns, key, json.dumps(value), created, now))   # value stored as JSON text
        self.conn.commit()

    def get(self, namespace, key):
        row = self.conn.execute(
            "SELECT value FROM store_items WHERE namespace=? AND key=?",
            (self._ns(namespace), key)).fetchone()
        return json.loads(row[0]) if row else None

    def search(self, namespace):
        prefix = self._ns(namespace)
        cur = self.conn.execute(
            "SELECT namespace, key, value FROM store_items WHERE namespace LIKE ?",
            (prefix + "%",))
        return [(r[0], r[1], json.loads(r[2])) for r in cur.fetchall()]

    def delete(self, namespace, key):
        # Remove one row by its cabinet+drawer (namespace) and its tab (key).
        self.conn.execute(
            "DELETE FROM store_items WHERE namespace=? AND key=?",
            (self._ns(namespace), key))
        self.conn.commit()

sql_store = SQLiteStore(DB_PATH)
print("Created a SQLite-backed store in the file:", DB_PATH)
'''),

code(r'''
# Save the SAME memory, with the SAME namespace and id, into the SQL store.
sql_store.put(namespace_for_memory, memory_id, memory)

# Read it back with the same kind of methods you already know.
print("get   :", sql_store.get(namespace_for_memory, memory_id))
print("search:", sql_store.search(("1",)))
'''),

code(r'''
# Now the live part: query the raw database table directly, with plain SQL.
# This is the actual row sitting on disk. Open bonus_memories.db in any SQLite
# viewer and you will see the very same thing.
print("Raw rows in the store_items table:")
print("-" * 90)
for ns, key, value, created in sqlite3.connect(DB_PATH).execute(
        "SELECT namespace, key, value, created_at FROM store_items"):
    print("namespace :", ns)
    print("key       :", key)
    print("value     :", value, " (stored as JSON text)")
    print("created_at:", created)
    print("-" * 90)

print("The file is real and stays on disk:", os.path.exists(DB_PATH))
print("Unlike InMemoryStore, this survives a kernel restart.")
'''),

md(r'''
That row is your memory, persisted. Notice the namespace `1/memories` is the cabinet and drawer, the `key` is the note's tab, and the `value` is the paper stored as JSON text. Same idea as the `InMemoryStore`, now sitting safely in a database file.
'''),

md(r'''
### Add another memory: same user, then a brand new user

Right now there is one row. Let us watch the table grow. We will add:

- another note for the **same** user 1 in the **same** `memories` drawer,
- a note for user 1 in a **different** drawer (`preferences`), a new section of the same cabinet,
- a note for a **brand new** user 2, which creates a brand new cabinet.

We keep user 2's key in a variable so we can delete just that note later.
'''),

code(r'''
import uuid

# 1. Same user 1, same "memories" drawer, a fresh tab (new uuid).
sql_store.put(("1", "memories"), str(uuid.uuid4()), {"food_preference": "I also enjoy sushi"})

# 2. Same user 1, but a DIFFERENT drawer. A new section in the same cabinet.
sql_store.put(("1", "preferences"), str(uuid.uuid4()), {"theme": "dark mode"})

# 3. A BRAND NEW user 2. This makes a new cabinet. Keep the key for later.
raj_key = str(uuid.uuid4())
sql_store.put(("2", "memories"), raj_key, {"name": "Raj"})

print("Added 2 more notes for user 1 and 1 note for the new user 2.")
'''),

code(r'''
# Look at the whole table now. Plain SQL, the real rows on disk.
print("Every row in the database now:")
print(f"{'namespace':<16} | {'key (tab)':<11} | value")
print("-" * 70)
for ns, key, value in sqlite3.connect(DB_PATH).execute(
        "SELECT namespace, key, value FROM store_items ORDER BY namespace, key"):
    print(f"{ns:<16} | {key[:8]}... | {value}")
print("-" * 70)
print("Two cabinets exist now: '1' and '2'. User 1 has two drawers: memories and preferences.")
'''),

md(r'''
You can see the database fill up: each `put` is one new row, the namespace column shows which cabinet and drawer it landed in, and a new user simply gets a new cabinet. Nothing was overwritten, because every note used a fresh key.
'''),

md(r'''
### Clean up, so the demo can be run again from scratch

So this is easy to demonstrate live and repeat, we tidy up at the end. First we delete one note by its namespace and key (to show `delete` working), then we close and remove the whole database file so the next run starts from an empty slate.
'''),

code(r'''
# Delete just ONE note: Raj's memory in cabinet 2.
sql_store.delete(("2", "memories"), raj_key)
print("After deleting Raj's note, user 2's cabinet holds:", sql_store.search(("2",)))

# Full reset: close the database connection and remove the file.
sql_store.conn.close()
os.remove(DB_PATH)
print("Deleted the file", DB_PATH, "-> does it still exist?", os.path.exists(DB_PATH))
print("Everything is clean. You can run this whole SQLite section again from the top.")
'''),

md(r'''
That is the full lifecycle in a real database: create, add for the same user, add for a new user, view the rows live, delete one, and reset. The `InMemoryStore` you used earlier in this notebook does the exact same operations; the only difference is that SQLite keeps them in a file you can see and reopen.
'''),

md(r'''
## 5. Read memories with store.search

`store.search(namespace)` gives you back a **list** of every memory in that drawer (up to a limit, which defaults to 10).

With `InMemoryStore`, the list comes back in the order you inserted them, so the **most recent memory is last** in the list. (Other store backends may order differently. We cover ordering carefully in Notebook 2.)
'''),

code(r'''
# Ask the store for everything in this user's drawer.
memories = store.search(namespace_for_memory)

print("Number of memories found:", len(memories))
print("The raw list:", memories)
'''),

md(r'''
## 6. What is inside a result? The Item object

Each thing in that list is not a plain dictionary. It is an object of type `Item`. An `Item` carries the value **plus** useful bookkeeping that the store added for you. To see it as a plain dictionary, call `.dict()` on it.

`memories[-1]` means "the last item in the list", which for `InMemoryStore` is the most recently inserted one.
'''),

code(r'''
# Grab the most recent memory (last in the list) and show it as a dictionary.
latest = memories[-1]
print(latest.dict())
'''),

md(r'''
The output has five fields. Here is what each one means:

| Field        | What it is                                                        |
| ------------ | ----------------------------------------------------------------- |
| `value`      | Your dictionary, the actual memory content                        |
| `key`        | The unique id you gave this memory                                |
| `namespace`  | The drawer it lives in (shown as a list in the dictionary form)   |
| `created_at` | Timestamp of when it was first created                            |
| `updated_at` | Timestamp of when it was last changed                             |

The store added `created_at` and `updated_at` automatically. You never set those yourself.

You can also reach into a single field directly instead of converting the whole thing.
'''),

code(r'''
latest = memories[-1]

# Reach into individual attributes with a dot.
print("value     :", latest.value)
print("key       :", latest.key)
print("namespace :", latest.namespace)
print("created_at:", latest.created_at)

# The value is a dictionary, so you can index into it as usual.
print("Just the food preference:", latest.value["food_preference"])
'''),

md(r'''
## 7. Fetch one exact memory with store.get

`search` gives you a whole list. If you already know the id of the memory you want, `store.get(namespace, key)` jumps straight to that one memory. It returns the `Item`, or `None` if nothing with that id exists in that drawer.
'''),

code(r'''
# We still have memory_id from when we saved it.
one = store.get(namespace_for_memory, memory_id)
print("Found it directly:", one.value)

# Ask for an id that does not exist, and you get None back.
missing = store.get(namespace_for_memory, "an-id-that-was-never-saved")
print("Looking up a missing id returns:", missing)
'''),

md(r'''
## 8. Updating a memory: put with the same key overwrites

There is no separate "update" method. To change a memory, you call `put` again **with the same key**. The store replaces the old value and bumps `updated_at` to the new time while keeping `created_at` the same.

Watch the two timestamps in the output: `created_at` stays put, `updated_at` moves forward.
'''),

code(r'''
import time

before = store.get(namespace_for_memory, memory_id)
print("Before update -> value:", before.value)
print("Before update -> created_at:", before.created_at)
print("Before update -> updated_at:", before.updated_at)

time.sleep(1)  # wait a second so the new timestamp is clearly later

# Same namespace, SAME key, new value. This overwrites.
store.put(namespace_for_memory, memory_id, {"food_preference": "I now prefer sushi"})

after = store.get(namespace_for_memory, memory_id)
print()
print("After update  -> value:", after.value)
print("After update  -> created_at:", after.created_at, "(unchanged)")
print("After update  -> updated_at:", after.updated_at, "(moved forward)")
'''),

md(r'''
What if you call `put` with a **new** key instead of the same one? Then you get a **second, separate** memory, not an update. This is how you accumulate many facts about a user.
'''),

code(r'''
# Save a brand new, different fact under a fresh id.
store.put(namespace_for_memory, str(uuid.uuid4()), {"name": "Sara"})
store.put(namespace_for_memory, str(uuid.uuid4()), {"city": "Pune"})

everything = store.search(namespace_for_memory)
print("This user now has", len(everything), "memories:")
for item in everything:
    print("  -", item.value)
'''),

md(r'''
## 8b. Appending preferences you learn over time

This is a very common real situation. You do not learn everything about a user at once. On Monday you learn they like window seats, on Wednesday that they are vegetarian, on Friday that they wake up early. You want to **add** to what you know, not erase the old facts.

The trap to avoid: calling `put` with the **same key** overwrites, so it would throw away the previous preference. To append, you must not reuse one key for everything. There are two clean patterns.

### Pattern A (recommended): one preference per memory

Every time you learn something new, save it as its **own** memory with a **fresh** key (a new `uuid`). The drawer simply grows. This is the pattern most LangGraph memory examples use, because each preference can then be searched, updated, or deleted on its own.
'''),

code(r'''
pref_store = InMemoryStore()
prefs_ns = ("sara", "preferences")

# Monday: we learn one thing. Save it as its own memory with a fresh key.
pref_store.put(prefs_ns, str(uuid.uuid4()), {"preference": "likes window seats"})

# Wednesday: we learn another. A new key means a new, separate memory.
pref_store.put(prefs_ns, str(uuid.uuid4()), {"preference": "prefers vegetarian food"})

# Friday: one more.
pref_store.put(prefs_ns, str(uuid.uuid4()), {"preference": "wakes up early"})

print("Everything we know about Sara's preferences:")
for item in pref_store.search(prefs_ns):
    print("  -", item.value["preference"])
'''),

md(r'''
Nothing was overwritten. Each new key added a new card to the drawer. To later remove just one preference, you delete that one key. To change one, you `put` it again with its own key.

### Pattern B: keep one growing list inside a single memory

Sometimes you want the whole profile as a single object. Here you do reuse **one fixed key**, but before writing you **read the current value, append to its list, and write the whole list back**. This is called read, modify, write.
'''),

code(r'''
profile_ns = ("sara", "profile")
PROFILE_KEY = "preferences"   # one fixed key we keep updating

def add_preference(store, ns, key, new_pref):
    # 1. Read what is already there, or start an empty list if nothing yet.
    existing = store.get(ns, key)
    prefs = list(existing.value["items"]) if existing else []

    # 2. Append, but only if it is genuinely new (simple de-duplication).
    if new_pref not in prefs:
        prefs.append(new_pref)

    # 3. Write the whole list back under the SAME key.
    store.put(ns, key, {"items": prefs})

add_preference(pref_store, profile_ns, PROFILE_KEY, "likes window seats")
add_preference(pref_store, profile_ns, PROFILE_KEY, "prefers vegetarian food")
add_preference(pref_store, profile_ns, PROFILE_KEY, "likes window seats")  # duplicate, ignored

profile = pref_store.get(profile_ns, PROFILE_KEY)
print("Sara's single profile memory now holds a growing list:")
for p in profile.value["items"]:
    print("  -", p)
'''),

md(r'''
### Which pattern should you use?

| | Pattern A (one memory each) | Pattern B (one growing list) |
| --- | --- | --- |
| Add a new preference | `put` with a new key | read, append, `put` same key |
| Delete just one | easy, delete that key | rewrite the whole list without it |
| Semantic search | ranks each preference on its own | the whole list is one searchable unit |
| Risk with many writers at once | safe, keys do not collide | two writers can overwrite each other |

Use **Pattern A by default**. Reach for Pattern B only when you always want the full profile together and it stays small.

One more real-world point. When preferences arrive as free text from a conversation, "I like window seats" and "I prefer sitting by the window" mean the same thing, so a plain `not in` check will not catch the duplicate. In a real assistant you usually let a language model decide whether a new statement is genuinely new, an update of an existing preference, or a duplicate, then write accordingly. You will see exactly that idea in Notebook 4, where the `write_memory` node extracts a fact before saving it.
'''),

md(r'''
## 9. Deleting a memory with store.delete

`store.delete(namespace, key)` removes one memory permanently. After deleting, `get` for that id returns `None` and the item no longer shows up in `search`.
'''),

code(r'''
print("Before delete, memory count:", len(store.search(namespace_for_memory)))

# Delete the very first memory we made (the food preference).
store.delete(namespace_for_memory, memory_id)

print("After delete, memory count :", len(store.search(namespace_for_memory)))
print("Direct lookup of deleted id:", store.get(namespace_for_memory, memory_id))
'''),

md(r'''
## 10. Namespaces keep different users apart

This is the payoff of the namespace idea. Two different users get two different drawers, and a search in one drawer never returns the other user's memories. Let us prove it.
'''),

code(r'''
# A fresh store so the demo is clean.
demo = InMemoryStore()

alice_ns = ("alice", "memories")
bob_ns = ("bob", "memories")

demo.put(alice_ns, str(uuid.uuid4()), {"fact": "Alice loves hiking"})
demo.put(alice_ns, str(uuid.uuid4()), {"fact": "Alice is vegetarian"})
demo.put(bob_ns,   str(uuid.uuid4()), {"fact": "Bob plays guitar"})

alice_memories = demo.search(alice_ns)
bob_memories = demo.search(bob_ns)

print("Alice has", len(alice_memories), "memories:")
for m in alice_memories:
    print("   ", m.value["fact"])

print("Bob has", len(bob_memories), "memories:")
for m in bob_memories:
    print("   ", m.value["fact"])
'''),

md(r'''
Alice's search returned only Alice's facts. Bob's stayed in Bob's drawer. The namespace is what gives you this clean separation, and it is why production apps almost always start the namespace with the user id.
'''),

md(r'''
## Recap and a cheat sheet

You now know the full basic toolkit of a store:

| You want to...            | Method                                  |
| ------------------------- | --------------------------------------- |
| Save or overwrite a memory | `store.put(namespace, key, value)`      |
| Get one memory by its id   | `store.get(namespace, key)`             |
| List memories in a drawer  | `store.search(namespace)`               |
| Delete one memory          | `store.delete(namespace, key)`          |

And the three parts of every memory: **namespace** (the drawer, a tuple), **key** (the folder tab, a unique id), **value** (the sheet of paper, a dictionary).

Next: **Notebook 2**, where `search` gets much more interesting. We cover prefix matching across namespaces, the limit trap, ordering differences between backends, and paging through thousands of memories.
'''),

]

save(NB, cells)
