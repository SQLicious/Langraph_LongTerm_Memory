# Long-term Memory in LangGraph, the class deck

A cinematic, LangChain-emerald PowerPoint for teaching LangGraph Stores (long-term memory),
concept-first and low on code. 49 slides.

## The files (open these)
- `DELIVERY/LongTermMemory_LangGraph.pptx` — full resolution (158 MB). Best for projecting.
- `DELIVERY/LongTermMemory_LangGraph_compressed.pptx` — JPEG version (15 MB). Best for sharing.

Both have the 60-second HyperFrames explainer **embedded on slide 38** (press play in Present mode).

## What's inside (the arc)
1. Open: the problem (an AI forgets), short vs long-term.
2. Part 1, the big idea: chat-to-store flow, plus a 5-image cinematic sequence of a memory being filed.
3. Part 2, anatomy: namespace, key, value; the four operations; append vs overwrite; the Item.
4. Part 3, searching and the traps: prefix matching, the silent limit, ordering, pagination, list_namespaces, filter.
5. Part 4, search by meaning: embeddings, the index config, controlling what's embedded, score.
6. Part 5, in a chatbot: the graph, the cross-thread proof, the embedded video, per-user isolation.
7. Part 6, under the hood: swappable backends, the BaseStore contract, the SQL schema, serialization.
8. Wrap: scenarios, edge cases in one place, recommendations, recap.

## Assets
- **Diagrams:** in `build/assets/eraser` and composed in the SVG engine.
- **Images:** in `build/assets/ai`.
- **Editable diagrams:** the `.drawio` files in `../architecture/drawio/`.
- **Video:** the explainer from `../memory-video/`.

## Editing and re-rendering
Everything is code, so any change is a fast re-render.
```
cd build
# edit deck.py (slide text/order) or engine.py (palette/fonts)
/Users/datasense/.claude/skills/cinematic-deck/scripts/.venv/bin/python3 assemble.py
```
`assemble.py` re-renders all slides, rebuilds both `.pptx`, and re-embeds the video.
Slides are image-based (that's the trade for design control), so keep the `.py` sources for edits.
