import os
import subprocess
from svgkit import (doc, grad, card, text, line, arrowhead, pill, icon_user,
                    icon_db, icon_chat, icon_drawer_handle, est_width, INK, MUTED, WHITE)

OUT = "/Users/datasense/Desktop/longterm/notebooks/images"

# palette
STORE_FILL = "url(#gStore)"
STORE_STROKE = "#6366f1"
CAB_FILL = "url(#gCab)"
CAB_STROKE = "#3b82f6"
DRW_FILL = "url(#gDrw)"
DRW_STROKE = "#f59e0b"
NOTE_FILL = "#dcfce7"
NOTE_STROKE = "#22c55e"
THREAD_FILL = "#ede9fe"
THREAD_STROKE = "#8b5cf6"

DEFS = (grad("gStore", "#f5f7ff", "#eaf0ff")
        + grad("gCab", "#eaf2ff", "#dbeafe")
        + grad("gDrw", "#fff7e6", "#fef0c7")
        + grad("gHead", "#6366f1", "#4f46e5")
        + arrowhead("arr", "#4f46e5")
        + arrowhead("arrG", "#94a3b8"))


def drawer(x, y, w, h, title, notes, show_notes=True):
    s = card(x, y, w, h, DRW_FILL, DRW_STROKE, rx=14, sw=2, shadow="tiny")
    s += icon_drawer_handle(x + w - 34, y + h / 2, "#b45309")
    s += text(x + 26, y + h / 2 - 8, title, size=19, weight=700, fill="#92400e")
    s += text(x + 26, y + h / 2 + 16, "drawer", size=12, weight=600, fill="#b45309")
    if show_notes:
        px = x + 190
        for n in notes:
            chip, pw = pill(px, y + h / 2 - 17, n, NOTE_FILL, NOTE_STROKE, size=14, h=34)
            s += chip
            px += pw + 14
    return s


def cabinet_header(x, y, w, name, color):
    s = icon_user(x + 34, y + 28, 22, color)
    s += text(x + 70, y + 24, name, size=22, weight=700, fill="#1e3a8a")
    s += text(x + 70, y + 46, "one person = one cabinet", size=12, weight=600, fill="#3b82f6")
    return s


def diagram_plain():
    W, H = 1520, 940
    b = []
    b.append(text(60, 62, "Where the assistant keeps what it remembers",
                  size=34, weight=800, fill=INK))
    b.append(text(60, 100, "One store holds everyone. Each person gets a cabinet. Each cabinet has drawers. Each drawer holds notes.",
                  size=17, weight=500, fill=MUTED))

    # store panel
    b.append(card(50, 140, W - 100, H - 180, STORE_FILL, STORE_STROKE, rx=24, sw=2.5))
    b.append(icon_db(96, 186, 46, 56, "#c7d2fe", "#4f46e5"))
    b.append(text(140, 178, "MEMORY STORE", size=22, weight=800, fill="#3730a3", spacing="1"))
    b.append(text(140, 202, "long-term memory, shared across every conversation",
                  size=13, weight=600, fill="#6366f1"))

    # Sara cabinet (full detail)
    cx, cy, cw, ch = 90, 250, 820, 620
    b.append(card(cx, cy, cw, ch, CAB_FILL, CAB_STROKE, rx=18, sw=2))
    b.append(cabinet_header(cx, cy + 18, cw, "Sara's cabinet", "#2563eb"))
    drawers = [
        ("About Sara", ["Name is Sara", "Lives in Pune"]),
        ("Food likes", ["Loves Italian food", "Allergic to peanuts"]),
        ("Past orders", ["Margherita pizza, May 2"]),
        ("Chat notes", ["Prefers short replies"]),
    ]
    dy = cy + 96
    for title, notes in drawers:
        b.append(drawer(cx + 26, dy, cw - 52, 112, title, notes))
        dy += 126

    # Raj cabinet (compact, shows separation)
    rx, ry, rw, rh = 940, 250, 490, 620
    b.append(card(rx, ry, rw, rh, CAB_FILL, CAB_STROKE, rx=18, sw=2))
    b.append(cabinet_header(rx, ry + 18, rw, "Raj's cabinet", "#2563eb"))
    b.append(text(rx + 30, ry + 86, "A different person.", size=15, weight=600, fill="#1e3a8a"))
    b.append(text(rx + 30, ry + 108, "His own drawers, his own notes,", size=14, weight=500, fill=MUTED))
    b.append(text(rx + 30, ry + 128, "kept completely separate from Sara.", size=14, weight=500, fill=MUTED))
    ry2 = ry + 156
    for title in ["About Raj", "Food likes", "Past orders", "Chat notes"]:
        b.append(drawer(rx + 26, ry2, rw - 52, 96, title, [], show_notes=False))
        ry2 += 110

    return doc(W, H, "\n".join(b), defs_extra=DEFS)


