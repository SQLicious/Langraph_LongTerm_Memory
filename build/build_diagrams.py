"""
Builds professional draw.io (.drawio) diagram files for the course.

Each diagram is authored once here as mxGraph XML, then wrapped into a .drawio
file. Labels are written as plain HTML and run through esc() so that <, >, &, and
" become valid XML entities inside the mxCell value attribute (this is exactly
what draw.io itself does when it saves a file).

Palette (the standard draw.io palette, so it looks native and clean):
    green  thread / conversation     fill #D5E8D4  stroke #82B366
    yellow checkpointer (short-term) fill #FFF2CC  stroke #D6B656
    blue   store (long-term)         fill #DAE8FC  stroke #6C8EBF
    purple graph node                fill #E1D5E7  stroke #9673A6
    orange note / callout            fill #FFE6CC  stroke #D79B00
    red    compare step              fill #F8CECC  stroke #B85450
    grey   neutral backdrop          fill #F5F5F5  stroke #999999
"""

import os

OUT = "/Users/datasense/Desktop/longterm/architecture/drawio"


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))


def wrap(name, inner):
    return (
        '<mxfile host="app.diagrams.net" version="24.0.0">\n'
        f'  <diagram id="{name}" name="{name}">\n'
        f"    {inner}\n"
        "  </diagram>\n"
        "</mxfile>\n"
    )


def model(cells, w=1169, h=826):
    return (
        f'<mxGraphModel dx="1200" dy="760" grid="0" gridSize="10" guides="1" '
        f'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
        f'pageWidth="{w}" pageHeight="{h}" math="0" shadow="0">\n'
        "  <root>\n"
        '    <mxCell id="0" />\n'
        '    <mxCell id="1" parent="0" />\n'
        f"{cells}\n"
        "  </root>\n"
        "</mxGraphModel>"
    )


def box(i, x, y, w, h, value, fill, stroke, font=13, extra=""):
    style = (
        f"rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
        f"fontSize={font};shadow=1;arcSize=8;verticalAlign=middle;align=center;{extra}"
    )
    return (
        f'    <mxCell id="{i}" value="{esc(value)}" style="{style}" vertex="1" parent="1">\n'
        f'      <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />\n'
        f"    </mxCell>"
    )


def text(i, x, y, w, h, value, font=14, bold=False, color="#333333", align="center"):
    fs = "1" if bold else "0"
    style = (
        f"text;html=1;fontSize={font};fontStyle={fs};align={align};"
        f"verticalAlign=middle;fontColor={color};"
    )
    return (
        f'    <mxCell id="{i}" value="{esc(value)}" style="{style}" vertex="1" parent="1">\n'
        f'      <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />\n'
        f"    </mxCell>"
    )


def backdrop(i, x, y, w, h, value, fill="#F5F5F5", stroke="#999999"):
    style = (
        f"rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
        f"verticalAlign=top;align=left;fontSize=14;spacingLeft=16;spacingTop=12;"
        f"arcSize=3;dashed=0;"
    )
    return (
        f'    <mxCell id="{i}" value="{esc(value)}" style="{style}" vertex="1" parent="1">\n'
        f'      <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />\n'
        f"    </mxCell>"
    )


def edge(i, src, tgt, value="", color="#555555", width=1,
         ex=None, ey=None, tx=None, ty=None, dashed=0, font=11):
    pts = ""
    if ex is not None:
        pts += f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
    if tx is not None:
        pts += f"entryX={tx};entryY={ty};entryDx=0;entryDy=0;"
    style = (
        f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;"
        f"strokeColor={color};strokeWidth={width};fontSize={font};"
        f"fontColor=#333333;labelBackgroundColor=#FFFFFF;dashed={dashed};{pts}"
    )
    return (
        f'    <mxCell id="{i}" value="{esc(value)}" style="{style}" edge="1" parent="1" '
        f'source="{src}" target="{tgt}">\n'
        '      <mxGeometry relative="1" as="geometry" />\n'
        "    </mxCell>"
    )


