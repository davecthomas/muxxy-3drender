"""The soft Muxxy (soft_octopus.py) in the film. He takes the place of the first guide when GUIDE=new, and keeps his path, his marks and his timing.
The film says where his head is and what he points at. The arms, the skin and the strokes come from the water and from his own muscles, so they have to be worked out in order, frame by frame."""
import bpy, math, os, numpy as np
from mathutils import Matrix, Quaternion, Vector
from muxxy_film.characters.soft_octopus import Soft, ARMS, AZ, DS, N, ORG, smooth
from muxxy_film.characters.living_skin import Living
from muxxy_film.characters.touch import Touch
from muxxy_film.core.common import N as N_
LOOK = .50                          # seconds. He starts to reach this long before he must be there
GLOW = float(os.environ.get("GLOW", 2.6))          # how bright his eyes are. The city is lighter than the tank he was made in
REACH = .9                          # seconds to unroll an arm all the way
SIZE = .88                          # against the size he is built at. This gives him the first guide's bulk
HOP = 30                            # frames he takes to glide over a jump in his path
SNAP, EASY = 15.0, 13.0                # degrees a frame: a turn this fast is a snap, and the fastest he may turn once it is eased
STEP, GRIP = 1/24, 5.3              # seconds a step, and how far along an arm things are held, in metres
def stroke_gap(k): r = math.sin(k*127.1+3.7)*43758.5453; return r-math.floor(r)
class Sunbeam:
    """Rippling sunlight that falls on him alone while he matches his surroundings. He may take on the color of a wall in deep shade, and then only light and shadow show that he is there. It comes from where the sun is, so his underside stays dark."""
    FAR, POWER = 40.0, float(os.environ.get("BEAM", .5))          # how far off it hangs, and how strong it is against the open sun
    def __init__(s, c, parts):
        d = bpy.data.lights.new("Sunlight on Muxxy", "SPOT"); d.color = (1, .93, .76); d.spot_size = math.radians(30); d.spot_blend = .4; d.shadow_soft_size = .15; s.o = o = bpy.data.objects.new(d.name, d); c.objects.link(o); o.rotation_mode = "QUATERNION"; o.visible_volume_scatter = False
        k = bpy.data.collections.new("Muxxy, lit"); [k.objects.link(q) for q in parts]; o.light_linking.receiver_collection = k; o.light_linking.blocker_collection = k; d.use_nodes = True; d.node_tree.nodes.clear(); n = N_(d.node_tree); I = n("ShaderNodeNewGeometry").outputs["Incoming"]; s.ax = [n("ShaderNodeVectorMath", {"operation":"DOT_PRODUCT"}, i0=I) for _ in range(2)]; s.t = n("ShaderNodeValue")
        v = n("ShaderNodeCombineXYZ", X=s.ax[0].outputs["Value"], Y=s.ax[1].outputs["Value"]).outputs[0]; M = lambda op, a, b=0.0, c_=0.0: n("ShaderNodeMath", {"operation":op}, i0=a, i1=b, i2=c_).outputs[0]
        net = lambda sc, sp: M("MAXIMUM", M("SUBTRACT", 1.0, M("MULTIPLY", M("ABSOLUTE", M("SUBTRACT", n("ShaderNodeTexNoise", {"noise_dimensions":"4D"}, Vector=v, W=M("MULTIPLY", s.t.outputs[0], sp), Scale=sc, Detail=1.0, Distortion=.6).outputs[0], .5)), 7.0)), 0.0)          # bright lines that wander and cross, as under moving water
        n("ShaderNodeOutputLight", Surface=n("ShaderNodeEmission", Strength=M("MULTIPLY_ADD", M("ADD", net(26.0, .55), net(41.0, .8)), .85, .45)).outputs[0])
    def aim(s, p, sun, t, k):
        s.o.hide_render = k < .004
        if s.o.hide_render: return
        s.o.location = p+sun*s.FAR; q = s.o.rotation_quaternion = (-sun).to_track_quat("-Z", "Y"); R = q.to_matrix(); s.t.outputs[0].default_value = t; s.o.data.energy = s.POWER*105*s.FAR**2*k
        for a, i in zip(s.ax, (0, 1)): a.inputs[1].default_value = R.col[i]
