"""The soft Muxxy (soft_octopus.py) in the film. He takes the place of the first guide when GUIDE=new, and keeps his path, his marks and his timing.
The film says where his head is and what he points at. The arms, the skin and the strokes come from the water and from his own muscles, so they have to be worked out in order, frame by frame."""
import math, os, numpy as np
from mathutils import Matrix, Vector
from muxxy_film.characters.soft_octopus import Soft, ARMS, AZ, DS, N, ORG, smooth
from muxxy_film.characters.living_skin import Living
from muxxy_film.shots import moods
LOOK = .50                          # seconds. He starts to reach this long before he must be there
GLOW = float(os.environ.get("GLOW", 2.6))          # how bright his eyes are. The city is lighter than the tank he was made in
REACH = .9                          # seconds to unroll an arm all the way
SIZE = .88                          # against the size he is built at. This gives him the first guide's bulk
STEP, GRIP = 1/24, 5.3              # seconds a step, and how far along an arm things are held, in metres
def stroke_gap(k): r = math.sin(k*127.1+3.7)*43758.5453; return r-math.floor(r)
class Guide:
    def __init__(s, c, fps=24):
        s.live = Living(); s.o = Soft("Muxxy", c, "flesh", living=s.live); s.parts = [s.o.body, s.o.suck, *s.o.eyes]; s.big = Matrix.Scale(SIZE, 4); s.n = None; look = s.o.eyes[1].data.materials[0].node_tree.nodes; s.glow, s.hide = look["Glow"].outputs[0], look["Hide"].outputs[0]
        for q in (s.o.body, s.o.suck): q.matrix_world = s.big
    def tip(s, k):
        """Where arm k holds things."""
        return Vector(s.o.joints[k][min(N-1, int(GRIP/SIZE/DS))]*SIZE)
    def begin(s, sh, act):
        """A new section: plan when he strokes, from how fast his path moves."""
        s.n, s.sh, s.act, s.f, s.arm, s.fresh, s.amt, s.aim, s.mark = sh.n, sh, act, None, {}, True, np.zeros((ARMS, 2)), np.zeros((ARMS, 3)), np.zeros((ARMS, 3)); T = s.T = np.arange(-4, sh.end+2, 1/12); s.o.arms = None
        B = [sh.body(max(0, t)) for t in T]; P = np.array([tuple(b[0]) for b in B]); s.P = P; go = np.array([1-b[2] for b in B]); w = np.hanning(9)[1:-1]; w /= w.sum(); soft = lambda x: np.convolve(np.pad(x, 3, mode="edge"), w, "valid"); s.go = soft(go)
        later = np.interp(T+.75, T, s.go); s.open = soft(np.clip(1.5*(later-s.go), 0, 1)); s.push = soft(np.clip(np.gradient(s.go, 1/12)*.9, 0, 1))
        G = np.array([tuple(sh.body(max(0, f*STEP))[0]) for f in range(int(sh.end/STEP)+3)]); go = np.diff(G, axis=0); s.cuts = [i+2 for i in np.flatnonzero(np.linalg.norm(np.diff(go, axis=0), axis=1) > 1.6) if np.linalg.norm(go[i+1]) > 1.6]          # frames where the film jumps to another place
    def pose(s, f):
        """Where his head is. The path works out his lean from its own speed, which means nothing across a cut, so there he keeps the lean from just before or just after it."""
        g, q, _ = s.sh.body(max(0.0, f*STEP))
        for c in s.cuts:
            if c-4 <= f < c: q = s.sh.body((c-5)*STEP)[1]
            if c <= f < c+4: q = s.sh.body((c+4)*STEP)[1]
        return g, q
    def strokes(s, t):
        """How wide he opens, how far he has closed, and how hard he pushes. On a journey one stroke starts it and he glides. In place he makes a small one now and then to hold against the water."""
        at = lambda x: float(np.interp(t, s.T, x)); go, wide, jet = at(s.go), at(s.open), at(s.push); shut = go*.82*(1-.55*wide)
        k = math.floor(t/6.1); a = (k+.15+.45*stroke_gap(k+s.n*7))*6.1; u = t-a; e = (.24+.22*stroke_gap(k+s.n*7+50))*(1-go)*(1-min(1, float(s.amt[:, 0].max())*2))
        own = s.act.stroke(t) if s.act and hasattr(s.act, "stroke") else None
        if own: wide = max(wide, own[0]); shut = max(0.0, go*.82*(1-.85*wide)); jet = max(jet, own[1])
        wide = max(wide, e*float(smooth(u/1.0)*(1-smooth((u-.9)/.6)))); shut = max(shut, e*.7*float(smooth((u-.9)/.8)*(1-smooth((u-2.0)/2.2)))); return wide, shut, jet
    def reaching(s, t, M):
        """Each arm that points or holds something, eased so that no arm ever snaps to a new place."""
        want = {}; inv = M.inverted(); ahead = min(s.sh.end, t+LOOK)
        for j, p, w in s.sh.target(ahead):
            if j not in s.arm: d = np.array(inv @ p); d = d/np.linalg.norm(d); last = s.arm.get(j-1); s.arm[j] = max(range(ARMS), key=lambda i: d[0]*math.cos(AZ[i])*.94+d[1]*math.sin(AZ[i])*.94-.34*d[2]+(.12 if i == last else 0))
            want[s.arm[j]] = (p, w)
        if s.act:
            now = s.act.arms(t)
            for k, (p, w) in s.act.arms(ahead).items(): want[k] = (Vector(now.get(k, (p,))[0]), w)          # when to reach comes from a moment ahead, where to reach from now
        out = []
        for k in range(ARMS):
            p, w = want.get(k, (None, 0.0))
            if p is not None:          # his aim goes along with a thing that moves, and eases over to a new one
                q = np.array(p); go = q-s.mark[k]; s.mark[k] = q; s.aim[k] += go if np.linalg.norm(go) < .8 else 0; s.aim[k] = q if s.amt[k, 0] < .02 else s.aim[k]+(q-s.aim[k])*min(1, STEP/.22)
            if s.fresh: s.amt[k] = w
            for i, x in ((1, w), (0, s.amt[k, 1])): s.amt[k, i] += float(np.clip((x-s.amt[k, i])*STEP/.18, -STEP/REACH, STEP/REACH))
            if s.amt[k, 0] > .004: out.append((k, np.array(inv @ Vector(s.aim[k]))/SIZE, float(s.amt[k, 0])*.96))
        return out
    def step(s, f, skin):
        t = f*STEP; g, q = s.pose(f); M = Matrix.LocRotScale(g, q, None); Z = np.array(M); Z[:3, 3] /= SIZE
        s.fresh = s.f is None or f in s.cuts
        if s.fresh: s.o.arms = None; s.o.time = None; s.o.Y1 = None; s.o.D[:] = 0; s.o.DV[:] = 0
        s.at = g.copy(); wide, shut, jet = s.strokes(t); reach = s.reaching(t, M); water = lambda P, _: s.sh.tide.speed(P.reshape(-1, 3)*SIZE, np.full(P.size//3, t)).reshape(P.shape)*(1.15/SIZE)
        s.paint(t); s.o.step(t, STEP, Matrix(Z), dict(wide=wide, shut=shut, jet=jet, fill=wide, glide=float(np.interp(t, s.T, s.go)), reach=reach), water, skin=skin); s.f = f
        if skin:
            for e in s.o.eyes: e.matrix_world = s.big @ e.matrix_world
    def paint(s, t):
        """What his skin shows. An act can ask for charges of light, for pale clouds and for the color of stone."""
        k = s.act.skin(t) if s.act and hasattr(s.act, "skin") else {}; arcs = [x for x in k.get("charge", ()) if 0 <= t-x[0] <= x[1]][:2]; A = [((t-a)/d, p) for a, d, p in arcs]+[(None, 0)]*2; on, off = k.get("stone", (0.0, 0.0)); drift = .22*max(0, math.sin(t*.37+s.n))
        s.live.set(A[0], A[1], max(k.get("cloud", 0.0), drift), (on if off < 1 else 0, off if off < 1 else 0), moods.COLORS[k.get("mood", "moss")]); hid = on*(1-off)*(k.get("mood", "moss") == "moss");          # his eyes only go dark when he hides
        s.hide.default_value = float(smooth(hid*1.6)); far = (Vector(s.sh.camera(max(0.0, t))[0])-s.pose(max(0, s.f or 0))[0]).length; s.glow.default_value = GLOW*(1+1.1*min(1, max(0, (far-15)/22)))*float(1-.72*smooth(hid*1.6)+k.get("flash", 0.0))
    def to(s, sh, act, t, tip):
        """Bring him to time t of a section. Frames that are not wanted still have to be lived through, but only the last two seconds of them need their skin."""
        if s.n != sh.n: s.begin(sh, act)
        want = round(t/STEP); soon = int(os.environ.get("LIVED", 48))
        for f in range(-72 if s.f is None else s.f+1, want+1):
            s.step(f, f >= want-soon)
            if act and f != want and f >= want-60 and f >= 0: act.at(f*STEP, tip)
