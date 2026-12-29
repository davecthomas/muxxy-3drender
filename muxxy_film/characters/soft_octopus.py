"""A softer Muxxy, for films after the first one. There are no bones. Eight arms of 48 joints and a head of 12 are worked out for every frame, and the skin is stretched over them.
Three ways to move the same body, so they can be compared:
  muscle   every bend is worked out from the muscles. The skin follows exactly.
  flesh    halfway between muscle and rubber: the arms still trail in the water, but they hold their line, and the skin hardly wobbles.
  rubber   the same muscles pull on arms that hang in real water, so they trail, whip and settle. The skin is a thin film that lags behind and ripples.
  goo      the rubber body, with its skin melted together again in every frame, so parts that touch flow into each other.
Use: o = Soft("Muxxy", kind="flesh"); then o.step(t, dt, M, act) once a frame, in order. M places the head. The face looks down local -Y and the head points up local +Z."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
from muxxy_film.core import common; from muxxy_film.core.common import *
from muxxy_film.characters.octopus import tube; from muxxy_film.characters.living_skin import Living

ARMS, N, LEN, M_, ROOT_R, ROOT_Z, PITCH, WEB = 8, 48, 8.4, 12, .36, -.38, math.radians(-35), 3.3
U_ = np.linspace(0, 1, N); DS = LEN/(N-1); AZ = np.radians(22.5+45*np.arange(ARMS)); HEAD0, HEAD1 = -.6, 2.55; TOP_Z, TOP_H = 1.46, 1.08          # from TOP_Z up the head is half of a true ball
RAD = np.stack([np.cos(AZ), np.sin(AZ), 0*AZ], 1); ZED = np.array([0, 0, 1.0]); ORG = RAD*ROOT_R+ZED*ROOT_Z
smooth = lambda x: (lambda c: c*c*(3-2*c))(np.clip(x, 0, 1)); unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def radius(u): return .37*(1-u)**1.05*(1+.10*np.exp(-(u/.10)**2))+.014
def wander(x, a=0.0): return (np.sin(x+a*7.3)+.62*np.sin(1.618*x+a*3.1+1)+.38*np.sin(2.414*x+a*5.7+2))/1.55       # slow, between -1 and 1, and never quite repeats
def frame(pitch, az=AZ):
    """The way an arm leaves the body: along it, up from it, and to its side."""
    R = np.stack([np.cos(az), np.sin(az), 0*az], 1); c, s = np.cos(pitch)[:, None], np.sin(pitch)[:, None]; T = R*c+ZED*s; U = -R*s+ZED*c; return T, U, np.cross(T, U)

# ---------- the body at rest ----------
KEYS = [(-.78,.30,.28,2.0),(-.50,.60,.57,2.0),(-.12,.72,.69,2.0),(.18,.70,.66,2.0),(.46,.74,.58,1.9),(.78,.88,.56,1.8),(1.08,1.05,.72,1.85),(1.40,1.14,.90,2.0),(1.70,1.11,.95,2.0),(1.98,.98,.87,2.0),(2.20,.79,.71,2.0),(2.36,.57,.52,2.0),(2.46,.34,.31,2.0),(2.52,.06,.06,2.0)]          # the face of the first Muxxy, under a round soft top with no point and no fins
LEAN = lambda z: .20*np.maximum(0, z-.45)**1.2          # the top sits back behind the brow
def section(z):
    K = np.array(KEYS); return [np.interp(z, K[:, 0], K[:, i]) for i in (1, 2, 3)]
def rest_mesh(name, c):
    V, F = [], []
    def add(v, f): b = len(V); V.extend(v); F.extend(tuple(i+b for i in q) for q in f)
    seg = 80; zs = np.concatenate([np.linspace(KEYS[0][0], TOP_Z, 74), TOP_Z+TOP_H*np.sin(np.linspace(0, math.pi/2*.985, 34))[1:]]); lev = len(zs)-1; S = np.array([section(z) for z in zs]); k = np.hanning(9); k /= k.sum(); S = np.stack([np.convolve(np.pad(S[:, i], 4, mode="edge"), k, "valid") for i in range(3)], 1)
    q = zs > TOP_Z-1e-6; d = np.sqrt(np.maximum(0, 1-((zs[q]-TOP_Z)/TOP_H)**2)); S[q] = np.stack([S[~q][-1, 0]*d, S[~q][-1, 1]*d, 0*d+2.0], 1); v = []
    for z, (rx, ry, p) in zip(zs, S):
        for j in range(seg): a = 2*math.pi*j/seg; ca, sa = math.cos(a), math.sin(a); v.append(Vector((math.copysign(abs(ca)**(2/p), ca)*rx, math.copysign(abs(sa)**(2/p), sa)*ry+float(LEAN(z)), z)))
    f = [(i*seg+j, i*seg+(j+1)%seg, (i+1)*seg+(j+1)%seg, (i+1)*seg+j) for i in range(lev) for j in range(seg)]+[tuple(reversed(range(seg))), tuple(lev*seg+j for j in range(seg))]; add(v, f)
    def ridge(pts, n, r0, r1, sg=16): path = [pts[i].lerp(pts[i+1], t/n) for i in range(len(pts)-1) for t in range(n)]+[pts[-1]]; q = len(path)-1; add(*tube(path, [r0+r1*math.sin(math.pi*i/q)**.8 for i in range(q+1)], sg))
    for s in (-1, 1):          # the brow that makes the frown, and soft swellings round the eyes
        ridge([Vector((s*x, y, z)) for x, y, z in ((.03,-.74,.19),(.18,-.81,.28),(.38,-.79,.44),(.58,-.68,.60),(.79,-.46,.75),(.95,-.22,.90))], 7, .06, .15)
        ridge([Vector((s*x, y, z)) for x, y, z in ((.10,-.66,-.10),(.32,-.70,-.02),(.55,-.60,.12),(.72,-.40,.30))], 7, .05, .085)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1); bm.transform(Matrix.Translation((s*.42,-.40,.26)) @ Matrix.Diagonal((.33,.33,.29,1))); add([x.co.copy() for x in bm.verts], [tuple(x.index for x in q.verts) for q in bm.faces]); bm.free()
    T, U, S_ = frame(np.full(ARMS, PITCH))
    for k in range(ARMS): n = 90; add(*tube([Vector(ORG[k]+T[k]*LEN*i/n) for i in range(n+1)], [float(radius(i/n)) for i in range(n+1)], 22))
    for k in range(ARMS):      # the film between each arm and the next, with a hollow edge
        a, b = k, (k+1) % ARMS; nu, nv = 14, 22; v = []; w = nv+1; B = (nu+1)*w; q = lambda i, j, t: t*B+i*w+j; f = []; up = unit(U[a]+U[b])
        for top in (1, -1):
            for i in range(nu+1):
                g = i/nu; edge = WEB*(1-.44*(4*g*(1-g))**.65)
                for j in range(nv+1): r = edge*j/nv; v.append(Vector((ORG[a]+T[a]*r)*(1-g)+(ORG[b]+T[b]*r)*g+up*top*(.058-.022*j/nv)))
        for i in range(nu):
            for j in range(nv): f += [(q(i,j,0), q(i,j+1,0), q(i+1,j+1,0), q(i+1,j,0)), (q(i,j,1), q(i+1,j,1), q(i+1,j+1,1), q(i,j+1,1))]
            f += [(q(i,nv,0), q(i,nv,1), q(i+1,nv,1), q(i+1,nv,0)), (q(i,0,0), q(i+1,0,0), q(i+1,0,1), q(i,0,1))]
        for j in range(nv): f += [(q(0,j,0), q(0,j,1), q(0,j+1,1), q(0,j+1,0)), (q(nu,j,0), q(nu,j+1,0), q(nu,j+1,1), q(nu,j,1))]
        add(v, f)
    o = mesh(name+" skin", V, F, c); m = o.modifiers.new("Remesh", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .036; m = o.modifiers.new("Smooth", "SMOOTH"); m.factor = .5; m.iterations = 6
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; me.shade_smooth(); return o
def suckers(name, c):
    """Two rows of cups under each arm, down to a very fine tip."""
    V, F = [], []; T, U, S_ = frame(np.full(ARMS, PITCH)); prof = [(.92,-.15),(1.05,.16),(1.0,.36),(.80,.46),(.58,.36),(.40,.10),(.16,.02)]; own = []
    for k in range(ARMS):
        s, row = .95, 0
        while s < LEN*.985:
            r = float(radius(s/LEN)); z = r*.41; nrm = unit(-U[k]*.88+S_[k]*(.48 if row else -.48)); cen = ORG[k]+T[k]*s+nrm*r*.90; t2 = np.cross(nrm, T[k]); b = len(V)
            for pr, ph in prof: V += [Vector(cen+(T[k]*math.cos(a)+t2*math.sin(a))*z*pr+nrm*z*ph) for a in (2*math.pi*j/12 for j in range(12))]
            F += [(b+i*12+j, b+i*12+(j+1)%12, b+(i+1)*12+(j+1)%12, b+(i+1)*12+j) for i in range(len(prof)-1) for j in range(12)]+[tuple(b+(len(prof)-1)*12+j for j in range(12))]; own += [k]*(12*len(prof)); s += max(.035, z*1.22); row ^= 1
    return mesh(name+" suckers", V, F, c, smooth=True), np.array(own)

# ---------- how each point of the skin hangs on the arms and the head ----------
class Bind:
    def __init__(s, X, own=None):
        T, U, S = frame(np.full(ARMS, PITCH)); n = len(X); s.X = X; s.n = n
        if own is not None: k = own; k2 = own; g = np.zeros(n); rho = np.einsum("ij,ij->i", X-ORG[k], T[k]); h = np.zeros(n)
        else:
            k = np.floor((np.degrees(np.arctan2(X[:, 1], X[:, 0]))-22.5)/45).astype(int) % ARMS; k2 = (k+1) % ARMS
            m = unit(T[k]+T[k2]); e = unit(T[k2]-T[k]); up = unit(np.cross(m, e)); up *= np.sign(up[:, 2:]); mid = (ORG[k]+ORG[k2])/2; cb = np.einsum("ij,ij->i", T[k], m); sb = np.einsum("ij,ij->i", T[k2], e); ha = np.linalg.norm(ORG[k2]-ORG[k], axis=1)/2; v = X-mid
            rho = np.maximum(0, np.einsum("ij,ij->i", v, m)/cb); W = ha+rho*sb; g = np.clip((np.einsum("ij,ij->i", v, e)+W)/(2*W), 0, 1); h = np.einsum("ij,ij->i", v, up)
        def local(q): d = X-ORG[q]; s_ = np.einsum("ij,ij->i", d, T[q]); return s_, np.einsum("ij,ij->i", d, S[q]), np.einsum("ij,ij->i", d, U[q])
        s.k, s.k2, s.g, s.h = k, k2, g, h; s.a1, s.a2 = local(k), local(k2)
        far = lambda a: smooth((np.abs(a[1])-.90*radius(np.clip(a[0]/LEN, 0, 1)))/(1.0*radius(np.clip(a[0]/LEN, 0, 1))+.05)); m1, m2 = far(s.a1), far(s.a2)
        w1, w2, w3 = (1-m1)*smooth(2*(1-g)), (1-m2)*smooth(2*g), m1*m2+1e-6
        if own is not None: w1, w2, w3 = np.ones(n), np.zeros(n), np.zeros(n)
        t = w1+w2+w3; s.w1, s.w2, s.w3 = w1/t, w2/t, w3/t; s.arm = smooth((rho-.20)/1.15)*(1-smooth((X[:, 2]+.42)/.45)); s.arm = np.ones(n) if own is not None else s.arm
        ix = lambda x: (lambda y: (np.minimum(y.astype(int), N-2), y-np.minimum(y.astype(int), N-2)))(np.clip(x/DS, 0, N-1)); s.i1, s.i2, s.i3 = ix(s.a1[0]), ix(s.a2[0]), ix(rho)
        s.over1, s.over2 = np.clip(s.a1[0]-LEN, 0, None), np.clip(s.a2[0]-LEN, 0, None); s.rho = rho; edge = WEB*(1-.44*np.clip(4*g*(1-g), 0, 1)**.65); s.bil = np.sin(np.pi*g)*np.sin(np.pi*np.clip(rho/(edge*1.35+1e-6), 0, 1))*s.arm*(s.w3)
        z = (X[:, 2]-HEAD0)/(HEAD1-HEAD0)*(M_-1); s.hi = np.clip(z.astype(int), 0, M_-2); s.hf = np.clip(z, 0, M_-1)-s.hi; s.zed = X[:, 2]
        s.loose = np.clip(s.arm*(.18+.82*s.w3*smooth(rho/1.2))+(1-s.arm)*(.10+.75*smooth((X[:, 2]-.7)/1.0)), 0, 1)          # how slack the film is here: taut on the arms and face, slack between them and on top
    def __call__(s, A, H, bil, t):
        P, T, U, S, R = A
        def on(k, i, a, over): j, f = i; f = f[:, None]; L = lambda Q: Q[k, j]*(1-f)+Q[k, j+1]*f; r = (R[k, j]*(1-f[:, 0])+R[k, j+1]*f[:, 0])[:, None]; return L(P)+r*(L(S)*a[1][:, None]+L(U)*a[2][:, None])+L(T)*over[:, None]
        X = s.w1[:, None]*on(s.k, s.i1, s.a1, s.over1)
        if s.w2.any() or s.w3.any():
            j, f = s.i3; f = f[:, None]; L = lambda Q, k: Q[k, j]*(1-f)+Q[k, j+1]*f; g = s.g[:, None]; up = unit(L(U, s.k)*(1-g)+L(U, s.k2)*g)
            X = X+s.w2[:, None]*on(s.k2, s.i2, s.a2, s.over2)+s.w3[:, None]*(L(P, s.k)*(1-g)+L(P, s.k2)*g+up*(s.h+s.bil*(bil[s.k]*1.0+.10*np.sin(s.rho*2.6-t*1.9+s.k*1.7)))[:, None])
        C, HX, HY, wx, wy = H; f = s.hf[:, None]; L = lambda Q: Q[s.hi]*(1-f)+Q[s.hi+1]*f; l = lambda q: q[s.hi]*(1-s.hf)+q[s.hi+1]*s.hf
        rip = .035*smooth((s.zed-.9)/.8)*np.sin(s.zed*2.3-t*1.7+s.X[:, 0]*1.4); Y = L(C)+L(HX)*(s.X[:, 0]*l(wx))[:, None]+L(HY)*(s.X[:, 1]*l(wy)+rip)[:, None]; a = s.arm[:, None]; return X*a+Y*(1-a)

CARRY = .8                          # how much of its speed an arm keeps from one small step to the next. Near 1 the corrections that keep its length feed back and the tip buzzes
TURN = 3.5                          # radians a second. No piece of an arm turns faster than this, so nothing flicks
LEAD = .5                           # metres a step. When he is carried faster than this his arms are carried with him, or the water would tear them straight
FIRM = dict(muscle=1.0, flesh=.5, rubber=0.0, goo=0.0)          # how closely the body holds the pose its muscles ask for
def turned(was, now, most):
    """Directions that follow others, but turn no further than this in one step."""
    a = np.arccos(np.clip(np.einsum("aij,aij->ai", was, now), -1, 1))[..., None]; w = np.minimum(1, most/np.maximum(a, 1e-4)); return np.where(a < 1e-3, now, unit((np.sin((1-w)*a)*was+np.sin(w*a)*now)/np.maximum(np.sin(a), 1e-3)))          # two directions that are the same have no angle to divide by
class Soft:
    def __init__(s, name="Muxxy", c=None, kind="flesh", skin=None, seed=0, living=None, firm=None):
        s.kind, s.name, s.seed = kind, name, seed; s.firm = FIRM[kind] if firm is None else firm; c = s.c = c or coll(name); o = s.body = rest_mesh(name, c); s.suck, own = suckers(name, c); me = o.data; n = len(me.vertices); X = np.empty(n*3); me.vertices.foreach_get("co", X); s.rest = X.reshape(-1, 3)
        s.bind = Bind(s.rest); q = np.empty(len(s.suck.data.vertices)*3); s.suck.data.vertices.foreach_get("co", q); s.sbind = Bind(q.reshape(-1, 3), own)
        for m in (me, s.suck.data): a = m.attributes.new("rest", "FLOAT_VECTOR", "POINT"); v = np.empty(len(m.vertices)*3); m.vertices.foreach_get("co", v); a.data.foreach_set("vector", v)
        s.living = None if skin else living or Living(); s.mats = skin or s.living.mats; me.materials.clear(); me.materials.append(s.mats[0]); s.suck.data.materials.append(s.mats[1]); s.eyes = eyes(name, c, .03 if kind == "goo" else 0); s.arms = None; s.time = None
        e = np.empty(len(me.edges)*2, np.int32); me.edges.foreach_get("vertices", e); s.e = e.reshape(-1, 2); s.deg = np.bincount(s.e.ravel(), minlength=n).astype(float); s.D = np.zeros((n, 3)); s.DV = np.zeros((n, 3)); s.Y1 = s.YV = None
        if kind == "goo": s.film = melt(name, c, o, s.mats[0])
    # ---- what the muscles want: how far each joint bends up and to the side, how long each piece is, and how the arm leaves the body
    touch, newly = None, True          # touch(joints, backs, thickness, fresh) gives the joints back with the arms kept out of solid things
    def muscles(s, t, act):
        u = U_[None, :]; k = np.arange(ARMS)[:, None]; a = k+1+s.seed*3.7; own = 1+.22*np.sin(k*2.4+s.seed); shut = act.get("shut", 0.0); wide = act.get("wide", 0.0)
        lift = np.radians(-22+15*wander(t*.33*own[:, 0], a[:, 0])+12*np.sin(k[:, 0]*2.4+.6)); hang = np.radians(48+16*wander(t*.29*own, a+11)); coil = np.radians(205+115*wander(t*.26*own, a+23)+60*np.sin(k*1.9))
        w1 = np.exp(-((u-.22)/.17)**2); w1 = w1/w1.sum(1, keepdims=True); w2 = np.clip(u-.38, 0, 1)**1.9; w2 = w2/w2.sum(1, keepdims=True); up = -hang*w1+coil*w2
        run = 2*np.pi*(1.25*u); wave = np.sin(run-t*1.15*own+a*2.1)*(.35+u); wavs = np.sin(run*.85-t*.93*own+a*3.3)*(.35+u); up = up+np.radians(3.4)*wave; side = np.radians(3.6)*wavs+np.radians(70)*wander(t*.21*own, a+31)*w2+np.radians(26)*wander(t*.25*own, a+41)*w1
        # a stroke: the arms open wide, then draw together behind and stream
        if shut or wide:
            z = lambda A, B, w: A*(1-w)+B*w; q = np.clip(shut*1.25-.25*u, 0, 1); lift = z(z(lift, np.radians(4), wide), np.radians(-83), shut); up = z(z(up, -np.radians(34)*w1+np.radians(70)*w2, wide*.85), np.radians(1.9)*wave*(.4+u)+np.radians(20)*w2, q); side = z(side, np.radians(2.6)*wavs*(.5+u), q)
        long = 1+.05*np.sin(2*np.pi*(1.6*u)-t*1.4+a*1.3)+.05*shut*u; T, U, S = frame(lift)
        # reaching: a bend runs out along the arm and leaves it straight behind, the way a live octopus does it
        for arm, to, amt in act.get("reach", ()):
            if amt <= 0: continue
            d = unit(np.asarray(to)-ORG[arm]); w = float(smooth(min(1, amt*1.6))); out = RAD[arm]*1.1*max(0, .5-float(T[arm]@d))*w*(1-w); T1 = unit(T[arm]*(1-w)**1+out*2+d*w);          # an arm that has to turn right round swings outwards. The straight way would take it through his own body
            S1 = unit(np.cross(T1, U[arm])); T[arm], U[arm], S[arm] = T1, np.cross(S1, T1), S1
            front = -.12+1.22*amt; past = smooth((U_-front)/.16); bump = np.exp(-((U_-front)/.075)**2); bump /= max(bump.sum(), 1.0); up[arm] = up[arm]*past+np.radians(165)*bump*smooth(amt*1.9)*(1-smooth((amt-.72)/.28))+np.radians(1.1)*wave[arm]*(1-past)*(.3+U_); side[arm] = side[arm]*past+np.radians(1.3)*wavs[arm]*(1-past)*(.3+U_); long[arm] = long[arm]*(1+.20*amt*(1-past))
        thick = (1+.085*np.sin(2*np.pi*(2.6*u)-t*1.9+a*2.0)*(1-u)**.5)/np.sqrt(long); return up, side, long, thick, (T, U, S)
    def follow(s, root, F0, up, side, long):
        P = np.zeros((ARMS, N, 3)); T_, U__, S_ = (np.zeros((ARMS, N, 3)) for _ in range(3)); P[:, 0] = root; T, U, S = F0
        for i in range(N):
            c, d = np.cos(up[:, i])[:, None], np.sin(up[:, i])[:, None]; T, U = T*c+U*d, U*c-T*d; c, d = np.cos(side[:, i])[:, None], np.sin(side[:, i])[:, None]; T, S = T*c+S*d, S*c-T*d; T_[:, i], U__[:, i], S_[:, i] = T, U, S
            if i < N-1: P[:, i+1] = P[:, i]+T*(DS*long[:, i])[:, None]
        return P, T_, U__, S_
    def head(s, t, M, act, dt):
        R, o = M[:3, :3], M[:3, 3]; z = np.linspace(HEAD0, HEAD1, M_); f = smooth((z-.75)/2.0); jet = act.get("jet", 0.0); fill = act.get("fill", 0.0); by = np.radians(11)*wander(t*.42, 50+s.seed)*f; bx = np.radians(9)*wander(t*.37, 60+s.seed)*f
        br = np.full(M_, .055*np.sin(t*1.5+s.seed)+.02*np.sin(t*2.6)); C = np.zeros((M_, 3)); T = np.tile(ZED, (M_, 1)); a = b = 0.0; p = np.array([0, 0, HEAD0]); H = (HEAD1-HEAD0)/(M_-1)
        for i in range(M_): C[i] = p; a += bx[i]*.2; b += by[i]*.2; T[i] = unit(np.array([math.sin(b), -math.sin(a), math.cos(a)*math.cos(b)])); p = p+T[i]*H*(1+(.05*jet+.13*fill+br[i]*.8)*f[i])
        C = C@R.T+o; T = T@R.T
        if s.kind != "muscle":         # the soft top of the head swings behind the rest of it
            if s.hP is None: s.hP, s.hV = C.copy(), np.zeros_like(C)
            for _ in range(4): h = dt/4; k = (150-128*f)[:, None]*(1+2.4*s.firm); s.hV += (k*(C-s.hP)-(2*(.42+.35*s.firm)*np.sqrt(k))*s.hV)*h; s.hP += s.hV*h; s.hP[f <= 0] = C[f <= 0]
            g = s.hP-C; g = g-T*np.einsum('ij,ij->i', g, T)[:, None]; C = C+g*np.minimum(1, .045*(1-.5*s.firm)/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)); T = unit(np.gradient(C, axis=0))          # it swings sideways only. Along its own length it would stretch to a point
        X = unit(R[:, 0]-T*(T@R[:, 0])[:, None]); Y = np.cross(T, X); w = 1+f*(br+.13*fill-.09*jet)+.05*f*np.sin(z*3.2-t*2.2); return C, X, Y, w, w*(1+.05*f*np.sin(t*1.1+1))
    def step(s, t, dt, M, act=None, flow=None, skin=True):
        """Move to time t. M is the 4 x 4 place of the head. act may hold wide, shut, jet, fill (0 to 1) and reach [(arm, point in the head's own axes, 0 to 1)]. flow(P, t) is the water. Without skin only the arms and the head move on, which is quicker, for frames nobody will see."""
        act = act or {}; M = np.array(M); R = M[:3, :3]; up, side, long, thick, (T0, U0, S0) = s.muscles(t, act); flow = flow or (lambda P, t: 0*P); Rp = R.T
        if s.arms is None: s.hP = s.hold = s.out = None; s.newly = True
        root = ORG@Rp+M[:3, 3]; F0 = (T0@Rp, U0@Rp, S0@Rp)
        if s.kind == "muscle" or s.arms is None: A = s.follow(root, F0, up, side, long); s.arms = A[0].copy(); s.V = np.zeros_like(s.arms); s.easy = A[1]@R; s.last = (M, F0, up, side, long, A[1])
        if s.kind != "muscle" and s.time is None and s.touch: P = s.touch(A[0].copy(), A[2], radius(U_)[None]*thick*1.08+.03, True); T_ = unit(np.gradient(P, axis=1)); U__ = unit(A[2]-T_*np.einsum("aij,aij->ai", A[2], T_)[..., None]); A = (P, T_, U__, np.cross(T_, U__))          # the first picture after a cut
        if s.kind != "muscle" and s.time is not None:
            M0, G0, u0, s0, l0, D0 = s.last; D1 = s.follow(root, F0, up, side, long)[1]; s.easy = turned(s.easy, D1@R, TURN*dt); D1 = s.easy@Rp
            own = .75-.35*U_*(1-s.firm); SUB = 8; h = dt/SUB; thk = 34*(1-U_)**1.2+11; work = np.ones((ARMS, 1))*(1+7*act.get("shut", 0)+2.5*act.get("wide", 0))
            for arm, _, amt in act.get("reach", ()): work[arm] += 7*min(1, amt*3)
            stiff = np.minimum(.5, (34*(1-U_)**1.3+7)*(1+.6*s.firm)*thk*h*h*work);          # how fast each joint answers its muscle, against water thick enough that nothing springs back
            r0 = ORG@M0[:3, :3].T+M0[:3, 3]; dr = M[:3, 3]-M0[:3, 3]; far = np.linalg.norm(dr)
            if far > LEAD: dr = dr*(1-LEAD/far); s.arms = s.arms+dr; r0 = r0+dr
            for q in range(1, SUB+1):
                w = q/SUB; rt = r0*(1-w)+root*w; F = [unit(a*(1-w)+b*w) for a, b in zip(G0, F0)]; aim = unit(D0*(1-w)+D1*w); uu, ss, ll = u0*(1-w)+up*w, s0*(1-w)+side*w, l0*(1-w)+long*w; P0 = s.arms; P = P0; Tn = unit(np.gradient(P, axis=1)); v = s.V-flow(P, t); along = np.einsum("aij,aij->ai", v, Tn)[..., None]*Tn
                v = along*np.exp(-.45*thk*h)[None, :, None]+(v-along)*np.exp(-thk*h)[None, :, None]+flow(P, t); P = P+v*h; P[:, 0] = rt; T, U, S = F          # water lets an arm slide lengthways and resists it sideways
                for i in range(N-1):
                    c, d = np.cos(uu[:, i])[:, None], np.sin(uu[:, i])[:, None]; Ta, Ua = T*c+U*d, U*c-T*d; c, d = np.cos(ss[:, i])[:, None], np.sin(ss[:, i])[:, None]; Ta, Sa = Ta*c+S*d, S*c-Ta*d
                    L = (DS*ll[:, i])[:, None]; k = 1.0 if i < 2 else stiff[:, i:i+1]; To = Ta if i < 2 else unit(Ta*(1-own[i])+aim[:, i]*own[i]); x = P[:, i+1]+(P[:, i]+To*L-P[:, i+1])*k;          # a joint follows the one before it, and also knows its own place in the pose. Without that the delays add up along the arm and it bunches
                    g = x-P[:, i]; n = np.linalg.norm(g, axis=1, keepdims=True); T = g/n; P[:, i+1] = P[:, i]+T*(n+(L-n)*.92); U = unit(Ua-T*np.einsum("ij,ij->i", Ua, T)[:, None]); S = np.cross(T, U)
                e = np.diff(P, axis=1); e = unit(e); bend = np.degrees(np.arccos(np.clip(np.einsum("aij,aij->ai", e[:, 1:], e[:, :-1]), -1, 1))); w_ = .34*np.clip((bend-np.degrees(np.hypot(uu, ss))[:, 1:N-1]-10)/22, 0, 1); w_ = np.maximum(w_, np.pad((w_[:, :-2]+w_[:, 2:])/2, ((0, 0), (1, 1))))[..., None]; w_[:, 0] = 0
                P[:, 1:-1] += w_*((P[:, :-2]+P[:, 2:])/2-P[:, 1:-1])          # flesh spreads a bend sharper than the muscles ask for out along the arm. It cannot fold
                s.V = CARRY*np.clip((P-P0)/h, -26, 26); s.arms = P
            P = s.arms.copy()
            if s.firm > 0:          # a firm body holds its line: each piece of the arm leans from where the water left it towards where the muscles want it, a moment late, so nothing snaps
                if s.hold is None: s.hold, s.hv = D1.copy(), np.zeros_like(D1)
                for _ in range(4): s.hv += ((D1-s.hold)/.16**2-2*s.hv/.16)*dt/4; s.hold = s.hold+s.hv*dt/4
                e = np.diff(P, axis=1); n = np.linalg.norm(e, axis=2, keepdims=True); m = min(1, 1.2*s.firm); e = unit(e/n*(1-m)+unit(s.hold[:, :-1])*m)
                for _ in range(10):          # where the two disagree the arm would crumple at one joint, so the bend is spread along it
                    b = np.degrees(np.arccos(np.clip(np.einsum("aij,aij->ai", e[:, 1:], e[:, :-1]), -1, 1))); w = np.zeros(e.shape[:2]); w[:, 1:] = b; w[:, :-1] = np.maximum(w[:, :-1], b); w = .5*np.clip((w-9)/14, 0, 1)[..., None]; w[:, :2] = 0; w[:, -1] = 0
                    e[:, 1:-1] = unit(e[:, 1:-1]+w[:, 1:-1]*((e[:, :-2]+e[:, 2:])/2-e[:, 1:-1]))
                s.out = e@R if s.out is None else turned(s.out, e@R, 1.2*TURN*dt); e = (s.out@Rp)*n; P[:, 1:] = P[:, :1]+np.cumsum(e, axis=1)
            k = np.array([.2, .6, .2]); P = P.copy(); P[:, 1:-1] = P[:, :-2]*k[0]+P[:, 1:-1]*k[1]+P[:, 2:]*k[2]; T_ = unit(np.gradient(P, axis=1)); U__ = np.zeros_like(P); U = F0[1]
            for i in range(N): U = unit(U-T_[:, i]*np.einsum("ij,ij->i", U, T_[:, i])[:, None]); U__[:, i] = U
            if s.touch:          # the film's stone. The arms bend along it
                P = s.touch(P, U__, radius(U_)[None]*thick*1.08+.03, s.time is None or s.newly); T_ = unit(np.gradient(P, axis=1)); U = F0[1]
                for i in range(N): U = unit(U-T_[:, i]*np.einsum("ij,ij->i", U, T_[:, i])[:, None]); U__[:, i] = U
            s.newly = False; A = (P, T_, U__, np.cross(T_, U__)); s.last = (M, F0, up, side, long, D1)
        s.time = t; s.joints = A[0]; H = s.head(t, M, act, dt)
        if not skin: s.Y1 = None; s.D[:] = 0; s.DV[:] = 0; return
        bil = .20+.10*np.sin(t*.8+np.arange(ARMS)*2.2)+.55*act.get("shut", 0)*(1-act.get("glide", 0))-.25*act.get("wide", 0); Q = (*A, thick); Y = s.bind(Q, H, bil, t)
        if s.kind != "muscle": Y = s.ripple(Y, dt)
        if s.living:          # the grains that stand up in the skin when he changes
            up = s.living.bumps(s.rest, s.e)
            if up.max() > 1e-4: me = s.body.data; me.vertices.foreach_set("co", Y.astype(np.float32).ravel()); me.update(); q = np.empty(len(Y)*3, np.float32); me.vertex_normals.foreach_get("vector", q); Y = Y+q.reshape(-1, 3)*up[:, None]
        for o, co in ((s.body, Y), (s.suck, s.sbind(Q, H, bil, t))): o.data.vertices.foreach_set("co", co.astype(np.float32).ravel()); o.data.update()
        B = Matrix([[*R[i], M[i, 3]] for i in range(3)]+[[0, 0, 0, 1]]); [setattr(e, "matrix_world", B) for e in s.eyes]
        for m in s.mats:
            if m.node_tree.nodes.get("Clock"): m.node_tree.nodes["Clock"].outputs[0].default_value = t
    def ripple(s, Y, dt):
        """The skin as a thin film: each point is held to the body by a spring, and pulled along by the skin next to it."""
        if s.Y1 is None: s.Y1, s.YV = Y.copy(), np.zeros_like(Y); return Y
        v = (Y-s.Y1)/dt; acc = np.clip((v-s.YV)/dt, -160, 160); s.Y1, s.YV = Y.copy(), v; b = s.bind.loose[:, None]*(1-.72*smooth((s.rest[:, 2:]-.35)/.5)*(np.hypot(s.rest[:, :1], s.rest[:, 1:2]) < 2.2)); k = (620*(1-b)**2+34)*(1+3*s.firm);          # tight over the head, so the dome shivers and stays round
        c = 2*(.17+.30*s.firm)*np.sqrt(k); SUB = 6; h = dt/SUB; i, j = s.e[:, 0], s.e[:, 1]; n = len(Y)
        for _ in range(SUB):
            d = s.D[j]-s.D[i]; L = np.stack([np.bincount(i, d[:, q], n)-np.bincount(j, d[:, q], n) for q in range(3)], 1)/s.deg[:, None]; s.DV += (-k*s.D-c*s.DV+900*L-acc*b)*h; s.DV *= 1-.25*h; s.D += s.DV*h
        m = np.linalg.norm(s.D, axis=1, keepdims=True); s.D *= np.minimum(1, .42*(1-.6*s.firm)*b/np.maximum(m, 1e-9)+0*m); return Y+s.D

class Swimmer:
    """The animal as a body in moving water. The surge pushes him off his place, he leans and trails, and only when he has drifted too far does he draw his arms in and ease back.
    Nothing here is on a beat: when he strokes, and how hard, comes from where the water has put him. go(t, dt, home, flow) returns the place of his head and what his arms are doing."""
    def __init__(s, home, slack=.75, drag=1.5, power=3.4): s.p = np.array(home, float); s.v = np.zeros(3); s.lean = np.zeros(2); s.lv = np.zeros(2); s.slack, s.drag, s.power = slack, drag, power; s.t0 = -99.0; s.effort = 0.0; s.dir = ZED.copy(); s.near = np.zeros(3)
    def go(s, t, dt, home, flow, yaw=0.0):
        home = np.array(home, float); SUB = 6; h = dt/SUB
        for q in range(SUB):
            now = t-dt+h*(q+1); W = flow(s.p[None], now)[0]; off = home-s.p; s.near += (off-s.near)*min(1, h/.45)          # he feels where he is a little late
            ahead = s.near-(s.v*.7); far = np.linalg.norm(ahead)
            if now-s.t0 > 2.6+1.3*(math.sin(s.t0*12.9)*.5+.5) and far > s.slack: s.t0, s.effort, s.dir = now, float(np.clip(.34+.30*far, .4, .95)), ahead/far
            k = now-s.t0; push = s.effort*max(0, math.sin(math.pi*np.clip((k-.75)/1.15, 0, 1)))**1.3; a = s.drag*(W-s.v)+s.dir*push*s.power+.22*s.near; s.v += a*h; s.p += s.v*h
            rel = W-s.v; want = np.array([rel[0], rel[1]])*.30+s.dir[:2]*push*.42; s.lv += (6.5*(want-s.lean)-3.6*s.lv)*h; s.lean += s.lv*h
        k = t-s.t0; e = s.effort; wide = e*smooth(k/.85)*(1-smooth((k-.80)/.45)); shut = e*.78*smooth((k-.80)/.60)*(1-smooth((k-1.75)/1.9)); jet = e*max(0, math.sin(math.pi*np.clip((k-.75)/.95, 0, 1)))
        up = unit(np.array([math.tan(np.clip(s.lean[0], -.9, .9)), math.tan(np.clip(s.lean[1], -.9, .9)), 1.0])); M = Matrix.Translation(Vector(s.p)) @ Vector((0, 0, 1)).rotation_difference(Vector(up)).to_matrix().to_4x4() @ Matrix.Rotation(yaw, 4, "Z")
        return M, dict(wide=float(wide), shut=float(shut), jet=float(jet), fill=float(wide), glide=float(smooth((k-1.9)/1.0)))

# ---------- looks ----------
def eye_look(name="Soft octopus eye"):
    """The eye of a live octopus: a wide black bar whose top edge dips and whose inner corner hangs lower, pale blue light along the top of it and at its lower corners, and an iris the color of the skin.
    It is laid out on the ball itself, looking down local -Y, with +X towards the outside of the head. Glow is how bright the blue is. Hide turns the iris the color of stone."""
    m, n = material(name)
    if not n: return m
    M = lambda op, a, b=0.0, c=None: n("ShaderNodeMath", {"operation":op}, **({"i0":a, "i1":b} | ({"i2":c} if c is not None else {}))).outputs[0]; R = lambda v, a, b, c=0.0, d=1.0: n("ShaderNodeMapRange", {"interpolation_type":"SMOOTHSTEP"}, Value=v, From_Min=a, From_Max=b, To_Min=c, To_Max=d).outputs[0]; V = lambda k, v: (lambda q: (setattr(q, "name", k), setattr(q.outputs[0], "default_value", v), q.outputs[0])[2])(n("ShaderNodeValue"))
    q = n("ShaderNodeAttribute", {"attribute_name":"ball"}).outputs["Vector"]; x = n("ShaderNodeSeparateXYZ", Vector=q).outputs; X, Z = x[0], x[2]; r = M("SQRT", M("MULTIPLY_ADD", X, X, M("MULTIPLY", Z, Z))); ang = M("ARCTAN2", Z, X); glow, hide = V("Glow", 1.0), V("Hide", 0.0)
    u = M("DIVIDE", X, .56); u2 = M("MULTIPLY", u, u); top = M("MULTIPLY_ADD", u2, .15, .13); low = M("ADD", M("MULTIPLY_ADD", u2, .07, -.33), M("MULTIPLY", u, .11)); far = M("SUBTRACT", M("ABSOLUTE", X), .60)
    d = M("SMOOTH_MAX", M("SMOOTH_MAX", M("SUBTRACT", Z, top), M("SUBTRACT", low, Z), .16), far, .34); pupil = R(d, -.02, .05, 1.0, 0.0)
    near = M("POWER", R(d, .02, .36, 1.0, 0.0), 1.7); over = M("MULTIPLY", R(Z, .02, .22), M("MULTIPLY_ADD", u2, -.62, 1.0)); corner = M("MULTIPLY", R(M("ABSOLUTE", u), .5, 1.05), M("MULTIPLY", R(Z, -.12, .06, 1.0, .25), .62)); light = M("MULTIPLY", M("MULTIPLY", near, M("MAXIMUM", M("MAXIMUM", over, corner), .04)), M("SUBTRACT", 1.0, pupil))
    fine = n("ShaderNodeTexNoise", Vector=n("ShaderNodeCombineXYZ", X=M("MULTIPLY", ang, 1.1), Y=M("MULTIPLY", r, 13.0)).outputs[0], Scale=1.0, Detail=4.0, Roughness=.6).outputs[0]; band = M("MULTIPLY", R(M("ABSOLUTE", M("ADD", Z, .02)), .05, .34, .30, 1.0), R(r, .72, 1.0, 1.0, .35)); mix = lambda f, a, b, how="MIX": n("ShaderNodeMix", {"data_type":"RGBA", "blend_type":how}, Factor=f, i6=a, i7=b).outputs[2]
    iris = mix(R(fine, .32, .68), mix(hide, srgb("#35187a"), srgb("#3b4434")), mix(hide, srgb("#9a72e6"), srgb("#6f735c"))); iris = mix(1.0, iris, n("ShaderNodeCombineColor", Red=band, Green=band, Blue=band).outputs[0], "MULTIPLY"); iris = mix(M("MULTIPLY", light, .8), iris, srgb("#4a7be0")); iris = mix(pupil, iris, (.001, .001, .002, 1))
    s = n("ShaderNodeBsdfPrincipled", Base_Color=iris, Roughness=.35, Coat_Weight=.35, Coat_Roughness=.12, Coat_IOR=1.40, Emission_Color=srgb("#3d7dff")); n.l.new(M("MULTIPLY", M("MULTIPLY", light, glow), 1.3), s.inputs["Emission Strength"]); n("ShaderNodeOutputMaterial", Surface=s.outputs[0]); return m
def eyes(name, c, out=0.0):
    """Round eyes set deep under the brow, which hides the top of them as an octopus's heavy lid does. Skin of a darker violet runs round each."""
    look = eye_look(); dark, n = material("Soft octopus socket"); o = []
    if n: n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=srgb("#160733"), Roughness=.30, Coat_Weight=.8).outputs[0])
    for s in (-1, 1):
        for kind, mat, sc, off in (("socket", dark, (.300,.115,.235), 0), ("eye", look, (.270,.125,.210), -.035)):
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1); me = bpy.data.meshes.new(kind); bm.to_mesh(me); bm.free(); me.shade_smooth(); q = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", q); q[::3] *= s; me.attributes.new("ball", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", q)
            me.transform(Matrix.Translation((s*.40,-.665+off-out,.205)) @ Matrix.Rotation(s*math.radians(24), 4, "Z") @ Matrix.Rotation(-s*math.radians(13), 4, "Y") @ Matrix.Diagonal((*sc, 1))); o.append(obj(f"{name} {kind}{s}", me, c, [mat]))
    return o
