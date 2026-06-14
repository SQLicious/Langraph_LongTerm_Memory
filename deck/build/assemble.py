"""Render all slides, assemble the .pptx, embed the video on the video slide,
and produce a compressed (JPEG) variant for sharing."""
import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches

import engine as E
from engine import render, build_pptx, contact_sheet, OUT
import deck

# 1. render every slide PNG
items=[]
for i,(name,fn) in enumerate(deck.S):
    png=render(fn(i+1), name)
    items.append((name, png, False))
print("rendered", len(items), "slides")
contact_sheet([p for _,p,_ in items], os.path.join(OUT,"_deck_sheet.png"), cols=7)

FULL=os.path.join(OUT,"LongTermMemory_LangGraph.pptx")
COMP=os.path.join(OUT,"LongTermMemory_LangGraph_compressed.pptx")

# 2. full-res deck
build_pptx(items, FULL)

# 3. compressed deck (PNG -> JPEG q72)
jpg_items=[]
os.makedirs(os.path.join(OUT,"jpg"), exist_ok=True)
for name,png,_ in items:
    jp=os.path.join(OUT,"jpg",name+".jpg")
    Image.open(png).convert("RGB").save(jp,"JPEG",quality=72,optimize=True)
    jpg_items.append((name,jp,False))
build_pptx(jpg_items, COMP)

# 4. embed the explainer video full-bleed on the video slide(s), in BOTH decks
def embed_videos(pptx_path):
    prs=Presentation(pptx_path)
    for name,mp4 in deck.VIDEO_SLIDES.items():
        idx=[i for i,(n,_) in enumerate(deck.S) if n==name][0]
        poster=os.path.join(OUT, name+".png")
        prs.slides[idx].shapes.add_movie(
            mp4, 0, 0, Inches(13.333), Inches(7.5),
            poster_frame_image=poster, mime_type="video/mp4")
    prs.save(pptx_path)
    return pptx_path

embed_videos(FULL); embed_videos(COMP)
print("FULL :", FULL, round(os.path.getsize(FULL)/1e6,1),"MB")
print("COMP :", COMP, round(os.path.getsize(COMP)/1e6,1),"MB")