def legend(i_base, x, y, items):
    out = []
    cx = x
    for n, (fill, stroke, label) in enumerate(items):
        sid = f"{i_base}s{n}"
        tid = f"{i_base}t{n}"
        out.append(
            f'    <mxCell id="{sid}" value="" style="rounded=1;whiteSpace=wrap;'
            f'html=1;fillColor={fill};strokeColor={stroke};arcSize=30;" vertex="1" '
            f'parent="1"><mxGeometry x="{cx}" y="{y}" width="26" height="18" '
            f'as="geometry" /></mxCell>'
        )
        out.append(text(tid, cx + 32, y - 3, 240, 24, label, font=12, align="left"))
        cx += 30 + 9 * len(label) + 40
    return "\n".join(out)


SP = "&nbsp;"  # written literally into HTML; esc() leaves the ampersand encoded


def diagram_1():
    c = []
    c.append(text("d1title", 60, 18, 1050, 34,
                  "Short-term memory vs Long-term memory in LangGraph",
                  font=24, bold=True, color="#1A1A1A"))
    c.append(text("d1sub", 60, 56, 1050, 24,
                  "One user, two separate conversations. Each thread keeps its own private transcript; both reach into a single shared store.",
                  font=13, color="#666666"))

    c.append(backdrop("d1bandA", 60, 100, 1050, 250,
                      "<b>SHORT-TERM MEMORY</b>   private to each conversation, handled by the CHECKPOINTER"))
    c.append(box("d1t1", 110, 190, 190, 90,
                 "<b>Thread 1</b><br><span style='font-size:11px'>Monday chat<br>thread_id = conversation-1</span>",
                 "#D5E8D4", "#82B366"))
    c.append(box("d1cp1", 330, 190, 230, 90,
                 "<b>Checkpointer</b><br><span style='font-size:11px'>saves the full transcript<br>of Thread 1 only</span>",
                 "#FFF2CC", "#D6B656"))
    c.append(box("d1t2", 640, 190, 190, 90,
                 "<b>Thread 2</b><br><span style='font-size:11px'>Friday chat<br>thread_id = conversation-2</span>",
                 "#D5E8D4", "#82B366"))
    c.append(box("d1cp2", 850, 190, 230, 90,
                 "<b>Checkpointer</b><br><span style='font-size:11px'>saves the full transcript<br>of Thread 2 only</span>",
                 "#FFF2CC", "#D6B656"))

    c.append(backdrop("d1bandB", 60, 390, 1050, 200,
                      "<b>LONG-TERM MEMORY</b>   shared across every conversation, handled by the STORE",
                      fill="#F0F6FF", stroke="#6C8EBF"))
    c.append(box("d1store", 360, 445, 420, 110,
                 "<b>STORE</b><br><span style='font-size:11px'>namespace = (sara, memories)<br>&#8226; The user's name is Sara<br>&#8226; The user is allergic to peanuts</span>",
                 "#DAE8FC", "#6C8EBF", font=15))
    c.append(box("d1note", 820, 445, 260, 110,
                 "<span style='font-size:11px'>A brand new thread starts with an <b>empty</b> transcript, yet it immediately sees these shared facts. That is <b>cross-thread</b> memory.</span>",
                 "#FFE6CC", "#D79B00", font=11,
                 extra="shape=note;size=16;align=left;spacingLeft=8;"))

    c.append(edge("d1e1", "d1t1", "d1cp1", "reads / writes transcript",
                  ex=1, ey=0.5, tx=0, ty=0.5))
    c.append(edge("d1e2", "d1t2", "d1cp2", "reads / writes transcript",
                  ex=1, ey=0.5, tx=0, ty=0.5))
    c.append(edge("d1e3", "d1t1", "d1store", "put / search facts",
                  color="#2E6FAF", width=2, ex=0.5, ey=1, tx=0.25, ty=0))
    c.append(edge("d1e4", "d1t2", "d1store", "put / search facts",
                  color="#2E6FAF", width=2, ex=0.5, ey=1, tx=0.6, ty=0))

    c.append(legend("d1leg", 110, 615, [
        ("#D5E8D4", "#82B366", "Conversation / thread"),
        ("#FFF2CC", "#D6B656", "Checkpointer (short-term)"),
        ("#DAE8FC", "#6C8EBF", "Store (long-term)"),
    ]))
    return model("\n".join(c))


