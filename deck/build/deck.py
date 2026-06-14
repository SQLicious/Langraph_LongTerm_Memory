"""Full deck: Long-term Memory in LangGraph (LangChain-emerald cinematic).
Concept-first, low-code. Renders PNG slides; assemble.py embeds the video."""
import os, math
import engine as E
from engine import *

TOPIC="Long-term Memory"
AI="assets/ai"; ER="assets/eraser"

# ============================ diagram builders ======================================
def _panel(x,y,w,h,stroke=BORDER1):
    return f'<g filter="url(#ds)">'+rrect(x,y,w,h,16,fill="url(#cardg)",stroke=stroke,sw=1.5)+'</g>'

def diag_compare(left, right):
    pw=510; gap=60; x0=(W-(2*pw+gap))/2; y=196; h=350; b=[]
    for col,(title,acc,bullets) in zip((x0,x0+pw+gap),(left,right)):
        b.append(_panel(col,y,pw,h,BORDER1))
        b.append(f'<rect x="{col}" y="{y}" width="{pw}" height="6" rx="3" fill="{acc}"/>')
        b.append(txt(col+28,y+50,title,26,WHITE,FAM_DISPLAY,400)); yy=y+98
        for bl in bullets:
            b.append(f'<circle cx="{col+34}" cy="{yy-5}" r="4" fill="{acc}"/>')
            for ln in wrap(bl,F_REG,18,pw-92): b.append(txt(col+50,yy,ln,18,CAP,FAM_BODY,400)); yy+=23
            yy+=14
    b.append(txt(W/2,y+h/2+6,"VS",30,CREAM,FAM_DISPLAY,400,"middle",filt="hglowG"))
    return "\n".join(b)

def diag_flow(steps, y=250, ch=158):   # steps=[(title,sub,glyph,color)]
    n=len(steps); cw=250; gap=(W-160-cw*n)/(n-1); x0=80; b=[]
    for i,(t,s,gl,c) in enumerate(steps):
        x=x0+i*(cw+gap)
        b.append(_panel(x,y,cw,ch,c))
        b.append(f'<rect x="{x}" y="{y}" width="{cw}" height="6" rx="3" fill="{c}"/>')
        b.append(GLYPH[gl](x+cw/2,y+56,0.66,c))
        b.append(txt(x+cw/2,y+ch-42,t,20,WHITE,FAM_BODY,700,"middle"))
        for j,ln in enumerate(wrap(s,F_REG,14,cw-28)): b.append(txt(x+cw/2,y+ch-22+j*16,ln,14,CAP,FAM_BODY,400,"middle"))
        if i<n-1: b.append(arrow(x+cw+6,y+ch/2,x+cw+gap-6,GOLD))
    return "\n".join(b)

def diag_nested(panel_label, groups):
    cx0,cy0,cw,chh=110,180,W-220,400; b=[rrect(cx0,cy0,cw,chh,18,fill=SURF1,stroke=BLUE,sw=2)]
    b.append(txt(cx0+24,cy0+36,panel_label,16,SKYBLUE,FAM_BODY,700,spacing=3))
    n=len(groups); gw=(cw-80-(n-1)*30)/n
    for j,(name,kids) in enumerate(groups):
        gx=cx0+40+j*(gw+30)
        b.append(_panel(gx,cy0+66,gw,chh-104,BORDER2))
        b.append(txt(gx+gw/2,cy0+100,name,17,WHITE,FAM_BODY,700,"middle"))
        for k,kid in enumerate(kids):
            ky=cy0+126+k*58
            b.append(rrect(gx+18,ky,gw-36,46,8,fill=SURF3,stroke=GOLD,sw=1.3))
            b.append(txt(gx+gw/2,ky+29,kid,15,CREAM,FAM_BODY,600,"middle"))
    return "\n".join(b)

