"""Builds the connections in links.py. An aqueduct is a stone channel on arches with light running in it. A cable is an armoured line on the sea floor, with a thread of light and a bronze housing every few metres."""
import numpy as np
from muxxy_film.sets.ruin import *; from muxxy_film.sets.city import *; from muxxy_film.sets import links
UP = Vector((0,0,1))
def offset(P, d):
    """A line beside a line, d metres to its right, mitred at the corners."""
    P = [Vector(p) for p in P]; out = []
    for i, p in enumerate(P):
        a = (p-P[i-1]).normalized() if i else None; b = (P[i+1]-p).normalized() if i < len(P)-1 else None; na, nb = (Vector((v.y, -v.x, 0)) if v is not None else None for v in (a, b))
        if na is None: out.append(p+nb*d)
        elif nb is None: out.append(p+na*d)
        else: m = (na+nb).normalized(); out.append(p+m*d/max(.35, m.dot(na)))
    return out
def fine(P, step=1.0):
    out = []
    for a, b in zip(P, P[1:]): n = max(1, int((b-a).length/step)); out += [a.lerp(b, i/n) for i in range(n)]
    return out+[P[-1]]
def runs(P): L = [0]; [L.append(L[-1]+(b-a).length) for a, b in zip(P, P[1:])]; return L
def thread(name, P, r, mat, c, back=False, seg=5):
    P = [Vector(p) for p in P]; P = P[::-1] if back else P; v, f = tube_xy(P, r, seg); o = mesh(name, v, f, c, [mat], smooth=True); set_len(o, [l for l in runs(P) for _ in range(seg)]); return o
def spans(l):
    """Split a route where it crosses a chasm, so its piers go down to the bottom there."""
    out = []
    for a, b in zip(l["pts"], l["pts"][1:]):
        cut = [0, 1]
        for k, ax in (("deep", 1), ("deep_x", 0)):
            if k in l and abs(b[ax]-a[ax]) > 1: cut += [t for t in ((q-a[ax])/(b[ax]-a[ax]) for q in l[k]) if 0 < t < 1]
        cut = sorted(cut)
        for s, t in zip(cut, cut[1:]):
            m = (s+t)/2; mid = [a[i]+(b[i]-a[i])*m for i in (0, 1)]; dp = any(k in l and l[k][0] < mid[ax] < l[k][1] for k, ax in (("deep", 1), ("deep_x", 0)))
            out.append((tuple(a[i]+(b[i]-a[i])*s for i in (0,1)), tuple(a[i]+(b[i]-a[i])*t for i in (0,1)), s == 0, t == 1, dp))
    return out
