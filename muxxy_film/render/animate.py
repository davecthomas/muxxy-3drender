"""Animate a scene from its recorded narration.
blender -b FILE.blend -P muxxy_film/render/animate.py -- OUT WIDTH SAMPLES FPS LIMIT scene [scene ...]      WIDTH 0 only checks the paths and writes the sound cues.
The camera reaches each storyboard frame on its cue word. The guide swims with it, and points one arm at each thing as the narration names it."""
import sys, os, time, json, shutil; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.abspath(f"{__file__}/../../.."))
from muxxy_film.core.common import *; from muxxy_film.sets.ruin import warp; from muxxy_film.characters import octopus; from muxxy_film.shots import film; from muxxy_film.fx import water; from muxxy_film.characters import life; from muxxy_film.fx import tide; from muxxy_film.shots import cues, acts; from muxxy_film.props import names; import numpy as np
from muxxy_film.shots import acts2, acts3, acts4, acts5, acts6
A = sys.argv[sys.argv.index("--")+1:]; OUT, W, SMP, FPS, LIMIT = A[0], int(A[1]), int(A[2]), int(A[3]), float(A[4]); NS = [int(x) for x in A[5:]]; LEAD, TAIL = 1.0, 1.2
TL = json.load(open(f"{ROOT}/data/timeline.json")); WORDS = json.load(open(f"{ROOT}/data/words.json")); UPV = Vector((0,0,1))
ease = lambda t: (lambda x: x*x*x*(x*(6*x-15)+10))(min(1.0, max(0.0, t)))
def said(n, phrase, frm=0):
    T = [cues.norm(w[0]) for w in WORDS[f"{n:02d}"]]; q = [cues.norm(x) for x in phrase.split()]; i = next((i for i in range(frm, len(T)-len(q)+1) if T[i:i+len(q)] == q), None); return (None, frm) if i is None else (LEAD+WORDS[f"{n:02d}"][i][1], i)
LIFE = {1:[("whale",0),("manta",3),("fish",5),("fish",6),("fish",8),("crab",8)],2:["fish","crab","crab","jelly","eel"],3:["fish","crab","jelly"],4:["manta","fish","crab"],5:["eel","fish","jelly"],6:["fish","fish"],7:["eel","fish","crab"],8:["jelly","fish","fish"],9:["fish","eel"],10:["crab","fish","jelly","angler","jelly"],
        11:["fish","manta","crab"],12:["fish","jelly"],13:["fish","manta","crab"],14:["jelly","jelly","crab","fish"],15:["whale","fish","manta"],16:["fish","jelly","jelly","manta"],17:["jelly","jelly","eel","fish"],18:["fish","crab","jelly"],19:["whale","manta","manta"],20:["fish"],21:[],22:["fish","jelly"]}
S = bpy.context.scene; c = coll("Shot")
if W: S, c = water.stage(W, SMP); S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = int(os.environ.get("QUAL", 93)); S.render.use_persistent_data = True
if os.environ.get("CLIP_CPU"): S.cycles.device = "CPU"
cam = camera("Film camera", (0,0,0), (0,1,0), 24, c); S.camera = cam; cam.rotation_mode = "QUATERNION"
_o = bpy.data.objects["Octopus"]; _c = _o.users_collection[0]; [bpy.data.objects.remove(o, do_unlink=True) for o in (*_o.children_recursive, _o)]          # the guide is made fresh from octopus.py, so it can change without a new city
[bpy.data.materials.remove(m) for m in [bpy.data.materials.get("Octopus skin")] if m]; rig = octopus.make("Octopus", _c); PALE = bpy.data.materials["Octopus skin"].node_tree.nodes["Blanch"]; rig.name = "Octopus"; rig.rotation_mode = "QUATERNION"; bones = list(rig.pose.bones); PR, WMK = bpy.data.objects["Pull request"], bpy.data.objects["Wordmark"]; guide_all = [rig, *rig.children_recursive]
from muxxy_film.render import patch
SOFT, OLD_ONE = None, [o for o in guide_all if o is not rig]
if os.environ.get("GUIDE", "first") == "new":          # the soft Muxxy takes over. The first one stays in the scene, unseen
    from muxxy_film.characters.guide import Guide; SOFT = Guide(_c); [setattr(o, "hide_render", True) for o in guide_all]; guide_all += SOFT.parts
GONE = ("PRIVATE","AGENT CHAT","DECISION","SHAFT AGENT CHAT","GATE FREE SANDBOX","aq edge-chat","cable chat-","cable worker-chat","name chatroom.","name run_service.chatroom")          # signs and pipes of what Muxxy no longer has, or that are named better now
GONE = [o for o in S.objects if o.name.startswith(GONE)]
def clear(on):
    """Hide them. A patched frame keeps them, because the old frame round the patch has them too."""
    for o in GONE: o.hide_render = on
clear(True)
GROW = ("Barnacles","Tufts","Wall coral","Algae","Coral","Sponges","Kelp","Rubble","Floor weed","kit "); hidden = [o for o in S.objects if (o.hide_render and o not in guide_all) or o.name.startswith(("Sandbox lid",))]          # not the first guide: patch.py measures where he was, and Blender does not move what is hidden from the viewport
def solid():
    """Hide what light and swimmers pass through, so rays only meet stone."""
    for o in guide_all+hidden: o.hide_viewport = True
    for o in [WMK, *WMK.children, PR, *PR.children]: o.hide_viewport = True
    for o in S.objects:
        if o.name.startswith(GROW) or o.name.startswith("Water "): o.hide_viewport = True
    bpy.context.view_layer.update(); return bpy.context.evaluated_depsgraph_get()
def show():
    for o in S.objects:
        if o not in hidden: o.hide_viewport = False
    bpy.context.view_layer.update()
DIR = [Vector(v).normalized() for v in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(1,1,1),(-1,1,1),(1,-1,1),(-1,-1,1),(1,1,-1),(-1,1,-1),(1,-1,-1),(-1,-1,-1))]
class Way:
    """Rays against the stone."""
    def __init__(s): s.dg = solid()
    def room(s, p, r): return min([(h[1]-p).length for h in (S.ray_cast(s.dg, p, d, distance=r) for d in DIR) if h[0]], default=r)
    def open(s, a, b, end=.97):
        """True when b can be seen from a. Glass is solid to the guide, and it does not hide anything."""
        d = b-a; u = d.normalized(); far = d.length*end; p = a
        while far > 0:
            h = S.ray_cast(s.dg, p, u, distance=far)
            if not h[0]: return True
            if not h[4].name.startswith("Sandbox glass"): return False
            k = (h[1]-p).length+.02; p = p+u*k; far -= k
        return True