def diagram_2():
    c = []
    c.append(text("d2title", 60, 18, 1050, 34,
                  "Anatomy of a memory: namespace, key, value",
                  font=24, bold=True, color="#1A1A1A"))
    c.append(text("d2sub", 60, 56, 1050, 24,
                  "A store is a filing cabinet. The namespace is a drawer, the key is a folder tab, the value is the sheet of paper inside.",
                  font=13, color="#666666"))

    c.append(backdrop("d2cab", 60, 100, 640, 470,
                      "<b>STORE</b>   the filing cabinet"))
    c.append(box("d2ns1", 100, 160, 560, 180,
                 "<div style='text-align:left'><b>namespace = (alice, memories)</b>   <span style='font-size:11px;color:#666'>a drawer</span></div>",
                 "#DAE8FC", "#6C8EBF", font=13,
                 extra="verticalAlign=top;align=left;spacingLeft=12;spacingTop=8;"))
    c.append(box("d2i1", 130, 210, 500, 50,
                 "<div style='text-align:left'><b>key</b>: a1b2-c3d4   <span style='color:#888'>folder tab</span><br><b>value</b>: { food_preference: I like pizza }</div>",
                 "#FFFFFF", "#9DB8D2", font=11, extra="align=left;spacingLeft=10;"))
    c.append(box("d2i2", 130, 270, 500, 50,
                 "<div style='text-align:left'><b>key</b>: e5f6-7890   <span style='color:#888'>folder tab</span><br><b>value</b>: { name: Alice }</div>",
                 "#FFFFFF", "#9DB8D2", font=11, extra="align=left;spacingLeft=10;"))
    c.append(box("d2ns2", 100, 360, 560, 120,
                 "<div style='text-align:left'><b>namespace = (alice, preferences)</b>   <span style='font-size:11px;color:#666'>another drawer for the same user</span></div>",
                 "#DAE8FC", "#6C8EBF", font=13,
                 extra="verticalAlign=top;align=left;spacingLeft=12;spacingTop=8;"))
    c.append(box("d2i3", 130, 410, 500, 50,
                 "<div style='text-align:left'><b>key</b>: 11aa-22bb<br><b>value</b>: { theme: dark mode }</div>",
                 "#FFFFFF", "#9DB8D2", font=11, extra="align=left;spacingLeft=10;"))
    c.append(box("d2ns3", 100, 500, 560, 50,
                 "<div style='text-align:left'><b>namespace = (bob, memories)</b>   { fact: plays guitar }   <span style='font-size:11px;color:#666'>a different user, kept separate</span></div>",
                 "#E8F0FB", "#9DB8D2", font=11, extra="align=left;spacingLeft=12;"))

    c.append(box("d2item", 740, 160, 370, 290,
                 "<div style='text-align:left'><b>What search() and get() return: an Item</b><br><br>"
                 "<b>value</b>   your dictionary (the memory content)<br><br>"
                 "<b>key</b>   the unique id you gave it<br><br>"
                 "<b>namespace</b>   the drawer it lives in<br><br>"
                 "<b>created_at</b>   when it was first saved<br><br>"
                 "<b>updated_at</b>   when it was last changed<br><br>"
                 "<span style='font-size:11px;color:#888'>created_at and updated_at are added by the store for you.</span></div>",
                 "#E1D5E7", "#9673A6", font=12,
                 extra="verticalAlign=top;align=left;spacingLeft=14;spacingTop=12;"))
    c.append(box("d2call", 740, 470, 370, 90,
                 "<div style='text-align:left'><b>store.put(namespace, key, value)</b><br><span style='font-size:11px'>writes one memory. The same key again overwrites it and bumps updated_at.</span></div>",
                 "#FFE6CC", "#D79B00", font=12,
                 extra="shape=note;size=14;align=left;spacingLeft=10;verticalAlign=top;spacingTop=8;"))
    c.append(edge("d2arrow", "d2i1", "d2item", "becomes an Item",
                  color="#9673A6", width=2, ex=1, ey=0.5, tx=0, ty=0.4))
    return model("\n".join(c))


