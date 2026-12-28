"""Write docs/SCRIPT.md: the whole narration, and what happens on screen as each phrase is spoken. It reads the same files the film is made from, so it always matches."""
import json, re, sys
sys.path[:0] = [".", "tools"]; from muxxy_film.shots import film; from plan import frames, starts, LEAD, FPS
T = json.load(open("data/timeline.json")); at0, total = starts(); clock = lambda s: f"{int(s//60)}:{s%60:04.1f}"; L = []
L += ["# The Muxxy film: full script", "", f"Running time {clock(total)[:-2]}. The narrator is Google's Chirp 3 HD voice Enceladus (British English), at 0.9 speed.", "", "This file is written by `make script` from `muxxy_film/shots/film.py`, `muxxy_film/shots/cues.py` and the recorded narration in `assets/audio/narration/`. Change those files, then run it again. Times count from the start of the finished film.", ""]
for s in film.SCENES:
    n = s["n"]; q = T[str(n)]; begin = at0[n]; L += [f"## {n}. {s['title']}", "", f"Starts at {clock(begin)}", "", "**Narration**", "", s["vo"], "", "**On screen**", ""]
    shots = {c["shot"]: c for c in q["cues"] if c["shot"]}
    for f in s["frames"]:
        c = shots.get(f["id"]); when = begin+LEAD+(c["at"]-q["start"]) if c else begin; L += [f"{f['id']}, from {clock(when)}, {f['lens']} mm lens. {f['note']}", ""]
    L += ["| Time | Spoken words | What happens |", "|---|---|---|"]+[f"| {clock(begin+LEAD+c['at']-q['start'])} | {c['words']} | {c['event']} |" for c in q["cues"]]+[""]
S = json.load(open("assets/audio/sfx/sources.json")); L += ["## Sound", "", "| Recording | By | License | Used for |", "|---|---|---|---|"]+[f"| [{x['name']}](https://freesound.org/s/{x['id']}/) | {x['by']} | {x['license']} | {x['use']} |" for x in S]+[""]+[x["credit"] for x in S if x.get("credit")]+[""]
open("docs/SCRIPT.md","w").write("\n".join(L)); print("wrote docs/SCRIPT.md,", sum(len(s["vo"].split()) for s in film.SCENES), "spoken words")