def look_q(p, q): d = q-p; return d.to_track_quat("-Z","Y") if abs(d.normalized().z) < .985 else Quaternion((1,0,0,0))
def spline(P, u):
    L = [0]; [L.append(L[-1]+max(.01, (b-a).length)) for a, b in zip(P, P[1:])]; x = u*L[-1]; i = min(len(P)-2, max(0, next((j for j in range(len(P)-1) if x <= L[j+1]), len(P)-2))); h = L[i+1]-L[i]; v = (x-L[i])/h
    d = lambda j: ((P[j+1]-P[j-1])/(L[j+1]-L[j-1]) if 0 < j < len(P)-1 else (P[1]-P[0])/(L[1]-L[0]) if j == 0 else (P[-1]-P[-2])/(L[-1]-L[-2]))*h
    a, b = P[i], P[i+1]; return a*(2*v**3-3*v*v+1)+d(i)*(v**3-2*v*v+v)+b*(3*v*v-2*v**3)+d(i+1)*(v**3-v*v), i, v
ACT = {}
PH = 37.3                                    # seconds between one scene's strokes and the next one's, so that no two scenes swim alike
class Shot:
    def __init__(s, n, way):
        s.sc = next(x for x in film.SCENES if x["n"] == n); s.n = n; s.own = getattr(acts.ACTS.get(n), "track", None);          # an act may bring its own path for the guide and the camera
        T = TL[str(n)]; ln = T["end"]-T["start"]; s.end = min(LIMIT, LEAD+ln+(5.0 if n == 19 else TAIL)); F = s.F = s.sc["frames"]; at = {q["shot"]: q["at"]-T["start"]+LEAD for q in T["cues"] if q["shot"]}
        s.K = [0.0]
        for f in F[1:]: s.K.append(max(at.get(f["id"], s.K[-1]+6)+f.get("late", 0), s.K[-1]+(2.0 if "go" in f or "cut" in f else 4.6)))
        D = acts.shift(); wp = lambda f, p: Vector(p)+D if f.get("stage") else warp(p)          # a stage keeps its measurements, the city bends them
        s.C = [wp(f, f["cam"]) for f in F]; s.Q = [look_q(wp(f, f["cam"]), wp(f, f["look"])) for f in F]; s.L = [f["lens"] for f in F]; s.seg = []; s.far = []
        for i in range(len(F)-1):
            V = [(warp(a), look_q(warp(a), warp(b))) for a, b in film.VIA.get(F[i+1]["id"], ())]; P = [s.C[i]]+[v[0] for v in V]+[s.C[i+1]]; Q = [s.Q[i]]+[v[1] for v in V]+[s.Q[i+1]]; gap = s.K[i+1]-s.K[i]; dist = sum((b-a).length for a, b in zip(P, P[1:])); turn = sum(math.degrees(a.rotation_difference(b).angle) for a, b in zip(Q, Q[1:])); s.far.append(max(1, dist)); s.seg.append((P, Q, .02 if F[i+1].get("cut") else min(gap*.93, F[i+1].get("go") or max(3.4, dist/7.5, turn/26))))
        s.W = [wp(f, f["guide"]["at"]) for f in F]; s.off = [q.inverted() @ (wp(f, f["guide"]["at"])-p) for f, p, q in zip(F, s.C, s.Q)]
        s.P = []; k = 0
        for phrase, tgt, nm in (() if n == 1 else film.POINTS.get(n, ())):
            t, k = said(n, phrase, k)
            if t is not None and t < s.end+.5: s.P.append((t, warp(tgt), nm))
        i = max(range(len(F)), key=lambda i: (s.K[i+1] if i+1 < len(F) else s.end)-s.K[i]); r = s.Q[i] @ Vector((1,0,0)); s.tide = tide.Tide(math.atan2(r.y, r.x)+.35, n*PH)          # the swell runs mostly across the longest shot
        s.scale = np.ones(1); s.fit(way)
    def camera(s, t):
        if s.own: return s.own.camera(t)
        i = max(0, sum(k <= t for k in s.K)-1)
        if i == len(s.K)-1:
            u = t-s.K[i]; f = s.Q[i] @ Vector((0,0,-1)); p, q, l = s.C[i]+f*(1.6*(1-math.exp(-u*.07))), s.Q[i], s.L[i]
        else:
            P, Q, d = s.seg[i]; gap = s.K[i+1]-s.K[i]; cr = min(.05, 1.1/s.far[i]); u = cr*(t-s.K[i])/gap+(1-cr)*ease((t-(s.K[i+1]-d))/d); p, j, v = spline(P, u); q = Q[j].slerp(Q[j+1], v*v*(3-2*v)); l = s.L[i]+(s.L[i+1]-s.L[i])*u
        return p+Vector((.09*math.sin(t*.8), .06*math.sin(t*.6+1), .09*math.sin(t*.95+2))), q @ Quaternion((0,0,1), .010*math.sin(t*.7)), l
    def mix(s, t):
        i = max(0, sum(k <= t for k in s.K)-1)
        if i == len(s.K)-1: return i, i, 0.0
        P, Q, d = s.seg[i]; return i, i+1, ease((t+(.35 if d > .1 else 0)-(s.K[i+1]-d))/d)
    def raw(s, t, k=1.0):
        a, b, u = s.mix(t); p, q, _ = s.camera(t)
        if s.own: return s.own.guide(t), p, q
        if s.F[a].get("stage") and s.F[b].get("stage"): return s.W[a].lerp(s.W[b], u), p, q          # on a stage it keeps its mark
        return p+q @ (s.off[a].lerp(s.off[b], u)*k), p, q
    def fit(s, way):
        """Keep the guide out of the stone and in sight: bring it nearer the camera where the water is tight."""
        s.dt = .25; ts = np.arange(-3, s.end+1.5, s.dt); v = []
        for t in ts:
            for k in (.86, .78, .70, .6, .5, .42, .34):
                g, p, q = s.raw(max(0, t), k); r = 1.9*min(1, k+.25)
                if way.room(g, r) >= r and way.open(p, g, 1): break
            v.append(k)
        v = np.array(v); m = np.array([v[max(0, i-3):i+4].min() for i in range(len(v))]); w = np.hanning(9)[1:-1]; w /= w.sum(); s.scale = np.convolve(np.pad(m, 3, mode="edge"), w, "valid"); s.tight = float(m.min())
        s.bad = {}
        for t in np.arange(0, s.end, .2):
            p, q, _ = s.camera(t); o = s.raw(t, float(np.interp(t, ts, s.scale)))[0]
            for who, x, r in (("cam", p, .8), ("guide", o, 1.2)):
                for d in DIR:
                    h = S.ray_cast(way.dg, x, d, distance=r)
                    if h[0]: e = s.bad.setdefault((who, h[4].name), [round(float(t), 1), 9]); e[1] = min(e[1], round((h[1]-x).length, 2))
        s.room = min((way.room(s.camera(t)[0], 1.2), round(float(t), 1)) for t in np.arange(0, s.end, .2))
    def target(s, t):
        """What it points at now, how strongly, and every pointing that is under way."""
        out = []
        for j, (a, p, nm) in enumerate(s.P):
            nx = s.P[j+1][0] if j+1 < len(s.P) else s.end+9; b = min(nx, a+5.2); w = ease((t-a+.95)/1.35)*(1-ease((t-b+.35)/1.5))
            if w > .001: out.append((j, p, w))
        return out
    def path(s, u, k):
        """The planned way through the city: where, how fast and which way."""
        g = s.raw(u, k)[0]; d = (s.raw(u+.15, k)[0]-s.raw(max(0, u-.15), k)[0])/(.15+min(u, .15)); return g, d.length, d.normalized() if d.length > 1e-4 else UPV
    def body(s, t):
        t = max(0.0, t)
        def at(u):
            u = max(0.0, u); k = float(np.interp(u, np.arange(-3, s.end+1.5, s.dt)[:len(s.scale)], s.scale)); g, sp_, dr = s.path(u, k); w_ = ease((sp_-.7)/2.0); g += Vector(s.tide.shift([g], u-.45)[0])*.85*min(1, k*1.2)+dr*(.95*w_*(octopus.surge(u+s.n*PH)-.38)*k)          # the water carries it; a stroke only when it is going somewhere
            dg = ACT[s.n].dodge(u) if s.n in ACT else None; g = g+dg[0] if dg else g
            for j, p, w in s.target(u): d = p-g; g = g+d.normalized()*min(1.0, d.length*.06)*w*k
            return g
        g = at(t); v = (at(t+.12)-at(t-.12))/.24 if t > .12 else (at(t+.12)-g)/.12; sp = s.path(t, float(np.interp(t, np.arange(-3, s.end+1.5, s.dt)[:len(s.scale)], s.scale)))[1]; tg = s.target(t); pw = max((w for *_, w in tg), default=0); hov = max(ease((2.7-sp)/1.9), .93*pw); ia, ib, _ = s.mix(t); hov = max(hov, .94) if s.F[ia].get("stage") and s.F[ib].get("stage") and not s.own else hov
        dg = ACT[s.n].dodge(t) if s.n in ACT else None; hov = min(hov, 1-dg[1]) if dg else hov
        cp = s.camera(t)[0]; d = cp-g; yaw = math.atan2(d.y, d.x)+math.pi/2+.20*octopus.drift(t*.15, 51+s.n)
        for j, p, w in tg:         # turns part of the way to what it points at
            e = p-g; y2 = math.atan2(e.y, e.x)+math.pi/2; yaw += w*max(-.55, min(.55, ((y2-yaw+math.pi) % (2*math.pi))-math.pi))*.55
        lean = UPV-Vector(s.tide.speed([g], t-.5)[0])*.17; lean.z = 1; qh = UPV.rotation_difference(lean.normalized()) @ Quaternion(UPV, yaw) @ Quaternion((1,0,0), .07*octopus.drift(t*.22, 57+s.n)); vd = v.normalized() if sp > .05 else UPV; qs = UPV.rotation_difference((vd+UPV*.12).normalized()) @ Quaternion(UPV, .45*octopus.drift(t*.17, 53+s.n)); return g, qs.slerp(qh, hov), hov
