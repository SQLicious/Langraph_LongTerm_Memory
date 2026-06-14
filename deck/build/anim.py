"""SVG frames -> looping GIF (PowerPoint plays embedded GIFs in Present mode).

Build each frame as a full engine slide, then `make_gif(frames, "name", durations)`.
Embed in the deck via the slide list:  ("name", ("__GIF__", "out/anim_name.gif"))

`demo()` shows the pattern: a "self-healing" loop (one item dies, gets replaced).
"""
import os, subprocess
import engine as E
from engine import W, H, page, txt, rrect, badge, eyebrow, GLYPH, BLUE, GOLD, GREEN, RED, WHITE, CAP, SKYBLUE, CREAM, LINE, SURF1, SURF2, FAM_DISPLAY, FAM_BODY

FR=os.path.join(E.OUT,"frames"); os.makedirs(FR, exist_ok=True)

def make_gif(frame_svgs, name, durations):
    """frame_svgs: list of full SVG strings. durations: ms per frame (list)."""
    from PIL import Image
    paths=[]
    for i,svg in enumerate(frame_svgs):
        sp=os.path.join(FR,f"{name}_{i:02d}.svg"); pp=sp[:-4]+".png"
        open(sp,"w").write(svg); subprocess.run(["rsvg-convert","-w",str(W),"-h",str(H),"-o",pp,sp],check=True); paths.append(pp)
    imgs=[Image.open(p).convert("P",palette=Image.ADAPTIVE) for p in paths]
    out=os.path.join(E.OUT,f"anim_{name}.gif")
    imgs[0].save(out,save_all=True,append_images=imgs[1:],duration=durations,loop=0,disposal=2)
    print("GIF ->", out); return out

def _pod(x,y,state="ok"):
    # generic node — uses the built-in 'box' glyph (no external logo needed). For real
    # logos, swap in  badge(x, y-6, 40, ensure_icon("<name>"))  for your topic.
    col={"ok":GREEN,"dying":RED,"new":GREEN}.get(state,BLUE)
    if state=="empty":
        return f'<rect x="{x-60}" y="{y-44}" width="120" height="88" rx="10" fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="8 8" opacity="0.45"/>'
    return (rrect(x-60,y-44,120,88,10,fill=SURF2,stroke=col,sw=2.6)+GLYPH["box"](x,y-4,0.42,col)
            +f'<circle cx="{x-26}" cy="{y+28}" r="5" fill="{col}"/>')

def demo():
    """Self-healing: 5 items, one crashes, a fresh one replaces it. Edit freely."""
    states_seq=[(["ok"]*5,"Five running. Exactly the wish.",GREEN),
                (["ok"]*5,"All healthy. Just watching.",CAP),
                (["ok","ok","dying","ok","ok"],"One crashes…",RED),
                (["ok","ok","empty","ok","ok"],"Now there are four.",RED),
                (["ok","ok","empty","ok","ok"],"It notices: 'I wanted five.'",GOLD),
                (["ok","ok","new","ok","ok"],"…and starts a replacement.",SKYBLUE),
                (["ok"]*5,"Back to five. Automatically.",GREEN)]
    frames=[]
    for states,cap,col in states_seq:
        b=[eyebrow(84,74,"Self-healing"),txt(84,128,"It keeps reality matching the wish.",38,WHITE,FAM_DISPLAY,400,"start",0.5)]
        xs=[W/2+(i-2)*200 for i in range(5)]
        for i,st in enumerate(states): b.append(_pod(xs[i],380,st))
        b.append(txt(W/2,560,cap,26,col,FAM_BODY,600,"middle"))
        frames.append(page("\n".join(b),topic="Animation"))
    make_gif(frames,"selfheal",[1000,700,700,900,900,600,1200])

if __name__=="__main__":
    demo()