def diag_grid(items, cols=3, ch=128, y0=196):
    cw=(W-200-(cols-1)*24)/cols; x0=100; b=[]
    for i,(t,s,c) in enumerate(items):
        r,col=divmod(i,cols); x=x0+col*(cw+24); y=y0+r*(ch+20)
        b.append(_panel(x,y,cw,ch,BORDER1))
        b.append(f'<rect x="{x}" y="{y}" width="6" height="{ch}" rx="3" fill="{c}"/>')
        b.append(txt(x+28,y+42,t,19,WHITE,FAM_BODY,700)); yy=y+70
        for ln in wrap(s,F_REG,15,cw-52): b.append(txt(x+28,yy,ln,15,CAP,FAM_BODY,400)); yy+=20
    return "\n".join(b)

def diag_stats(triples):
    cw=360; gap=28; x0=(W-(3*cw+2*gap))/2; y=320; b=[]
    for i,(num,label,c) in enumerate(triples):
        x=x0+i*(cw+gap)
        b.append(txt(x+cw/2,y,num,90,c,FAM_DISPLAY,400,"middle",filt="hglowG"))
        for j,ln in enumerate(wrap(label,F_REG,18,cw-10)): b.append(txt(x+cw/2,y+48+j*25,ln,18,CAP,FAM_BODY,500,"middle"))
    return "\n".join(b)

def store_anatomy():
    cards=[("NAMESPACE","which cabinet & drawer","box",BLUE,'( "sara", "food" )'),
           ("KEY","the note's unique tab","lock",GOLD,'"k3"'),
           ("VALUE","the note's content","bulb",GREEN,'{ allergic: peanuts }')]
    n=3; cw=330; gap=(W-160-cw*n)/(n-1); x0=80; y=224; ch=200; b=[]
    for i,(t,s,gl,c,ex) in enumerate(cards):
        x=x0+i*(cw+gap); b.append(_panel(x,y,cw,ch,c))
        b.append(f'<rect x="{x}" y="{y}" width="{cw}" height="6" rx="3" fill="{c}"/>')
        b.append(GLYPH[gl](x+cw/2,y+56,0.76,c))
        b.append(txt(x+cw/2,y+116,t,24,WHITE,FAM_DISPLAY,400,"middle",1))
        b.append(txt(x+cw/2,y+142,s,15,CAP,FAM_BODY,400,"middle"))
        b.append(rrect(x+24,y+156,cw-48,30,8,fill=SURF1,stroke=LINE,sw=1))
        b.append(txt(x+cw/2,y+176,ex,15,SKYBLUE,FAM_MONO,500,"middle"))
        if i<n-1: b.append(arrow(x+cw+8,y+ch/2,x+cw+gap-8,GOLD))
    return "\n".join(b)

def diag_prefix():
    b=[]; x=180; y=210
    b.append(rrect(x,y,360,300,16,fill=SURF1,stroke=BLUE,sw=2))
    b.append(txt(x+24,y+38,'namespace tree',15,SKYBLUE,FAM_BODY,700,spacing=2))
    b.append(rrect(x+30,y+64,300,52,10,fill=SURF2,stroke=GOLD,sw=1.6))
    b.append(txt(x+180,y+95,'"alice"',20,WHITE,FAM_MONO,500,"middle"))
    for k,lbl in enumerate(['"alice" / "memories"','"alice" / "preferences"']):
        ky=y+140+k*70
        b.append(rrect(x+60,ky,270,52,8,fill=SURF3,stroke=GREEN,sw=1.4))
        b.append(txt(x+195,ky+31,lbl,15,CREAM,FAM_MONO,500,"middle"))
        b.append(line(x+45,y+116,x+60,ky+26,LINE,2))
    sx=640
    b.append(_panel(sx,y+30,500,120,BORDER1))
    b.append(txt(sx+28,y+72,'search( ("alice",) )',24,WHITE,FAM_MONO,500))
    b.append(txt(sx+28,y+108,"matches the PREFIX, so it returns",17,CAP,FAM_BODY,400))
    b.append(txt(sx+28,y+132,"BOTH drawers, not just one.",17,CAP,FAM_BODY,400))
    b.append(rrect(sx,y+190,500,110,14,fill="url(#cardg)",stroke=GOLD,sw=1.6))
    b.append(GLYPH["warning"](sx+50,y+245,0.6,GOLD))
    for j,ln in enumerate(["To get one exact drawer, pass the FULL","namespace, or filter on item.namespace."]):
        b.append(txt(sx+96,y+232+j*26,ln,17,CREAM,FAM_BODY,500))
    return "\n".join(b)