def snap(): return [(b.rotation_quaternion.copy(), b.scale.copy()) for b in bones]
ARM = {}
tip = SOFT.tip if SOFT else lambda k: rig.matrix_world @ bones[BI[f"arm{k}.13"]].tail
BI = {b.name: i for i, b in enumerate(bones)}
unfurl = lambda w, i: ease(max(0.0, min(1.0, 1.65*w-.65*i/(octopus.BONES-1))))         # an arm reaches out from the body first and the tip last, and lets go the other way
def wash(sh):
    """How the guide has been moving, twelve times a second, so that its arms can trail behind it."""
    sh.TT = np.arange(-1.5, sh.end+1, 1/12); P = np.array([tuple(sh.body(t)[0]) for t in sh.TT]); V = np.gradient(P, 1/12, axis=0); w = np.hanning(9)[1:-1]; w /= w.sum(); sh.V = np.stack([np.convolve(np.pad(V[:,i], 3, mode="edge"), w, "valid") for i in range(3)], 1)
def place(sh, t):
    if not SOFT: return place_first(sh, t)
    if patch.FROM: place_first(sh, t); sh.was = bpy.context.view_layer.update() or True
    SOFT.to(sh, ACT.get(sh.n), t, tip)
    if not patch.FROM or patch.whole(sh.n, round(t*FPS)): rig.location = SOFT.at
def place_first(sh, t):
    if not hasattr(sh, "V"): wash(sh)
    g, q, k = sh.body(t); qi = q.inverted()
    n_ = octopus.BONES; b = t-.10-1.0*np.arange(n_)/(n_-1); f = sh.tide.speed(np.tile(np.array(g), (n_, 1)), b)*1.45-np.stack([np.interp(b, sh.TT, sh.V[:,i]) for i in range(3)], 1)*.30; l = np.linalg.norm(f, axis=1); f *= (1.6*np.tanh(l/1.6)/np.maximum(l, 1e-6))[:, None]; W_ = [qi @ Vector(x) for x in f]
    flow = lambda u: W_[round(u*(n_-1))]          # the water passing each part of an arm. The tips feel it last
    rig.location = g; rig.rotation_quaternion = q; bpy.context.view_layer.update(); tt = t+sh.n*PH; NV = ACT[sh.n].nerves(t) if sh.n in ACT else {}; octopus.pose(rig, tt, "swim", flow=flow, dash=NV.get("dash", 0)); a = snap(); PALE.outputs[0].default_value = .85*NV.get("flare", 0)+.35*NV.get("dash", 0); TG = sh.target(t); octopus.pose(rig, tt, "hover", flow=flow, flare=NV.get("flare", 0), calm=max((w for *_, w in TG), default=0)); h = snap(); R = [(x[0].slerp(y[0], k), x[1].lerp(y[1], k)) for x, y in zip(a, h)]; inv = rig.matrix_world.inverted()
    for j, p, w in TG:
        if (sh.n, j) not in ARM: d = ((inv @ p)-Vector((0,0,-.3))).normalized(); last = ARM.get((sh.n, j-1)); ARM[(sh.n, j)] = max((i for i in range(octopus.ARMS)), key=lambda i: octopus.arm_dir(i).dot(d)+(.12 if i == last else 0))
        arm = ARM[(sh.n, j)]; octopus.pose(rig, tt, "hover", point_at=p, point_arms=[arm], wave=.55)
        for i, b in enumerate(bones):
            if b.name.startswith(f"arm{arm}."): R[i] = (R[i][0].slerp(b.rotation_quaternion, unfurl(w, int(b.name[-2:]))), R[i][1])
    AC = ACT.get(sh.n)
    for arm, (p, w) in (AC.arms(t).items() if AC else ()):
        octopus.pose(rig, tt, "hover", point_at=p, point_arms=[arm], wave=.45)
        for i, b in enumerate(bones):
            if b.name.startswith(f"arm{arm}."): R[i] = (R[i][0].slerp(b.rotation_quaternion, unfurl(w, int(b.name[-2:]))), R[i][1])
    for b, (r_, s_) in zip(bones, R): b.rotation_quaternion = r_; b.scale = s_
    bpy.context.view_layer.update(); return k
