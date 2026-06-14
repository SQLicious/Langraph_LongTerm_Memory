from nbbuild import md, code, save

NB = "/Users/datasense/Desktop/longterm/notebooks/00_setup_and_python_primer.ipynb"

cells = [

md(r'''
# Notebook 0 - Setup and the small bits of Python you actually need

Welcome. This is the first notebook in a short course on **LangGraph Stores**, which is the tool LangGraph gives you for **long-term memory**.

This notebook does two jobs:

1. It explains, in plain words, what "memory" even means for a chatbot, and the difference between **short-term** and **long-term** memory.
2. It teaches the four tiny pieces of Python you need before the rest of the course makes sense. We do not assume you already know Python. If you have seen these before, this is a fast refresher.

By the end you will have a working environment and you will understand the words we keep using: *dictionary*, *tuple*, *key*, *value*, *namespace*, and *async*.

> How to use this notebook: read a cell, then run it. Run a cell by clicking it and pressing `Shift` and `Enter` together.
'''),

md(r'''
## 1. What is "memory" for a chatbot?

A large language model (the AI behind the chat) has no memory of its own. Every time you send a message, the model is handed some text, it produces a reply, and then it forgets everything. It is like talking to a brilliant person who has their memory wiped after every single sentence.

So if we want a chatbot that *remembers*, **we** have to store the information somewhere and hand it back to the model on the next turn. "Memory" in this course just means: **text we save now so we can give it back to the model later.**

There are two kinds of memory, and they solve two different problems.
'''),

md(r'''
## 2. Short-term memory vs long-term memory

Think about a single chat window open on your screen. That one open conversation is called a **thread**.

**Short-term memory** is memory *inside one thread*. It is the running transcript of the current conversation: what you said three messages ago, what the bot replied. In LangGraph this is handled by a **checkpointer**. When you reopen the same thread, the checkpointer reloads the whole conversation so the bot can continue where you left off.

**Long-term memory** is memory *that lives outside of any one thread*. It is the small set of durable facts you want the bot to remember about a user no matter which conversation they are in: "their name is Sara", "they are allergic to peanuts", "they prefer short answers". In LangGraph this is handled by a **store**, which is the subject of this whole course.

A human analogy:

- **Short-term memory (checkpointer)** is like the notepad next to you during one phone call. When the call ends, the notepad is tied to that one call.
- **Long-term memory (store)** is like the address book on your desk. It does not belong to any single call. Every call can read from it and write to it.

The key difference to burn into your head:

> A checkpointer is scoped to **one thread**. A store is shared **across all threads**.

That is the entire reason stores exist. If a user starts a brand new conversation tomorrow, the new thread has an empty short-term memory, but it can still reach into the shared store and pull out "their name is Sara".
'''),

md(r'''
Here is the same idea as a picture.

![Short-term memory versus long-term memory](images/00_short_vs_long.png)

Notice that each thread has its **own private** short-term memory (the two amber checkpointer boxes), but both threads point at the **same** blue store. That single shared box is long-term memory.
'''),

md(r'''
And here is the whole thing end to end, which is the picture to keep in your head for the rest of the course. People chat in separate threads at the top. The facts worth keeping fall into one shared database (the store) at the bottom, where each person gets their own cabinet of drawers.

![From chat to database: people chat in threads, durable facts land in the shared store](images/07_architecture_overview.png)
'''),

md(r'''
## 3. The four pieces of Python you need

Stores are built out of four very small Python ideas. If you understand these four, every line of code in this course will read clearly. Run each cell and watch the output.

### 3.1 The dictionary: a labelled box of values

A **dictionary** stores data as `label: value` pairs. The label is called a **key**. You look things up by key. In a store, the *content of a memory* is always a dictionary.
'''),

code(r'''
# A dictionary is written with curly braces { }.
# Each entry is  key : value  and entries are separated by commas.
person = {"name": "Sara", "city": "Pune", "likes_pizza": True}

# You read a value by putting its key in square brackets.
print("Name is:", person["name"])
print("City is:", person["city"])

# The whole thing:
print("Full dictionary:", person)
'''),

code(r'''
# You can add a new key at any time, or change an existing one.
person["job"] = "teacher"      # add a new key
person["city"] = "Mumbai"      # overwrite an existing key
print(person)
'''),

md(r'''
### 3.2 The tuple: a fixed, ordered group of items

A **tuple** is an ordered group of items written with round brackets `( )`. The thing that makes a tuple special: once created, it cannot be changed. That "cannot change" property is exactly why stores use a tuple to label *where* a memory lives. That label is called the **namespace**, and we will meet it in the next notebook.
'''),

code(r'''
# A tuple uses round brackets.
namespace = ("user_42", "memories")
print("The namespace is:", namespace)

# You read items by position, starting at 0.
print("First item:", namespace[0])
print("Second item:", namespace[1])

# A one-item tuple needs a trailing comma, or Python thinks the brackets are
# just grouping. This is a classic beginner trap, so look closely:
one = ("alice",)     # this is a tuple with one item
not_a_tuple = ("alice")  # this is just the string "alice"
print(type(one), type(not_a_tuple))
'''),

md(r'''
### 3.3 uuid: making a guaranteed-unique id

Every memory we save needs its own unique id so we can find it again and not accidentally overwrite a different memory. Inventing unique ids by hand is hard. Python's `uuid` module hands you a fresh, globally unique string every time you ask.
'''),

code(r'''
import uuid

# uuid4() invents a random unique id. We wrap it in str() to get plain text.
memory_id_1 = str(uuid.uuid4())
memory_id_2 = str(uuid.uuid4())

print("First  id:", memory_id_1)
print("Second id:", memory_id_2)
print("Are they different?", memory_id_1 != memory_id_2)
'''),

md(r'''
### 3.4 async and await: code that can wait politely

Some store methods come in two flavours. There is a normal version like `put`, and an "async" version like `aput` (the extra **a** stands for *async*).

You do not need the deep theory. Here is all you need for this course:

- **Async** is a way of writing code that may need to *wait* for something slow (a database, a network call) without freezing everything else.
- An async function is defined with `async def` instead of plain `def`.
- Inside an async function, when you call another async thing, you put the word `await` in front of it. `await` means "wait here for this to finish, then continue".
- LangGraph nodes are very often async, which is why you will see `await store.aput(...)` and `await store.asearch(...)` later. When you are working outside of LangGraph, the plain `store.put(...)` and `store.search(...)` are simpler and we will use those first.

Run the tiny example below to see the shape of async code. Jupyter is friendly here: it lets you use `await` at the top level of a cell, which normal Python scripts do not allow.
''')
,

code(r'''
import asyncio

# A normal (synchronous) function.
def greet_sync(name):
    return "Hi " + name

# An async function. Note "async def".
async def greet_async(name):
    await asyncio.sleep(0)   # pretend to wait for something slow
    return "Hi " + name

print(greet_sync("Sara"))

# To run an async function we must "await" it.
# Jupyter allows await directly in a cell, so this just works:
result = await greet_async("Sara")
print(result)
'''),

md(r'''
That is the whole Python primer. Dictionary, tuple, uuid, async. Everything else we build on top of these.
'''),

md(r'''
## 4. Install the libraries

Run the next cell once. It installs LangGraph, LangChain, the OpenAI connector, and the helper that reads your `.env` file. The `-q` flag just keeps the output quiet.

If you are on a managed environment that blocks installs, ask your instructor, but on a normal machine this works as is.
'''),

code(r'''
# The %pip magic installs into the exact Python that this notebook is using,
# which avoids the classic "installed it but Python cannot find it" problem.
%pip install -q -r ../requirements.txt
print("Install step finished. If you saw no red errors, you are good.")
'''),

md(r'''
## 5. Load your OpenAI key from the .env file

Two of the later notebooks (semantic search, and the chatbot) call OpenAI, so they need a key. We keep the key in a separate file named `.env` so it never gets pasted into a notebook and never gets shared by accident.

**Before running the next cell**, open the file `.env` in the project folder and replace the placeholder with your real key. The line should look like:

```
OPENAI_API_KEY="sk-...your real key..."
```

The notebooks that only use the in-memory store (Notebook 1 and most of Notebook 2) do **not** need a key, so you can start the course even before you have one.
'''),

code(r'''
from dotenv import load_dotenv
import os

# load_dotenv reads the .env file and loads each line into the environment.
# We look one folder up ("../") because .env sits next to the notebooks folder.
load_dotenv("../.env")

key = os.getenv("OPENAI_API_KEY")

if not key or key.startswith("sk-paste"):
    print("No real key found yet.")
    print("That is fine for Notebook 1. Add your key to .env before Notebook 3.")
else:
    # We only print a masked preview, never the whole key.
    print("Key loaded. It starts with:", key[:7], "and ends with:", key[-4:])
'''),

md(r'''
## 6. Quick check that the store library imports

This last cell does not call any AI and does not need a key. It just confirms that LangGraph installed correctly by importing the in-memory store and creating one. If this runs without an error, your setup is complete.
'''),

code(r'''
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()
print("Success. Created a store:", store)
print("You are ready for Notebook 1.")
'''),

md(r'''
## Recap

- A chatbot has no memory of its own, so we save text and feed it back.
- **Short-term memory** lives inside one thread and is handled by a **checkpointer**.
- **Long-term memory** is shared across all threads and is handled by a **store**.
- The four Python ideas you need: **dictionary** (a memory's content), **tuple** (a memory's namespace label), **uuid** (a unique id per memory), and **async/await** (for the `a`-prefixed methods used inside LangGraph).

Next: **Notebook 1**, where we actually save and read memories with a store.
'''),

]

save(NB, cells)