def diag_item():
    fields=[("value","your dictionary, the memory content",GREEN),
            ("key","the unique id you gave it",GOLD),
            ("namespace","the cabinet + drawer it lives in",BLUE),
            ("created_at","when it was first saved (set for you)",SKYBLUE),
            ("updated_at","when it last changed (set for you)",SKYBLUE)]
    x=200; y=200; rh=72; w=880; b=[_panel(x-20,y-16,w+40,len(fields)*rh+36,BORDER1)]
    for i,(f,d,c) in enumerate(fields):
        yy=y+i*rh
        b.append(rrect(x,yy,210,52,9,fill=SURF2,stroke=c,sw=1.5))
        b.append(txt(x+105,yy+33,f,19,WHITE,FAM_MONO,500,"middle"))
        b.append(txt(x+245,yy+33,d,18,CAP,FAM_BODY,400))
    return "\n".join(b)

def diag_sql():
    rows=[("namespace","TEXT[]","the cabinet + drawer",BLUE),
          ("key","TEXT","the note's tab  (PRIMARY KEY)",GOLD),
          ("value","JSONB","the content, stored as JSON",GREEN),
          ("created_at","TIMESTAMPTZ","set on first write",SKYBLUE),
          ("updated_at","TIMESTAMPTZ","bumped on every write",SKYBLUE)]
    x=170; y=200; rh=62; w=940; b=[_panel(x-20,y-44,w+40,len(rows)*rh+86,BORDER1)]
    b.append(txt(x,y-8,"TABLE  store_items",20,WHITE,FAM_MONO,500))
    for i,(col,typ,desc,c) in enumerate(rows):
        yy=y+24+i*rh
        b.append(f'<rect x="{x}" y="{yy}" width="6" height="44" rx="3" fill="{c}"/>')
        b.append(txt(x+22,yy+30,col,18,WHITE,FAM_MONO,500))
        b.append(txt(x+230,yy+30,typ,16,GOLD,FAM_MONO,500))
        b.append(txt(x+470,yy+30,desc,16,CAP,FAM_BODY,400))
    return "\n".join(b)

def image_slide(kicker, title, img_path, caption="", page_no=None, maxh=420):
    from PIL import Image
    iw,ih=Image.open(img_path).size
    sc=min((W-220)/iw, maxh/ih); dw,dh=iw*sc, ih*sc
    x=(W-dw)/2; y=176+(maxh-dh)/2
    cx=110; b=[f'<rect x="{cx}" y="78" width="26" height="3" fill="{GOLD}"/>',
               txt(cx+36,86,kicker.upper(),16,GOLD,FAM_BODY,700,spacing=3),
               txt(cx,132,title,40,WHITE,FAM_DISPLAY,400,spacing=0.5),
               f'<g filter="url(#ds)">'+rrect(x-18,y-18,dw+36,dh+36,16,fill=SURF1,stroke=BORDER1,sw=1.4)+'</g>',
               f'<image x="{x}" y="{y}" width="{dw}" height="{dh}" href="{data_uri(img_path)}" preserveAspectRatio="xMidYMid meet"/>']
    if caption:
        for i,ln in enumerate(wrap(caption,F_REG,19,W-220)): b.append(txt(W/2,y+dh+44+i*26,ln,19,CAP,FAM_BODY,500,"middle"))
    return page("\n".join(b),topic=TOPIC,page_no=page_no)