class Guide:
    def __init__(s, c, fps=24):
        s.city = list(bpy.context.scene.objects); s.live = Living(); s.o = Soft("Muxxy", c, "flesh", living=s.live); s.parts = [s.o.body, s.o.suck, *s.o.eyes]; s.big = Matrix.Scale(SIZE, 4); s.n = None; s.sea = None; s.beam = Sunbeam(c, s.parts); look = s.o.eyes[1].data.materials[0].node_tree.nodes; s.glow, s.hide = look["Glow"].outputs[0], look["Hide"].outputs[0]
        for q in (s.o.body, s.o.suck): q.matrix_world = s.big
    def tip(s, k):
        """Where arm k holds things."""
        return Vector(s.o.joints[k][min(N-1, int(GRIP/SIZE/DS))]*SIZE)
    def begin(s, sh, act):
        """A new section: plan when he strokes, from how fast his path moves."""
        s.n, s.sh, s.act, s.f, s.arm, s.fresh, s.amt, s.aim, s.mark = sh.n, sh, act, None, {}, True, np.zeros((ARMS, 2)), np.zeros((ARMS, 3)), np.zeros((ARMS, 3)); T = s.T = np.arange(-4, sh.end+2, 1/12); s.o.arms = None
        s.stone = Touch(s.city, act.c.objects if act else ()); s.held = ()
        def touch(P, U, R, fresh): Q = s.stone(P*SIZE, R*SIZE, s.held, fresh, STEP)/SIZE; s.free = P; return Q
        s.o.touch = touch if os.environ.get("TOUCH", "1") == "1" else None; B = [sh.body(max(0, t)) for t in T]; P = np.array([tuple(b[0]) for b in B]); s.P = P; go = np.array([1-b[2] for b in B]); w = np.hanning(9)[1:-1]; w /= w.sum(); soft = lambda x: np.convolve(np.pad(x, 3, mode="edge"), w, "valid"); s.go = soft(go)
        later = np.interp(T+.75, T, s.go); s.open = soft(np.clip(1.5*(later-s.go), 0, 1)); s.push = soft(np.clip(np.gradient(s.go, 1/12)*.9, 0, 1))
        G = np.array([tuple(sh.body(max(0, f*STEP))[0]) for f in range(int(sh.end/STEP)+3)]); go = np.diff(G, axis=0); s.cuts = [i+2 for i in np.flatnonzero(np.linalg.norm(np.diff(go, axis=0), axis=1) > 1.6) if np.linalg.norm(go[i+1]) > 1.6]          # frames where his path jumps to another place
        cam = lambda f: sh.camera(max(0.0, f*STEP))[0]; s.joins = list(s.cuts); s.hops = [(c, Vector(2*G[c-1]-G[c-2]-G[c])) for c in s.cuts if (cam(c)-cam(c-1)).length < 1]; s.cuts = [c for c in s.cuts if c not in dict(s.hops)]          # when the camera stays where it is, a jump would show, so he glides over instead
        s.Q = {}; s.ease_turns()
    def ease_turns(s):
        """The path can turn him on the spot when he sets off: up to 97 degrees in one frame. Around each such snap he rolls into the turn over about half a second instead. In the reef (section 21) he whips round on purpose."""
        n = int(s.sh.end/STEP)+3; s.Q = {}; ends = [0, *s.cuts, n]
        if s.n == 21: return
        for a, b in zip(ends, ends[1:]):
            q = np.array([tuple(s.pose(f)[1]) for f in range(a, b)])
            for i in range(1, len(q)): q[i] *= 1 if q[i] @ q[i-1] >= 0 else -1
            turn = lambda x: 2*np.degrees(np.arccos(np.clip(np.abs((x[1:]*x[:-1]).sum(1)), 0, 1))); hit = np.flatnonzero((turn(q) > SNAP) | np.isin(np.arange(a+1, b), [c for c, _ in s.hops]))
            if not len(hit): continue
            i = np.arange(len(q)); k = 1-smooth((np.abs(i[:, None]-hit[None]-.5).min(1)-14)/8)          # how much of the eased turn he takes: all of it near the snap, none of it 22 frames away
            for wide in (5, 6.5, 8, 10, 12, 15):          # frames. Wider until no frame turns him too far
                g = np.exp(-.5*(np.arange(-3*wide, 3*wide+1)/wide)**2); g /= g.sum(); m = len(g)//2; e = np.stack([np.convolve(np.pad(q[:, c], m, mode="edge"), g, "valid")[:len(q)] for c in range(4)], 1); e /= np.maximum(np.linalg.norm(e, axis=1), 1e-6)[:, None]
                r = np.array([tuple(Quaternion(x).slerp(Quaternion(y if x @ y >= 0 else -y), float(w))) if w < 1 else y for x, y, w in zip(q, e, k)])
                if turn(r).max() < EASY: break
            s.Q.update({a+int(j): Quaternion(r[j]) for j in np.flatnonzero(k > 0)})
    def pose(s, f):
        """Where his head is. The path works out his lean from its own speed, which means nothing across a cut, so there he keeps the lean from just before or just after it."""
        g, q, _ = s.sh.body(max(0.0, f*STEP))
        for c in getattr(s, "joins", s.cuts):
            if c-4 <= f < c: q = s.sh.body((c-5)*STEP)[1]
            if c <= f < c+4: q = s.sh.body((c+4)*STEP)[1]
        q = getattr(s, "Q", {}).get(f, q)
        for c, off in s.hops: g = g+off*(1-float(smooth((f-c+1)/HOP))) if f >= c else g
        return (g+s.act.aside(f*STEP) if hasattr(s.act, "aside") else g), q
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
            now = s.act.arms(t); s.held = tuple(now)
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
        if skin: s.beam.aim(g+Vector((0, 0, -1.5)), s.sea.dir if s.sea else Vector((.3, -.4, .87)), t, float(smooth(s.hid*1.2))*(max(.35, s.act.day(t)) if s.act else 1))
        if skin:
            for e in s.o.eyes: e.matrix_world = s.big @ e.matrix_world
    def paint(s, t):
        """What his skin shows. An act can ask for charges of light, for pale clouds and for the color of stone."""
        k = s.act.skin(t) if s.act and hasattr(s.act, "skin") else {}; arcs = [x for x in k.get("charge", ()) if 0 <= t-x[0] <= x[1]][:2]; A = [((t-a)/d, p) for a, d, p in arcs]+[(None, 0)]*2; on, off = k.get("stone", (0.0, 0.0)); drift = .22*max(0, math.sin(t*.37+s.n))
        s.live.set(A[0], A[1], max(k.get("cloud", 0.0), drift), (on if off < 1 else 0, off if off < 1 else 0), k.get("place", "stone")); hid = s.hid = on*(1-off); s.hide.default_value = float(smooth(hid*1.6)); far = (Vector(s.sh.camera(max(0.0, t))[0])-s.pose(max(0, s.f or 0))[0]).length; s.glow.default_value = GLOW*(1+1.1*min(1, max(0, (far-15)/22)))*float(1-.85*smooth(hid*1.6)+k.get("flash", 0.0))
    def to(s, sh, act, t, tip):
        """Bring him to time t of a section. Frames that are not wanted still have to be lived through, but only the last two seconds of them need their skin."""
        if s.n != sh.n: s.begin(sh, act)
        want = round(t/STEP); soon = int(os.environ.get("LIVED", 48))
        for f in range(-72 if s.f is None else s.f+1, want+1):
            s.step(f, f >= want-soon)
            if act and f != want and f >= want-60 and f >= 0: act.at(f*STEP, tip)
