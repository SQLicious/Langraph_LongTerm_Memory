"""New conceptual teaching images for long-term memory. Clean flat infographic
style, white background, clear arrows and labels. Built to open in draw.io."""
import aiimg

aiimg.STYLE = (
    " — Clean flat vector infographic diagram on a plain WHITE background, professional and "
    "easy to read, bold rounded shapes with thick clean outlines, clear bold directional arrows, "
    "soft emerald-green and teal with warm amber accents, generous spacing, simple and uncluttered. "
    "Use a few short, correctly spelled English labels. NOT photorealistic, no 3D render."
)
from aiimg import gen

IMAGES = {
 "concept_crossconv":
   "One person using a single assistant across THREE separate conversations. In the center one "
   "friendly person. Around them three labelled chat windows: Chat 1, Chat 2, Chat 3. In Chat 1 the "
   "person shares a fact written on a small note card. A bold downward arrow labelled SAVE carries "
   "that note into a central database cylinder labelled LONG-TERM MEMORY STORE at the bottom. From the "
   "store, two bold upward arrows labelled RECALL carry the same note back up into Chat 2 and Chat 3, "
   "showing the fact saved in one chat is reused in the others.",
 "concept_store_structure":
   "A long-term memory STORE drawn as a tall filing cabinet. A large bracket labels the whole cabinet "
   "STORE. Each drawer has a tab labelled as a NAMESPACE such as (sara, memories) and (raj, memories). "
   "One drawer is open showing two note cards; each card has a small tab labelled KEY and a body "
   "labelled VALUE with short example text. Clear callout lines point to the words STORE, NAMESPACE, "
   "KEY and VALUE.",
 "concept_write_path":
   "A numbered left-to-right flow titled HOW A MEMORY IS STORED. Four steps connected by arrows: "
   "1) a user chat bubble saying something, 2) a funnel labelled keep the durable fact, 3) a single "
   "note card, 4) the note card sliding into one labelled drawer of a filing cabinet. Steps numbered 1 to 4.",
 "concept_read_path":
   "A numbered left-to-right flow titled HOW A MEMORY IS RECALLED. Four steps connected by arrows: "
   "1) a user chat bubble asking a question, 2) a magnifying glass searching a filing cabinet labelled "
   "search, 3) a matching note card pulled out of a drawer, 4) the assistant replying with an answer "
   "that uses the note. Steps numbered 1 to 4.",
 "concept_short_vs_long2":
   "A split comparison infographic with a vertical divider down the middle. Left half titled "
   "SHORT-TERM with a single chat window and a small sticky notepad, caption: remembers only this "
   "conversation, erased when it ends. Right half titled LONG-TERM with a large database cylinder and "
   "filing cabinet, caption: shared across every conversation, kept for next time.",
}

for name, prompt in IMAGES.items():
    print("=> generating", name)
    gen(prompt, name, "1536x1024")
    print("   done", name)
print("ALL CONCEPT IMAGES DONE")
