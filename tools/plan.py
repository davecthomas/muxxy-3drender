"""How long each section is, and where it starts in the finished film. A section is a second of lead, the narration, and a short tail."""
import json, os
OUT = os.environ.get("OUT", "build/1920w-24fps"); FPS = int(os.environ.get("FPS", 24)); DISSOLVE = float(os.environ.get("DISSOLVE", .5)); LEAD, TAIL, LAST = 1.0, 1.2, 5.0      # the same numbers as in muxxy_film/render/animate.py
def seconds():
    T = json.load(open("data/timeline.json")); return {int(n): LEAD+s["end"]-s["start"]+(LAST if int(n) == 19 else TAIL) for n, s in T.items()}
def frames(): return {n: int(round(s, 6)*FPS)+1 for n, s in seconds().items()}
def starts():
    at, o = 0.0, {}
    for n, k in frames().items(): o[n] = at; at += k/FPS-DISSOLVE
    return o, at+DISSOLVE