def note_card(x, y, w, h, key, value_lines):
    s = card(x, y, w, h, "#f0fdf4", NOTE_STROKE, rx=12, sw=1.5, shadow="tiny")
    tabw = est_width("key: " + key, 13)
    s += card(x + 16, y - 14, tabw, 28, NOTE_FILL, NOTE_STROKE, rx=14, sw=1.5, shadow="tiny")
    s += text(x + 16 + tabw / 2, y - 14 + 19, "key: " + key, size=13, weight=700,
              fill="#166534", anchor="middle")
    s += text(x + 20, y + 36, "value (the paper):", size=12, weight=700, fill="#15803d")
    yy = y + 60
    for ln in value_lines:
        s += text(x + 20, yy, ln, size=15, weight=600, fill=INK)
        yy += 23
    return s


def drawer_col(x, y, w, h, title, namespace, cards):
    s = card(x, y, w, h, DRW_FILL, DRW_STROKE, rx=16, sw=2, shadow="tiny")
    s += icon_drawer_handle(x + w / 2, y + 22, "#b45309")
    s += text(x + 24, y + 56, title, size=20, weight=700, fill="#92400e")
    s += text(x + 24, y + 80, "namespace =", size=12, weight=600, fill="#b45309")
    s += text(x + 24, y + 100, namespace, size=13, weight=700, fill="#b45309")
    cy = y + 132
    for key, vlines in cards:
        ch = 56 + 23 * len(vlines)
        s += note_card(x + 24, cy + 14, w - 48, ch, key, vlines)
        cy += ch + 30
    return s


