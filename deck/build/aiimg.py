"""OpenAI image generation for cinematic hero BACKGROUNDS (overlay text yourself).
Reads OPENAI_API_KEY from the env or a local .env. Caches by filename. Never prints the key.

CLI:   python aiimg.py "a prompt"  myname  [size]   ->  assets/ai/myname.png
Code:  from aiimg import gen ; gen("prompt", "name")
"""
import os, json, base64, urllib.request, sys

def _load_env():
    for cand in (os.path.join(os.getcwd(), ".env"), os.path.join(os.path.dirname(os.getcwd()), ".env")):
        if os.path.exists(cand):
            for line in open(cand):
                line=line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k,v=line.split("=",1); os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
_load_env()
KEY=os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENAI_KEY")
OUT=os.environ.get("CINEDECK_AI", os.path.join("assets","ai")); os.makedirs(OUT, exist_ok=True)

# Lock ONE house style across every image so the deck feels like a single film.
# Edit to match the brand grade. ALWAYS keep the "NO text" + negative-space clauses.
STYLE=(" — Cinematic film still, dramatic lighting, deep emerald-green and teal shadows with "
       "soft warm gold rim-light highlights, very high contrast, premium, photoreal, "
       "ultra-detailed, clean modern tech aesthetic. Absolutely NO text, NO words, NO letters, "
       "NO logos, NO watermark. Leave generous negative space on the LEFT for a title. 16:9.")

def _post(payload):
    req=urllib.request.Request("https://api.openai.com/v1/images/generations",
        data=json.dumps(payload).encode(), headers={"Authorization":f"Bearer {KEY}","Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=240) as r: return json.load(r)

def gen(prompt, name, size="1536x1024", quality="high", style=True):
    path=os.path.join(OUT, name+".png")
    if os.path.exists(path): print("cached:", name); return path
    full=prompt+(STYLE if style else "")
    try:
        d=_post({"model":"gpt-image-1","prompt":full,"size":size,"quality":quality,"n":1})
    except Exception as e:
        print("gpt-image-1 failed -> dall-e-3:", str(e)[:120])
        sz="1792x1024" if size.startswith("1536") else "1024x1024"
        d=_post({"model":"dall-e-3","prompt":full,"size":sz,"response_format":"b64_json","quality":"hd","n":1})
    open(path,"wb").write(base64.b64decode(d["data"][0]["b64_json"])); print("saved:", path); return path

if __name__=="__main__":
    if len(sys.argv)<3: print('usage: python aiimg.py "prompt" name [size]'); sys.exit(1)
    gen(sys.argv[1], sys.argv[2], size=sys.argv[3] if len(sys.argv)>3 else "1536x1024")
