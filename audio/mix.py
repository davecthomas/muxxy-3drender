"""The soundtrack of the whole film, from the narration and five recordings. mix.py OUT_DIR   writes OUT_DIR/soundtrack.wav
OUT_DIR/frames/NN.json, written while a section renders, says when bubbles leave the guide and when the guide moves on. data/sound_cues.tsv holds the sounds placed by hand.
Every choice of clip comes from a fixed seed, so the same film always gets the same sound."""
import functools, json, os, re, subprocess, sys, wave, numpy as np
print = functools.partial(print, flush=True)
sys.path.insert(0, "tools"); from plan import starts, film_time, EDITS, LEAD, frames
SR = 48000; OUT = sys.argv[1]; rng = np.random.default_rng(2612); norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); W = json.load(open("data/words.json"))
# levels: how loud each kind of sound is, against a narration of 0.13
VOICE, BED, DEEP, BUBBLES, SWIM, STONE, SHARK, WHALE = .130, .0125, .0075, .042, .022, .046, .080, .024
WHALE_GAP = (55, 125)              # seconds between whales, picked at random
def load(i):
    x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"assets/audio/sfx/{i}/preview.mp3","-ac","2","-ar",str(SR),"-f","f32le","-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); return x
def even(n): k = 1 << max(8, int(np.log2(n))-6); return -(-n//k)*k          # a length the Fourier transform is quick at
def low(x, hz, order=2): n = even(len(x)); f = np.fft.rfftfreq(n, 1/SR); return np.fft.irfft(np.fft.rfft(x, n, axis=0)/np.sqrt(1+(f/hz)**(2*order))[:, None].astype(np.float32), n, axis=0)[:len(x)].astype(np.float32)
def pitch(x, k): n = int(len(x)/k); t = np.arange(n)*k; return np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)      # below 1 is slower and deeper
def fade(x, a, b): n = len(x); x = x.copy(); a, b = min(n//2, int(a*SR)), min(n//2, int(b*SR)); x[:a] *= np.sin(np.linspace(0, np.pi/2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi/2, b))[:, None]; return x
def level(x, to): return x*(to/(np.sqrt((x**2).mean())+1e-9))
def pan(x, p): th = (np.clip(p, -1, 1)*.6+1)*np.pi/4; m = x.mean(1); return (np.stack([m*np.cos(th), m*np.sin(th)], 1)*.8+x*.4).astype(np.float32)
def room(x, secs=1.4, hz=700, wet=.45):
    m = int(secs*SR); r = np.random.default_rng(8); h = r.standard_normal((m, 2))*np.exp(-np.arange(m)/SR/(secs/5))[:, None]; h = low(h, hz); h /= np.sqrt((h**2).sum(0)); L = even(len(x)+m); y = np.fft.irfft(np.fft.rfft(x, L, axis=0)*np.fft.rfft(h, L, axis=0), L, axis=0); y *= wet; y[:len(x)] += x; return y.astype(np.float32)
def loud(x, win=.05): k = int(win*SR); n = len(x)//k; return np.sqrt((x[:n*k].reshape(n, k, 2)**2).mean((1, 2))), k
def said(n, words):
    q = [norm(w) for w in words.split()]; t = [norm(w[0]) for w in W[f"{n:02d}"]]; i = next((i for i in range(len(t)) if t[i:i+len(q)] == q), None); assert i is not None, f"section {n} does not say: {words}"; return LEAD+W[f"{n:02d}"][i][1]
def when(n, t, off=0.0): t = film_time(n, t); return None if t is None else t+off
at0, total = starts(); N = int(total*SR)+1; mix, fx, bed = (np.zeros((N, 2), np.float32) for _ in range(3))
def put(track, x, t):
    if t is None: return          # this moment was left out of the film
    a = int(t*SR); b = max(0, -a); e = min(len(x), N-a)
    if e > b: track[a+b:a+e] += x[b:e]
# ---------- the narration ----------
V = {}
def take(k): w = wave.open(f"assets/audio/narration/{k}.wav"); assert w.getframerate() == SR; return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1).astype(np.float32)/32768
for n in sorted(frames()):
    if W.get(f"{n:02d}"): V[n] = take(f"{n:02d}")          # the first shot has no words
s = np.concatenate(list(V.values())); g = VOICE/np.sqrt((s[np.abs(s) > .01]**2).mean())
def voice(v, t): put(mix, np.repeat((v*g)[:, None], 2, 1), t)
for n, v in V.items():
    e = EDITS.get(n, {})
    if "narration_until" in e: v = v[:int((said(n, e["narration_until"])-LEAD-.12)*SR)].copy(); v[-int(.05*SR):] *= np.linspace(1, 0, int(.05*SR))
    voice(v, at0[n]+LEAD)
    if "take" in e: x = take(e["take"]); talk = lambda y: np.sqrt((y[np.abs(y) > .01]**2).mean()); voice(x*(talk(V[n])/talk(x)), film_time(n, e["take_at"]))         # as loud as the rest of its section