def diagram_technical():
    W, H = 1520, 1070
    b = []
    b.append(text(60, 62, "The same picture, now with the real terms",
                  size=34, weight=800, fill=INK))
    b.append(text(60, 100, "Cabinet, drawer and note are the everyday words. Store, namespace, key and value are what you type in code.",
                  size=17, weight=500, fill=MUTED))

    # store panel
    b.append(card(50, 140, W - 100, 650, STORE_FILL, STORE_STROKE, rx=24, sw=2.5))
    b.append(icon_db(96, 186, 46, 56, "#c7d2fe", "#4f46e5"))
    b.append(text(140, 178, "THE STORE", size=22, weight=800, fill="#3730a3", spacing="1"))
    b.append(text(140, 202, "the whole records room", size=13, weight=600, fill="#6366f1"))

    # Sara cabinet
    cx, cy, cw, ch = 90, 250, W - 180, 520
    b.append(card(cx, cy, cw, ch, CAB_FILL, CAB_STROKE, rx=18, sw=2))
    b.append(icon_user(cx + 36, cy + 36, 22, "#2563eb"))
    b.append(text(cx + 72, cy + 34, "Sara's cabinet", size=22, weight=700, fill="#1e3a8a"))
    b.append(text(cx + 72, cy + 56, "= user id 'sara'  (the first part of every namespace below)",
                  size=14, weight=600, fill="#3b82f6"))

    col_w = (cw - 60 - 2 * 24) // 3
    cols = [
        ("About Sara", "('sara', 'about')",
         [("k1", ["{ name: Sara }"])]),
        ("Food likes", "('sara', 'food_preferences')",
         [("k2", ["{ text: Loves", "  Italian food }"]),
          ("k3", ["{ text: Allergic", "  to peanuts }"])]),
        ("Chat notes", "('sara', 'chat_notes')",
         [("k4", ["{ text: Prefers", "  short replies }"])]),
    ]
    colx = cx + 30
    for title, ns, cards in cols:
        b.append(drawer_col(colx, cy + 92, col_w, ch - 120, title, ns, cards))
        colx += col_w + 24

    # bottom band: mapping + code
    by = 820
    b.append(card(50, by, 760, 220, "#f5f3ff", "#8b5cf6", rx=20, sw=2))
    b.append(text(78, by + 40, "How the picture maps to the words", size=19, weight=800, fill="#6d28d9"))
    rows = [
        ("Records room", "the STORE"),
        ("Cabinet", "user id  (1st part of the namespace)"),
        ("Drawer", "the section  (2nd part of the namespace)"),
        ("Note's tab", "key  (a unique id)"),
        ("Note's paper", "value  (a dictionary)"),
    ]
    yy = by + 74
    for left, right in rows:
        b.append(text(78, yy, left, size=15, weight=700, fill="#5b21b6"))
        b.append(text(300, yy, "=", size=15, weight=700, fill=MUTED, anchor="middle"))
        b.append(text(320, yy, right, size=15, weight=500, fill=INK))
        yy += 28

    b.append(card(840, by, W - 890, 220, "#fff7ed", "#f97316", rx=20, sw=2))
    b.append(text(868, by + 40, "The peanut note was saved by one line of code",
                  size=18, weight=800, fill="#c2410c"))
    b.append(text(868, by + 86, "store.put(  ('sara','food_preferences'),  'k3',  { 'text': 'Allergic to peanuts' }  )",
                  size=16, weight=700, fill=INK))
    b.append(text(868, by + 128, "namespace (cabinet + drawer)        key (tab)        value (paper)",
                  size=13, weight=600, fill="#ea580c"))
    b.append(line(905, by + 96, 905, by + 116, "#ea580c", 2))
    b.append(text(868, by + 172, "Same three parts you point at in the picture above.",
                  size=14, weight=500, fill=MUTED))

    return doc(W, H, "\n".join(b), defs_extra=DEFS)


def thread_card(x, y, w, h, header, snippet):
    s = card(x, y, w, h, THREAD_FILL, THREAD_STROKE, rx=14, sw=2, shadow="tiny")
    s += icon_chat(x + 22, y + 22, 30, 22, "#ffffff", THREAD_STROKE)
    s += text(x + 64, y + 40, header, size=16, weight=700, fill="#5b21b6")
    s += text(x + 24, y + 74, snippet, size=15, weight=500, fill=INK)
    return s


def drawer_mini(x, y, w, h, title, notes):
    s = card(x, y, w, h, DRW_FILL, DRW_STROKE, rx=12, sw=1.8, shadow="tiny")
    s += icon_drawer_handle(x + w - 30, y + h / 2, "#b45309")
    s += text(x + 22, y + h / 2 + 6, title, size=16, weight=700, fill="#92400e")
    px = x + 180
    for n in notes:
        chip, pw = pill(px, y + h / 2 - 16, n, NOTE_FILL, NOTE_STROKE, size=13, h=32)
        s += chip
        px += pw + 12
    return s


