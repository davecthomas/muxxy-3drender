"""Join the rendered frames and the soundtrack into one film. film.py OUT_DIR [film/muxxy-film.mp4]
With SOFAR=1 it joins only what is rendered so far, with the matching sound, and skips the rest.
Each section dissolves into the next, and so do the two sides of a cut listed in data/edits.json. A piece is only encoded again when its frames or the encoding settings changed."""
import glob, hashlib, json, os, subprocess, sys
sys.path.insert(0, "tools"); from plan import frames, clips, places, FPS, DISSOLVE
OUT = sys.argv[1]; TO = sys.argv[2] if len(sys.argv) > 2 else "film/muxxy-film.mp4"; CRF = os.environ.get("CRF", "16"); PRESET = os.environ.get("PRESET", "slow"); K = frames(); part = f"{OUT}/parts"; os.makedirs(part, exist_ok=True); os.makedirs(os.path.dirname(TO) or ".", exist_ok=True)
SOFAR = bool(os.environ.get("SOFAR")); SOUND = os.environ.get("SOUND", f"{OUT}/soundtrack.wav")
if SOFAR: K = {n: next((i for i in range(k) if not os.path.exists(f"{OUT}/frames/{n:02d}_{i:04d}.jpg")), k) for n, k in K.items()}; K = {n: k for n, k in K.items() if k >= FPS*3}
missing = {n: [i for i in range(k) if not os.path.exists(f"{OUT}/frames/{n:02d}_{i:04d}.jpg")] for n, k in K.items()}; missing = {n: m for n, m in missing.items() if m}
if missing: sys.exit("Some frames are not rendered yet, so the film cannot be joined. Run: make frames\n"+"\n".join(f"  section {n}: {len(m)} missing, the first is frame {m[0]}" for n, m in missing.items()))
if not os.path.exists(SOUND): sys.exit("There is no soundtrack yet. Run: make soundtrack")
# JPEG frames use the full brightness range and the old color matrix. Video players expect the limited range and BT.709, so both are converted here and written into the file.
COLOR = "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int"; TAGS = ["-color_range","tv","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709"]
run = lambda *c: subprocess.run(["ffmpeg","-y","-v","error","-stats",*c], check=True); D = round(DISSOLVE*FPS); C = clips(K); AT = {(n, a): at for n, a, _, at in places()[0]}; seq = lambda n, a: ["-framerate",str(FPS),"-start_number",str(a),"-i",f"{OUT}/frames/{n:02d}_%04d.jpg"]; L = []
# QuickTime reads the decoder header of the first piece only, so every piece must have the same one. The level, the reference frames and the top data rate are fixed here, within what phones, browsers and TVs can play.
enc = ["-c:v","libx264","-preset",PRESET,"-crf",CRF,"-profile:v","high","-level:v","4.2","-refs","4","-maxrate","50M","-bufsize","50M","-pix_fmt","yuv420p","-g",str(FPS*2),"-r",str(FPS),*TAGS,"-x264-params","colorprim=bt709:transfer=bt709:colormatrix=bt709"]
KEY = hashlib.md5(" ".join(enc).encode()).hexdigest()[:8]          # part of each piece's name, so a piece made with other settings is never used in its place
def fresh(p, *ns):
    """True when this piece is newer than every frame it is made of."""
    return os.path.exists(p) and all(os.path.getmtime(p) > max(map(os.path.getmtime, glob.glob(f"{OUT}/frames/{n:02d}_*.jpg"))) for n in ns)
def name(c): return f"{c[0]:02d}" if (c[0], 0, frames()[c[0]]) == c else f"{c[0]:02d}_{c[1]:04d}-{c[2]:04d}"
for i, c in enumerate(C):
    n, first, end = c; a, b = first+(D if i else 0), end-(D if i < len(C)-1 else 0); p = f"{part}/{n:02d}_{a:04d}-{b:04d}.{KEY}.mp4"; L.append(p)          # named by the frames it holds, so a piece from an older cut is never used in its place
    if not fresh(p, n): print(f"section {n}: {b-a} frames"); run(*seq(n, a), "-frames:v",str(b-a),"-vf",COLOR,*enc,p)
    if D and i < len(C)-1:
        m, start, _ = C[i+1]; q = f"{part}/{name(c)}-to-{name(C[i+1])}.{KEY}.mp4"; L.append(q)
        if not fresh(q, n, m): run(*seq(n, b), *seq(m, start), "-filter_complex",f"[0:v]trim=end_frame={D},{COLOR}[a];[1:v]trim=end_frame={D},{COLOR}[b];[a][b]blend=all_expr='A*(1-(N+1)/{D+1})+B*(N+1)/{D+1}'[v]","-map","[v]","-frames:v",str(D),*enc,q)
head = lambda p: subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_data_hash","md5","-show_entries","stream=extradata_hash","-of","csv=p=0",p], capture_output=True, text=True, check=True).stdout.strip()
H = {p: head(p) for p in L}
if len(set(H.values())) != 1 or not H[L[0]]: sys.exit("The pieces have different decoder headers, so QuickTime would stop partway. Delete the odd ones and run: make video\n"+"\n".join(f"  {h}  {p}" for p, h in H.items()))
open(f"{part}/list.txt","w").write("".join(f"file '{os.path.basename(p)}'\n" for p in L))
if SOFAR:           # the sound of each section, cut from the whole track and joined the same way as the picture
    cut = "".join(f"[0:a]atrim={AT[n, a]}:{AT[n, a]+(b-a)/FPS},asetpts=PTS-STARTPTS[s{i}];" for i, (n, a, b) in enumerate(C)); j = "[s0]"
    for i in range(1, len(C)): cut += f"{j}[s{i}]acrossfade=d={DISSOLVE}:c1=tri:c2=tri[j{i}];"; j = f"[j{i}]"
    run("-i",SOUND,"-filter_complex",cut+f"{j}afade=t=out:st={sum(b-a for _, a, b in C)/FPS-DISSOLVE*(len(C)-1)-1}:d=1[a]","-map","[a]",f"{part}/sofar.wav"); SOUND = f"{part}/sofar.wav"
NEW = TO+".new.mp4"; print("joining"); run("-f","concat","-safe","0","-i",f"{part}/list.txt","-i",SOUND,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","256k","-movflags","+faststart","-metadata","title=Muxxy","-metadata","comment=Whale and orca recordings: raiden04 on Freesound, from data by Rychen et al., ETH Zürich, 2023. CC BY 4.0. Other sounds: Sclolex, Tim_Verberne and PostProdDog on Freesound, CC0.",NEW)
J = json.loads(subprocess.run(["ffprobe","-v","error","-count_packets","-show_entries","stream=codec_type,width,height,nb_read_packets,duration","-of","json",NEW], capture_output=True, text=True, check=True).stdout)["streams"]; v = next(s for s in J if s["codec_type"] == "video"); w = sum(b-a for _, a, b in C)-D*(len(C)-1); got = int(v["nb_read_packets"])
if got != w: sys.exit(f"{NEW} has {got} frames and should have {w}, so {TO} was left as it was")
os.replace(NEW, TO)
print(f"{TO}: {v['width']} x {v['height']}, {got} frames, {got/FPS/60:.2f} min, {os.path.getsize(TO)/1e6:.0f} MB")