def habitat(sh, way):
    """Find clear water for each animal: in view, away from the guide and from what is being shown."""
    r = np.random.RandomState(sh.n*13+2); out = []; dep = dict(fish=(13,27), jelly=(7,18), manta=(20,42), eel=(6,13), whale=(62,105), angler=(11,20)); vel = dict(fish=1.5, jelly=.12, manta=1.9, eel=.7, whale=2.4, angler=.25); rad = dict(fish=1.6, jelly=1.4, manta=3.0, eel=.9, whale=0, angler=1.2)
    seen = [(t, *sh.camera(t), sh.body(t)[0]) for t in np.arange(0, sh.end, .6)]
    def crosses(a, v, tm):
        """Whether it would swim in front of the guide at any moment."""
        for t, p, q, l, g in seen:
            w = q.inverted() @ (a+v*(t-tm)-p); go = q.inverted() @ (g-p); hw = 18/l
            if w.z < -.5 and go.z < -.5 and -w.z < -go.z+1.5 and abs(w.x/-w.z-go.x/-go.z)/hw < .30+1.6/-w.z/hw and abs(w.y/-w.z-go.y/-go.z)/hw/.5625 < .55: return True
        return False
    for q_, kind in enumerate(LIFE[sh.n]):
        best = None; keys = [i for i, k in enumerate(sh.K) if k < sh.end-1]
        if isinstance(kind, tuple): kind, i = kind; keys = [i] if i in keys else keys
        for tr in range(260):
            i = keys[(tr+q_) % len(keys)]; stay = (sh.K[i+1] if i+1 < len(sh.K) else sh.end); tm = max(1.5, min(sh.end-1, (sh.K[i]+min(stay, sh.end))/2)); p, q, l = sh.camera(tm); hw = 18/l
            if kind == "crab":
                d = q @ Vector((r.uniform(-.75,.75)*hw, r.uniform(-.55,.1)*hw, -1)).normalized(); h = S.ray_cast(way.dg, p, d, distance=24)
                if not h[0] or h[2].z < .6 or (h[1]-p).length < 4.5: continue
                e = Vector((r.normal(), r.normal(), 0)).normalized(); P = []
                for u in np.linspace(-1.6, 1.6, 9): g = S.ray_cast(way.dg, h[1]+e*u+UPV*1.2, -UPV, distance=2.4); P.append(g[1] if g[0] else None)
                if any(x is None for x in P) or max(abs(P[k].z-P[k+1].z) for k in range(8)) > .34: continue
                best = (0, tm, P, None); break
            x, y = r.uniform(-.88,.88), r.uniform(-.25 if kind != "whale" else .15, .82); z = r.uniform(*dep[kind]); o = Vector((x*hw, y*hw*.5625, -1))*z; a = p+q @ o; g = sh.body(tm)[0]; go = q.inverted() @ (g-p); gx, gy = go.x/-go.z/hw, go.y/-go.z/hw/.5625
            if math.hypot(x-gx, (y-gy)*.6) < .36: continue
            side = q @ Vector((1,0,0)); hd = (side*r.choice((-1,1))+(q @ Vector((0,0,-1)))*r.uniform(-.45,.45)); hd.z *= .3; hd.normalize(); v = vel[kind]; span = min(7, sh.end/2); Z = [a+hd*v*u for u in np.linspace(-span, span, 7)]
            if kind != "whale" and (min(way.room(w, rad[kind]) for w in Z) < rad[kind] or sum(way.open(sh.camera(max(0, min(sh.end, tm+u)))[0], w, 1) for w, u in zip(Z, np.linspace(-span, span, 7))) < 5): continue
            tg = [q.inverted() @ (w-p) for _, w, _ in sh.P if (w-p).length < 60]; sc = sum(max(0, (.4 if kind == "fish" else .62)-math.hypot(o.x/z/hw+w.x/w.z/hw, .6*(o.y/z+w.y/w.z)/hw/.5625)) for w in tg if w.z < -1)
            if kind in ("eel","manta","jelly","angler") and crosses(a, hd*v, tm): sc += 5
            if best is None or sc < best[0]: best = (sc, tm, a, hd*v)
            if sc == 0: break
        out.append((kind, best))
    return out
def animals(sh, H):
    out = []
    for q_, (kind, b) in enumerate(H):
        if b is None: continue
        _, tm, a, v = b; sd = sh.n*10+q_
        if kind == "crab":
            def path(t, P=a, tm=tm): u = 4+3.6*math.sin((t-tm)*.34); i = max(0, min(7, int(u))); return P[i].lerp(P[i+1], u-i)
            o = life.Crab(c, sd); out.append(lambda t, o=o, path=path, z=.42+.25*((sd*7) % 5)/5: o.pose(path, t, z)); continue
        up, amp, w = Vector((0,0,1)), dict(fish=.9, jelly=.25, manta=1.2, eel=.35, whale=.8, angler=.1)[kind], dict(fish=.5, jelly=.2, manta=.3, eel=.8, whale=.15, angler=.3)[kind]; sd_ = v.cross(up).normalized()
        path = lambda t, a=a, v=v, tm=tm, amp=amp, w=w, sd_=sd_, ph=sd, w8=dict(fish=.35, jelly=.95, manta=.3, eel=.35, whale=.05, angler=.5)[kind]: a+v*(t-tm)+Vector(sh.tide.shift([a], t)[0]-sh.tide.shift([a], tm)[0])*w8+(up*.6*math.sin(t*w+ph)+sd_*math.sin(t*w*.7+ph*2))*amp-(up*.6*math.sin(tm*w+ph)+sd_*math.sin(tm*w*.7+ph*2))*amp
        if kind == "fish": o = life.Fish(c, 46+sd % 5*16, (.34,.42,.5)[sd % 3], sd, (("#25343a","#b9c6c2"),("#6b3a12","#e0a24a"),("#1c2f4a","#7fb2c8"))[sd % 3]); out.append(lambda t, o=o, path=path: o.at(path, t))
        else: o = life.KIND[kind](c, sd); z = dict(jelly=.7+.5*((sd*3) % 7)/7, manta=1.0+.3*(sd % 3), eel=1.0, whale=1.35, angler=1.25)[kind]; out.append(lambda t, o=o, path=path, z=z: o.pose(path, t, z))
    return out
os.makedirs(OUT, exist_ok=True); names.settle(); way = Way(); SH = [Shot(n, way) for n in NS]; HB = {s.n: habitat(s, way) for s in SH}
for s in SH: print("PATH", s.n, f"{s.end:.1f}s", "keys", [round(k, 1) for k in s.K], "camera room", round(s.room[0], 2), "at", s.room[1], "guide nearest", round(s.tight, 2), "points", len(s.P), "life", [(k, b is not None, b and ("CROSSES" if b[0] >= 5 else "clear")) for k, b in HB[s.n]], "TOUCH", s.bad, flush=True)
show()
if W:
    for s in SH:
        if s.n in acts.ACTS: ACT[s.n] = a = acts.ACTS[s.n](s, c, lambda n, q: said(n, q)[0]); a.lit_names = names.Names(s.n, c, lambda n, q: said(n, q)[0]); s.P = [p for p in a.points if p[0] < s.end+.5] if a.points else s.P; [setattr(o, "hide_render", True) for o in c.objects if o.type == "MESH" and not o.name.startswith("Water ")]