def diagram_3():
    c = []
    c.append(text("d3title", 60, 18, 1050, 34,
                  "How semantic search finds memories by meaning",
                  font=24, bold=True, color="#1A1A1A"))
    c.append(text("d3sub", 60, 56, 1050, 24,
                  "Text becomes a list of numbers (an embedding). Similar meanings get similar numbers, so the closest memories are the most relevant.",
                  font=13, color="#666666"))

    c.append(text("d3lane1", 80, 124, 260, 20, "QUERY PATH (at search time)",
                  font=11, bold=True, color="#999999", align="left"))
    c.append(box("d3q", 80, 150, 230, 70,
                 "<b>Query</b><br><span style='font-size:11px'>what does the user<br>like to eat?</span>",
                 "#D5E8D4", "#82B366"))
    c.append(box("d3qe", 380, 150, 200, 70,
                 "<b>Embedding model</b><br><span style='font-size:11px'>text-embedding-3-small</span>",
                 "#E1D5E7", "#9673A6"))
    c.append(box("d3qv", 650, 150, 230, 70,
                 "<b>query vector</b><br><span style='font-size:11px'>[0.12, -0.40, 0.07, ...]<br>1536 numbers</span>",
                 "#FFF2CC", "#D6B656"))

    c.append(text("d3lane2", 80, 274, 260, 20, "MEMORY PATH (at put time)",
                  font=11, bold=True, color="#999999", align="left"))
    c.append(box("d3m", 80, 300, 230, 70,
                 "<b>Stored memories</b><br><span style='font-size:11px'>I love Italian cuisine<br>I go cycling ...</span>",
                 "#D5E8D4", "#82B366"))
    c.append(box("d3me", 380, 300, 200, 70,
                 "<b>Embedding model</b><br><span style='font-size:11px'>same model, at put() time</span>",
                 "#E1D5E7", "#9673A6"))
    c.append(box("d3mv", 650, 300, 230, 70,
                 "<b>memory vectors</b><br><span style='font-size:11px'>[0.11, -0.39, 0.08, ...]</span>",
                 "#FFF2CC", "#D6B656"))

    c.append(box("d3cmp", 950, 225, 150, 120,
                 "<b>compare</b><br><span style='font-size:11px'>cosine similarity<br>(distance on the<br>meaning map)</span>",
                 "#F8CECC", "#B85450", font=12))
    c.append(box("d3res", 760, 440, 340, 110,
                 "<div style='text-align:left'><b>Ranked results (closest first)</b><br>"
                 "<span style='font-size:11px'>1. I love Italian cuisine   score 0.89<br>"
                 "2. Spicy Thai curry   score 0.81<br>"
                 "3. I go cycling   score 0.42 (lower, less relevant)</span></div>",
                 "#DAE8FC", "#6C8EBF", font=12,
                 extra="align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;"))

    c.append(edge("d3e1", "d3q", "d3qe", color="#555555", ex=1, ey=0.5, tx=0, ty=0.5))
    c.append(edge("d3e2", "d3qe", "d3qv", color="#555555", ex=1, ey=0.5, tx=0, ty=0.5))
    c.append(edge("d3e3", "d3m", "d3me", color="#555555", ex=1, ey=0.5, tx=0, ty=0.5))
    c.append(edge("d3e4", "d3me", "d3mv", color="#555555", ex=1, ey=0.5, tx=0, ty=0.5))
    c.append(edge("d3e5", "d3qv", "d3cmp", color="#B85450", width=2, ex=1, ey=0.5, tx=0, ty=0.25))
    c.append(edge("d3e6", "d3mv", "d3cmp", color="#B85450", width=2, ex=1, ey=0.5, tx=0, ty=0.75))
    c.append(edge("d3e7", "d3cmp", "d3res", "nearest memories",
                  color="#2E6FAF", width=2, ex=0.5, ey=1, tx=0.7, ty=0))
    return model("\n".join(c))