# ---------- the sea: two recordings, looped with long joins so no seam is heard ----------
def loop(x, first, join=8.0):
    j = int(join*SR); o = np.zeros((N, 2), np.float32); a = -j;          # it starts before the film does, so the film opens with the sea already running
    x = np.concatenate([x[int(first*SR):], x[:int(first*SR)]]) if first else x; y = fade(x, join, join)
    while a < N: b, e = max(0, -a), min(len(y), N-a); o[a+b:a+e] += y[b:e]; a += len(y)-j
    return o
deep = load(261002); bed += level(loop(low(load(482167), 2400), 0), BED)+level(loop(low(deep, 260), 40), DEEP)
swell = 1+.22*np.sin(np.arange(N)/SR*2*np.pi/13.7)+.12*np.sin(np.arange(N)/SR*2*np.pi/31.3+1); bed *= swell[:, None].astype(np.float32)
if 0 in at0:          # on the black screen the sea is only a murmur. It sinks as the ink covers the lens, and comes up again as the city opens
    clock = np.arange(N)/SR; up = np.clip((clock-at0[1]+1.6)/2.6, 0, 1)**1.5; before = 2.4*np.clip(clock/.8, 0, 1)*np.clip((at0[0]+.2-clock)/1.1, 0, 1) if at0[0] > 0 else 0*up; bed *= (.10+.90*np.maximum(up, before))[:, None].astype(np.float32)
# ---------- clips cut from the recordings ----------
e, k = loud(deep); m = np.median(e); on = [i for i in range(2, len(e)-60) if e[i] > 2.1*m and e[i-1] <= 2.1*m]; bursts = []
for i in on:
    if bursts and i*k-bursts[-1][0] < .9*SR: continue
    j = i
    while j < len(e)-1 and j-i < 44 and e[j:j+6].max() > 1.25*m: j += 1
    if (j-i)*.05 >= .45: bursts.append((max(0, i*k-int(.06*SR)), j*k+int(.12*SR)))
move = load(484187); e, k = loud(move, .1); strokes = []; i = 0
while i < len(e)-4:
    if e[i] > .008: j = i; j += next((q for q in range(1, 28) if i+q >= len(e) or e[i+q] < .0025), 28); strokes.append((max(0, i*k-int(.12*SR)), min(len(move), j*k+int(.15*SR)))); i = j
    i += 1
