"""How long each section is, and where it starts in the finished film. A section is a second of lead, the narration, and a short tail.
data/edits.json holds changes made after the pictures were rendered: frames to leave out of a section, and a line of narration to use instead. Leaving frames out splits a section into two clips."""
import json, os
OUT = os.environ.get("OUT", "build/1920w-24fps"); FPS = int(os.environ.get("FPS", 24)); DISSOLVE = float(os.environ.get("DISSOLVE", .5)); LEAD, TAIL, LAST = 1.0, 1.2, 5.0      # the same numbers as in muxxy_film/render/animate.py
EDITS = {int(n): e for n, e in json.load(open("data/edits.json")).items()} if os.path.exists("data/edits.json") else {}
def seconds():
    T = json.load(open("data/timeline.json")); return {int(n): LEAD+s["end"]-s["start"]+(LAST if int(n) == 19 else TAIL) for n, s in T.items()}
def frames():
    """How many frames of each section are rendered."""
    return {n: int(round(s, 6)*FPS)+1 for n, s in seconds().items()}
def clips(K=None):
    """The pieces the film is joined from: (section, first frame, frame after the last). Every piece dissolves into the next. The frame numbers in edits.json are for 24 frames a second."""
    o = []
    for n, k in (K or frames()).items():
        d = EDITS.get(n, {}).get("drop")
        if d: a, b = (round(x*FPS/24) for x in d); o += [(n, 0, min(a, k))]+([(n, b, k)] if b < k else [])
        else: o.append((n, 0, k))
    return o
def places(K=None):
    """Where each clip starts in the film, in seconds, and how long the film is."""
    at, o = 0.0, []
    for n, a, b in clips(K): o.append((n, a, b, at)); at += (b-a)/FPS-DISSOLVE
    return o, at+DISSOLVE
def starts():
    P, total = places(); o = {}
    for n, a, b, at in P: o.setdefault(n, at)
    return o, total
def film_time(n, t):
    """When second t of section n is seen in the film, or None if that moment was left out."""
    P = [p for p in places()[0] if p[0] == n]
    for i, (_, a, b, at) in enumerate(P):
        if (t < b/FPS or i == len(P)-1) and (t >= a/FPS or i == 0): return at+t-a/FPS
    return None