def image_forward(kicker, title_lines, img_path, points, page_no=None, accent=BLUE):
    """Image shown LARGE and fully visible on the right; short text on the left."""
    from PIL import Image
    iw,ih=Image.open(img_path).size
    px,py,pw,ph=624,150,584,470
    sc=min(pw/iw, ph/ih); dw,dh=iw*sc, ih*sc
    ix=px+(pw-dw)/2; iy=py+(ph-dh)/2
    lx=84; b=[f'<rect x="{lx}" y="158" width="26" height="3" fill="{GOLD}"/>',
              txt(lx+36,166,kicker.upper(),16,GOLD,FAM_BODY,700,spacing=3)]
    y=224
    for ln in title_lines: b.append(txt(lx,y,ln,50,WHITE,FAM_DISPLAY,400,spacing=0.5)); y+=54
    y+=24
    for pt in points:
        b.append(f'<circle cx="{lx+8}" cy="{y-6}" r="4.5" fill="{accent}"/>')
        for wl in wrap(pt,F_REG,21,470): b.append(txt(lx+30,y,wl,21,CAP,FAM_BODY,400)); y+=28
        y+=14
    b.append(f'<g filter="url(#ds)">'+rrect(ix-14,iy-14,dw+28,dh+28,16,fill=SURF1,stroke=BORDER1,sw=1.4)+'</g>')
    b.append(f'<image x="{ix}" y="{iy}" width="{dw}" height="{dh}" href="{data_uri(img_path)}" preserveAspectRatio="xMidYMid meet"/>')
    return page("\n".join(b),topic=TOPIC,page_no=page_no)

def seq_slide(img, idx, big, sub, page_no=None):
    return image_forward(f"how memory is stored · step {idx} of 5", big, f"{AI}/{img}.png",
                         [sub], page_no=page_no, accent=GREEN)

