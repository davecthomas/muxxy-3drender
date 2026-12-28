"""Find frames spoiled by the denoiser's vertical streaks, and remove them so they render again.
streaks.py FRAMES_DIR SECTION   prints how many it removed. A streak is a column that stands out from its neighbours all the way down."""
import glob, os, subprocess, sys, numpy as np
def read(f, w, h): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-f","rawvideo","-pix_fmt","rgb24","-"], capture_output=True).stdout, np.uint8).reshape(h, w, 3).astype(np.float32)
def size(f): return [int(x) for x in subprocess.run(["ffprobe","-v","error","-show_entries","stream=width,height","-of","csv=p=0",f], capture_output=True, text=True).stdout.strip().split(",")[:2]]
def score(a):
    d = np.clip(a[:,1:-1]-.5*(a[:,:-2]+a[:,2:]), -20, 20); k = a.shape[0]//6; b = np.stack([d[i*k:(i+1)*k].mean(0) for i in range(6)])      # six bands down the picture
    return float(np.mean(np.abs(np.median(b, axis=0))))
if __name__ == "__main__":
    F = sorted(glob.glob(f"{sys.argv[1]}/{int(sys.argv[2]):02d}_*.jpg")); w, h = size(F[0]); bad = [f for f in F if score(read(f, w, h)) > 1.0]; [os.remove(f) for f in bad]; print(len(bad))