def sounds(s, near, births):
    J = []
    for b in births:
        p, q, _ = s.camera(b[0]); d = near(b[0])[0]-p; J.append([round(b[0], 3), round(b[1], 4), round(float(d.dot(q @ Vector((1,0,0)))/d.length*1.6), 2), round(d.length, 1)])
    json.dump(dict(scene=s.n, end=round(s.end, 2), lead=LEAD, bubbles=J, points=[[round(t, 2), nm] for t, _, nm in s.P], keys=s.K), open(f"{OUT}/{s.n:02d}.json", "w"))
def trail(s):
    TT = np.arange(-3, s.end+.5, 1/12); track = []
    for t in TT:
        g, q, k = s.body(t); M = Matrix.LocRotScale(g, q, None); (p1, w1), (p2, w2) = [((M @ Vector(a)), (M.to_3x3() @ Vector(b)).normalized()) for a, b in (((0,-.62,-.18),(0,-.35,-1)),((.74,.10,.12),(1,.25,.35)))]; track.append((p1.lerp(p2, k), w1.slerp(w2, k) if w1.dot(w2) > -.99 else w1))
    near = lambda t: track[int(min(len(track)-1, max(0, round((t+3)*12))))]; return near, water.Bubbles.births(-2.5, s.end, 1.0)
for s in SH: s.near, s.births = trail(s); s.births = [(b[0]-s.n*PH, *b[1:]) for b in water.Bubbles.births(-2.5+s.n*PH, s.end+s.n*PH, 1.0)]; s.births = sorted(s.births+(ACT[s.n].gasp() if s.n in ACT and ACT[s.n].gasp else [])); sounds(s, s.near, s.births)
if not W: sys.exit()
def pr_at(s, t):
    """Where the pull request is."""
    a, b, u = s.mix(t); fa, fb = s.F[a], s.F[b]; pa = fa.get("pr", (-31,150,6.2)); pb = fb.get("pr", pa); return warp(tuple(x+(y-x)*u for x, y in zip(pa, pb)))+Vector((0,0,.10*math.sin(t*1.1)))
# ---------- everything that moves besides the camera, the guide and the animals ----------
bub, snow, frond = water.Bubbles(c), water.Snow(c), life.Fronds(c)
beam = [spot(f"Lighthouse beam {i}", warp((30,75,61.4)), (0,0,0), c, (1,.84,.55), 2600000, 7.5, .35, .5) for i in range(2)]
sea = water.SEA; key = spot("Guide, from the sun side", (0,0,0), (0,0,1), c, (1,.93,.78), 1, 56, 1.0, .5); key.visible_volume_scatter = False
for x, y, z, col, e in ((2,100,-13,VIOLET,5200),(30,100,-13,VIOLET,5200),(16,88,-9,(.25,.8,1),2600),(-4,122,-14,CYAN,3000),(36,122,-14,AMBER,2400)): point("Hall lamp", (x,y,z), c, col, e, 1.2)
SKY = {o: o.data.energy for o in c.objects if o.type == "LIGHT" and o.name.startswith("Surface")}
FLOW = {m: bpy.data.materials[f"Flow: {m}"] for m in ("work","work water","model calls","events","stopped","stopped water")}; lvl = lambda m: m.node_tree.nodes["Level"].outputs[0]; emis = lambda m: next(x for x in m.node_tree.nodes if x.type == "EMISSION")
glow = lambda m: emis(m).inputs["Strength"]; sway = []
for o in bpy.data.objects:
    if o.name.startswith(("kit kelp","kit curtain","kit tuft")): q = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get("co", q); sway.append((o, q.reshape(-1, 3), o.name.split()[1]))
bar = [o for o in bpy.data.objects if o.name.startswith("Approval bar")]; bar0 = [o.location.copy() for o in bar]; TH = bpy.data.objects["A person's pull request"]
pupil = bpy.data.materials["Watching"]; pup = next(o for o in bpy.data.objects if o.name.startswith("Watch pupil")); pz = np.empty(len(pup.data.vertices)*3, np.float32); pup.data.vertices.foreach_get("co", pz); pz = pz.reshape(-1, 3); pcz = pz[:,2].mean()
ticks = sorted((o for o in bpy.data.objects if o.name.startswith("Watch tick")), key=lambda o: o.name); own = []
for i, o in enumerate(ticks): m = bpy.data.materials["Tick, looked"].copy(); m.name = f"Tick {i}"; o.data.materials.clear(); o.data.materials.append(m); [setattr(p, "material_index", 0) for p in o.data.polygons]; own.append(m)
stones = {}
for o in bpy.data.objects:
    if o.type == "MESH" and (o.name.split(".")[0] in ("Issue stone","Issue seam","ISSUE") or o.name.startswith("ISSUE")) and not o.name.startswith("ISSUES"): p = sum((o.matrix_world @ v.co for v in o.data.vertices), Vector())/len(o.data.vertices); stones.setdefault(round((p.y+7-1.7)/3.4), []).append((o, o.location.copy()))
issue = lambda t: Vector((-34+2.2*math.sin(t*7), -7+34*t, 30.5+5.5*math.sin(t*math.pi)-7*t))
def when(n, phrase, d=99.0): t, _ = said(n, phrase); return d if t is None else t
FLORA = []
BEND = dict(kelp=(1.9, 9.0, 1.4, .11), curtain=(.95, 4.0, 1.3, .16), tuft=(.30, 1.0, 1.3, .3))          # reach of the tip in metres at 1 m/s, at this height, how it grows with height, seconds the bend takes to climb a metre
def flora(s, t):
    """Everything rooted to the stone leans with the water at its own place, and its tips follow late."""
    p, q, _ = s.camera(t); p = np.array(p+q @ Vector((0,0,-12)))
    for i, (o, V, kind) in enumerate(sway):
        a, h0, e, lag = BEND[kind]; h = np.abs(V[:,2]); H = np.linspace(0, float(h.max())+.01, 20); sp = s.tide.speed(np.tile(p, (20, 1)), t-H*lag-.3*(i % 3)); k = a*(h/h0)**e
        Q = V.copy(); dx = k*np.interp(h, H, sp @ s.tide.way); dy = k*(.6*np.interp(h, H, sp @ np.array([-s.tide.way[1], s.tide.way[0], 0]))+.10*np.sin(t*1.5-h*.8+i)); Q[:,0] += dx; Q[:,1] += dy; Q[:,2] -= np.sign(V[:,2])*np.minimum(.5*h, (dx*dx+dy*dy)/(2*np.maximum(h, .3))); o.data.vertices.foreach_set("co", Q.ravel()); o.data.update()
    for me, P, M, g in FLORA:
        v = s.tide.speed(P+np.array([0, 0, 3.0]), t-.25); me.attributes["rot"].data.foreach_set("vector", tide.angles(tide.turn(np.stack([-v[:,1], v[:,0], 0*v[:,0]], 1)*g) @ M).astype(np.float32).ravel()); me.update()
