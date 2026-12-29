"""Write docs/SCRIPT.md: the whole narration, and what happens on screen as each phrase is spoken. It reads the same files the film is made from, so it always matches."""
import json, re, sys
sys.path[:0] = [".", "tools"]; from muxxy_film.shots import film; from plan import starts, film_time, EDITS, LEAD
T = json.load(open("data/timeline.json"));  at0, total = starts(); W = json.load(open("data/words.json")); TEXT = dict(l.rstrip("\n").split("\t", 1) for l in open("data/script.tsv") if l.strip()); norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); clock = lambda s: f"{int(s//60)}:{s%60:04.1f}"; L = []
ALL = ([film.OPENING | {"vo": TEXT["00"]}] if "0" in T else [])+film.SCENES; ALL.sort(key=lambda s: at0[s["n"]])
L += ["# The Muxxy film: full script", "", f"Running time {clock(total)[:-2]}. The narrator is Google's Chirp 3 HD voice Enceladus (British English), at 0.9 speed.", "", "This file is written by `make script` from `muxxy_film/shots/film.py`, `muxxy_film/shots/cues.py` and the recorded narration in `assets/audio/narration/`. Change those files, then run it again. Times count from the start of the finished film.", ""]
def edited(s):
    """The narration and on-screen moments of a section as the film shows them, after the changes in data/edits.json."""
    n = s["n"]; q = T[str(n)]; e = EDITS.get(n, {}); vo = s["vo"]; R = [(LEAD+c["at"]-q["start"], c["words"], c["event"]) for c in q["cues"]]
    if "take" in e:
        k = e["take"]; vo = vo[:vo.index(e["narration_until"])]+TEXT[k]; t = [norm(w[0]) for w in W[k]]; full = [norm(w[0]) for w in W[f"{n:02d}"]]; u = [norm(x) for x in e["narration_until"].split()]; stop = LEAD+next(W[f"{n:02d}"][i][1] for i in range(len(full)) if full[i:i+len(u)] == u); R = [r for r in R if r[0] < stop-.01]
        for words, event in e["cues"]: x = [norm(w) for w in words.split()]; i = next(i for i in range(len(t)) if t[i:i+len(x)] == x); R.append((e["take_at"]+W[k][i][1], words, event))
    return vo, R
for s in ALL:
    n = s["n"]; q = T[str(n)]; begin = at0[n]; L += [f"## {n}. {s['title']}", "", f"Starts at {clock(begin)}", "", "**Narration**", "", (E := edited(s))[0] or "No narration.", "", "**On screen**", ""]
    shots = {c["shot"]: c for c in q["cues"] if c["shot"]}
    for f in s["frames"]:
        if f["id"] in EDITS.get(n, {}).get("skip", []): continue
        c = shots.get(f["id"]); when = film_time(n, LEAD+c["at"]-q["start"]) if c else begin; L += [f"{f['id']}, from {clock(when)}, {f['lens']} mm lens. {EDITS.get(n, {}).get('notes', {}).get(f['id'], f['note'])}", ""]
    if E[1]: L += ["| Time | Spoken words | What happens |", "|---|---|---|"]+[f"| {clock(film_time(n, t))} | {words} | {event} |" for t, words, event in E[1]]+[""]
S = json.load(open("assets/audio/sfx/sources.json")); L += ["## Sound", "", "| Recording | By | License | Used for |", "|---|---|---|---|"]+[f"| [{x['name']}](https://freesound.org/s/{x['id']}/) | {x['by']} | {x['license']} | {x['use']} |" for x in S]+[""]+[x["credit"] for x in S if x.get("credit")]+[""]
open("docs/SCRIPT.md","w").write("\n".join(L)); print("wrote docs/SCRIPT.md,", sum(len(edited(s)[0].split()) for s in ALL), "spoken words")
