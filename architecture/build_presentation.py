"""A simple, clean presentation: one diagram per slide, in teaching order.
White background, a title at the top, the image centered below."""
import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

HERE = os.path.dirname(os.path.abspath(__file__))

SLIDES = [
    ("Short-term vs long-term memory", "concepts/concept_short_vs_long2.png"),
    ("Memory across conversations",    "concepts/concept_crossconv.png"),
    ("The store: namespace, key, value", "concepts/concept_store_structure.png"),
    ("How a memory is stored",         "concepts/concept_write_path.png"),
    ("How a memory is recalled",       "concepts/concept_read_path.png"),
    ("System architecture",            "eraser/system_architecture.png"),
    ("The store data model",           "eraser/store_data_model.png"),
    ("The chatbot graph",              "eraser/memory_graph.png"),
    ("Swappable store backends",       "eraser/store_backends.png"),
]

INK = RGBColor(0x1A, 0x2E, 0x28)
ACCENT = RGBColor(0x15, 0xA8, 0x77)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


def white_bg(slide):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = WHITE


def add_title(slide, text, size=30, color=INK, top=0.42):
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(top), Inches(12.13), Inches(0.9))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.name = "Inter"
    r.font.color.rgb = color


# ---- title slide ----
s = prs.slides.add_slide(blank)
white_bg(s)
add_title(s, "Long-Term Memory in LangGraph", size=46, top=2.7)
sub = s.shapes.add_textbox(Inches(0.6), Inches(3.8), Inches(12.13), Inches(0.8))
p = sub.text_frame.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "A visual walkthrough"
r.font.size = Pt(22)
r.font.name = "Inter"
r.font.color.rgb = ACCENT

# ---- image slides ----
BOX_W, BOX_H, TOP = 12.0, 5.55, 1.45
for title, rel in SLIDES:
    path = os.path.join(HERE, rel)
    if not os.path.exists(path):
        continue
    s = prs.slides.add_slide(blank)
    white_bg(s)
    add_title(s, title)
    iw, ih = Image.open(path).size
    aspect = iw / ih
    if aspect > BOX_W / BOX_H:
        w = BOX_W
        h = BOX_W / aspect
    else:
        h = BOX_H
        w = h * aspect
    left = (13.333 - w) / 2
    top = TOP + (BOX_H - h) / 2
    s.shapes.add_picture(path, Inches(left), Inches(top), width=Inches(w))

OUT = os.path.join(HERE, "LongTermMemory_Visual_Walkthrough.pptx")
prs.save(OUT)
print("wrote", OUT, round(os.path.getsize(OUT) / 1e6, 1), "MB,", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