def world(s, t):
    n = s.n; a, b, u = s.mix(t); fa, fb = s.F[a], s.F[b]; g = lambda k, d: fa.get(k, d)+(fb.get(k, d)-fa.get(k, d))*u
    dim = ACT[n].city(t) if n in ACT else 1.0
    for m in FLOW.values(): lvl(m).default_value = g("flow", 1.0)*dim
    red = 1-ease((t-when(15, "the next step")-2.2)/1.4) if n == 15 else 0.0
    for k, base in (("stopped", CYAN), ("stopped water", (.10,.62,.70,1))): emis(FLOW[k]).inputs[0].default_value = tuple(x*(1-red)+y*red for x, y in zip(base, (1,.06,.01,1)))
    dw = ACT[n].dawn(t) if n in ACT else 0.0; up = lambda v: v+(1-v)*dw
    for o, e in SKY.items(): o.data.energy = e*up(g("sky", 1.0))
    if SOFT: SOFT.sea = sea
    sea.rest.outputs[0].default_value = up(g("rest", 1.0)); sea.at(t*24); day = ACT[n].day(t) if n in ACT else 1.0; sea.level.outputs[0].default_value = day; sea.fill.data.energy = 24000*(.25+.75*day)
    PR.location = pr_at(s, t)
    for i, b_ in enumerate(beam): d0 = fa.get("beam", 238)+t*(16 if n == 15 else 9)+180*i-(60 if n == 15 else 0); al = math.radians(d0); d = Vector((math.sin(al), math.cos(al), math.tan(math.radians((-8 if i == 0 else 2))))); b_.location = warp((30,75,61.4))+d*2.2; b_.rotation_euler = d.to_track_quat("-Z","Y").to_euler()
    lift = ease((t-when(4, "You approve"))/1.8) if n == 4 else 0
    for o, l0 in zip(bar, bar0): o.location = l0+Vector((0,0,4.2*lift))
    TH.rotation_euler = (0, 0, math.radians(-20-150*(1-ease((t-when(12, "a person wrote")+.4)/2.2)) if n == 12 else -20))
    mk = next((f["mark"] for f in s.F if "mark" in f), None); mo = ease((t-when(19, "a goal tonight")+1.6)/2.2) if mk else 0
    for o in (WMK, *WMK.children): o.hide_render = mo <= .001
    if mk: WMK.location = warp(mk[:3])-Vector((0,0,3.2*(1-mo))); WMK.scale = (mk[3],)*3; WMK.rotation_euler = (math.radians(90),0,0)
    op = ease((t-when(16, "a label to"))/1.1) if n == 16 else 1; glow(pupil).default_value = .15+9.5*op*(1+.10*math.sin(t*3)); Q = pz.copy(); Q[:,2] = pcz+(Q[:,2]-pcz)*(.12+.88*op); pup.data.vertices.foreach_set("co", Q.ravel()); pup.data.update()
    lk = when(16, "As often as") if n == 16 else -9
    for i, m in enumerate(own): glow(m).default_value = .06+6.5*ease((t-lk-i*.16)/.25)
    adv = (max(0, t-when(16, "looks for")+1) if n == 16 else t*.3)*.017
    for i, L in stones.items():
        a0 = (i+.5)/10; at_ = (a0+adv) % 1; d = issue(at_)-issue(a0)+Vector((0,0,.12*math.sin(t*1.3+i*1.7)))
        for o, l0 in L: o.location = l0+d; o.hide_render = at_ > .91 or at_ < .02
    if not os.environ.get("NOSWAY"): flora(s, t)
REACH = dict(Barnacles=38, Tufts=42, Algae=62, Coral=60, Sponges=55, Kelp=95, Rubble=48); GR = {}
for o in bpy.data.objects:
    if o.name.startswith(GROW[:-1]) and o.type == "MESH" and "scl" in o.data.attributes:
        n = len(o.data.vertices); p = np.empty(n*3, np.float32); r = np.empty(n*3, np.float32); z = np.empty(n, np.float32); o.data.vertices.foreach_get("co", p); o.data.attributes["rot"].data.foreach_get("vector", r); o.data.attributes["scl"].data.foreach_get("value", z); GR[o] = (p.reshape(-1, 3), r.reshape(-1, 3), z)
