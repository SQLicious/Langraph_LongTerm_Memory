"""Improved visual-storytelling images for the deck: one consistent cast (a friendly
teal robot assistant + a young woman named Sara), telling the long-term-memory story."""
import aiimg

CAST = ("Consistent characters across the whole set: a friendly small rounded teal robot assistant "
        "with big kind eyes and short antenna, and a friendly young woman with short dark hair named "
        "Sara. Keep both characters looking identical every time.")

aiimg.STYLE = (
    " — Clean modern flat vector illustration, warm and friendly storybook-meets-tech style, bold "
    "rounded shapes with thick clean outlines, soft emerald-green and teal with warm amber accents on "
    "a light cream background, simple and uncluttered, easy for a beginner. " + CAST +
    " NOT photorealistic, no 3D. Use only a few short, correctly spelled English labels."
)
from aiimg import gen

IMAGES = {
 "story_intro":
   "The friendly teal robot assistant cheerfully waving hello to Sara across a simple chat window, "
   "warm welcoming scene, lots of open space at the top for a title.",
 "story_store":
   "A clear cut-away diagram of the robot assistant's memory drawn as a tall labeled filing cabinet "
   "with several open drawers, each drawer with a tab label like About, Food, Orders, and little note "
   "cards visible inside; the robot stands beside the cabinet pointing at it.",
 "story_save":
   "A clear left-to-right three-step illustration: Sara says 'I am allergic to peanuts' in a speech "
   "bubble, the robot writes it onto a small note card, and a curved arrow files that note into the "
   "drawer labeled Food. A short label SAVE near the arrow.",
 "story_recall":
   "A clear left-to-right illustration: in a brand new chat Sara asks 'what can I eat tonight?', the "
   "robot opens the Food drawer of the filing cabinet and pulls out the peanut note card to answer "
   "her. A short label RECALL near the arrow.",
 "story_persist":
   "Two separate chat windows side by side, one with a small label Monday and one labeled Friday, both "
   "connected by downward arrows to the SAME single filing cabinet sitting between and below them, the "
   "robot standing by the cabinet. Shows the memory is shared across different conversations.",
 "story_runtime":
   "The friendly robot being handed an open toolbox with a clear label runtime on it; inside the "
   "toolbox two clearly labeled items sit side by side: a key labeled store and a name badge labeled "
   "context. Simple, clean, explains the toolbox the robot is given.",
 "story_users":
   "Three friendly identical teal robots standing in a row, each beside its own separate filing "
   "cabinet, and each cabinet topped with a different person's name label, showing every user has "
   "their own private memory cabinet kept separate.",
}

for name, prompt in IMAGES.items():
    print("=> generating", name)
    gen(prompt, name, "1536x1024")
    print("   done", name)
print("ALL STORY IMAGES DONE")