def diagram_arch():
    W, H = 1520, 1000
    b = []
    b.append(text(60, 62, "How long-term memory works, from chat to database",
                  size=33, weight=800, fill=INK))
    b.append(text(60, 100, "People chat in separate threads at the top. Facts worth keeping fall into one shared store at the bottom.",
                  size=17, weight=500, fill=MUTED))

    # ---- top zone: people chatting ----
    b.append(text(60, 152, "1.  PEOPLE CHATTING", size=15, weight=800, fill="#7c3aed", spacing="1"))
    b.append(text(280, 152, "short-term memory lives inside each thread", size=13, weight=600, fill=MUTED))

    b.append(icon_user(132, 210, 24, "#7c3aed"))
    b.append(text(172, 204, "Sara", size=20, weight=800, fill=INK))
    b.append(text(172, 226, "two conversations", size=12, weight=600, fill=MUTED))
    b.append(thread_card(90, 250, 340, 108, "Thread: Monday chat", "“I'm allergic to peanuts”"))
    b.append(thread_card(450, 250, 340, 108, "Thread: Friday chat", "“what can I eat tonight?”"))

    b.append(icon_user(952, 210, 24, "#7c3aed"))
    b.append(text(992, 204, "Raj", size=20, weight=800, fill=INK))
    b.append(text(992, 226, "one conversation", size=12, weight=600, fill=MUTED))
    b.append(thread_card(910, 250, 340, 108, "Thread: today", "“remember I love sushi”"))

    # ---- middle: arrows into the store ----
    for sx in (260, 620, 1080):
        b.append(line(sx, 360, sx, 452, "#4f46e5", 3, arrow="arr"))
    b.append(card(430, 388, 660, 44, "#eef2ff", "#6366f1", rx=22, sw=1.5, shadow="tiny"))
    b.append(text(760, 415, "save a durable fact  =  put( )        read it back later  =  search( )",
                  size=15, weight=700, fill="#4338ca", anchor="middle"))

    # ---- bottom zone: the store ----
    b.append(text(60, 500, "2.  THE STORE", size=15, weight=800, fill="#3730a3", spacing="1"))
    b.append(text(230, 500, "long-term memory, one shared database for everyone", size=13, weight=600, fill=MUTED))

    b.append(card(50, 520, W - 100, 450, STORE_FILL, STORE_STROKE, rx=24, sw=2.5))
    b.append(icon_db(96, 566, 44, 54, "#c7d2fe", "#4f46e5"))
    b.append(text(138, 558, "MEMORY STORE", size=20, weight=800, fill="#3730a3", spacing="1"))
    b.append(text(138, 580, "a real database on disk", size=12, weight=600, fill="#6366f1"))

    # Sara cabinet
    b.append(card(90, 620, 820, 330, CAB_FILL, CAB_STROKE, rx=18, sw=2))
    b.append(icon_user(124, 656, 18, "#2563eb"))
    b.append(text(154, 662, "Sara's cabinet", size=19, weight=700, fill="#1e3a8a"))
    sdr = [("About Sara", ["Name is Sara"]),
           ("Food likes", ["Loves Italian", "Allergic to peanuts"]),
           ("Past orders", ["Margherita, May 2"]),
           ("Chat notes", ["Prefers short replies"])]
    yy = 696
    for t, n in sdr:
        b.append(drawer_mini(116, yy, 768, 56, t, n))
        yy += 62

    # Raj cabinet
    b.append(card(940, 620, 490, 330, CAB_FILL, CAB_STROKE, rx=18, sw=2))
    b.append(icon_user(974, 656, 18, "#2563eb"))
    b.append(text(1004, 662, "Raj's cabinet", size=19, weight=700, fill="#1e3a8a"))
    rdr = [("About Raj", ["Name is Raj"]),
           ("Food likes", ["Loves sushi"]),
           ("Past orders", []),
           ("Chat notes", [])]
    yy = 696
    for t, n in rdr:
        b.append(drawer_mini(966, yy, 438, 56, t, n))
        yy += 62

    return doc(W, H, "\n".join(b), defs_extra=DEFS)


def node(x, y, w, h, lines, fill, stroke, rx=16, sw=2, icon=None):
    """A card with vertically centered, multi-line text.
    lines = list of (text, size, weight, color)."""
    s = card(x, y, w, h, fill, stroke, rx=rx, sw=sw)
    total = sum(ln[1] + 8 for ln in lines)
    yy = y + h / 2 - total / 2 + lines[0][1]
    for txt_, size, weight, color in lines:
        s += text(x + w / 2, yy, txt_, size=size, weight=weight, fill=color, anchor="middle")
        yy += size + 8
    return s