def cull(s):
    """Growth is only kept where this scene's camera can see it. Beyond that the water hides it."""
    V = []; kept = 0; FLORA.clear()
    for t in np.arange(0, s.end+.4, .4): p, q, l = s.camera(t); V.append((np.array(p), np.array(q.inverted().to_matrix()), 18/l*1.18))
    for o, (P, R_, Z) in GR.items():
        far = next((d for k, d in REACH.items() if o.name.startswith(k)), 50 if "Wall" in o.name else 36); ok = np.zeros(len(P), bool)
        for p, M, hw in V:
            I = np.flatnonzero(~ok); d = P[I]-p; L = np.linalg.norm(d, axis=1); w = L < far; I, d, L = I[w], d[w], L[w]; x = d @ M.T; z = -x[:,2]; pad = 3.0; ok[I[(L < 7) | ((z > -1) & (np.abs(x[:,0]) < z*hw+pad) & (np.abs(x[:,1]) < z*hw*.5625+pad+(20 if "Kelp" in o.name else 3)))]] = True
        if s.n == 1:                     # nothing grows on the stage or up in front of the lens
            q = P-np.array(acts.STAGE); ok &= ~((np.abs(q[:,0]) < 24) & (q[:,1] > -30) & (q[:,1] < 9) & (("Kelp" in o.name) | (np.abs(q[:,0]+8) < 5)))
            if any(k in o.name for k in ("Kelp","Floor weed","Grass","Frond")): L_ = np.array(ACT[1].land); ok &= ~((np.abs(P[:,0]-L_[0]+8) < 24) & (P[:,1] > L_[1]-30) & (P[:,1] < L_[1]+(9 if "Kelp" in o.name else 4)))
            if "arnacle" not in o.name: L_ = np.array(ACT[1].land); ok &= ~((np.abs(P[:,0]-L_[0]+7) < 13) & (P[:,1] > L_[1]-18) & (P[:,1] < L_[1]+3.6) & (P[:,2] < 6))
        elif s.n in ACT and any(k in o.name for k in ("Kelp","Floor weed","Tufts","Algae")):          # nothing hangs between the lens and what is being shown
            for i, (p, q) in enumerate(zip(s.C, s.Q)):
                d = (P-np.array(p)) @ np.array(q.to_matrix()); z = -d[:,2]; hw = 18/s.L[i]; f = q @ Vector((0,0,-1)); f2 = np.array((f.x, f.y)); f2 /= np.linalg.norm(f2)+1e-6; e = P[:,:2]-np.array(p)[:2]; zf = e @ f2; xf = np.abs(e @ np.array((f2[1], -f2[0])))
                ok &= ~((zf > -2) & (zf < 15) & (xf < np.maximum(zf, 0)*hw*1.05+2.0) & (abs(f.z) < .9)) if "Kelp" in o.name else ~((z > 0) & (z < 13.5) & (np.abs(d[:,0]) < z*hw+1) & (np.abs(d[:,1]) < z*hw*.5625+2.5))
        if s.n == 21 and "Kelp" in o.name: ok &= ~((P[:,1] < -66) & (P[:,1] > -125) & (np.abs(P[:,0]+86) < 52))          # the reef needs its light
        if s.n == 6 and "Kelp" in o.name:          # one young plant stood in front of the last letter of TEMPORAL
            d = (P-np.array(s.C[0])) @ np.array(s.Q[0].to_matrix()); z = -d[:,2]; u = d[:,0]/np.maximum(z, .1)*s.L[0]/18; bad = ok & (z > 6) & (z < 30) & (u > .18) & (u < .46); ok &= ~bad
        if s.n == 13 and any(k in o.name for k in ("Coral","coral","Sponges")):          # coral on the wall behind had grown through the M of MAIN
            for t in np.arange(0, 5.3, .5):
                c = np.array(s.camera(t)[0]); u = (c[0]+118.9)/np.maximum(c[0]-P[:,0], .1); y, z = c[1]+(P[:,1]-c[1])*u, c[2]+(P[:,2]+.4-c[2])*u
                ok &= ~((P[:,0] > -121) & (P[:,0] < c[0]) & (np.abs(y-150) < 6.2) & (z > .3) & (z < 4.5))
        if s.n == 18 and "Wall coral" in o.name:          # one branch crossed the guide's face, and two stood in front of the sign
            for q, r in (((-5.7,114.7,6.9), 1.2), ((-3.2,121.1,1.7), 1.3)): ok &= np.linalg.norm(P-np.array(q), axis=1) > r
        me = o.data; me.clear_geometry(); m = int(ok.sum()); kept += m; me.vertices.add(m); me.vertices.foreach_set("co", P[ok].ravel())
        for nm, ty, v in (("rot", "FLOAT_VECTOR", R_[ok]), ("scl", "FLOAT", Z[ok])): a = me.attributes.get(nm) or me.attributes.new(nm, ty, "POINT"); a.data.foreach_set("vector" if ty == "FLOAT_VECTOR" else "value", v.ravel())
        me.update(); g = next((g for k, g in (("Kelp", .16), ("Floor weed", .18), ("Algae", -.12)) if o.name.startswith(k)), None)
        if g and m: FLORA.append((me, P[ok].astype(float), tide.facing(tide.mats(R_[ok]), P[ok].astype(float), s.tide.h), g))
    print("GROWTH", s.n, kept, "of", sum(len(v[2]) for v in GR.values()), flush=True)
NEAR = {(19, 356): .6}          # in this frame a stone passes through the camera, and part of the picture loses its water. The view starts a little further out
STILL = [(o, np.array([tuple(o.matrix_world @ Vector(v)) for v in o.bound_box])) for o in S.objects if (o.type == "MESH" and not o.hide_render and o not in GR and o not in guide_all and o not in (PR, WMK, *PR.children, *WMK.children) and not o.name.startswith(("Water ","Sea floor","Bubbles","Specks","Loose","ISSUE","Issue"))) or (o.type == "LIGHT" and o.name.startswith("Agent lamp"))]
STILL = [(o, b.min(0), b.max(0)) for o, b in STILL]
def near_only(s):
    """Stone and light too far off to show through the water is left out of this scene."""
    C = np.array([tuple(s.camera(t)[0]) for t in np.arange(0, s.end+.5, .5)]); top = C[:,2].max(); reach = getattr(ACT.get(s.n), "reach", 0) or (210 if top > 30 else 165); n = 0
    for o, a, b in STILL:
        d = np.linalg.norm(np.maximum(np.maximum(a-C, C-b), 0), axis=1).min(); em = o.type == "LIGHT" or "light" in o.name or "channel" in o.name; h = d > (reach*.85 if em else reach); n += h
        if o.hide_render != h: o.hide_render = bool(h)
    print("NEAR", s.n, len(STILL)-n, "of", len(STILL), flush=True)
class Rest:
    """Lights and animals that belong to one scene, taken away after it."""
    def __init__(s, sh):
        s.had = set(bpy.data.objects); s.an = animals(sh, HB[sh.n]); s.hl = []; TS = np.arange(.5, sh.end, 1.5); G_ = [sh.body(t)[0] for t in TS]; AC = ACT.get(sh.n)
        [o.hide_set(True) for o in guide_all+[sea.box, sea.top]]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); best = None; want = getattr(AC, "sun", None) or SUNS.get(sh.n)
        if not want:                     # the sun that reaches the most of what this scene shows, coming from the side
            Q = [(g, 1.0, sh.camera(t)[1]) for g, t in zip(G_, TS)]+[(p+(sh.camera(t)[0]-p).normalized()*1.6, 1.6, sh.camera(t)[1]) for t, p, _ in sh.P]
            for az in range(0, 360, 24):
                for tl in (14, 24, 35):
                    a, tt = math.radians(az), math.radians(tl); d = Vector((math.sin(tt)*math.sin(a), math.sin(tt)*math.cos(a), math.cos(tt))); sc = 0
                    for p, w, q in Q: f = q @ Vector((0,0,-1)); f.z = 0; h = Vector((d.x, d.y, 0)).normalized().dot(f.normalized()) if f.length > .1 else 0; sc += w*(0 if S.ray_cast(dg, p+d*2.6, d, distance=110)[0] else 1)*(1-.45*abs(h+.05))
                    if best is None or sc > best[0]: best = (sc, az, tl)
            want = best[1:]; print("SUN", sh.n, want, round(best[0]/max(1, sum(q[1] for q in Q)), 2), flush=True)
        [o.hide_set(False) for o in guide_all+[sea.box, sea.top]]; sea.aim(*want); by = {q[0]: q for q in film.SHAFTS}; own = [(p, 6.5, 1.15) for p in G_]+[(p, 7.5, 1.25) for t, p, _ in sh.P]+[(warp(by[k][1]), by[k][4]*1.3, by[k][5]*1.2) for f in sh.F for k in f.get("keep", ()) if k in by]+list(getattr(AC, "pools", ()))
        sea.openings([(warp(t), r*1.35, p*1.1) for _, t, az, tl, r, p in film.SHAFTS], own)
        for t, p, nm in (list(sh.P) if getattr(AC, "spots", True) else [])+list(getattr(AC, "lamps", ())):
            cp = sh.camera(min(sh.end, t+1.2))[0]; d = cp-p; L = d.length; k = min(9, max(2.4, L*.16)); k *= 1.5; l = spot(f"Named: {nm}", p+d.normalized()*k+UPV*k*.55, p, c, (1.0,.95,.80), 1, 50, 1.0, .3); l.visible_volume_scatter = False; s.hl.append((l, t, 95*k*k*(1.0 if L < 45 else 2.2)))
    def light(s, t):
        for l, a, e in s.hl: v = ease((t-a+.15)/.45)*(.34+.66*(1-ease((t-a-2.6)/2.2))); l.data.energy = e*v; l.hide_render = v < .002
    def drop(s):
        for o in [o for o in bpy.data.objects if o not in s.had]: bpy.data.objects.remove(o)
