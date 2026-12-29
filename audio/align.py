"""Find when each word of the script is spoken. align.py [section ...]      with no section it times all of them.
Writes data/words.json: {section: [[word, start, end], ...]} in seconds. Timing the same recording twice can move a word slightly, so name only the sections that were recorded again."""
import json, os, re, sys, difflib, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("vendor/whisper-base.en" if os.path.isdir("vendor/whisper-base.en") else "base.en", device="cpu", compute_type="int8", cpu_threads=4); want = [f"{int(a):02d}" if a.isdigit() else a for a in sys.argv[1:]]; out = json.load(open("data/words.json")) if want else {}
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
for line in open("data/script.tsv"):
    k, text = line.rstrip("\n").split("\t", 1); script = text.split()
    if want and k not in want: continue
    seg, _ = m.transcribe(np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",f"assets/audio/narration/{k}.wav","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout, np.float32), word_timestamps=True, beam_size=1, initial_prompt="Muxxy, meta-harness, Temporal, Postgres, HTTP Gateway, egress proxy, allowlist.")
    heard = [(w.word, float(w.start), float(w.end)) for s in seg for w in s.words]
    a, b = [norm(w) for w in script], [norm(w[0]) for w in heard]; t = [None]*len(script)
    for op in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for i in range(op.size): t[op.a+i] = heard[op.b+i][1:]
    hit = sum(x is not None for x in t)
    for i, x in enumerate(t):   # a word heard differently takes its place between its neighbours
        if x is None:
            p = next((t[j][1] for j in range(i-1, -1, -1) if t[j]), 0.0); n = next((t[j][0] for j in range(i+1, len(t)) if t[j]), p+.3); t[i] = (p, max(p, n))
    out[k] = [[w, round(x[0], 2), round(x[1], 2)] for w, x in zip(script, t)]; print(k, f"{hit}/{len(script)} words matched", flush=True)
json.dump(out, open("data/words.json", "w"))
