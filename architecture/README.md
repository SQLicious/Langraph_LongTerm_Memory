# Architecture diagrams

Standalone diagrams for the store / memory / namespace / drawer model, kept separate from the
notebooks.

## `eraser/` (PNG)
- `system_architecture.png` - the full app: chat UI to backend to the graph to the store.
- `store_data_model.png` - the store holding one namespace per user, each with key/value items.
- `memory_graph.png` - the chatbot graph: read and answer, then reflect and save.
- `store_backends.png` - one store interface, many backends (in-memory, Postgres, Redis, Mongo).

## `concepts/` (PNG)
Clean labelled diagrams of each idea: cross-conversation memory, store/namespace/key/value, the
write path, the read path, and short-term vs long-term.

## `drawio/` (editable, open in [draw.io](https://app.diagrams.net))
- `01_short_term_vs_long_term.drawio` - checkpointer vs store.
- `02_anatomy_of_a_memory.drawio` - namespace, key, value (the cabinet, drawer, note).
- `03_semantic_search_pipeline.drawio` - text to embedding to nearest match.
- `04_chatbot_memory_graph.drawio` - the read, answer, reflect flow.

`drawio_png/` holds white-background PNG exports of those four files.

## Presentation
`LongTermMemory_Visual_Walkthrough.pptx` is a slide walkthrough of the diagrams in teaching order.
`teaching_diagrams.drawio` packs the diagrams into one multi-tab file (regenerate with
`python build_teaching_drawio.py`).