def melt(name, c, body, mat, voxel=.036, swell=.11, passes=7):
    """A second skin made fresh in every frame: the body is swollen until its folds touch, smoothed like a liquid, and shrunk back. The body itself is hidden."""
    g = bpy.data.node_groups.new("Melt", "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); n = common.N(g); src = n("GeometryNodeObjectInfo", {"transform_space":"ORIGINAL"}, Object=body).outputs["Geometry"]
    own = n("GeometryNodeMeshToSDFGrid", Mesh=src, Voxel_Size=voxel, Band_Width=6).outputs[0]; q = own; q = n("GeometryNodeSDFGridOffset", Grid=q, Distance=swell).outputs[0]; q = n("GeometryNodeSDFGridMeanCurvature", Grid=q, Iterations=passes).outputs[0]; q = n("GeometryNodeSDFGridOffset", Grid=q, Distance=-swell*.92).outputs[0]; j = n("GeometryNodeSDFGridBoolean", {"operation":"UNION"}); [g.links.new(x, j.inputs[-1]) for x in (q, own)]; q = n("GeometryNodeSDFGridLaplacian", Grid=j.outputs[0], Iterations=1).outputs[0]          # the body itself is kept inside the film, so the brow and the arm tips stay
    out = n("GeometryNodeGridToMesh", Grid=q, Threshold=0.0, Adaptivity=0.0).outputs[0]; at = n("GeometryNodeInputNamedAttribute", {"data_type":"FLOAT_VECTOR"}, Name="rest").outputs[0]; near = n("GeometryNodeSampleNearestSurface", {"data_type":"FLOAT_VECTOR"}, Mesh=src, Value=at).outputs[0]
    out = n("GeometryNodeStoreNamedAttribute", {"data_type":"FLOAT_VECTOR","domain":"POINT"}, Geometry=out, Name="rest", Value=near).outputs[0]
    x = n("ShaderNodeSeparateXYZ", Vector=at).outputs; mth = lambda op, a, b, c=None: n("ShaderNodeMath", {"operation":op}, **({"i0":a, "i1":b} | ({"i2":c} if c is not None else {}))).outputs[0]; far = mth("MULTIPLY_ADD", mth("SQRT", mth("MULTIPLY_ADD", x[0], x[0], mth("MULTIPLY", x[1], x[1])), 0), .82, mth("MULTIPLY", x[2], -.57))
    tips = n("GeometryNodeDeleteGeometry", {"domain":"POINT"}, Geometry=src, Selection=n("ShaderNodeMath", {"operation":"LESS_THAN"}, i0=far, i1=5.2).outputs[0]).outputs[0]; j = n("GeometryNodeJoinGeometry"); [g.links.new(q_, j.inputs[0]) for q_ in (out, tips)]; out = j.outputs[0]          # the arm tips are finer than the film can hold, so they stay as they are
    out = n("GeometryNodeSetMaterial", Geometry=n("GeometryNodeSetShadeSmooth", Geometry=out).outputs[0], Material=mat).outputs[0]; n("NodeGroupOutput", Geometry=out)
    o = obj(name+" film", bpy.data.meshes.new(name+" film"), c, [mat]); o.modifiers.new("Melt", "NODES").node_group = g; body.hide_render = True; return o