EXP = os.environ.get("EXP", ""); SUNS = {17: (180, 8)}
# These glow faintly but light nothing. Left as lamps, thousands of bubbles would each be sampled as one.
if "asis" not in EXP:
    for m in bpy.data.materials:
        if m.name.startswith(("Bubble","Jelly","Octopus eye","Speck","Angler eye")): m.cycles.emission_sampling = "NONE"
if "none" in EXP:
    for m in bpy.data.materials: m.cycles.emission_sampling = "NONE"
if "tree" in EXP: S.cycles.use_light_tree = False
if "one" in EXP: S.cycles.samples = 1
if "nodn" in EXP: S.cycles.use_denoising = False
if "nocomp" in EXP: S.render.use_compositing = False
MENDED = {s.n: {int(x) for x in open(f"{OUT}/mended_{s.n:02d}.txt").read().split()} if os.path.exists(f"{OUT}/mended_{s.n:02d}.txt") else set() for s in SH}          # frames already gone over
for s in SH:
    cull(s); near_only(s); sea.clear(*(getattr(ACT.get(s.n), "water", None) or ()))
    for o in S.objects:                  # the signs on the far shore wait for their own scene
        if o.name.startswith("Glyph ") and o.name.endswith("light"): o.hide_render = s.n in (1, 22)
    R = Rest(s); T0 = time.time(); N_ = int(round(s.end, 6)*FPS)
    for fr in (sorted({round((x+.8)*FPS) for x, _ in ACT[s.n].lit_names.L}) if os.environ.get("ONLY") == "names" else [round(float(x)*FPS) for x in os.environ["ONLY"].split(",") if float(x) <= s.end] if os.environ.get("ONLY") else range(N_+1)):
        fp = f"{OUT}/{s.n:02d}_{fr:04d}.jpg"
        if patch.MEND and (patch.whole(s.n, fr) or fr in MENDED[s.n]): continue
        if not patch.MEND and os.path.exists(fp) and os.path.getsize(fp) > 2000: continue
        PT = [time.time()]; t = fr/FPS; world(s, t); PT.append(time.time()); place(s, t); PT.append(time.time()); p, q, l = s.camera(t); cam.location = p; cam.rotation_quaternion = q; cam.data.lens = l; cam.data.clip_start = NEAR.get((s.n, fr), .05); R.light(t); [f(t) for f in R.an]; P, Z, TB = [], [], []; gp = rig.location; sea.guard(gp)
        if s.n in ACT: ACT[s.n].at(t, tip); ACT[s.n].lit_names.at(t)
        kd = (sea.dir+(p-gp).normalized()*.75).normalized(); key.location = gp+kd*11; key.rotation_euler = (-kd).to_track_quat("-Z","Y").to_euler(); key.data.energy = 105*121*float(os.environ.get("KEY", ".75"))
        for b in s.births:
            if b[0] > t: break
            if t-b[0] > 14: continue
            src, wy = s.near(b[0]); x = water.Bubbles.at(b, t, src, wy); 
            if x.z < 128: P.append(x); TB.append(b[0]); Z.append(b[1]*min(1, .4+(t-b[0])*3)*(1+.012*max(0, x.z-src.z)))
        if P: P = [Vector(x) for x in np.array([tuple(x) for x in P])+s.tide.carried([tuple(x) for x in P], np.full(len(P), t), np.array(TB))]
        for kc, f_ in zip(s.K, s.F):             # a rush of bubbles across the lens hides a cut
            u = (t-kc+.55)/1.1
            if f_.get("wipe") and 0 < u < 1:
                r_ = np.random.RandomState(int(kc*10)); m_ = int(420*math.sin(math.pi*u)**.7)
                for a_, b_, d_, e_ in r_.rand(m_, 4): d_ = .7+2.6*d_; P.append(p+q @ Vector(((a_-.5)*1.7*d_, ((b_-.5)*1.1+(u-.5)*(1.1+e_))*d_, -d_))); Z.append((.05+.19*e_**2)*d_*.75)
        lk = p+q @ Vector((0,0,-10)); water.fill(bub.o, P, Z, True); snow.around(p, lk, t*24, tide=s.tide); frond.around(p, lk, t, tide=s.tide); S.frame_set(round(t*24)); S.render.filepath = fp; PT.append(time.time()); box = None
        if patch.FROM: clear(patch.whole(s.n, fr)); S.render.use_border = False
        if patch.FROM and not patch.whole(s.n, fr):
            bpy.context.view_layer.update(); was = f"{patch.FROM}/{s.n:02d}_{fr:04d}.jpg"; box = patch.area(S, patch.spread(OLD_ONE, cam, S), patch.spread(SOFT.parts, cam, S))
            if patch.MEND:
                now = patch.area(S, patch.spread(SOFT.parts, cam, S)); left = patch.spread(OLD_ONE, cam, S, patch.clean(S, now) if now else (9, 9, 9, 9)); box = patch.area(S, left); was = fp; open(f"{OUT}/mended_{s.n:02d}.txt", "a").write(f"{fr}\n") if box is None else None
                if box is None: continue
            if box is None: shutil.copy(was, fp); print("PATCH", s.n, fr, "he is out of view", flush=True); continue
            S.render.use_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = box; S.render.filepath = f"{OUT}/part_{s.n:02d}.jpg"
        bpy.ops.render.render(write_still=True)
        if box: seam = patch.blend(S.render.filepath, was, box, fp, S.render.image_settings.quality); open(f"{OUT}/mended_{s.n:02d}.txt", "a").write(f"{fr}\n") if patch.MEND else None; print("MEND" if patch.MEND else "PATCH", s.n, fr, f"area {100*(box[1]-box[0])*(box[3]-box[2]):.0f}%  SEAM {seam[0]:.1f} {seam[1]:.0f}  {time.time()-PT[0]:.1f} s", flush=True)
        PT.append(time.time())
        if os.environ.get("PROF"): print("PROF", fr, [round(b-a, 2) for a, b in zip(PT, PT[1:])], flush=True)
        if fr % 20 == 0: print("ANIM", s.n, fr, "of", N_, round((time.time()-T0)/(fr+1), 2), "s a frame", flush=True)
    R.drop(); print("SCENE", s.n, "done", round(time.time()-T0), "s", flush=True)