stone = low(load(578490), 1300); whales = load(797762); e, k = loud(whales, 1.0); song = [i for i in np.argsort(-e)[:60] if 3 < i < len(e)-12]
print(f"{len(bursts)} bubble bursts, {len(strokes)} swimming strokes, {len(song)} whale calls to choose from")
last = {}
def pick(name, L):
    """A clip that was not used lately."""
    r = last.setdefault(name, []); i = int(rng.choice([q for q in range(len(L)) if q not in r])); r.append(i); del r[:-max(1, min(12, len(L)//2))]; return L[i]
def bubble(big=1.0, p=0.0):
    a, b = pick("bubbles", bursts); k = float(np.exp(rng.uniform(np.log(.55), np.log(.98)))); return pan(level(fade(low(pitch(deep[a:b], k), rng.uniform(700, 1300)), .03, .30), 1.0)*big*rng.uniform(.6, 1.0), p)
def stroke(big=1.0, p=0.0, k=None): a, b = pick("strokes", strokes); return pan(level(fade(low(pitch(move[a:b], k or rng.uniform(.62, .95)), 1100), .06, .35), 1.0)*big, p)
# ---------- each section ----------
count = dict(bubbles=0, strokes=0, placed=0, whales=0)
for n in sorted(frames()):
    if n == 0: continue          # the opening is not under water
    if not os.path.exists(f"{OUT}/frames/{n:02d}.json"): print(f"section {n} has not started rendering, so it has no bubbles yet"); continue
    J = json.load(open(f"{OUT}/frames/{n:02d}.json")); jets = {}
    for b in J["bubbles"]: jets.setdefault(int((b[0]+.4)*.62), []).append(b)
    for q, L in sorted(jets.items()):
        t = min(b[0] for b in L); far = float(np.mean([b[3] for b in L])); p = float(np.mean([b[2] for b in L])); near = 1/(1+.028*max(0, far-8)); amount = min(1.25, .45+len(L)/90)
        if len(L) < 6 or not -.3 < t < J["end"]-.6: continue
        put(fx, bubble(BUBBLES*near*amount, p), when(n, t)); count["bubbles"] += 1
        if len(L) > 40: put(fx, bubble(BUBBLES*.6*near*amount, -p*.5), when(n, t, rng.uniform(.35, .9)))
        if len(L) > 24: put(fx, stroke(SWIM*.7*near, p), when(n, t, -.35)); count["strokes"] += 1
    for t in J["keys"][1:]: put(fx, stroke(SWIM, rng.uniform(-.5, .5), rng.uniform(.5, .7)), when(n, t, -.7)); count["strokes"] += 1
for l in open("data/sound_cues.tsv"):
    if l.startswith("#") or not l.strip(): continue
    n, words, off, what, big = l.rstrip("\n").split("\t")[:5]; n = int(n); t = when(n, float(words[1:]) if words.startswith("@") else said(n, words), float(off)); big = float(big)
    if t is None: continue
    count["placed"] += 1
    if what == "stone": a = int(rng.uniform(1.6, 9.0)*SR); put(fx, room(level(fade(pitch(stone[a:a+int(2.6*SR)], rng.uniform(.72, .9)), .25, .9), STONE*big)), t)
    if what == "shark": put(fx, room(level(fade(low(np.concatenate([pitch(move[a:b], .34) for a, b in strokes[:2]]), 420), 1.1, 1.0), SHARK*big)), t-.6)
    if what == "ink": [put(fx, room(stroke(SHARK*big*q, z, k_)), t+d) for d, q, z, k_ in ((0,1.0,0,.55),(.10,.7,-.7,.75),(.22,.6,.7,.48))]; [put(fx, bubble(BUBBLES*1.2*big, rng.uniform(-.9, .9)), t+d) for d in (.05,.25,.5,.9,1.4)]
t = rng.uniform(24, 45)
while t < total-14:
    i = pick("whales", song); d = rng.uniform(7, 11); put(fx, room(pan(level(fade(low(whales[int((i-2)*SR):int((i-2+d)*SR)], 1500), 2.4, 3.2), WHALE), rng.uniform(-.8, .8)), 2.6, 900, .8), t); count["whales"] += 1; t += rng.uniform(*WHALE_GAP)
# ---------- everything makes way for the voice ----------
v = np.abs(mix.mean(1)); w = int(.02*SR); q = v[:N//w*w].reshape(-1, w).max(1); h = np.hanning(17); q = np.convolve(np.minimum(1, q/.06), h/h.sum(), "same"); duck = np.interp(np.arange(N), (np.arange(len(q))+.5)*w, q).astype(np.float32)[:, None]
under = bed*(1-.22*duck)+fx*(1-.55*duck); out = mix+under; a, b = int(1.2*SR), int(3.0*SR); out[:a] *= np.linspace(0, 1, a)[:, None]**.5; out[-b:] *= np.linspace(1, 0, b)[:, None]
raw = f"{OUT}/soundtrack.raw.wav"; x = np.clip(out*.7, -1, 1); f = wave.open(raw, "wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype("<i2").tobytes()); f.close()
L = json.loads(re.search(r"\{[^{}]*target_offset[^{}]*\}", subprocess.run(["ffmpeg","-hide_banner","-i",raw,"-af","loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json","-f","null","-"], capture_output=True, text=True).stderr).group())
subprocess.run(["ffmpeg","-y","-v","error","-i",raw,"-af",f"loudnorm=I=-16:TP=-1.5:LRA=11:linear=true:measured_I={L['input_i']}:measured_TP={L['input_tp']}:measured_LRA={L['input_lra']}:measured_thresh={L['input_thresh']}:offset={L['target_offset']}","-ar",str(SR),"-c:a","pcm_s16le",f"{OUT}/soundtrack.wav"], check=True); os.remove(raw)
print(f"soundtrack {total/60:.2f} min:", ", ".join(f"{v} {k}" for k, v in count.items())); rms = lambda x: round(20*np.log10(np.sqrt((x**2).mean())+1e-9), 1); print("levels in dB: voice", rms(mix), "sea", rms(bed), "effects", rms(fx))
v, o = mix, under; k = SR//2; m = N//k; A, B = (np.sqrt((x[:m*k].reshape(m, k, 2)**2).mean((1, 2))) for x in (v, o)); talk = A > .04; q = 20*np.log10(A[talk]/(B[talk]+1e-9)); worst = np.argsort(np.where(talk, A/(B+1e-9), 9e9))[:3]
print(f"while the narrator speaks, the voice is {np.median(q):.0f} dB above everything else, and at least {np.percentile(q, 5):.0f} dB for 95% of the time. Closest at", ", ".join(f"{int(i*.5//60)}:{i*.5%60:04.1f}" for i in worst))
