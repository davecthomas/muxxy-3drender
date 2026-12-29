"""The coral reef outside the city, where the film opens. It is built on the sea floor when section 21 is rendered, so the city file stays as it is."""
import math, random
import numpy as np
from mathutils import noise; from mathutils.bvhtree import BVHTree
from muxxy_film.core.common import *; from muxxy_film.sets.ruin import flat_mat, sea_stone, instances
LOOKS = dict(fire=("#5e1408","#ff6a2a"), rose=("#5a0f35","#ff5f9e"), gold=("#6b3a06","#ffc04a"), rust=("#3d0f12","#b8443a"), teal=("#06403c","#4fe0c4"), bone=("#8a7f66","#f3e6c4"))
def skin_of(look):
    """Coral in two colors, pitted all over like the small animals that built it."""
    a, b = LOOKS[look]; m = flat_mat(f"Reef {look}", srgb(a), srgb(b), .8, 1.4, .18); nt = m.node_tree
    if not nt.nodes.get("Pits"): n = N(nt); s = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); v = n("ShaderNodeTexVoronoi", {"feature":"SMOOTH_F1"}, Vector=n("ShaderNodeTexCoord").outputs["Object"], Scale=26.0); v.name = "Pits"; nt.links.new(n("ShaderNodeBump", Height=v.outputs["Distance"], Strength=.55, Distance=.03).outputs[0], s.inputs["Normal"]); base = s.inputs["Base Color"]; old = base.links[0].from_socket          # growing tips are paler than the old coral below them
    if not nt.nodes.get("Tips"): t = n("ShaderNodeAttribute", {"attribute_name":"Tip"}); t.name = "Tips"; q = srgb(b); pale = tuple(min(1, c*1.15)+(1-min(1, c*1.15))*.20 for c in q[:3])+(1,); mx = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=n("ShaderNodeMath", {"operation":"POWER"}, i0=t.outputs["Fac"], i1=2.2).outputs[0], i6=old, i7=pale); nt.links.new(mx.outputs[2], base)
    return m
def model(name, V, F, T, look):
    o = mesh(name, V, F, coll("Kit"), [skin_of(look)], smooth=True); o.data.attributes.new("Tip", "FLOAT", "POINT").data.foreach_set("value", np.array(T, np.float32)); return o
def limb(V, F, T, r, p, d, l, r0, r1, t0, t1, sides=9, bend=.22):
    """One branch: it bends, narrows and ends in a round tip. Returns the line it follows."""
    d = d.normalized(); a = d.cross(Vector((.3,.9,.2))).normalized(); b = d.cross(a); w = a*r.uniform(-bend, bend)+b*r.uniform(-bend, bend); line = lambda u: p+d*(l*u)+w*(l*u*u); base = len(V); rows = [(u, 0, 1.0) for u in (0,.2,.4,.6,.8,1.0)]+[(1.0, math.sin(q), math.cos(q)) for q in (.5,.95,1.3)]; o = r.uniform(0, 9)
    for u, up, k in rows:
        c = line(u)+d*(up*r1*1.25); rad = (r0+(r1-r0)*u)*k
        for j in range(sides): g = j*2*math.pi/sides; z = rad*(1+.16*noise.noise(Vector((math.cos(g)*1.7+o, math.sin(g)*1.7, (u+up*.2)*l*9)))); V.append(tuple(c+(a*math.cos(g)+b*math.sin(g))*z)); T.append(t0+(t1-t0)*min(1, u+up*.2))
    V.append(tuple(line(1)+d*(r1*1.3))); T.append(t1); m = len(rows)
    F += [(base+i*sides+j, base+i*sides+(j+1) % sides, base+(i+1)*sides+(j+1) % sides, base+(i+1)*sides+j) for i in range(m-1) for j in range(sides)]+[(base+(m-1)*sides+j, base+(m-1)*sides+(j+1) % sides, len(V)-1) for j in range(sides)]
    return line
def staghorn(seed, look):
    """Staghorn coral: thick at the foot, forking again and again into short fingers."""
    r = random.Random(seed); V, F, T = [], [], []
    def go(p, d, l, rad, k):
        end = k == 0; q = limb(V, F, T, r, p, d, l, rad, rad*(.62 if end else .80), .0 if k > 1 else .15 if k == 1 else .35, .05 if k > 1 else .35 if k == 1 else 1.0)
        if end: return
        for i in range(3 if k < 3 else 2): u = 1.0 if i == 0 else r.uniform(.45, .95); e = Vector((d.x+r.uniform(-.85, .85), d.y+r.uniform(-.85, .85), d.z*.75+r.uniform(.10, .60))); go(q(u), e, l*r.uniform(.60, .84), rad*r.uniform(.66, .78), k-1)
    for i in range(4): g = i*1.57+r.uniform(-.5, .5); go(Vector((.12*math.cos(g), .12*math.sin(g), -.12)), Vector((.55*math.cos(g), .55*math.sin(g), 1)), .50, .082, 3)
    return model(f"kit reef staghorn {seed}", V, F, T, look)
