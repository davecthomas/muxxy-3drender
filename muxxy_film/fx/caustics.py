"""Sunlight through a rippling sea surface, worked out from the waves themselves.
Waves bend the sun's rays; where the rays crowd together the water below is bright. The pattern tiles, and it loops after LOOP seconds.
uv run --no-project --python 3.12 --with numpy --with pillow python muxxy_film/fx/caustics.py OUT [first last]
Each picture holds: red, the light (square root, 1.0 is eight times the average); green and blue, the slope of the surface."""
import subprocess, sys, numpy as np
def save(p, a): subprocess.run(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{a.shape[1]}x{a.shape[0]}","-i","-",p], input=a.tobytes(), check=True)
N, TILE, LOOP, FPS = 768, 44.0, 8.0, 24; FR = int(LOOP*FPS)
def waves(seed=5):
    r = np.random.default_rng(seed); W = []
    while len(W) < 90:
        lam = np.exp(r.uniform(np.log(1.3), np.log(19))); a = r.normal(.6, .75)            # the wind gives most waves one heading
        i, j = np.round(TILE/lam*np.cos(a)), np.round(TILE/lam*np.sin(a))
        if i == j == 0: continue
        k = 2*np.pi*np.hypot(i, j)/TILE; w = np.round(np.sqrt(9.81*k)*.62*LOOP/(2*np.pi)); s = .030*np.exp(-(np.log(k/1.0)/1.0)**2)*r.uniform(.5, 1.4)      # s is the slope of this wave
        W.append((i, j, s, max(1, w), r.uniform(0, 6.283)))
    return W
W = waves()
def slope(x, y, t):
    gx = np.zeros_like(x); gy = gx.copy()
    for i, j, s, w, p in W: c = s*np.cos(2*np.pi*(i*x+j*y-w*t/LOOP)+p); h = np.hypot(i, j); gx += c*i/h; gy += c*j/h
    return gx, gy
def frame(f, depth=46.0):
    t = f/FPS; M = N*2; g = (np.arange(M)+.5)/M; x, y = np.meshgrid(g, g); gx, gy = slope(x, y, t); k = depth*.25/TILE; px, py = ((x-gx*k) % 1)*N-.5, ((y-gy*k) % 1)*N-.5
    i, j = np.floor(px).astype(int), np.floor(py).astype(int); u, v = px-i, py-j; out = np.zeros(N*N)
    for a, b, w in ((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v)): out += np.bincount((((j+b) % N)*N+(i+a) % N).ravel(), w.ravel(), N*N)
    L = out.reshape(N, N)*N*N/M/M; F = np.fft.rfft2(L); q = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)); L = np.fft.irfft2(F*np.exp(-(q/.16)**2), (N, N)).clip(0)      # the sun is a disc, so no line is perfectly sharp
    gx, gy = gx[::2, ::2], gy[::2, ::2]; return np.stack([np.sqrt(L/8).clip(0, 1), (gx*1.6+.5).clip(0, 1), (gy*1.6+.5).clip(0, 1)], -1), L
if __name__ == "__main__":
    O = sys.argv[1]; a, b = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, FR)
    for f in range(a, b):
        im, L = frame(f); save(f"{O}/sea_{f+1:04d}.png", (im[::-1]*255+.5).astype(np.uint8))
        if f == a: print("frame", f, "mean", L.mean().round(3), "top 1%", np.quantile(L, .99).round(2), "low 10%", np.quantile(L, .1).round(2), "slope rms", np.hypot(*slope(*np.meshgrid(np.arange(64)/64, np.arange(64)/64), 0)).std().round(3), flush=True)
