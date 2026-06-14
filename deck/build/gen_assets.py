"""Generate the cinematic photoreal AI image set for the deck (emerald grade, no text)."""
from aiimg import gen

IMAGES = {
 # the 5-image "how a memory gets stored" sequence (subject center/right, room for a caption)
 "seq1_arrive":  "A single glowing human silhouette stepping up to a softly lit terminal at the entrance of a vast emerald data archive hall, tall cabinets receding into teal darkness, volumetric light beams, cinematic wide shot",
 "seq2_speak":   "A luminous speech bubble of light rising from a person seated at a glowing terminal, the words condensing into a single bright translucent memory card hovering in emerald-teal air, shallow depth of field, cinematic",
 "seq3_extract": "A glowing translucent memory card held up and inspected by soft robotic light, one crystalline fact glowing inside it, the rest of the scene in deep emerald shadow, macro cinematic close-up",
 "seq4_file":    "A glowing memory card sliding into a single open drawer of a tall emerald archive cabinet, the drawer lit from within with warm gold light, neighboring drawers dark, dramatic side lighting, cinematic",
 "seq5_recall":  "Days later in the same emerald archive, one drawer opening and a single glowing memory card flying back out along a luminous motion trail toward a new distant terminal, dynamic cinematic shot",
 # section heroes
 "hero_problem": "A lone figure sitting at a chat terminal in near darkness, cold screen glow on their face, a faint dissolving wisp of light fading away behind their head suggesting a memory being erased, moody cinematic, deep teal-green shadows",
 "hero_semantic":"An abstract three dimensional constellation of glowing emerald points clustering together by similarity in dark teal space, a few brighter points pulled toward a central glowing query node, luminous network lines, cinematic depth",
 "hero_under":   "An exposed cross-section view of a glowing emerald database engine, layered shelves and conduits of light moving data cards between tiers, intricate futuristic machinery, cinematic technical beauty, deep green and gold",
}

for name, prompt in IMAGES.items():
    print("=> generating", name)
    gen(prompt, name, "1536x1024")
    print("   done", name)
print("ALL IMAGES DONE")