def fan(seed, look):
    """A sea fan: thin branches, all in one plane, spread like a hand."""
    r = random.Random(seed); V, F, T = [], [], []
    def go(p, g, l, rad, k):
        d = Vector((math.sin(g), r.uniform(-.10, .10), math.cos(g))); q = limb(V, F, T, r, p, d, l, rad, rad*(.55 if k == 0 else .78), 1-(k+1)/7, 1-k/7, 6, .14)
        if k == 0: return
        for i, h in enumerate((-.42, .40) if k > 1 else (-.35, .05, .38)): go(q(1.0 if i == 0 else r.uniform(.6, 1)), g*.96+h*r.uniform(.6, 1.25), l*r.uniform(.72, .90), rad*.76, k-1)
    for g in (-.38, .02, .36): go(Vector((g*.12, 0, -.10)), g, .40, .046, 5)
    return model(f"kit reef fan {seed}", V, F, T, look)
def tubes(seed, look):
    """Tube sponges: soft pipes of different heights with thick round rims, open at the top."""
    r = random.Random(seed); V, F, T = [], [], []; n = 22
    for i in range(7):
        g = i*2.4+r.uniform(-.3, .3); k = .13*math.sqrt(i)+.02; x, y, h, w = k*math.cos(g), k*math.sin(g), r.uniform(.42, 1.12)*(1-.05*i), r.uniform(.075, .125); lx, ly = x*.75+r.uniform(-.1, .1), y*.75+r.uniform(-.1, .1); b = len(V); o = r.uniform(0, 9)
        prof = [(w*.72, -.12, 0), (w*.86, h*.18, .05), (w*1.0, h*.42, .12), (w*.94, h*.66, .25), (w*1.04, h*.86, .45), (w*1.13, h*.96, .8), (w*1.10, h*1.0, 1), (w*.96, h*1.018, 1), (w*.80, h*.99, .7), (w*.70, h*.90, .15), (w*.62, h*.62, 0), (w*.30, h*.45, 0)]
        for rr, z, t in prof:
            for j in range(n): q = j*2*math.pi/n; e = rr*(1+.13*noise.noise(Vector((math.cos(q)*1.2+o, math.sin(q)*1.2, z*3.2)))+.03*math.sin(q*7+o)); V.append((x+lx*z+e*math.cos(q), y+ly*z+e*math.sin(q), z+.02*math.sin(q*2+o)*(z > h*.8))); T.append(t)
        F += [(b+i_*n+j, b+i_*n+(j+1) % n, b+(i_+1)*n+(j+1) % n, b+(i_+1)*n+j) for i_ in range(len(prof)-1) for j in range(n)]
    return model(f"kit reef tubes {seed}", V, F, T, look)