# ============================ the deck ==============================================
S = [
 ("01_title", lambda p: title_slide(["LONG-TERM","MEMORY"],
     "LangGraph Stores, explained for builders, not just coders","DATASENSE · LANGGRAPH",topic=TOPIC,page_no=p)),
 ("02_watch", lambda p: image_forward("watch this first · 60 seconds",["See it before","you read it."],
     f"{AI}/hero_under.png",["This is long-term memory in action.","Press play in Present mode.","Then we go concept by concept."],page_no=p)),
 ("02c_meet", lambda p: image_forward("meet your assistant",["An assistant","that remembers you."],
     f"{AI}/story_intro.png",["You chat. It quietly keeps the facts worth remembering.","Next time, it already knows you."],page_no=p,accent=GREEN)),
 ("03_hook", lambda p: statement(["A model remembers","*nothing between messages."],
     "It answers, then forgets. Everything we call 'memory' is something we store and hand back.",accent=GOLD,page_no=p)),
 ("03_problem", lambda p: image_forward("the problem",["Start a new chat,","a stranger again."],
     f"{AI}/hero_problem.png",["Short-term memory dies with the thread.","We need something that outlives it."],page_no=p)),
 ("04_agenda", lambda p: diagram_slide("the plan","What this hour covers",
     diag_grid([("The big idea","store vs checkpointer, and why it matters.",BLUE),
                ("Anatomy","namespace, key, value, the three real words.",GOLD),
                ("Searching","prefix matching, the limit trap, ordering, paging.",GREEN),
                ("Search by meaning","embeddings and semantic recall.",BLUE),
                ("In a chatbot","cross-thread memory, live.",GOLD),
                ("Under the hood","backends, the contract, recommendations.",GREEN)],cols=3),
     "Light on code, heavy on the ideas and the traps.",topic=TOPIC,page_no=p)),
 ("04b_shortlong", lambda p: image_forward("two kinds of memory",["A notepad,","and a cabinet."],
     f"{AI}/concept_short_vs_long2.png",["Short-term: a notepad for one chat.","Long-term: a cabinet shared across every chat."],page_no=p,accent=GOLD)),
 ("05_compare", lambda p: diagram_slide("the two memories","Short-term vs long-term",
     diag_compare(("SHORT-TERM",GOLD,["Lives inside ONE conversation (a thread).","Handled by the checkpointer.","The running transcript of this chat.","Gone when you open a fresh thread."]),
                  ("LONG-TERM",BLUE,["Shared across EVERY conversation.","Handled by the store.","Durable facts: name, preferences, allergies.","This is what LangGraph Stores give you."])),
     "You already taught short-term. This deck lives on the right.",topic=TOPIC,page_no=p)),

 ("06_div1", lambda p: divider("PART ONE",["The big idea"],"One shared store, and the journey a memory takes into it.",topic=TOPIC,page_no=p)),
 ("07_arch", lambda p: diagram_slide("end to end","From chat to database",
     diag_flow([("You chat","in a thread","cloud",GOLD),("Keep a fact","worth remembering","bulb",GREEN),
                ("Store it","put into a drawer","box",BLUE),("Recall it","search any time","server",GOLD)]),
     "Short-term lives in the thread; long-term falls into the store and stays.",topic=TOPIC,page_no=p)),
 ("08_vault", lambda p: image_forward("long-term memory",["Not a notepad.","A real archive."],
     f"{AI}/hero_vault.png",["A durable, searchable database on disk.","Any future conversation can open it."],page_no=p)),
 ("08b_cross", lambda p: image_slide("memory across conversations","Saved once, reused everywhere",
     f"{AI}/concept_crossconv.png","A fact saved in one chat is written to the store, then recalled in every other conversation.",page_no=p,maxh=430)),
 ("08c_write", lambda p: image_slide("the write path","How a memory is stored",
     f"{AI}/concept_write_path.png","You say something, the assistant keeps the durable fact, and files it into the right drawer.",page_no=p,maxh=400)),
 ("08d_read", lambda p: image_slide("the read path","How a memory is recalled",
     f"{AI}/concept_read_path.png","A new question searches the drawers, the matching note comes back, and the answer uses it.",page_no=p,maxh=400)),
 ("09_ill_cab", lambda p: image_forward("the store, visually",["A cabinet","of drawers."],
     f"{AI}/story_store.png",["Each drawer is a topic of the user's memory.","Each note inside is one fact."],page_no=p)),
 ("10_ill_save", lambda p: image_forward("storing a memory",["A fact gets","filed away."],
     f"{AI}/story_save.png",["You say something worth keeping.","It is saved into the right drawer."],page_no=p,accent=GREEN)),
 ("11_ill_recall", lambda p: image_forward("recalling a memory",["Later, it is","pulled back out."],
     f"{AI}/story_recall.png",["A new question reaches into the drawer.","The matching note comes back."],page_no=p,accent=GREEN)),
 ("12_ill_persist", lambda p: image_forward("across conversations",["It persists","across chats."],
     f"{AI}/story_persist.png",["Monday's chat and Friday's chat","both share the one cabinet."],page_no=p)),
 ("13_ill_users", lambda p: image_forward("kept separate",["One cabinet","per person."],
     f"{AI}/story_users.png",["Sara's drawers never mix with Raj's.","The namespace keeps them apart."],page_no=p)),
 ("14_nested", lambda p: diagram_slide("the mental model","One store, a cabinet per person",
     diag_nested("THE STORE  ·  one shared database",[("Sara's cabinet",["About","Food likes","Orders"]),("Raj's cabinet",["About","Food likes","Orders"])]),
     "A search in Sara's cabinet never returns Raj's notes. The namespace keeps them apart.",topic=TOPIC,page_no=p)),

 ("15_div2", lambda p: divider("PART TWO",["What a memory","is made of"],"Three words you can point at in the picture.",topic=TOPIC,page_no=p)),
 ("16_anat", lambda p: diagram_slide("anatomy","Every memory is three things",store_anatomy(),
     "namespace picks the drawer · key is the tab · value is the paper inside.",topic=TOPIC,page_no=p)),
 ("16b_struct", lambda p: image_slide("the store, in detail","Cabinet, drawers, notes",
     f"{AI}/concept_store_structure.png","The store is a cabinet; each drawer is a namespace; each note is a key and a value.",page_no=p,maxh=420)),
 ("16c_model", lambda p: image_slide("the data model","One store, a namespace per user",
     f"{ER}/store_data_model.png","Inside the store, each user has their own namespace holding key and value items.",page_no=p,maxh=400)),
 ("17_ns", lambda p: diagram_slide("namespace","A tuple that names the location",
     diag_flow([("First item","the user / cabinet","server",BLUE),("Second item","the section / drawer","box",GOLD),("Any depth","you design it","server",GREEN)]),
     '("sara","memories") · ("sara","preferences") · ("team","project","decisions"). Start with the user id.',topic=TOPIC,page_no=p)),
 ("18_ops", lambda p: diagram_slide("the verbs","Four operations, one store",
     diag_grid([("put(ns, key, value)","Save a memory. Same key overwrites it.",BLUE),
                ("get(ns, key)","Fetch one memory straight by its id.",GOLD),
                ("search(ns, ...)","List or rank the memories in a drawer.",GREEN),
                ("delete(ns, key)","Remove one memory for good.",RED)],cols=2,ch=120),
     "These four cover almost everything you will ever do with a store.",topic=TOPIC,page_no=p)),
 ("19_append", lambda p: diagram_slide("growing memory","Append, do not overwrite",
     diag_compare(("ONE NOTE PER FACT",BLUE,["A fresh key (uuid) for each new fact.","The drawer simply grows.","Delete or update each one on its own.","The recommended default."]),
                  ("ONE GROWING LIST",GOLD,["Reuse one fixed key.","Read, append to the list, write it back.","Good when you want the whole profile.","Watch out for concurrent writers."])),
     "The trap: the SAME key overwrites. To add, use a new key (or read-modify-write).",topic=TOPIC,page_no=p)),
 ("20_item", lambda p: diagram_slide("what you get back","The Item object",diag_item(),
     "search() and get() return Items. created_at and updated_at are added by the store for you.",topic=TOPIC,page_no=p)),

 ("21_div3", lambda p: divider("PART THREE",["Finding memories","(and the traps)"],"search() is friendly. It is also full of sharp edges.",topic=TOPIC,page_no=p)),
 ("22_prefix", lambda p: diagram_slide("the big surprise","Search matches a PREFIX",diag_prefix(),
     'Searching ("alice",) returns every drawer beneath alice. Powerful, and a classic gotcha.',topic=TOPIC,page_no=p)),
 ("23_limit", lambda p: statement_icon(["The limit trap"],
     "Default search limit is 10. Extra results are dropped SILENTLY, no error, no warning. Set it high, or paginate.",GLYPH["warning"](W/2,300,1.2,GOLD),page_no=p)),
 ("24_order", lambda p: diagram_slide("do not rely on order","Ordering depends on the backend",
     diag_compare(("InMemoryStore",GOLD,["Returns items in INSERTION order.","Newest item is LAST in the list.","Great for learning and tests."]),
                  ("PostgresStore",BLUE,["Returns by updated_at DESCENDING.","Newest item is FIRST in the list.","Your 'latest' flips when you deploy."])),
     "Safe habit: sort on item.updated_at yourself whenever order actually matters.",topic=TOPIC,page_no=p)),
 ("25_page", lambda p: diagram_slide("walking a huge drawer","Pagination = limit + offset",
     diag_flow([("Page 1","offset 0","box",BLUE),("Page 2","offset += size","box",GOLD),("Page 3","offset += size","box",GREEN),("Stop","empty page","lock",GOLD)]),
     "Pull memories in pages; stop when a page comes back empty. Never assume one search got them all.",topic=TOPIC,page_no=p)),
 ("26_lns", lambda p: diagram_slide("discovery","list_namespaces: what drawers exist?",
     diag_grid([("Find every user","Loop over all cabinets in the store.",BLUE),
                ("prefix / suffix","Match by the start or end of the path.",GOLD),
                ("max_depth","Trim how deep the returned paths go.",GREEN)],cols=3,ch=128),
     "The pattern behind 'run a nightly job over every user's memories'.",topic=TOPIC,page_no=p)),
 ("27_filter", lambda p: diagram_slide("no AI required","filter: exact match on values",
     diag_flow([("All memories","in the drawer","box",BLUE),("filter = {kind: food}","keep matches","lock",GOLD),("Just food","the rest dropped","bulb",GREEN)]),
     "A plain exact-match filter on the value dictionary. Handy when memories carry a category or flag.",topic=TOPIC,page_no=p)),

 ("28_div4", lambda p: divider("PART FOUR",["Search by meaning"],"Humans don't remember in exact words. Neither should your search.",topic=TOPIC,page_no=p)),
 ("29_why", lambda p: statement(["“Italian cuisine” and","*“what do I like to eat?”"],
     "Different words, same meaning. Exact-text search finds nothing. Semantic search finds the memory.",accent=BLUE,page_no=p)),
 ("30_semhero", lambda p: image_forward("meaning becomes geometry",["Similar meanings","sit close together."],
     f"{AI}/hero_semantic.png",["Each memory becomes a point in space.","The nearest points to your question win."],page_no=p)),
 ("31_embed", lambda p: diagram_slide("the pipeline","How semantic search works",
     diag_flow([("Text","a memory or query","bulb",GOLD),("Embedding model","turns it to numbers","server",BLUE),("Vector","1536 numbers","box",GREEN),("Nearest","ranked by similarity","cloud",GOLD)]),
     "The query and every memory go through the same model; the closest vectors win.",topic=TOPIC,page_no=p)),
 ("32_index", lambda p: diagram_slide("turning it on","The index configuration",
     diag_grid([("embed","the embedding model that makes the vectors.",BLUE),
                ("dims","how many numbers per vector (1536).",GOLD),
                ("fields","which parts of a memory to embed.",GREEN)],cols=3,ch=132),
     "Pass an index when you create the store. No deep code, just these three settings.",topic=TOPIC,page_no=p)),
 ("33_control", lambda p: diagram_slide("precision","Control what gets embedded",
     diag_compare(("fields = [...]",BLUE,["Embed only the fields you name.","Keep chatty 'context' out of meaning.","Set once, applies to every put."]),
                  ("index = False",GOLD,["Store a memory WITHOUT embedding it.","Still retrievable by get / plain search.","Never appears in a semantic query."])),
     "Embed what carries meaning; skip system fields that would only pollute the results.",topic=TOPIC,page_no=p)),
 ("34_score", lambda p: diagram_slide("ranking","Every match comes with a score",
     diag_stats([("0.89","strong match, keep it",GREEN),("0.42","weak match, maybe ignore",GOLD),("top-k","return only the best few",BLUE)]),
     "score = how close in meaning. Threshold it to drop weak matches.",topic=TOPIC,page_no=p)),

 ("35_div5", lambda p: divider("PART FIVE",["Putting it in","a chatbot"],"Checkpointer and store, working together.",topic=TOPIC,page_no=p)),
 ("35b_runtime", lambda p: image_forward("what each node is handed",["The Runtime","toolbox."],
     f"{AI}/story_runtime.png",["Every node gets a runtime.","Inside: the store (memory) and the context (who the user is)."],page_no=p)),
 ("35c_sysarch", lambda p: image_slide("the full system","From React UI to the store",f"{ER}/system_architecture.png",
     "The app end to end: a React chat UI, a FastAPI backend, the LangGraph graph, and the store, checkpointer and model behind it.",page_no=p,maxh=380)),
 ("36_graph", lambda p: image_slide("the graph","Two nodes, two memories",f"{ER}/chatbot_graph.png",
     "write_memory saves new facts (aput); call_model reads relevant ones (asearch) and replies. The checkpointer holds the transcript.",page_no=p,maxh=388)),
 ("37_proof", lambda p: statement(["Taught in chat one.","*Recalled in chat two."],
     "Sara says 'I'm allergic to peanuts' on Monday. On Friday a brand new thread still avoids peanuts, because the fact lived in the store, not the thread.",accent=BLUE,page_no=p)),
 ("39_isolation", lambda p: diagram_slide("safety","Memory is per user",
     diag_flow([("user_id first","in the namespace","server",BLUE),("Sara's search","sees only Sara","lock",GOLD),("Raj's search","sees only Raj","lock",GREEN)]),
     "Starting the namespace with the user id gives clean, automatic separation between people.",topic=TOPIC,page_no=p)),

 ("40_div6", lambda p: divider("PART SIX",["Under the hood","(for the curious)"],"You can stop here. Or peek at how a store is actually built.",topic=TOPIC,page_no=p)),
 ("41_backends", lambda p: image_slide("same API, swap the engine","One interface, many backends",f"{ER}/store_backends.png",
     "InMemoryStore for learning; Postgres, Redis or Mongo in production. The put / get / search calls never change.",page_no=p,maxh=392)),
 ("42_contract", lambda p: diagram_slide("the contract","A store is five async methods",
     diag_grid([("aput / aget / adelete","store, fetch, remove one memory.",BLUE),
                ("asearch","return items under a prefix, optionally ranked.",GOLD),
                ("alist_namespaces","discover which drawers exist.",GREEN),
                ("sync versions","optional put / get / search for sync graphs.",SKYBLUE)],cols=2,ch=120),
     "Implement these on any database and it becomes a LangGraph store.",topic=TOPIC,page_no=p)),
 ("43_sql", lambda p: diagram_slide("namespace design","Why (namespace, key) is the primary key",diag_sql(),
     "Keying by (namespace, key) makes get O(1); an index on namespace makes prefix search fast.",topic=TOPIC,page_no=p)),
 ("44_serial", lambda p: diagram_slide("a quiet rule","Keep values JSON-friendly",
     diag_compare(("DO",GREEN,["Plain dicts, strings, numbers, lists.","Store a datetime as an ISO string.","Anything json.dumps can handle."]),
                  ("DON'T",RED,["Raw datetime / custom objects.","File handles, model instances.","A DB-backed store will fail to save."])),
     "If it doesn't survive json.dumps, it doesn't belong in a value.",topic=TOPIC,page_no=p)),

 ("45_scenarios", lambda p: diagram_slide("where it shines","Real scenarios",
     diag_grid([("Personal assistant","names, preferences, allergies, habits.",BLUE),
                ("Support agent","past tickets and resolutions per customer.",GOLD),
                ("Multi-tenant SaaS","one store, a namespace per org and user.",GREEN),
                ("Long projects","decisions and context across many sessions.",BLUE),
                ("Recommendations","what each user liked, remembered over time.",GOLD),
                ("Onboarding","what a user has and hasn't been shown yet.",GREEN)],cols=3),
     "Anywhere the assistant should still know you tomorrow.",topic=TOPIC,page_no=p)),
 ("46_edges", lambda p: diagram_slide("don't get bitten","Edge cases, in one place",
     diag_grid([("Silent limit","default 10; overflow vanishes. Set it high.",GOLD),
                ("Order flips","in-memory vs Postgres differ. Sort yourself.",BLUE),
                ("Prefix surprise","(\"alice\",) returns sub-drawers too.",GREEN),
                ("Overwrite","same key replaces. New key to append.",RED),
                ("Semantic dupes","'window seat' == 'by the window'.",GOLD),
                ("Serialization","no raw datetimes inside a value.",BLUE)],cols=3),
     "Every one of these has bitten someone in production.",topic=TOPIC,page_no=p)),
 ("47_recs", lambda p: diagram_slide("habits","Recommendations",
     diag_grid([("Namespace by user","(user_id, \"memories\") keeps people apart.",BLUE),
                ("Never trust bare search","set a generous limit or paginate.",GOLD),
                ("Sort by updated_at","order is portable only when you sort.",GREEN),
                ("Append with new keys","don't overwrite what you meant to keep.",BLUE),
                ("Embed only meaning","skip system fields with index control.",GOLD),
                ("Let an LLM dedupe","judge new vs duplicate facts before saving.",GREEN)],cols=3),
     "Six habits that prevent almost every store bug.",topic=TOPIC,page_no=p)),
 ("48_recap", lambda p: statement(["Short-term is one chat.","*Long-term is the store."],
     "One store, a cabinet per person, drawers of notes you can search by name or by meaning. That's it.",accent=BLUE,page_no=p)),
 ("49_close", lambda p: title_slide(["THANK","YOU"],"Workbook, notebooks, diagrams and this deck are in your project folder.","DATASENSE · LANGGRAPH STORES",topic=TOPIC,page_no=p)),
]

VIDEO_SLIDES={"02_watch":"assets/video/explainer_60s.mp4"}

if __name__=="__main__":
    pngs=[]
    for i,(name,fn) in enumerate(S):
        pngs.append((name, render(fn(i+1), name), False))
    contact_sheet([p for _,p,_ in pngs], os.path.join(OUT,"_deck_sheet.png"), cols=7)
    print("rendered", len(pngs), "deck slides")
