"""Makes the city solid for the soft guide's arms. Every joint of an arm remembers which side of a stone it was on, and it may not cross the surface. A wall stops the arm, a slab that moves pushes it along, and when the stone has gone the arm eases back to its own pose.
It works on the finished pose of each step and gives nothing back to the simulation, so it can never make him shake."""
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
SKIP = ("Agent at work","Agent in its sandbox","Barnacles","Tufts","Wall coral","Algae","Coral","Sponges","Kelp","Rubble","Floor weed","kit ","Water ","name ","Octopus","Muxxy","Wordmark","Motes","School","Bubbles","Fish","Manta","Eel","Whale","Jelly","Crab","Shark","Angler","Seahorse","Reef")
FREE = 4              # the first pieces of an arm belong to the body and do not bend away
EASE, REST = .16, 1.1 # seconds for an arm to drift back to its own pose once the stone has gone, and while it still rests on it. The second is slow, or the arm would tremble
CLEAR = .05           # metres kept between skin and stone
PUSH, STOP = 11.0, 22 # metres a second. The fastest that a loose stone can push an arm, and that a wall can turn one aside
LAG, SLIP = 1.1, .35  # metres and seconds. When a stone gets this far ahead of an arm that gives way to it, the arm slips past it for a moment
FLIES = 11.0          # metres a second. A loose thing that flies past him faster than this does not take his arms along
def world(o):
    """Where an object is now, without waiting for the scene to update."""
    return o.matrix_basis if o.parent is None else world(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis
class Stone:
    """One solid thing. Its surface is only read when an arm first comes near it."""
    def __init__(s, o, moves): s.o, s.moves, s.tree = o, moves, None; s.box = np.array([tuple(v) for v in o.bound_box]); s.lo = s.hi = s.was = s.mid = None; s.on = s.full = False; d = np.sort(np.ptp(s.box, axis=0)); s.flat = d[0] < .3*d[1]; s.place(); s.was = None
    def place(s, him=None, dt=1):
        """Where it is now. him: how far he moved in this step. It keeps where it was a step ago, so that an arm it runs into is pushed and not passed through."""
        o = s.o; s.was = s.local if s.on else None; s.on = not o.hide_render and (not s.moves or (o.parent or o).scale.x > .03)
        if s.on: s.m = world(o); s.inv = s.m.inverted_safe(); s.local = np.array(s.inv); c = np.array(s.m @ Vector(s.box.mean(0))); went = c-s.mid if s.mid is not None else 0*c; s.mid = c; M = np.array(s.m); B = s.box@M[:3, :3].T+M[:3, 3]; s.lo, s.hi = B.min(0), B.max(0); s.k = s.m.median_scale; s.n = s.m.to_3x3().inverted_safe().transposed(); s.on = him is None or np.linalg.norm(went-him) < FLIES*dt
        else: s.mid = None
    def read(s):
        """An open sheet, such as a strip of light or a channel, has no inside. It is kept off from both sides."""
        me = s.o.data; n = len(me.vertices); q = np.empty(n*3, np.float32); me.vertices.foreach_get("co", q); q = q.reshape(-1, 3); s.tree = BVHTree.FromPolygons(q.tolist(), [tuple(f.vertices) for f in me.polygons])
        e = np.empty(len(me.loops), np.int32); me.loops.foreach_get("edge_index", e); s.shut = (np.bincount(e, minlength=len(me.edges)) == 2).mean() > .97; me.calc_loop_triangles(); k = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get("vertices", k); A, B, C = (q[k.reshape(-1, 3)[:, i]].astype(float)-q.mean(0) for i in range(3)); v = np.einsum("ij,ij->i", A, np.cross(B, C)).sum()/6; s.way = -1.0 if v < 0 and s.shut else 1.0; s.full = bool(s.shut and abs(v) > .55*np.prod(np.ptp(q, axis=0)))          # full: a block fills its own box, an animal does not
    def within(s, q):
        """Whether a point in the stone's own axes is inside it."""
        h = s.tree.find_nearest(q); return h[0] is not None and (q-h[0]).dot(h[1])*s.way < 0
    def keep(s, q0, q1, r, quick):
        """A joint goes from q0 to q1, both in the stone's own axes. Where it has to be instead, in the world, or None if nothing is in its way. r is how far off the surface it must stay."""
        if s.tree is None: s.read()
        q1 = Vector(q1)
        if q0 is not None:
            q0 = Vector(q0); d = q1-q0; l = d.length
            if l > 1e-6:
                h = s.tree.ray_cast(q0, d/l, l)
                if h[0] is not None and not (s.shut and h[1].dot(d)*s.way > 0):          # on its way out of a closed stone it may pass
                    n = (s.n @ h[1]).normalized(); n = -n if h[1].dot(d) > 0 else n; p = s.m @ q1; return p+n*(r-(p-s.m @ h[0]).dot(n))
        h = s.tree.find_nearest(q1, (8.0 if s.shut else r)/s.k)
        if h[0] is None: return None
        p, at = s.m @ q1, s.m @ h[0]; n = (s.n @ h[1]).normalized()*s.way; d = p-at; l = d.length
        if s.shut and d.dot(n) < 0: go = l+r; return p+(n if l < 1e-4 else -d/l)*(go if quick else min(go, .12))          # it is inside. It comes out by the shortest way, and not all at once
        return p+(d/l if l > 1e-4 else n)*(r-l) if l < r else None
    def near(s, p, far):
        """The closest point of the surface: how far outside it p is (negative inside) and which way is out."""
        if s.tree is None: s.read()
        h = s.tree.find_nearest(s.inv @ p, far/s.k)
        if h[0] is None: return None
        at = s.m @ h[0]; n = (s.n @ h[1]).normalized()*s.way; d = p-at; l = d.length; side = d.dot(n) if s.shut else 1.0; return (l, d/l) if side >= 0 and l > 1e-4 else (-l, n if l < 1e-4 else -d/l)
class Touch:
    def __init__(s, city, shot):
        ok = lambda o: o.type == "MESH" and not o.name.startswith(SKIP) and not o.get("mark") and len(o.data.polygons) > 3 and "letters" not in o.name and "glow" not in o.name.lower() and not (o.name.startswith("cable") and o.name.endswith("light")); carried = lambda o: o.parent is not None and o.parent.name == "Pull request"          # the block that the film moves about
        s.still = [Stone(o, False) for o in city if ok(o) and not o.hide_render and not carried(o)]; s.still = [q for q in s.still if q.on]; s.lo, s.hi = (np.array([getattr(q, k) for q in s.still]) for k in ("lo", "hi")); s.shot = [Stone(o, True) for o in [*shot, *(o for o in city if carried(o))] if ok(o) and o.parent]; s.X = s.root = None; s.hits = 0; s.through_ = {}; s.past = {}; s.met = set()
    def about(s, lo, hi, moving):
        L = [s.still[i] for i in np.flatnonzero(((s.lo < hi) & (s.hi > lo)).all(1))]; return L+[q for q in moving if (q.lo < hi).all() and (q.hi > lo).all()]
    def __call__(s, P, R, held, fresh, dt):
        """P: the joints of the arms in the world, as he would hold them in open water. R: how thick the arm is at each. held: arms that hold something, which may touch loose things."""
        root = P[:, 0].mean(0); him = root-s.root if s.root is not None and not fresh else None; s.root = root; moving = [q for q in s.shot if q.place(him, dt) or q.on]; fresh = fresh or s.X is None; was = P if fresh else s.X; lay = {k[0] for k in s.met}; O = np.zeros_like(P) if fresh else s.O*np.exp(-dt/np.array([REST if a in lay else EASE for a in range(len(P))]))[:, None, None]; L = np.linalg.norm(np.diff(P, axis=1), axis=2, keepdims=True); own = P+O; X = own.copy(); lo, hi = np.minimum(was, X).min(1)-.5, np.maximum(was, X).max(1)+.5; near = [s.about(lo[a], hi[a], () if a in held else moving) for a in range(len(P))]; s.hits = 0; s.met = set(); loose = {id(q) for q in moving}; s.past = {k: v-dt for k, v in s.past.items() if v > dt}; near = [[o for o in L_ if (a, id(o)) not in s.past] for a, L_ in enumerate(near)]
        for i in range(24 if fresh else 5):
            n = s.edges(X, R, near, fresh, i == 0)+s.push(X, None if fresh else was, R, near)
            if not n: break
            s.hits += n; D = X-own
            for _ in range(3): D[:, FREE:-1] = D[:, FREE:-1]*.5+(D[:, FREE-1:-2]+D[:, FREE+1:])*.25          # its neighbours come along, so the arm bends and does not kink
            X = s.length(own+D, L)
        if s.hits or np.abs(O).max() > 1e-4:
            if not s.hits: X = s.length(X, L)
            s.push(X, None if fresh else was, R, near); X = s.length(X, L)
            if not fresh:
                D = X-own; far = np.linalg.norm(D, axis=2).max(1); hit = np.array([any(k[0] == a and k[1] in loose for k in s.met) for a in range(len(P))]); alive = {id(q) for q in moving if not (q.flat or q.full)}; D *= np.minimum(1, np.where(hit, PUSH, STOP)*dt/np.maximum(far, 1e-6))[:, None, None]; D[[a for a in np.flatnonzero(hit) if all(k[1] in alive for k in s.met if k[0] == a)]] *= .35; X = s.length(own+D, L)          # animals push softly
                for a in np.flatnonzero(hit & (far > PUSH*dt+LAG)): s.past.update({k: SLIP for k in s.met if k[0] == a and k[1] in loose})
            s.O = X-P; s.O[np.abs(s.O) < 1e-5] = 0
        else: s.O = O*0
        s.X = X; return X
    def length(s, X, L):
        """Give every piece its own length again, from the body outwards."""
        for i in range(FREE, X.shape[1]-1): g = X[:, i+1]-X[:, i]; X[:, i+1] = X[:, i]+g*(L[:, i]/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6))
        return X
    def edges(s, X, R, near, quick, first):
        """A stone can cut across an arm between two joints. At a corner the arm is lifted off it. A plate or a wall slides the arm off by its nearest edge, and if that is too far the rest of the arm is drawn back to the side the body is on."""
        n = 0; most = 1.5 if quick else .16; s.through_ = {} if first else s.through_
        for a, O in enumerate(near):
            for o in O:
                if o.tree is None: o.read()
                if o.moves and not (o.flat or o.full): continue          # an animal turns an arm aside joint by joint
                Q = X[a, FREE-1:]@o.local[:3, :3].T+o.local[:3, 3]; lo, hi = o.box.min(0), o.box.max(0)
                for i in np.flatnonzero(((np.minimum(Q[:-1], Q[1:]) <= hi) & (np.maximum(Q[:-1], Q[1:]) >= lo)).all(1)):
                    u, v = Vector(Q[i]), Vector(Q[i+1]); d = v-u; l = d.length
                    if l < 1e-6: continue
                    h = o.tree.ray_cast(u, d/l, l)
                    if h[0] is None: continue
                    k = o.tree.ray_cast(v, -d/l, l); j = FREE-1+i; n1 = (o.n @ h[1]).normalized(); n1 = -n1 if h[1].dot(d) > 0 else n1; n2 = (o.n @ k[1]).normalized() if k[0] is not None else -n1; n2 = -n2 if k[0] is not None and k[1].dot(d) < 0 else n2
                    if o.shut and o.within(u) != o.within(v): continue          # one end is inside. That joint is moved by the stone itself
                    mid = (h[0]+(k[0] if k[0] is not None else h[0]))/2; r = float(R[a, j])+CLEAR; n += 1
                    if n1.dot(n2) > -.5: g = (n1+n2).normalized()*min(most, (o.m @ h[0]-o.m @ (k[0] or h[0])).length*.5+r*.5); X[a, max(FREE, j):j+2] += np.array(g); continue
                    ax = int(np.argmax(np.abs(np.array(h[1])))); best = None
                    for b in range(3):
                        if b == ax: continue
                        for side, edge in ((-1, lo[b]), (1, hi[b])):
                            w = o.m.to_3x3().col[b]*side; far = abs(edge-mid[b])*w.length
                            if best is None or far < best[0]: best = (far, w.normalized())
                    if best[0] < 1.6: X[a, max(FREE, j):j+2] += np.array(best[1])*min(most, best[0]+r); s.through_[a, id(o)] = min(j, s.through_.get((a, id(o)), 99)); continue
                    e = np.array(n1); at = np.array(o.m @ h[0]); gap = (X[a, j+1:]-at)@e; X[a, j+1:] += e*np.clip(r-gap, 0, most*2)[:, None]; s.through_[a, id(o)] = min(j, s.through_.get((a, id(o)), 99)); break
        return n
    def push(s, X, was, R, near):
        """Move every joint that is in stone, or that crossed into it, back to the side it came from."""
        n = 0
        for a, O in enumerate(near):
            for o in O:
                m = o.local; B = X[a, FREE:]@m[:3, :3].T+m[:3, 3]; w = o.was if o.moves else m; A = B if was is None or w is None else was[a, FREE:]@w[:3, :3].T+w[:3, 3]; r = R[a, FREE:]+CLEAR; e = r[:, None]/o.k
                stop = s.through_.get((a, id(o)), 99)-FREE          # past the place where a stone cuts through an arm, the joints are on the wrong side of it and must be free to come back
                for i in np.flatnonzero(((np.minimum(A, B) <= o.box.max(0)+e) & (np.maximum(A, B) >= o.box.min(0)-e)).all(1)):
                    if i > stop: break
                    p = o.keep(None if A is B else A[i], B[i], float(r[i]), was is None)
                    if p is not None: X[a, FREE+i] = p; n += 1; s.met.add((a, id(o)))
        return n
    def inside(s, P, R, held):
        """For checks: how many joints are in stone, and the deepest."""
        n, d = 0, 0.0; moving = [q for q in s.shot if q.on]
        for a in range(len(P)):
            for o in s.about(P[a].min(0), P[a].max(0), () if a in held else moving):
                for i in range(6, P.shape[1]):
                    h = o.near(Vector(P[a, i]), 1.2)
                    if h and o.shut and h[0] < -.04: n += 1; d = min(d, h[0])
        return n, d
    def through(s, P, held):
        """For checks: whether any arm goes in at one side of a surface and out at the other."""
        moving = [q for q in s.shot if q.on]
        for a in range(len(P)):
            for o in s.about(P[a].min(0), P[a].max(0), () if a in held else moving):
                if o.tree is None: o.read()
                Q = [o.inv @ Vector(p) for p in P[a, 6:]]
                for u, v in zip(Q, Q[1:]):
                    d = v-u
                    if o.tree.ray_cast(u, d.normalized(), d.length)[0] is not None: return True
        return False