def diagram_shortlong():
    W, H = 1460, 780
    b = []
    b.append(text(60, 62, "Short-term memory vs Long-term memory", size=33, weight=800, fill=INK))
    b.append(text(60, 100, "Each conversation keeps its own private transcript. One shared store holds the durable facts.",
                  size=16, weight=500, fill=MUTED))

    b.append(card(50, 132, W - 100, 250, "#fafafa", "#cbd5e1", rx=20, sw=2, shadow=None))
    b.append(text(78, 170, "SHORT-TERM  ·  private to each conversation (the checkpointer)",
                  size=15, weight=800, fill="#64748b", spacing="0.5"))
    b.append(node(90, 200, 300, 150,
                  [("Thread 1", 20, 800, INK), ("Monday chat", 14, 500, MUTED),
                   ("thread_id = conversation-1", 12, 600, "#7c3aed")],
                  THREAD_FILL, THREAD_STROKE))
    b.append(node(430, 200, 300, 150,
                  [("Checkpointer", 19, 800, "#92400e"), ("the running transcript", 14, 500, MUTED),
                   ("of Thread 1 only", 13, 600, "#b45309")],
                  DRW_FILL, DRW_STROKE))
    b.append(node(740, 200, 300, 150,
                  [("Thread 2", 20, 800, INK), ("Friday chat", 14, 500, MUTED),
                   ("thread_id = conversation-2", 12, 600, "#7c3aed")],
                  THREAD_FILL, THREAD_STROKE))
    b.append(node(1080, 200, 300, 150,
                  [("Checkpointer", 19, 800, "#92400e"), ("the running transcript", 14, 500, MUTED),
                   ("of Thread 2 only", 13, 600, "#b45309")],
                  DRW_FILL, DRW_STROKE))
    b.append(line(240, 275, 425, 275, "#94a3b8", 2.5, arrow="arrG"))
    b.append(line(890, 275, 1075, 275, "#94a3b8", 2.5, arrow="arrG"))

    # store
    b.append(card(50, 430, W - 100, 300, "url(#gStore)", STORE_STROKE, rx=20, sw=2.5))
    b.append(text(78, 470, "LONG-TERM  ·  shared across every conversation (the store)",
                  size=15, weight=800, fill="#4f46e5", spacing="0.5"))
    b.append(icon_db(140, 600, 56, 70, "#c7d2fe", "#4f46e5"))
    b.append(node(280, 520, 520, 170,
                  [("STORE", 24, 800, "#3730a3"),
                   ("namespace = ( \"sara\", \"memories\" )", 16, 700, "#4338ca"),
                   ("• The user's name is Sara", 15, 500, INK),
                   ("• The user is allergic to peanuts", 15, 500, INK)],
                  "#eef2ff", "#6366f1"))
    b.append(node(840, 520, 540, 170,
                  [("A brand new thread starts EMPTY,", 16, 700, "#9a3412"),
                   ("but immediately sees these shared", 15, 500, INK),
                   ("facts. That is cross-thread memory.", 15, 500, INK)],
                  "#fff7ed", "#f97316"))
    b.append(line(240, 350, 320, 518, "#4f46e5", 3, arrow="arr"))
    b.append(line(890, 350, 760, 518, "#4f46e5", 3, arrow="arr"))
    b.append(text(150, 400, "put / search", size=13, weight=700, fill="#4f46e5"))
    return doc(W, H, "\n".join(b), defs_extra=DEFS)


