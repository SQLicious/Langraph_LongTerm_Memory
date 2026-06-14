"""
Generate fancy explainer POSTERS with OpenAI's image model (gpt-image-1).

These are decorative, classroom-friendly posters (not precise diagrams; for
precise diagrams use the SVG/PNG set in notebooks/images). Run this once after
putting a real OPENAI_API_KEY in the .env file.

    cd /Users/datasense/Desktop/longterm
    .venv/bin/python build/generate_posters.py

Output: posters/poster_1.png ... poster_4.png
Cost note: gpt-image-1 charges per image. Four high-quality images is a few
cents to a couple of dollars depending on size and quality.
"""

import base64
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

KEY = os.getenv("OPENAI_API_KEY", "")
if not KEY or KEY.startswith("sk-paste"):
    raise SystemExit(
        "No real OpenAI key found. Put your key in .env (replace the placeholder) and re-run."
    )

client = OpenAI(api_key=KEY)

OUT = os.path.join(os.path.dirname(__file__), "..", "posters")
os.makedirs(OUT, exist_ok=True)

STYLE = (
    "Modern flat vector infographic poster, clean tech illustration, soft gradients, "
    "rounded shapes, indigo blue and amber and mint green palette on a light background, "
    "generous whitespace, crisp geometric icons, professional and friendly, suitable for a "
    "classroom slide. Use only a few short, correctly spelled words as labels. Not photorealistic."
)

POSTERS = [
    (
        "poster_1_hero",
        "A hero poster titled 'LONG-TERM MEMORY FOR AI AGENTS'. Center: a glowing database "
        "cylinder that opens into a tall filing cabinet with several labelled drawers sliding out, "
        "each drawer holding little note cards. A friendly robot assistant stands beside it. "
        + STYLE,
    ),
    (
        "poster_2_cabinets",
        "An explainer poster titled 'ONE CABINET PER PERSON'. Three filing cabinets side by side, "
        "each labelled with a different person's name, each cabinet has four open drawers labelled "
        "with topics, notes inside the drawers. Arrows show notes being filed away. "
        + STYLE,
    ),
    (
        "poster_3_short_vs_long",
        "A split comparison poster titled 'SHORT-TERM vs LONG-TERM'. Left half: a single chat "
        "conversation bubble with a small notepad, labelled short-term. Right half: a big shared "
        "database vault with drawers, labelled long-term, with two chat windows both connecting to it. "
        + STYLE,
    ),
    (
        "poster_4_semantic",
        "A poster titled 'SEARCH BY MEANING'. A piece of text transforming into a row of glowing dots "
        "(a vector) that travels onto a star-map of meaning where similar ideas cluster together, and "
        "a magnifying glass picks the nearest notes. "
        + STYLE,
    ),
]

SIZE = "1024x1536"   # portrait poster

for name, prompt in POSTERS:
    print("generating", name, "...")
    result = client.images.generate(
        model="gpt-image-1",
        prompt=prompt,
        size=SIZE,
        quality="high",
        n=1,
    )
    data = base64.b64decode(result.data[0].b64_json)
    path = os.path.join(OUT, name + ".png")
    with open(path, "wb") as f:
        f.write(data)
    print("  saved", path)

print("Done. Open the posters/ folder.")