def aqueduct(l, c, C, mats, flows, i):
    h = l["z"]; p0 = l.get("p", 8.0); roof = l.get("roof"); name = f"aq {l['id']}"; stone_ = mats[i % len(mats)]
    for j, (a, b, s0, s1, dp) in enumerate(spans(l)):
        a, b = Vector((*a, 0)), Vector((*b, 0)); d = (b-a).normalized(); L = (b-a).length; e0, e1 = (1.4 if s0 and j else 0), (1.4 if s1 and tuple(b[:2]) != tuple(l["pts"][-1]) else 0); bot = h-(3.2 if roof else 1.75) if (roof or p0 == 0) else (-47 if dp else -2.4)
        M = Matrix((d, Vector((-d.y, d.x, 0)), UP)).transposed().to_4x4(); M.translation = a; n = max(1, round(L/p0)) if p0 else 1; p = L/n; pw = .95 if p > 5.5 else .7; R = min(p/2-pw, 3.6 if p < 12 else p/2-pw); flat = min(1, 4.2/R)
        def fn(X, Y, Z):
            deck = both(np.abs(Y)-1.45, between(Z, h-1.55, h+.75), between(X, -e0, L+e1)); deck = any_(deck, both(np.abs(Y)-1.75, between(Z, h-1.8, h-1.42), between(X, -e0, L+e1))); deck = both(deck, -both(np.abs(Y)-.88, h-.42-Z))
            if roof or p0 == 0: return any_(deck, both(np.abs(Y)-1.6, between(Z, bot-.6, h-1.4), between(X, -e0, L+e1)))
            xm = np.abs((X/p) % 1-.5)*p; crown = h-2.15; zc = crown-R*flat; hole = any_(both(xm-R, Z-zc), np.hypot(xm, (Z-zc)/flat)-R)          # openings between piers at the ends of each bay
            if zc-R > 5 and not dp: tie = zc-R*.9; hole = both(hole, -between(Z, tie-1.1, tie)); z2 = tie-1.1-R*flat; hole = any_(both(hole, tie-Z), both(any_(both(xm-R, Z-z2), np.hypot(xm, (Z-z2)/flat)-R), Z-tie+1.1))
            wall = both(np.abs(Y)-(1.08+.018*np.clip(h-Z, 0, 60)), between(Z, bot, h-1.5), between(X, -e0, L+e1)); return any_(deck, both(wall, -hole))
        w = 1.9+(.018*(h-bot) if not roof else 0); field(f"{name} {j}", fn, (-e0,L+e1,-w,w,bot-.7,h+.8), c, [stone_], vox=.27 if not dp else .34, M=M, jut=.09, bite=.5, erode=.15, block=(2.0,1.0), seed=(i*5+j) % 37)
    P = [Vector((*q, h)) for q in l["pts"]]; ft = flows[l["kind"]]
    lane = offset(P, 0); F = fine(lane); V = []; S = offset(F, .62), offset(F, -.62)
    for u, v in zip(*S): V += [u-UP*.18, v-UP*.18]
    o = mesh(f"{name} channel", V, [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(len(F)-1)], C, [flows[l["kind"]+" water"]]); set_len(o, [q for q in runs(F) for _ in (0, 1)])
    thread(f"{name} light a", fine(offset(P, 1.58), 2.4), .085, ft, C); thread(f"{name} light b", fine(offset(P, -1.58), 2.4), .085, ft, C, back=l["way"] == 2)
    for q in l.get("posts", ()): aged(f"{name} post", [(q[0]-1.3,q[0]+1.3,q[1]-1.3,q[1]+1.3,q[2]-1,h-1.4)], c, stone_)
    if l.get("drop"):          # the channel falls down a chute to a lower place
        e, q = P[-1], (P[-1]-P[-2]).normalized(); f2 = [e, e+q*2.2-UP*.5, e+q*4.6-UP*(h-l["drop"])*.6, e+q*6.4-UP*(h-l["drop"])]; thread(f"{name} fall", fine(f2, .5), .42, ft, C)
        aged(f"{name} chute", [(e.x-1.7,e.x+1.7,e.y+k*1.6-.4,e.y+k*1.6+1.4,-2,h-.6-(h-l["drop"])*(k/4)**1.1) for k in range(5)], c, stone_)
    return P
def housing(c, C, stone_, at, n_, label, h, sign=True):
    """Where an aqueduct enters a building: a stone surround with what flows through it carved above."""
    n_ = Vector((n_.x, n_.y, 0)).normalized(); rt = UP.cross(n_); M = frame(tuple(at+n_*.1), (rt, UP)); w = 2.7
    aged(f"port {label} {at.x:.0f} {at.y:.0f}", [(-w,-1.75,-2.6,2.1,-1.6,1.1),(1.75,w,-2.6,2.1,-1.6,1.1),(-w-.3,w+.3,1.6,3.0,-1.6,1.5),(-w-.1,w+.1,-3.2,-2.2,-1.6,1.3)], c, stone_, M=M, bite=.35, erode=.1)
    if not sign: return
    tw = min(9.5, max(4.6, len(label)*.62)); carve(f"port sign {label} {at.x:.0f} {at.y:.0f}", [(label, .92, 0, 0)], tw, 1.55, tuple(at+n_*1.75+UP*3.75), (rt, UP), C, depth=.16, thick=.45, border=False)
def relax(P, floor, g=.052, rounds=900):
    """Let a line of points sag under its own weight until it rests on the sea floor. Its two ends are held."""
    X = np.array([tuple(p) for p in P], float); f = floor(X[:,0], X[:,1])+.42; z = np.linspace(X[0,2], X[-1,2], len(X)); 
    for _ in range(rounds):
        for o in (1, 2): i = np.arange(o, len(z)-1, 2); z[i] = np.maximum(f[i], (z[i-1]+z[i+1])/2-g/2)
    X[:,2] = z; return [Vector(p) for p in X]
def smooth(P, k=3):
    for _ in range(k): P = [P[0]]+[q for a, b in zip(P, P[1:]) for q in (a.lerp(b, .25), a.lerp(b, .75))]+[P[-1]]
    return P
def armour():
    m, n = material("Cable armour")
    if n:
        g = n("ShaderNodeNewGeometry"); a = n("ShaderNodeAttribute", {"attribute_name":"len"}).outputs["Fac"]; tw = n("ShaderNodeAttribute", {"attribute_name":"turn"}).outputs["Fac"]
        s = n("ShaderNodeMath", {"operation":"SINE"}, i0=n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=a, i1=9.0, i2=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=tw, i1=6*math.pi*2).outputs[0]).outputs[0]).outputs[0]
        base = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=n("ShaderNodeMapRange", Value=s, From_Min=-1).outputs[0], i6=srgb("#0d1012"), i7=srgb("#3a3f3c")).outputs[2]; c, alg, _ = growth(n, g, base, .6, .62, .35, 9.0)
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=.58, Metallic=.25, Normal=n("ShaderNodeBump", Strength=.9, Distance=.07, Height=s).outputs[0]).outputs[0])
    return m
