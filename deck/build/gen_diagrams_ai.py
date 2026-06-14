"""Generate CLEAR, LABELED AI illustration diagrams of the drawer/memory concept.
Flat infographic style (not cinematic), made to actually explain the idea visually."""
import aiimg

# Override the cinematic house style with a clean, educational illustration style.
aiimg.STYLE = (
    " — Clean flat vector infographic illustration for a teaching slide, friendly and simple, "
    "bold rounded shapes with thick outlines, soft emerald-green and teal with warm amber accents "
    "on a light off-white background, generous spacing, clear and uncluttered, NOT photorealistic, "
    "no 3D render. Use only a few short, correctly spelled English labels. Easy for a beginner to read."
)
from aiimg import gen

IMAGES = {
 "concept_cabinet":
   "A single tall filing cabinet that represents one person's memory store, with four open drawers "
   "stacked vertically, each drawer with a small label tab reading a topic like About, Food, Orders, "
   "Notes, and a couple of little note cards visible inside each drawer. A clean labeled diagram that "
   "explains how one user's memories are organized into drawers.",
 "concept_users":
   "Three separate filing cabinets standing side by side, each cabinet topped with a different person's "
   "name label, showing clearly that every user gets their own private cabinet of memories kept separate "
   "from the others. Simple labeled comparison diagram.",
 "concept_save":
   "A simple left-to-right diagram: on the left a person with a chat speech bubble, a curved arrow "
   "carrying one small glowing note card from the bubble into a single open drawer of a filing cabinet "
   "on the right. A short label like SAVE near the arrow. Explains how a fact gets filed away.",
 "concept_recall":
   "A simple left-to-right diagram: on the left a chat speech bubble asking a question, a curved arrow "
   "reaching into an open drawer of a filing cabinet and pulling one note card back out toward the "
   "speech bubble. A short label like RECALL or SEARCH near the arrow. Explains retrieving a memory.",
 "concept_persist":
   "A diagram with two separate small chat windows at the top, one labeled Monday and one labeled Friday, "
   "and arrows from both of them pointing down to the SAME single filing cabinet at the bottom. Explains "
   "that long-term memory persists and is shared across different conversations.",
 "concept_short_long":
   "A clean split comparison diagram. Left half: a small sticky notepad inside a single chat window, "
   "labeled SHORT-TERM. Right half: a large filing cabinet with drawers, labeled LONG-TERM. A simple "
   "side by side comparison of the two kinds of memory.",
}

for name, prompt in IMAGES.items():
    print("=> generating", name)
    gen(prompt, name, "1536x1024")
    print("   done", name)
print("ALL DIAGRAM ILLUSTRATIONS DONE")
