"""Join the rendered frames and the soundtrack into one film. film.py OUT_DIR [film/muxxy-film.mp4]
With SOFAR=1 it joins only what is rendered so far, with the matching sound, and skips the rest.
Each section dissolves into the next. A section is only encoded again when its frames changed."""
import glob, json, os, subprocess, sys
sys.path.insert(0, "tools"); from plan import frames, starts, FPS, DISSOLVE
OUT = sys.argv[1]; TO = sys.argv[2] if len(sys.argv) > 2 else "film/muxxy-film.mp4"; CRF = os.environ.get("CRF", "16"); PRESET = os.environ.get("PRESET", "slow"); K = frames(); part = f"{OUT}/parts"; os.makedirs(part, exist_ok=True); os.makedirs(os.path.dirname(TO) or ".", exist_ok=True)
SOFAR = bool(os.environ.get("SOFAR")); SOUND = os.environ.get("SOUND", f"{OUT}/soundtrack.wav"); FULL = dict(K)
if SOFAR: K = {n: next((i for i in range(k) if not os.path.exists(f"{OUT}/frames/{n:02d}_{i:04d}.jpg")), k) for n, k in K.items()}; K = {n: k for n, k in K.items() if k >= FPS*3}
missing = {n: [i for i in range(k) if not os.path.exists(f"{OUT}/frames/{n:02d}_{i:04d}.jpg")] for n, k in K.items()}; missing = {n: m for n, m in missing.items() if m}
if missing: sys.exit("Some frames are not rendered yet, so the film cannot be joined. Run: make frames\n"+"\n".join(f"  section {n}: {len(m)} missing, the first is frame {m[0]}" for n, m in missing.items()))
if not os.path.exists(SOUND): sys.exit("There is no soundtrack yet. Run: make soundtrack")
# JPEG frames use the full brightness range and the old color matrix. Video players expect the limited range and BT.709, so both are converted here and written into the file.
COLOR = "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int"; TAGS = ["-color_range","tv","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709"]
run = lambda *c: subprocess.run(["ffmpeg","-y","-v","error","-stats",*c], check=True); D = round(DISSOLVE*FPS); at, total = starts(); N = sorted(K); seq = lambda n, a: ["-framerate",str(FPS),"-start_number",str(a),"-i",f"{OUT}/frames/{n:02d}_%04d.jpg"]; enc = ["-c:v","libx264","-preset",PRESET,"-crf",CRF,"-pix_fmt","yuv420p","-g",str(FPS*2),"-r",str(FPS),*TAGS]; L = []
def fresh(p, *ns):
    """True when this piece is newer than every frame it is made of."""
    return os.path.exists(p) and all(os.path.getmtime(p) > max(map(os.path.getmtime, glob.glob(f"{OUT}/frames/{n:02d}_*.jpg"))) for n in ns)
for i, n in enumerate(N):
    a, b = (D if i else 0), K[n]-(D if i < len(N)-1 else 0); p = f"{part}/{n:02d}{'' if K[n] == FULL[n] and (i < len(N)-1 or n == 19) and (i or n == 1) else '-part'}.{CRF}.mp4"; L.append(p)
    if "-part" in p or not fresh(p, n): print(f"section {n}: {b-a} frames"); run(*seq(n, a), "-frames:v",str(b-a),"-vf",COLOR,*enc,p)
    if D and i < len(N)-1:
        m = N[i+1]; q = f"{part}/{n:02d}-{m:02d}.{CRF}.mp4"; L.append(q)
        if not fresh(q, n, m): run(*seq(n, b), *seq(m, 0), "-filter_complex",f"[0:v]trim=end_frame={D},{COLOR}[a];[1:v]trim=end_frame={D},{COLOR}[b];[a][b]blend=all_expr='A*(1-(N+1)/{D+1})+B*(N+1)/{D+1}'[v]","-map","[v]","-frames:v",str(D),*enc,q)
open(f"{part}/list.txt","w").write("".join(f"file '{os.path.basename(p)}'\n" for p in L))
if SOFAR:           # the sound of each section, cut from the whole track and joined the same way as the picture
    cut = "".join(f"[0:a]atrim={at[n]}:{at[n]+K[n]/FPS},asetpts=PTS-STARTPTS[s{n}];" for n in N); j = f"[s{N[0]}]"
    for n in N[1:]: cut += f"{j}[s{n}]acrossfade=d={DISSOLVE}:c1=tri:c2=tri[j{n}];"; j = f"[j{n}]"
    run("-i",SOUND,"-filter_complex",cut+f"{j}afade=t=out:st={sum(K.values())/FPS-DISSOLVE*(len(N)-1)-1}:d=1[a]","-map","[a]",f"{part}/sofar.wav"); SOUND = f"{part}/sofar.wav"
print("joining"); run("-f","concat","-safe","0","-i",f"{part}/list.txt","-i",SOUND,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","256k","-movflags","+faststart","-metadata","title=Muxxy","-metadata","comment=Whale and orca recordings: raiden04 on Freesound, from data by Rychen et al., ETH Zürich, 2023. CC BY 4.0. Other sounds: Sclolex, Tim_Verberne and PostProdDog on Freesound, CC0.",TO)
J = json.loads(subprocess.run(["ffprobe","-v","error","-count_packets","-show_entries","stream=codec_type,width,height,nb_read_packets,duration","-of","json",TO], capture_output=True, text=True, check=True).stdout)["streams"]; v = next(s for s in J if s["codec_type"] == "video"); w = sum(K.values())-D*(len(N)-1); got = int(v["nb_read_packets"])
print(f"{TO}: {v['width']} x {v['height']}, {got} frames, {got/FPS/60:.2f} min, {os.path.getsize(TO)/1e6:.0f} MB"); sys.exit(0 if got == w else f"expected {w} frames, so something is wrong")