def paint(o, look, c): q = obj(f"{o.name} {look}", o.data.copy(), coll("Kit")); q.data.materials.clear(); q.data.materials.append(skin_of(look)); return q
def lump(name, r, squash, rough, seed, c, m, sub=5, fold=0.0):
    """A boulder, or with folds a brain coral."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); o_ = Vector((seed*7.3, seed*3.1, seed*1.7))
    for v in bm.verts:
        d = v.co.normalized(); k = 1+rough*noise.fractal(d*1.3+o_, 1.0, 2.1, 5)
        if fold: k += fold*(1-min(1, 5*abs(noise.noise(d*5.2+o_+noise.noise_vector(d*2.1+o_)*.9))))*-1
        v.co = Vector((d.x*r[0], d.y*r[1], d.z*r[2]*(squash if d.z < 0 else 1)))*k
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); return obj(name, me, c, [m])
def table(seed, c, m):
    """A table coral: a short stalk and a wide plate with a ragged edge."""
    r = np.random.RandomState(seed); n = 72; a = np.arange(n)*2*np.pi/n; e = 1+.10*np.sin(a*5+seed)+.07*np.sin(a*11+seed*2)+.05*r.rand(n); V, F = [], []
    for rr, z in ((.10,-.55),(.13,-.25),(.34,-.07),(.98,.05),(1.0,.09),(.72,.055),(.35,.03),(.02,.02)): k = e if rr > .5 else 1; V += [(x, y, z+.05*np.sin(3*t+seed)*rr) for x, y, t in zip(rr*k*np.cos(a), rr*k*np.sin(a), a)]
    F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(7) for j in range(n)]; return mesh(f"kit reef table {seed}", V, F, c, [m], smooth=True)
def build(c, at, path):
    """at is the middle of the reef on the ground plan. path is the line he swims, kept open."""
    r = np.random.RandomState(5); rock = sea_stone("Reef rock", srgb("#1d2422"), srgb("#6d6a58"), "plain", weed=.6); floor = bpy.data.objects["Sea floor"]; dg = bpy.context.evaluated_depsgraph_get(); fl = BVHTree.FromObject(floor, dg); mw = floor.matrix_world; mi = mw.inverted()
    def ground(x, y): h = fl.ray_cast(mi @ Vector((x, y, 90)), (mi.to_3x3() @ Vector((0,0,-1))).normalized()); return (mw @ h[0]).z if h[0] else 0.0
    # heaps of rock: x and y from the middle, size, height. Tall ones stand behind him, low ones between him and the lens
    HEAPS = [(-27,9,(9,6,7.5)),(-15,13,(8,6,10.5)),(-3,10,(7,5,6.0)),(8,14,(10,7,12.0)),(20,10,(8,6,7.0)),(33,13,(9,7,10.5)),(46,9,(8,6,7)),(-21,-7,(4.5,2.6,2.1)),(-8,-7.6,(3.6,2.4,1.5)),(4,-7.2,(4.6,2.6,2.0)),(16,-7.8,(3.4,2.2,1.4)),(27,-7,(4.4,2.6,2.1)),(-34,-6,(4,3,2.5)),(1,25,(13,8,15)),(27,27,(12,8,17)),(-26,26,(13,8,14))]
    R = []
    for i, (x, y, s) in enumerate(HEAPS): o = lump(f"Reef rock {i}", s, .35, .30, i+1, c, rock); o.location = (at[0]+x, at[1]+y, ground(at[0]+x, at[1]+y)-.12*s[2]); R.append(o)
    bpy.context.view_layer.update(); V, F = [], []
    for o in R: b = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [tuple(q+b for q in p.vertices) for p in o.data.polygons]
    bv = BVHTree.FromPolygons(V, F); K = bpy.data.objects; line = np.array(path)
    def spots(n, box, high=1.0, seed=0, steep=.15):
        """Places to grow, on the rock or the floor beside it, as points with the way the surface faces."""
        q = np.random.RandomState(seed); P, N_ = [], []
        while len(P) < n:
            x, y = at[0]+q.uniform(*box[:2]), at[1]+q.uniform(*box[2:]); h = bv.ray_cast(Vector((x, y, 60)), Vector((0,0,-1)))
            if h[0] and h[1].z > steep: p, m = h[0], h[1]
            elif q.rand() < .22: p, m = Vector((x, y, ground(x, y))), Vector((0,0,1))
            else: continue
            P.append(tuple(p)); N_.append(tuple(m))
        return np.array(P), np.array(N_)
    def grow(name, models, n, box, s0, s1, seed, up=.45):
        p, m = spots(n, box, seed=seed); q = np.random.RandomState(seed+50); d = np.min(np.linalg.norm(p[:, None]-line[None], axis=2), axis=1); s = (s0+(s1-s0)*q.rand(n)**1.8)*np.clip((d-2.0)/5, .25, 1)*np.where(p[:, 1] < at[1]-6, .5, 1);          # small beside his way and close to the lens
        instances(f"Reef {name}", models, p, m, s, c, upright=up, seed=seed)
    B, FR, ALL = (-38,52,3,30), (-38,40,-11,-4.4), (-38,52,-10,30); tf = [K[f"kit tuft {i}"] for i in range(3)]
    grow("fans", [fan(1, "rose"), fan(2, "rust"), fan(3, "fire")], 150, B, 2.0, 5.5, 1, .7); grow("staghorn", [staghorn(1, "bone"), staghorn(2, "gold"), staghorn(3, "fire")], 420, B, 1.3, 3.6, 2)
    grow("near coral", [staghorn(4, "rose"), staghorn(5, "gold"), fan(4, "fire"), staghorn(6, "bone")], 130, FR, .7, 1.9, 3); grow("tubes", [tubes(1, "gold"), tubes(2, "rust"), tubes(3, "teal")], 190, B, 1.4, 4.2, 4, .6)
    grow("soft coral", [paint(tf[0], "rose", c), paint(tf[1], "teal", c), paint(tf[2], "gold", c)], 900, ALL, .8, 2.2, 5); grow("tables", [table(i, coll("Kit"), skin_of(k)) for i, k in enumerate(("teal","gold","rust"))], 46, B, 1.2, 3.4, 6, .92)
    grow("shells", [K[f"kit barnacle {i}"] for i in range(4)], 700, ALL, .10, .30, 7, 0); br = [lump(f"kit reef brain {i}", (1,1,.8), .3, .10, i+31, coll("Kit"), skin_of(k), 5, .10) for i, k in enumerate(("bone","rose","teal"))]; grow("brains", br, 60, ALL, .8, 2.3, 8, .5)
    return R