def diagram_semantic():
    W, H = 1500, 640
    b = []
    b.append(text(60, 62, "Semantic search: finding memories by meaning", size=32, weight=800, fill=INK))
    b.append(text(60, 100, "Text becomes a list of numbers (an embedding). Similar meanings sit close together, so the nearest memories win.",
                  size=16, weight=500, fill=MUTED))

    b.append(text(70, 165, "QUERY  (at search time)", size=13, weight=800, fill="#16a34a", spacing="0.5"))
    b.append(node(70, 180, 250, 96, [("Query", 18, 800, INK), ("“what do I like to eat?”", 14, 500, INK)],
                  "#dcfce7", "#22c55e"))
    b.append(node(370, 180, 230, 96, [("Embedding", 18, 800, "#6d28d9"), ("model", 15, 600, "#6d28d9")],
                  "#ede9fe", "#8b5cf6"))
    b.append(node(650, 180, 250, 96, [("query vector", 17, 800, "#92400e"),
                  ("[0.12, -0.40, ...]", 14, 600, INK), ("1536 numbers", 12, 500, MUTED)],
                  DRW_FILL, DRW_STROKE))

    b.append(text(70, 335, "MEMORIES  (at save time)", size=13, weight=800, fill="#16a34a", spacing="0.5"))
    b.append(node(70, 350, 250, 96, [("Stored memory", 17, 800, INK), ("“I love Italian food”", 14, 500, INK)],
                  "#dcfce7", "#22c55e"))
    b.append(node(370, 350, 230, 96, [("Embedding", 18, 800, "#6d28d9"), ("same model", 14, 600, "#6d28d9")],
                  "#ede9fe", "#8b5cf6"))
    b.append(node(650, 350, 250, 96, [("memory vector", 17, 800, "#92400e"),
                  ("[0.11, -0.39, ...]", 14, 600, INK)], DRW_FILL, DRW_STROKE))

    b.append(node(980, 230, 180, 170, [("compare", 18, 800, "#b91c1c"),
                  ("cosine", 14, 600, INK), ("similarity", 14, 600, INK),
                  ("(distance on the", 12, 500, MUTED), ("meaning map)", 12, 500, MUTED)],
                  "#fee2e2", "#ef4444"))
    b.append(node(1190, 250, 260, 130, [("Nearest first", 17, 800, "#3730a3"),
                  ("1. Italian food  0.89", 14, 600, INK),
                  ("2. Thai curry   0.81", 14, 600, INK),
                  ("3. cycling       0.42", 14, 500, MUTED)],
                  "#eef2ff", "#6366f1"))

    b.append(line(320, 228, 366, 228, "#94a3b8", 2.5, arrow="arrG"))
    b.append(line(600, 228, 646, 228, "#94a3b8", 2.5, arrow="arrG"))
    b.append(line(320, 398, 366, 398, "#94a3b8", 2.5, arrow="arrG"))
    b.append(line(600, 398, 646, 398, "#94a3b8", 2.5, arrow="arrG"))
    b.append(line(900, 228, 976, 280, "#ef4444", 3, arrow="arr"))
    b.append(line(900, 398, 976, 350, "#ef4444", 3, arrow="arr"))
    b.append(line(1160, 315, 1186, 315, "#4f46e5", 3, arrow="arr"))
    return doc(W, H, "\n".join(b), defs_extra=DEFS)


def diagram_chatbot():
    W, H = 1500, 770
    b = []
    b.append(text(60, 62, "A chatbot that remembers you, the right way", size=32, weight=800, fill=INK))
    b.append(text(60, 100, "Read memories first, answer the user, then reflect and save new facts after the reply.",
                  size=16, weight=500, fill=MUTED))

    b.append(card(50, 140, W - 100, 250, "#fafafa", "#cbd5e1", rx=20, sw=2, shadow=None))
    b.append(text(78, 178, "THE GRAPH  ·  one turn runs left to right", size=15, weight=800, fill="#64748b"))
    b.append(node(86, 232, 120, 106, [("START", 18, 800, "#166534")], "#dcfce7", "#22c55e", rx=53))
    b.append(node(258, 212, 320, 146, [("call_model", 20, 800, "#6d28d9"),
                  ("1. read the user's memories", 14, 500, INK), ("2. answer using them", 14, 500, INK)],
                  "#ede9fe", "#8b5cf6"))
    b.append(node(636, 212, 320, 146, [("reflect", 20, 800, "#6d28d9"),
                  ("3. after the reply, pull out", 14, 500, INK), ("new facts and save them", 14, 500, INK)],
                  "#ede9fe", "#8b5cf6"))
    b.append(node(1006, 232, 120, 106, [("END", 18, 800, "#166534")], "#dcfce7", "#22c55e", rx=53))
    b.append(line(206, 285, 252, 285, "#475569", 3, arrow="arr"))
    b.append(line(578, 285, 630, 285, "#475569", 3, arrow="arr"))
    b.append(line(956, 285, 1002, 285, "#475569", 3, arrow="arr"))

    b.append(node(90, 470, 430, 152, [("CHECKPOINTER", 19, 800, "#92400e"),
                  ("short-term memory", 15, 500, INK), ("one transcript per thread_id", 14, 600, "#b45309")],
                  DRW_FILL, DRW_STROKE))
    b.append(node(640, 470, 480, 152, [("STORE", 20, 800, "#3730a3"),
                  ("long-term memory, shared by all threads", 15, 500, INK),
                  ("namespace = ( user_id, \"memories\" )", 14, 700, "#4338ca")],
                  "url(#gStore)", "#6366f1"))
    # call_model reads from the store
    b.append(line(400, 360, 770, 466, "#16a34a", 3, dash="2 7", arrow="arr"))
    b.append(text(430, 430, "asearch( )  READ facts", size=13, weight=700, fill="#16a34a"))
    # reflect writes to the store, after the answer
    b.append(line(820, 360, 900, 466, "#2563eb", 3, dash="2 7", arrow="arr"))
    b.append(text(845, 430, "aput( )  SAVE facts", size=13, weight=700, fill="#2563eb"))
    # call_model appends the reply to the checkpointer
    b.append(line(360, 360, 330, 466, "#b45309", 3, dash="2 7", arrow="arrG"))
    b.append(text(150, 430, "append reply", size=13, weight=700, fill="#b45309"))
    return doc(W, H, "\n".join(b), defs_extra=DEFS)


