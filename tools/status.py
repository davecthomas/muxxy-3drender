"""How much of the film is rendered, and how long is left at the speed of the last frames."""
import glob, json, os, re, time, sys; sys.path.insert(0, "tools"); from plan import OUT, frames
f = sorted(glob.glob(f"{OUT}/frames/*.jpg"), key=os.path.getmtime); total = sum(frames().values()); done = sorted(map(int, os.listdir(f"{OUT}/done"))) if os.path.isdir(f"{OUT}/done") else []
if len(f) < 3: print(f"{len(f)} of {total} frames in {OUT}"); sys.exit()
t = [os.path.getmtime(x) for x in f[-60:]]; r = (t[-1]-t[0])/(len(t)-1); log = open(f"{OUT}/render.log").read() if os.path.exists(f"{OUT}/render.log") else ""; ago = time.time()-t[-1]; m = round(r*(total-len(f))/60)
print(f"{time.strftime('%H:%M')} | {len(f)} of {total} frames ({100*len(f)/total:.1f}%) | {r:.1f} s a frame | {m//60} h {m%60} min left")
print("sections done:", " ".join(map(str, done)) or "none", "| rendering:", int(os.path.basename(f[-1])[:2]), "| last frame", round(ago), "s ago", "" if ago < 180 else "(STOPPED)", "| restarts:", log.count("RESTART"), "| errors:", len(re.findall(r"Traceback|Error:", log)))
