"""Record the narration again. record.py [section ...]      with no section it records all of them.
Reads data/script.tsv, speaks it with Google's Chirp 3 HD voice, and keeps each take in assets/audio/narration/raw. data/say.tsv says how to pronounce a word, in phonetic letters. Then it adds the pauses in data/pauses.tsv and saves assets/audio/narration.
record.py --pauses [section ...] uses the takes already in assets/audio/narration/raw, and needs no Google account.
Needs the gcloud command, signed in with "gcloud auth application-default login", and a project with the Text-to-Speech API turned on."""
import base64, json, os, re, subprocess, sys, urllib.request, wave, numpy as np
VOICE, RATE, SR = "en-GB-Chirp3-HD-Enceladus", 0.9, 48000; A = [a for a in sys.argv[1:] if a != "--pauses"]; norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
script = dict(l.rstrip("\n").split("\t", 1) for l in open("data/script.tsv") if l.strip()); want = [f"{int(a):02d}" if a.isdigit() else a for a in A] or sorted(script); pauses = {}
for l in open("data/pauses.tsv"):
    if l.strip(): k, words, secs = l.rstrip("\n").split("\t"); pauses.setdefault(k, []).append((words, float(secs)))
say = [l.rstrip("\n").split("\t") for l in open("data/say.tsv") if l.strip()]
def speak(k):
    run = lambda *c: subprocess.run(c, capture_output=True, text=True, check=True).stdout.strip(); tok = run("gcloud","auth","application-default","print-access-token"); proj = run("gcloud","config","get-value","project")
    body = {"input":{"text":script[k], "customPronunciations":{"pronunciations":[{"phrase":w, "phoneticEncoding":"PHONETIC_ENCODING_IPA", "pronunciation":q} for w, q in say]}}, "voice":{"languageCode":"en-GB","name":VOICE}, "audioConfig":{"audioEncoding":"LINEAR16","sampleRateHertz":SR,"speakingRate":RATE}}
    q = urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize", data=json.dumps(body).encode(), headers={"Authorization":f"Bearer {tok}","x-goog-user-project":proj,"Content-Type":"application/json"})
    x = base64.b64decode(json.load(urllib.request.urlopen(q, timeout=180))["audioContent"]); open(f"assets/audio/narration/raw/{k}.wav","wb").write(x)
def load(p): w = wave.open(p); assert w.getframerate() == SR and w.getnchannels() == 1; return np.frombuffer(w.readframes(w.getnframes()), "<i2")
def save(p, x): w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.astype("<i2").tobytes()); w.close()
def rest(k, x):
    """Put each pause into the quiet after its words."""
    if k not in pauses: return x
    from faster_whisper import WhisperModel
    m = WhisperModel("vendor/whisper-base.en" if os.path.isdir("vendor/whisper-base.en") else "base.en", device="cpu", compute_type="int8", cpu_threads=4); y = np.interp(np.arange(0, len(x), 3), np.arange(len(x)), x).astype(np.float32)/32768; H = [(norm(w.word), w.start, w.end) for s in m.transcribe(y, word_timestamps=True, beam_size=1, initial_prompt="Muxxy")[0] for w in s.words]
    for words, secs in pauses[k]:
        q = [norm(w) for w in words.split()]; i = next(i for i in range(len(H)) if [h[0] for h in H[i:i+len(q)]] == q)+len(q)-1; a = int(max(0, H[i][2]-.15)*SR); b = int((H[i+1][1]+.15 if i+1 < len(H) else len(x)/SR)*SR); win = int(.02*SR)
        e = [np.abs(x[j:j+win].astype(float)).mean() for j in range(a, max(a+win, b-win), win//2)]; at = a+int(np.argmin(e))*(win//2)+win//2; x = np.concatenate([x[:at], np.zeros(int(secs*SR), x.dtype), x[at:]]); H = [(w, s+secs*(s*SR > at), z+secs*(z*SR > at)) for w, s, z in H]; print(k, f"{secs} s of quiet after \"{words}\", at {at/SR:.2f} s")
    return x
os.makedirs("assets/audio/narration/raw", exist_ok=True); L = json.load(open("data/lengths.json"))
for k in want:
    if "--pauses" not in sys.argv: speak(k)
    elif not os.path.exists(f"assets/audio/narration/raw/{k}.wav"): print(k, "has no separate take, so it stays as it is"); continue
    x = rest(k, load(f"assets/audio/narration/raw/{k}.wav")); save(os.environ.get("TEST_OUT", "assets/audio/narration")+f"/{k}.wav", x); print(k, round(len(x)/SR, 2), "s")
    if "TEST_OUT" not in os.environ: L[k] = round(len(x)/SR, 3)
if "TEST_OUT" not in os.environ: json.dump(L, open("data/lengths.json", "w"))