def diagram_runtime():
    W, H = 1500, 740
    b = []
    b.append(text(60, 60, "What is Runtime? The toolbox LangGraph hands to every node",
                  size=31, weight=800, fill=INK))
    b.append(text(60, 98, "You never build it. LangGraph creates it for each call and passes it into your node.",
                  size=16, weight=500, fill=MUTED))

    # left: your node with the official signature
    b.append(card(70, 180, 470, 360, "#ede9fe", "#8b5cf6", rx=18, sw=2))
    b.append(text(100, 224, "YOUR NODE", size=16, weight=800, fill="#6d28d9", spacing="1"))
    code_lines = ["async def call_model(", "        state: MessagesState,",
                  "        runtime: Runtime[Context],", "):", "    ...   # your code"]
    yy = 270
    for ln in code_lines:
        b.append(text(100, yy, ln, size=20, weight=600, fill=INK))
        yy += 34
    b.append(text(100, yy + 18, "Just ask for a 'runtime' parameter,", size=15, weight=500, fill=MUTED))
    b.append(text(100, yy + 40, "typed Runtime[Context]. That's it.", size=15, weight=500, fill=MUTED))

    # arrow
    b.append(line(548, 360, 636, 360, "#4f46e5", 4, arrow="arr"))
    b.append(text(592, 338, "injects", size=15, weight=800, fill="#4f46e5", anchor="middle"))

    # right: the runtime object and what's inside it
    b.append(card(650, 168, 790, 432, "url(#gStore)", "#6366f1", rx=20, sw=2.5))
    b.append(text(684, 212, "runtime", size=26, weight=800, fill="#3730a3"))
    b.append(text(684, 238, "the object your node receives", size=14, weight=500, fill="#6366f1"))

    b.append(node(688, 268, 714, 138, [
        ("runtime.store", 22, 800, "#1e3a8a"),
        ("the long-term memory STORE", 16, 600, INK),
        ("asearch( ) to read facts · aput( ) to save them", 14, 500, MUTED)],
        "#dbeafe", "#3b82f6"))
    b.append(node(688, 430, 714, 138, [
        ("runtime.context", 22, 800, "#166534"),
        ("the data you passed in for THIS call", 16, 600, INK),
        ("context.user_id = which person you are serving", 14, 500, MUTED)],
        "#dcfce7", "#22c55e"))

    b.append(text(W/2, 690, "So a node uses runtime.store to reach long-term memory, and runtime.context.user_id to know whose memory to use.",
                  size=17, weight=600, fill="#374151", anchor="middle"))
    return doc(W, H, "\n".join(b), defs_extra=DEFS)


def render(name, svg, scale=2):
    svg_path = os.path.join(OUT, name + ".svg")
    png_path = os.path.join(OUT, name + ".png")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)
    subprocess.run(["rsvg-convert", "-z", str(scale), "-o", png_path, svg_path], check=True)
    print("rendered", png_path)


if __name__ == "__main__":
    render("05_memory_room_plain", diagram_plain())
    render("06_memory_room_technical", diagram_technical())
    render("07_architecture_overview", diagram_arch())
    render("00_short_vs_long", diagram_shortlong())
    render("03_semantic_search", diagram_semantic())
    render("04_chatbot_graph", diagram_chatbot())
