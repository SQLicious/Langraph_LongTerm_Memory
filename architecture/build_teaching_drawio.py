"""Pack the concept images + the Eraser architecture diagrams into ONE multi-page
.drawio file, so each image opens as its own tab in the draw.io app."""
import os, base64, html
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "teaching_diagrams.drawio")

PAGES = [
    ("1. Cross-conversation memory", "concepts/concept_crossconv.png"),
    ("2. Store, drawer, namespace",  "concepts/concept_store_structure.png"),
    ("3. How a memory is stored",    "concepts/concept_write_path.png"),
    ("4. How a memory is recalled",  "concepts/concept_read_path.png"),
    ("5. Short-term vs long-term",   "concepts/concept_short_vs_long2.png"),
    ("6. System architecture",       "eraser/system_architecture.png"),
    ("7. Store data model",          "eraser/store_data_model.png"),
    ("8. Chatbot memory graph",      "eraser/memory_graph.png"),
    ("9. Store backends",            "eraser/store_backends.png"),
]


def page(title, path, idx):
    im = Image.open(path)
    w, h = im.size
    scale = min(1.0, 1200.0 / w)
    W, H = int(w * scale), int(h * scale)
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    style = ("shape=image;imageAspect=0;aspect=fixed;verticalLabelPosition=bottom;"
             f"verticalAlign=top;image=data:image/png,{b64};")
    t = html.escape(title, quote=True)
    return (
        f'  <diagram id="page{idx}" name="{t}">\n'
        f'    <mxGraphModel dx="900" dy="640" grid="0" gridSize="10" guides="1" tooltips="1" '
        f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W+80}" '
        f'pageHeight="{H+80}" math="0" shadow="0">\n'
        f'      <root>\n'
        f'        <mxCell id="0" />\n'
        f'        <mxCell id="1" parent="0" />\n'
        f'        <mxCell id="img{idx}" value="" style="{style}" vertex="1" parent="1">\n'
        f'          <mxGeometry x="40" y="40" width="{W}" height="{H}" as="geometry" />\n'
        f'        </mxCell>\n'
        f'      </root>\n'
        f'    </mxGraphModel>\n'
        f'  </diagram>'
    )


pages = [(t, os.path.join(HERE, p)) for t, p in PAGES if os.path.exists(os.path.join(HERE, p))]
body = "\n".join(page(t, p, i) for i, (t, p) in enumerate(pages))
xml = '<mxfile host="app.diagrams.net" version="24.0.0">\n' + body + "\n</mxfile>\n"
with open(OUT, "w") as f:
    f.write(xml)
print(f"wrote {OUT} with {len(pages)} pages:")
for t, _ in pages:
    print("  -", t)