def cable(l, floor, c, C, flows, i, curb):
    rs = np.random.RandomState(i+3); ft = flows[l["kind"]]; name = f"cable {l['id']}"; ends = []; r = l["r"]; seg = 14
    base = [Vector((*q, 0)) for q in l["pts"]]; z0 = l["z"][0] if l["z"][0] is not None else 1.75; z1 = l["z"][1]
    for s in range(l["n"]):
        P = [p.copy() for p in base]; P = fine(smooth(P), 1.0); F = [v for v in offset(P, (s-(l["n"]-1)/2)*(1.5+.2*r))]; m = len(F); k = np.arange(m); w = np.sin(np.pi*k/(m-1)); wob = np.interp(k, np.arange(0, m+9, 9), rs.uniform(-1, 1, len(np.arange(0, m+9, 9))))*.8*np.minimum(1, w*3)
        for q, a in enumerate(F): d = (F[min(q+1, m-1)]-F[max(q-1, 0)]).normalized(); a += Vector((d.y, -d.x, 0))*wob[q]
        tails = [(F, z1)] if not l.get("split") else [(fine(smooth([F[max(0, m-14)], F[-1], Vector((F[-1].x*.35+x*.65, 232, 0)), Vector((x, y, 0))]), 1.0), z) for (x, y), z in zip(l["split"], l["split_z"])]
        parts = [(F, z0, None)] if l.get("split") else []
        for q, (T, zz) in enumerate(tails): parts.append((T, None if l.get("split") else z0, zz))
        for q, (T, za, zb) in enumerate(parts):
            T[0].z = za if za is not None else float(floor(np.array([T[0].x]), np.array([T[0].y]))[0])+.42; T[-1].z = zb if zb is not None else (1.75 if not l.get("split") else float(floor(np.array([T[-1].x]), np.array([T[-1].y]))[0])+.42)
            T = relax(T, floor)
            if l.get("down"):          # over the curb and down the shaft to the hall
                cc = Vector((curb[0], curb[1], 0)); o_ = (T[-1]-cc); o_.z = 0; o_.normalize(); R = curb[2]; T = T+[cc+o_*(R+.6)+UP*1.9, cc+o_*(R-.3)+UP*1.6]+[cc+o_*(R-.75)+UP*z for z in np.linspace(.6, -3.6, 5)]+[cc+o_*(R-.9-(k+1)*.16)+UP*z for k, z in enumerate(np.linspace(-6, -23.4, 14))]
            v, f = tube_xy(T, r, seg); o = mesh(f"{name} {s}{q}", v, f, c, [armour()], smooth=True); set_len(o, [a for a in runs(T) for _ in range(seg)]); o.data.attributes.new("turn", "FLOAT", "POINT").data.foreach_set("value", [j/seg for _ in T for j in range(seg)])
            thread(f"{name} light {s}{q}", [p+UP*(r*.98) if abs((T[min(k+1, len(T)-1)]-T[max(k-1, 0)]).normalized().z) < .8 else p+(Vector((curb[0], curb[1], p.z))-p).normalized()*r*.98 for k, p in enumerate(T)], r*.30, ft, C, back=l["way"] == 2 and s % 2 == 1)
            if za is not None: ends.append((T[0], (T[1]-T[0])))
            if zb is not None: ends.append((T[-1], (T[-2]-T[-1])))
            L = runs(T); q0 = 7+rs.uniform(0, 5)
            for k in range(2, len(T)-3):          # repeater housings, as on a real undersea cable
                if L[k] >= q0 and L[-1]-L[k] > 5: d = (T[k+1]-T[k-1]).normalized(); q0 = L[k]+rs.uniform(13, 19); v, f = tube_xy([T[k]+d*u for u in (-1.5,-1.2,-.7,-.32,-.3,.3,.32,.7,1.2,1.5)], [r*1.05,r*1.7,r*2.0,r*2.05,r*1.8,r*1.8,r*2.05,r*2.0,r*1.7,r*1.05], 16); o = mesh(f"{name} housing", v, f, C, [brass(), ft], smooth=True); set_len(o, [L[k]]*len(v)); o.data.polygons.foreach_set("material_index", [1 if 4 <= u//16 < 5 else 0 for u in range(len(f)-2)]+[0, 0])
    return ends
def gland(c, C, at, d, label, r, sign=True):
    """Where a cable enters a wall: a bronze collar on a stone boss, with what it carries carved beside it."""
    n_ = Vector((d.x, d.y, 0)).normalized(); rt = UP.cross(n_); b = 1.1+r*2.2; aged(f"boss {label} {at.x:.0f} {at.y:.0f}", [(-b,b,-b,b,-1.8,.55)], c, giant(), M=frame(tuple(at), (rt, UP)), bite=.25, erode=.08)
    q = at+n_*.4; v, f = tube_xy([q, q+n_*.5, q+n_*.9, q+n_*1.5, q+n_*1.7], [r*2.5, r*2.4, r*1.9, r*1.5, r*1.05], 20); mesh(f"gland {label}", v, f, C, [brass()], smooth=True)
    if sign and label: tw = min(9.5, max(4.4, len(label)*.60)); carve(f"cable sign {label} {at.x:.0f} {at.y:.0f}", [(label, .88, 0, 0)], tw, 1.45, tuple(at+n_*.75+UP*(b+1.0)), (rt, UP), C, depth=.15, thick=.45, border=False)
def build(c, C, floor, flows, curb):
    mats = [lime(), pale(), giant(), sand_stone()]
    for i, l in enumerate(links.LINKS):
        if l["form"] == "aqueduct":
            P = aqueduct(l, c, C, mats, flows, i)
            if l.get("port", 1):
                for at, nx, e in ((P[0], P[1], l["ends"][0]), (P[-1], P[-2], l["ends"][1])):
                    if not e.startswith("aq ") and not l.get("drop") and e != "Temporal": d = (nx-at).normalized(); housing(c, C, mats[i % 4], at+d*(1.5 if e != "Egress proxy" else 1.2), d, l["label"], l["z"], e != "Egress proxy")
        else:
            E = cable(l, floor, c, C, flows, i, curb); seen = []
            for at, d in E: first = all((at-q).length > 4 for q in seen); seen.append(at); gland(c, C, at+Vector((d.x, d.y, 0)).normalized()*1.1, d, l["label"], l["r"], first)
def stubs(c, C, places, flows, x0, gates=None):
    """Every sandbox is joined to its row: work comes in on one side and model turns leave on the other. gates: the y of the proxy each row belongs to, for added servers."""
    rows = {}
    for x, y, j, y0 in places: rows.setdefault((j, y0), []).append((x, y))
    for (j, y0), R in rows.items():
        X1 = max(x for x, _ in R)+3; gy = gates.get(j) if gates else None
        for s, k in ((-6.6,"work"),(6.6,"model")):
            T = [Vector((x, y0+s+.35*math.sin(x*.7+j), .42+.12*math.sin(x))) for x in np.arange(x0, X1, 1.0)]; T = ([Vector((183.6, gy+(-.6 if s < 0 else .6), 6.0)), Vector((184.7, gy+(-.6 if s < 0 else .6), 3.2)), Vector((x0-.2+(s > 0)*.5, gy+(y0+s-gy)*.12, .9))]+[Vector((x0-.2+(s > 0)*.5, gy+(y0+s-gy)*q, .45)) for q in (.3,.5,.7,.88)]+[Vector((x0+.7, y0+s, .45))]+T[2:]) if gy else T
            if not gy: T[0].z = 5.4; T[1].z = 3.4; T[2].z = 1.6
            v, f = tube_xy(T, .34, 12); o = mesh(f"row {j} {k}", v, f, c, [armour()], smooth=True); set_len(o, [a for a in runs(T) for _ in range(12)]); thread(f"row light {j} {k}", [p+UP*.34 for p in T], .11, flows[k], C, back=k == "model")
            for x, y in R:
                e = Vector((x+1.2, y+(-4.7 if s < 0 else 4.7), 1.5)); q = [Vector((x+2.6, y0+s, .45)), Vector((x+1.9, y0+s*.93, .8)), Vector((x+1.4, (y0+s+e.y)/2, 1.25)), e]; T = fine(smooth(q, 2), .5); v, f = tube_xy(T, .26, 10); o = mesh(f"stub {x:.0f} {y:.0f} {k}", v, f, c, [armour()], smooth=True); set_len(o, [a for a in runs(T) for _ in range(10)]); thread(f"stub light {x:.0f} {y:.0f} {k}", [p+UP*.26 for p in T], .09, flows[k], C, back=k == "model")
                d = (T[-2]-T[-1]).normalized(); v, f = tube_xy([e, e+d*.5, e+d*.9], [.62,.56,.36], 14); mesh(f"stub gland {x:.0f}", v, f, C, [brass()], smooth=True)