def diagram_4():
    c = []
    c.append(text("d4title", 60, 18, 1050, 34,
                  "A LangGraph chatbot that remembers you across conversations",
                  font=23, bold=True, color="#1A1A1A"))
    c.append(text("d4sub", 60, 54, 1050, 24,
                  "Each turn flows through two nodes. call_model reads memories and replies; reflect then saves any new facts.",
                  font=13, color="#666666"))

    c.append(backdrop("d4graph", 60, 96, 1050, 210,
                      "<b>THE GRAPH</b>   one turn of the conversation runs left to right"))
    c.append(box("d4start", 100, 170, 90, 60, "<b>START</b>", "#D5E8D4", "#82B366",
                 extra="shape=ellipse;"))
    c.append(box("d4cm", 250, 160, 230, 80,
                 "<b>call_model</b><br><span style='font-size:11px'>1. read the user's memories<br>2. answer using them</span>",
                 "#E1D5E7", "#9673A6"))
    c.append(box("d4rf", 560, 160, 230, 80,
                 "<b>reflect</b><br><span style='font-size:11px'>3. after the reply, save<br>new facts (add / update)</span>",
                 "#E1D5E7", "#9673A6"))
    c.append(box("d4end", 870, 170, 90, 60, "<b>END</b>", "#D5E8D4", "#82B366",
                 extra="shape=ellipse;"))
    c.append(edge("d4e1", "d4start", "d4cm", ex=1, ey=0.5, tx=0, ty=0.5, color="#555555", width=2))
    c.append(edge("d4e2", "d4cm", "d4rf", ex=1, ey=0.5, tx=0, ty=0.5, color="#555555", width=2))
    c.append(edge("d4e3", "d4rf", "d4end", ex=1, ey=0.5, tx=0, ty=0.5, color="#555555", width=2))

    c.append(box("d4store", 470, 360, 360, 90,
                 "<b>STORE</b>   long-term, shared by all threads<br><span style='font-size:11px'>(user_id, memories)</span>",
                 "#DAE8FC", "#6C8EBF", font=14))
    c.append(box("d4cp", 100, 360, 300, 90,
                 "<b>CHECKPOINTER</b>   short-term<br><span style='font-size:11px'>one transcript per thread_id</span>",
                 "#FFF2CC", "#D6B656", font=14))
    c.append(edge("d4e4", "d4cm", "d4store", "asearch(...) read facts",
                  color="#2E6FAF", width=2, ex=0.5, ey=1, tx=0.25, ty=0, dashed=1))
    c.append(edge("d4e5", "d4rf", "d4store", "aput(...) save facts",
                  color="#2E6FAF", width=2, ex=0.5, ey=1, tx=0.75, ty=0))
    c.append(edge("d4e6", "d4cm", "d4cp", "append reply to transcript",
                  color="#B8860B", width=2, ex=0.2, ey=1, tx=0.8, ty=0, dashed=1))

    c.append(box("d4proof", 60, 500, 1050, 90,
                 "<div style='text-align:left'><b>The proof:</b>   "
                 "In <b>conversation-1</b> the user says: my name is Sara, I am allergic to peanuts. reflect saves both facts to the store.   "
                 "Later, in a brand new <b>conversation-2</b> (same user_id, empty transcript), the user asks: what should I avoid eating? "
                 "call_model searches the store, finds the peanut fact, and answers correctly. The knowledge survived because it lived in the store, not in either thread.</div>",
                 "#FFE6CC", "#D79B00", font=12,
                 extra="align=left;verticalAlign=middle;spacingLeft=14;"))
    return model("\n".join(c))


diagrams = {
    "01_short_term_vs_long_term": diagram_1(),
    "02_anatomy_of_a_memory": diagram_2(),
    "03_semantic_search_pipeline": diagram_3(),
    "04_chatbot_memory_graph": diagram_4(),
}

os.makedirs(OUT, exist_ok=True)
for name, inner in diagrams.items():
    path = os.path.join(OUT, name + ".drawio")
    with open(path, "w", encoding="utf-8") as f:
        f.write(wrap(name, inner))
    print("wrote", path)
