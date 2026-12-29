"""The coral reef outside the city, where the film opens. It is built on the sea floor when section 21 is rendered, so the city file stays as it is."""
import numpy as np
from mathutils import noise; from mathutils.bvhtree import BVHTree
from muxxy_film.core.common import *; from muxxy_film.sets.ruin import flat_mat, sea_stone, instances
LOOKS = dict(fire=("#5e1408","#ff6a2a"), rose=("#5a0f35","#ff5f9e"), gold=("#6b3a06","#ffc04a"), rust=("#3d0f12","#b8443a"), teal=("#06403c","#4fe0c4"), bone=("#8a7f66","#f3e6c4"))
def skin_of(look):
    """Coral in two colors, pitted all over like the small animals that built it."""
    a, b = LOOKS[look]; m = flat_mat(f"Reef {look}", srgb(a), srgb(b), .8, 1.4, .18); nt = m.node_tree
    if not nt.nodes.get("Pits"): n = N(nt); s = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); v = n("ShaderNodeTexVoronoi", {"feature":"SMOOTH_F1"}, Vector=n("ShaderNodeTexCoord").outputs["Object"], Scale=26.0); v.name = "Pits"; nt.links.new(n("ShaderNodeBump", Height=v.outputs["Distance"], Strength=.55, Distance=.03).outputs[0], s.inputs["Normal"])
    return m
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
    B, FR, ALL = (-38,52,3,30), (-38,40,-11,-4.4), (-38,52,-10,30); co = [K[f"kit coral {i}"] for i in range(4)]; sp = [K[f"kit sponge {i}"] for i in range(2)]; tf = [K[f"kit tuft {i}"] for i in range(3)]
    grow("fans", [paint(co[0], "rose", c), paint(co[1], "rust", c), paint(co[0], "fire", c)], 150, B, 2.0, 5.5, 1, .7); grow("staghorn", [paint(co[2], "bone", c), paint(co[3], "gold", c), paint(co[2], "fire", c)], 420, B, 1.3, 3.6, 2)
    grow("near coral", [paint(co[3], "rose", c), paint(co[2], "gold", c), paint(co[1], "fire", c)], 130, FR, .7, 1.9, 3); grow("tubes", [paint(sp[0], "gold", c), paint(sp[1], "rust", c), paint(sp[0], "teal", c)], 230, ALL, 1.4, 4.2, 4, .6)
    grow("soft coral", [paint(tf[0], "rose", c), paint(tf[1], "teal", c), paint(tf[2], "gold", c)], 900, ALL, .8, 2.2, 5); grow("tables", [table(i, coll("Kit"), skin_of(k)) for i, k in enumerate(("teal","gold","rust"))], 46, B, 1.2, 3.4, 6, .92)
    grow("shells", [K[f"kit barnacle {i}"] for i in range(4)], 700, ALL, .10, .30, 7, 0); br = [lump(f"kit reef brain {i}", (1,1,.8), .3, .10, i+31, coll("Kit"), skin_of(k), 5, .10) for i, k in enumerate(("bone","rose","teal"))]; grow("brains", br, 60, ALL, .8, 2.3, 8, .5)
    return R
