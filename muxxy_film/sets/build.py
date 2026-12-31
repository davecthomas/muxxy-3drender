"""Assemble the drowned city and save scenes/muxxy-city.blend.  blender -b -P muxxy_film/sets/build.py
Every large thing here is a real part of Muxxy, and its form says what the part does."""
import sys, os, time; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.abspath(f"{__file__}/../../.."))
from muxxy_film.sets.ruin import *; from muxxy_film.sets.city import *; from muxxy_film.sets import city; from muxxy_film.characters import octopus; from muxxy_film.sets import wonders; from muxxy_film.shots import film; from muxxy_film.sets import links, waterworks
T0 = time.time(); reset(); S = bpy.context.scene
def tick(m): print(f"[{time.time()-T0:5.1f}s] {m}", flush=True)
H, C, G, P, L, U = (coll(n) for n in ("Landmarks", "Carvings", "Ground", "Pipes", "Lights", "Undercity")); Mo = coll("Modules"); Gr = coll("Growth"); Kt = coll("Kit")
gW, gM, gE = flow("Flow: work", CYAN), flow("Flow: model calls", AMBER, speed=11, gap=12), flow("Flow: events", VIOLET, speed=5, gap=9)
glowc = emission_mat("Agent at work", CYAN, 5)
def panel(*a, **k): return carve(a[0], a[1], a[2], a[3], a[4], a[5], C, **k)
def ball(name, at, r, c, m):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); o = obj(name, me, c, [m]); o.location = at; return o
def drum(name, x, y, r, z0, z1, c, mat, m=72, bev=.25):
    V = [(x+q*math.cos(2*math.pi*j/m), y+q*math.sin(2*math.pi*j/m), z) for q, z in ((r-bev,z0),(r,z0+bev),(r,z1-bev),(r-bev,z1)) for j in range(m)]
    return mesh(name, V, [(q*m+j, q*m+(j+1)%m, (q+1)*m+(j+1)%m, (q+1)*m+j) for q in range(3) for j in range(m)]+[tuple(reversed(range(m))), tuple(3*m+j for j in range(m))], c, [mat])
CX, CY, OR = 16, 118, 11.5; UP = Vector((0,0,1))
def round_face(deg): a = math.radians(deg); nrm = Vector((math.cos(a),math.sin(a),0)); return nrm, (UP.cross(nrm), UP)

# ---------- sea floor ----------
def depth(X, Y):
    """Height of the sea floor. The city stands on rock, and each chasm is a boundary between networks."""
    q = np.stack([X, Y, X*0], 1); n1, n2, n3 = noise_pts(q, .11, 2)-.5, noise_pts(q, .42, 9)-.5, noise_pts(q, .035, 5)-.5
    z = np.clip(noise_pts(q, .085, 33)-.50, 0, 1)*2.6+n2*.16; cut = np.zeros_like(X)
    for x0, x1, y0, y1 in CHASMS.values(): d = np.minimum(np.minimum(X-x0, x1-X), np.minimum(Y-y0, y1-Y))+n1*2.6+n2*1.4; t = np.clip(d/2.6+.35, 0, 1); cut = np.maximum(cut, t*t*(3-2*t))
    out = np.maximum.reduce([X-(238+n3*30), Y-(226+n1*8+n3*14), -174-X+n3*30]); t = np.clip(out/9, 0, 1); cut = np.maximum(cut, t*t*(3-2*t)*.95)
    shore = np.clip((-12-Y)/60, 0, 1); z += shore*(n3*14+3*n1); return z-cut*(44+n1*8)
gx, gy = np.arange(-330, 345, 1.2), np.arange(-190, 390, 1.2); X, Y = np.meshgrid(gx, gy, indexing="ij"); X, Y = X.ravel(), Y.ravel(); Z = depth(X, Y); R = np.hypot(X-CX, Y-CY); near = (R > OR-.8) & (R < OR+1.4); k = (OR+.6)/np.where(near, R, 1); X = np.where(near, CX+(X-CX)*k, X); Y = np.where(near, CY+(Y-CY)*k, Y); Z = np.where(R < OR+3, np.minimum(Z, .1), Z)
nx, ny = len(gx), len(gy); I = np.arange(nx*ny).reshape(nx, ny); q = np.stack([I[:-1,:-1], I[1:,:-1], I[1:,1:], I[:-1,1:]], -1).reshape(-1, 4); q = q[~(R[q] < OR-.7).any(1)]
me = bpy.data.meshes.new("Sea floor"); me.vertices.add(len(X)); me.vertices.foreach_set("co", np.stack([X, Y, Z], 1).astype(np.float32).ravel()); me.loops.add(len(q)*4); me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, len(q)*4, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
def seabed():
    m, n = material("Sea floor")
    if n:
        g = n("ShaderNodeNewGeometry"); p = g.outputs["Position"]; nz = n("ShaderNodeSeparateXYZ", Vector=g.outputs["Normal"]).outputs[2]
        w = n("ShaderNodeVectorMath", {"operation":"MULTIPLY_ADD"}, i0=n("ShaderNodeTexNoise", Vector=p, Scale=.5, Detail=2.0).outputs["Color"], i1=(1,1,1), i2=p).outputs[0]; vp = n("ShaderNodeVectorMath", {"operation":"MULTIPLY"}, i0=w, i1=(.42,.42,0)).outputs[0]
        ed = n("ShaderNodeTexVoronoi", {"feature":"DISTANCE_TO_EDGE"}, Vector=vp).outputs[0]; tone = n("ShaderNodeSeparateColor", Color=n("ShaderNodeTexVoronoi", Vector=vp).outputs["Color"]).outputs[0]; gap = n("ShaderNodeMapRange", Value=ed, From_Max=.05, To_Min=1.0, To_Max=0.0).outputs[0]
        st = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=tone, i6=srgb("#23251f"), i7=srgb("#5d5a4b")).outputs[2]; st = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=gap, i6=st, i7=srgb("#12130f")).outputs[2]
        st, alg, _ = growth(n, g, st, .9, .42, .15, 1.0)
        big = n("ShaderNodeTexNoise", Vector=p, Scale=.085, Detail=7.0, Roughness=.6).outputs[0]; fine = n("ShaderNodeTexNoise", Vector=p, Scale=7.0, Detail=6.0).outputs[0]
        rp = n("ShaderNodeTexWave", {"bands_direction":"DIAGONAL"}, Vector=p, Scale=.55, Distortion=5.0, Detail=2.0, Detail_Scale=.6).outputs[1]; sand = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=fine, i6=srgb("#5e563f"), i7=srgb("#a39672")).outputs[2]
        k = n("ShaderNodeMapRange", {"interpolation_type":"SMOOTHSTEP"}, Value=n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=fine, i1=.10, i2=big).outputs[0], From_Min=.49, From_Max=.58).outputs[0]; k = n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=k, i1=n("ShaderNodeMapRange", Value=nz, From_Min=.62, From_Max=.86).outputs[0]).outputs[0]
        c = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=k, i6=st, i7=sand).outputs[2]; hs = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=gap, i1=-1.2, i2=fine).outputs[0]; h = n("ShaderNodeMix", Factor=k, i2=hs, i3=n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=rp, i1=.9, i2=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=fine, i1=.25).outputs[0]).outputs[0]).outputs[0]
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=.9, IOR=1.12, Normal=n("ShaderNodeBump", Strength=.8, Distance=.13, Height=h).outputs[0]).outputs[0])
    return m
floor = obj("Sea floor", me, G, [seabed()])
field("Opening curb", lambda X, Y, Z: both(cyl(X, Y, OR+1.7, CX, CY), -cyl(X, Y, OR, CX, CY), between(Z, -2, 1.15)), (CX-13.6,CX+13.6,CY-13.6,CY+13.6,-2,1.3), G, [lime()], vox=.26, jut=.12, bite=.7, erode=.16, block=(2.4,1.2))
tick("sea floor")

# ---------- module stones: every one a real module, no two alike ----------
CORR = links.corridors(.5)
def blocked(x0, x1, y0, y1, pad=.6): return any(x0 < b+pad and x1 > a-pad and y0 < d+pad and y1 > c-pad for a, b, c, d in list(STREETS)+list(HEROES.values())+CORR)
VIEW = np.array([(tuple(f["cam"]), tuple(f["look"])) for sc in film.SCENES for f in sc["frames"]]+[(tuple(f["cam"]), tuple(f["guide"]["at"])) for sc in film.SCENES for f in sc["frames"]]+[(tuple(f["cam"]), (f["look"][0], f["look"][1], 3)) for sc in film.SCENES for f in sc["frames"] if f["cam"][2] < 14]+film.CLEAR, float)
TRIP = []          # the camera also needs clear water between one frame and the next
for sc in film.SCENES:
    for f, g in zip(sc["frames"], sc["frames"][1:]): q = [tuple(f["cam"])]+[tuple(v[0]) for v in film.VIA.get(g["id"], ())]+[tuple(g["cam"])]; TRIP += list(zip(q, q[1:]))+list(zip(q[1:], q))
TRIP += [(tuple(f["cam"]), tuple(q[1])) for sc in film.SCENES for f in sc["frames"] for q in film.POINTS.get(sc["n"], ()) if math.dist(f["cam"], q[1]) < 75]; VIEW2 = np.concatenate([VIEW, np.array(TRIP, float)])
def sight(P, r=2.4, flat=False, far=.8, views=None):
    """True where a point is clear of every camera and of the line from it to what it films."""
    P = np.atleast_2d(np.asarray(P, float)); ok = np.ones(len(P), bool); q = 2 if flat else 3
    for a, b in (VIEW if views is None else views):
        d = (b-a)*far; e = a+d; m = r*1.6; I = np.flatnonzero(ok & (P[:,0] > min(a[0],e[0])-m) & (P[:,0] < max(a[0],e[0])+m) & (P[:,1] > min(a[1],e[1])-m) & (P[:,1] < max(a[1],e[1])+m))
        if not len(I): continue
        Q = P[I]; L = (d[:q]**2).sum() or 1; t = np.clip(((Q[:,:q]-a[:q])*d[:q]).sum(1)/L, 0, 1); near = np.linalg.norm(Q[:,:q]-a[:q]-t[:,None]*d[:q], axis=1) < r*(1+.5*(t < .15)); z = a[2]+t*d[2]
        ok[I] = ~(near & (Q[:,2] < z+6) & ((z < 30) | (not flat)) & ((Q[:,2] > z-9) | (z < 14)))
    return ok
def seen(x, y, w): return not sight([(x+i*w, y+j*w, 5) for i in (-1,0,1) for j in (-1,0,1)], 1.6, True).all()
pit = 6.9
def plots(k):
    out = []
    for i in range(int(-172/k), int(233/k)):
        for j in range(1, int(216/k)):
            x, y = i*k+(j % 3-1)*k*.14, 8+j*k*.97+(i % 2)*k*.19
            if x < -26 and 100 < y < 200: continue             # the code host's quarter
            if x > -170 and x < 232 and y < 222 and not blocked(x-k*.41, x+k*.41, y-k*.41, y+k*.41, .3) and not seen(x, y, k*.36): out.append((x, y))
    return out
cells_ = plots(pit)
while len(cells_) < len(DATA) and pit > 4.6: pit -= .1; cells_ = plots(pit)
order = {}
for k, m in DATA.items(): order.setdefault(m["package"], []).append(k)
place, free = {}, set(cells_)
for pk in sorted(order, key=lambda p: (p == "core", len(order[p]))):
    ax, ay = ANCHOR[pk]
    for k in sorted(order[pk], key=lambda k: -DATA[k]["lines"]):
        c = min(free, key=lambda c: (c[0]-ax)**2+(c[1]-ay)**2, default=None)
        if c is None: break
        free.discard(c); place[k] = c
tick(f"{len(cells_)} plots, {len(place)} of {len(DATA)} modules placed")
height = {}; mats_ = [basalt(), basalt(), green(), lime(), sand_stone(), giant()]
def facing(x, y):
    out = []
    for f, dx, dy in (("S",0,-1),("E",1,0),("W",-1,0),("N",0,1)):
        px, py = x+dx*9, y+dy*9
        if any(a-3 < px < b+3 and c-3 < py < d+3 for a, b, c, d in STREETS): out.append(f)
    return out[:3] or ["S"]
for q_, (k, (x, y)) in enumerate(place.items()):
    m = DATA[k]; h = height[k] = 5+21*min(1, m["lines"]/1500)**.7; w = pit*(.325+rnd.random()*.08); kind = rnd.choice((0,0,1,1,2,3,4,5,6,7)) if h > 8 else rnd.choice((0,3,5,7)); mt = mats_[rnd.randrange(6)]
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rnd.gauss(0, 7)), 4, "Z") @ Matrix.Rotation(math.radians(rnd.gauss(0, 2.6)), 4, "X") @ Matrix.Rotation(math.radians(rnd.gauss(0, 2.6)), 4, "Y")
    a = dict(vox=.34, M=M, seed=q_ % 41, crumble=rnd.choice((0,.15,.35,.6)), top=h, erode=.2, jut=.13, bite=.75, block=rnd.choice(((2.2,1.1),(3,1.6),(1.6,.8)))); base = (-w,w,-w,w,-2,4.9); nm = f"mod {k}"
    if kind == 0: ruin(nm, [base,(-w,w,-w,w,-2,h*.62),(-w+.6,w-.6,-w+.6,w-.6,h*.6,h)], Mo, [mt], **a)
    elif kind == 5: ruin(nm, [base]+[(-w+i*.75,w-i*.75,-w+i*.75,w-i*.75,-2,h*(i+1)/4) for i in range(4)], Mo, [mt], **a)
    elif kind == 7: ruin(nm, [base,(-w*.9,w*.9,-w*.5,w*.35,-2,h)], Mo, [mt], **a)
    elif kind == 6: ruin(nm, [base,(-w,-w+1,-w,w,-2,h),(w-1,w,-w,w,-2,h*.8),(-w,w,w-1,w,-2,h*.95),(-w,w,-w,-w+1,-2,h*.55)], Mo, [mt], **{**a, "crumble":.7})
    else:
        r1 = random.Random(q_); hs = [(r1.uniform(-.52,.52)*w, r1.uniform(-.52,.52)*w, r1.uniform(.55,1)*h) for _ in range(6)]+[(0,0,h)]
        def fn(X, Y, Z, w=w, h=h, kind=kind, hs=hs):
            b = both(np.abs(X)-w, np.abs(Y)-w, between(Z, -2, 4.9))
            if kind == 1: return any_(b, both(np.maximum(np.abs(X), np.abs(Y))-w*(1.0-.5*np.clip(Z/h, 0, 1)), between(Z, -2, h)))
            if kind == 2: return any_(b, *[both(hexp(X, Y, w*.40, hx, hy, .2), between(Z, -2, hh)) for hx, hy, hh in hs])
            if kind == 3: s = np.floor(Z/2.4); return any_(b, both(np.hypot(X-.34*np.sin(s*2.1), Y-.34*np.cos(s*3.7))-w*.86, between(Z, -2, h)))
            return any_(b, both(cyl(X, Y, w*.92), between(Z, -2, h-w*.8)), both(np.sqrt(X*X+Y*Y+(Z-(h-w*.85))**2)-w*.9, -(np.sqrt(X*X+Y*Y+(Z-(h-w*.85))**2)-w*.62), -(cyl(X, Y, w*.3))))
        field(nm, fn, (-w,w,-w,w,-2,h+.2), Mo, [mt], **a)
    for f in facing(x, y):
        dx, dy = {"S":(0,-1),"N":(0,1),"E":(1,0),"W":(-1,0)}[f]; o = carve(f"name {k} {f}", [(m["name"].replace("_"," ").upper(), .9, 0, 0)], min(4.3, w*1.86), 1.5, (dx*(w+.2), dy*(w+.2), min(3.4, h-1.6)), f, C, depth=.16, thick=.5, gold=False, res=2, border=False, M=M)
tick("modules raised")

# ---------- the Edge: alone on the far shore. The causeway is the only way over ----------
aged("Edge gatehouse", [(-22,-5.5,-6,6,-2,26),(5.5,22,-6,6,-2,26),(-5.5,5.5,-6,6,13,26),(-23,-4.9,-7,7,-2,1.6),(4.9,23,-7,7,-2,1.6),(-22.7,22.7,-6.7,6.7,24.6,25.6),(-15,-11,-7.4,-6,-2,22),(11,15,-7.4,-6,-2,22),(-22,-16,-6,6,26,37),(17,22,-6,6,26,31),(-6.3,6.3,-6.8,6.8,13,14.2)], H, giant(), crumble=.22, top=37, block=(3.6,1.8))
panel("EDGE", [("EDGE",4.0,0,.9),("SIGN-IN · ROLES · ROUTING",1.05,0,-1.95)], 18, 6.4, (0,-7.0,19.2), "S", depth=.4)
aged("Causeway", [(-7.4,7.4,5,37,-2.6,-.05),(-7.6,-6.6,6,36,-.5,1.0),(6.6,7.6,6,36,-.5,1.0)]+[(-5.5,5.5,y-1.7,y+1.7,-46,-2) for y in (13.5,20,26.5)], H, lime(), vox=.32, bite=1.0)
aged("Rampart west", [(-300,-7.5,30.4,35.2,-3,12)]+[(x-2.4,x+2.4,29.6,36.2,-3,15+(x % 5)) for x in range(-290,-20,23)]+[(-13,-7,29.4,36.4,-3,22)], H, basalt(), vox=.62, crumble=.62, top=22, bite=1.4)
aged("Rampart east", [(7.5,260,30.4,35.2,-3,12)]+[(x-2.4,x+2.4,29.6,36.2,-3,15+(x % 5)) for x in range(34,255,23)]+[(7,13,29.4,36.4,-3,19)], H, basalt(), vox=.62, crumble=.62, top=22, bite=1.4)
panel("PRIVATE", [("PRIVATE",1.15,0,.55),("NETWORK",1.15,0,-.85)], 5.2, 3.4, (-10,29.2,8.5), "S", depth=.22)
aged("Console desk", [(-17,-9,-25,-21,-1,3.4),(-17.6,-8.4,-25.4,-20.6,-1,.8),(-17,-9,-22.2,-21,3.4,9.6)], H, sand_stone())
panel("CONSOLE", [("CONSOLE",1.35,0,1.6)], 7.2, 5.4, (-13,-22.45,6.6), "S", depth=.25)
relief("Console glyph", [[(-2.6,-2),(-2.6,.2),(2.6,.2),(2.6,-2),(-2.6,-2)],[(-1.9,-1.3),(-.9,-.6)],[(-.5,-1.35),(1.6,-1.35)]], frame((-13,-22.43,6.6),"S"), C, r=.11, glow=gW)
aged("Command line stone", [(10,15.5,-24,-21.6,-1,8.4),(9.5,16,-24.5,-21.1,-1,.8)], H, green())
panel("MH", [("MH",2.2,0,1.0),("COMMAND LINE",.62,0,-1.3)], 4.8, 4.6, (12.75,-24.2,5.2), "S", depth=.25)
mass("Tracker tower", -41,-27,-22,-9,36,H,3,m=sand_stone(),crumble=.45,top=36)
panel("TRACKER", [("TRACKER",2.0,0,1.9),("GITHUB ISSUES",1.0,0,-.6),("JIRA",1.0,0,-2.2)], 11, 7.4, (-34,-22.9,6.6), "S")
wonders.offerings(H, C, gW, depth); wonders.label_watch(H, C, gW)
tick("the Edge")

# ---------- the Planner, with the Task Manager's lighthouse built into the same block: one process ----------
mass("Planner", -23,23,60,84,34,H,2,crumble=.3,top=34,m=lime())
panel("PLANNER", [("PLANNER",3.6,0,0)], 25, 5.2, (0,59.1,5.2), "S", depth=.42)
aged("Planner relief field", [(-18,18,58.9,60.4,9,31.5)], H, slab_mat(), jut=0, bite=.35, erode=.1, vox=.24)
tree = [[(0,-10.5),(0,-5.5)]]; lv = [(0,-5.5)]; nodes = [(0,-5.5,1.15)]
for row, (xs, y) in enumerate((((-10,0,10),-.2),((-14.5,-10,-5.5,0,5.5,10,14.5),4.4),((-14.5,-10,-5.5,0,5.5,10,14.5),8.6))):
    for i, x in enumerate(xs):
        px, py = min(lv, key=lambda p: abs(p[0]-x)); my = (py+y)/2; tree.append([(px,py),(px,my),(x,my),(x,y)]); nodes.append((x,y,1.0-.08*row))
    lv = [(x,y) for x in xs]
relief("Planner tree", tree, frame((0,58.85,20.2),"S"), C, r=.30, glow=gW)
for x, y, k in nodes: boxes("Task stone", [(x-k,x+k,57.95,59.2,20.2+y-k*.62,20.2+y+k*.62)], C, [slab_mat()], bevel=.14)
mass("Task Manager tower", 23,37,68,82,57,H,3,m=pale(),bite=.5,block=(2.4,1.3))
for f, p in (("W",(23.9,75,46)),("S",(30,68.9,46))): panel(f"TASK MANAGER {f}", [("TASK",2.5,0,1.7),("MANAGER",1.7,0,-1.5)], 9.6, 7.0, p, f)
drum("Lantern floor", 30, 75, 5.6, 56.8, 58.2, H, pale()); drum("Lantern roof", 30, 75, 5.2, 64.6, 65.8, H, pale()); drum("Lantern cap", 30, 75, 3.6, 65.8, 67.4, H, copper())
for i in range(8): a = i*math.pi/4+.2; drum("Lantern post", 30+4.3*math.cos(a), 75+4.3*math.sin(a), .38, 58, 64.8, H, brass(), 14, .06)
ball("Lantern", (30,75,61.4), 1.5, C, emission_mat("Lantern light", (1,.80,.48,1), 26))
# Plan review: two standing stones before the approval arch
for sy, t, sub in ((-1,"PLAN","TASKS IN ORDER"),(1,"REVIEW","A SECOND MODEL")):
    nrm = Vector((-.80,-.60*sy,0)); up = Vector((0,0,1)); rt = up.cross(nrm); cen = Vector((26.2,50+sy*6.6,0)); fr = frame(tuple(cen), (rt,up))
    aged(f"{t} stone", [(-2.9,2.9,-1.5,9.6,-1.8,0),(-3.4,3.4,-1.5,.9,-2.3,.5)], H, green() if sy < 0 else pale(), M=fr)
    carve(f"{t} STONE", [(t,1.5 if t=="PLAN" else 1.3,0,2.4),(sub,.55,0,1.05)], 5.0, 7.2, tuple(cen+nrm*.22+up*5.4), (rt,up), C, depth=.22)
    M = frame(tuple(cen+nrm*.22+up*5.4), (rt,up))
    if sy < 0: relief("Plan lines", [[(-1.9,-.3-i*.8),(1.9-.7*(i%2),-.3-i*.8)] for i in range(4)], M, C, r=.1, glow=gW)
    else: relief("Review eye", [arc(0,-2.9,2.35,148,32,18),arc(0,-.35,2.35,-148,-32,18),arc(0,-1.62,.62,0,360,20)], M, C, r=.12, glow=gW)
aged("Approval arch", [(33,36.5,43.5,46.4,0,12),(33,36.5,53.6,56.5,0,12),(32.6,36.9,43,57,12,17.4),(32.2,37.3,42.6,57.4,17.4,18.4)], H, sand_stone())
panel("APPROVE", [("YOU APPROVE",1.75,0,0)], 12.8, 3.4, (32.3,50,14.7), "W", depth=.32)
boxes("Approval bar", [(34.2,35.3,46.4,53.6,8.8,11.8)], C, [slab_mat()], bevel=.12)
# Configuration: a wing of the Planner, which serves it
mass("Configuration", -42,-25,68,84,16,H,2,m=sand_stone(),crumble=.4,top=16)
panel("CONFIGURATION", [("CONFIGURATION",1.7,0,0)], 14.4, 2.8, (-33.5,67.0,4), "S")
relief("Sliders", [q for i in range(5) for q in ([(-5+i*2.5,-2),(-5+i*2.5,2)],[(-5.7+i*2.5,[-.6,1,.2,-1.2,1.3][i]),(-4.3+i*2.5,[-.6,1,.2,-1.2,1.3][i])])], frame((-33.5,68.8,10.8),"S"), C, r=.18, glow=gW)
# ---------- Agent Chat: a sunken theatre. Each of the four architects has the form of its character ----------
AX, AY = -68, 66
field("Agent Chat tiers", lambda X, Y, Z: both(any_(*[both(cyl(X, Y, 9.8+i*1.8), -cyl(X, Y, 8+i*1.8), Z-(.9+i*.95)) for i in range(6)], both(cyl(X, Y, 9), Z-.25)), -Z-2, -both(np.abs(X)-3.4, Y)), (-19,19,-19,19,-2,6.2), H, [lime()], vox=.36, M=Matrix.Translation((AX,AY,0)), crumble=.4, top=6.2, jut=.12)
def seat(deg, name, fn, box, mt, **k):
    a = math.radians(deg); n_ = Vector((-math.cos(a),-math.sin(a),0)); rt = UP.cross(n_); at = Vector((AX,AY,0))-n_*22.5; M = Matrix((rt,-n_,UP)).transposed().to_4x4(); M.translation = at      # local -y looks at the center
    aged(f"{name} plinth", [(-4.4,4.4,-3.2,4,-3,7),(-4.9,4.9,-3.7,4.4,-3,.8),(-4.7,4.7,-3.5,4.3,6.2,7.1)], H, mt, M=M); field(f"{name} figure", fn, box, H, [mt], M=M @ Matrix.Translation((0,0,7)), **k)
    carve(name, [(name,1.35,0,0)], 8.2, 2.2, tuple(at+n_*3.75+UP*3.9), (rt,UP), C, depth=.24)
seat(28, "ENTHUSIAST", lambda X,Y,Z: any_(both(np.hypot(X,Y)-(1.1+.055*np.maximum(Z,0)**1.75), between(Z,-1,11.5)), *[both(np.hypot(X-(2.2+.16*Z)*math.cos(b),Y-(2.2+.16*Z)*math.sin(b))-(1.05-.075*(Z-8)), between(Z,8,19)) for b in [i*math.pi/3 for i in range(6)]]), (-6.4,6.4,-6.4,6.4,-1,19), sand_stone(), vox=.24, jut=0, bite=.5, erode=.14)
seat(68, "HISTORIAN", lambda X,Y,Z: both(np.maximum(np.abs(X-.35*np.sin(np.floor(Z/1.1)*2.3)),np.abs(Y-.3*np.cos(np.floor(Z/1.1)*4.1)))-(3.1-.05*Z+.5*np.sin(np.floor(Z/1.1)*1.7)), between(Z,-1,17)), (-4.4,4.4,-4.4,4.4,-1,17), lime(), vox=.2, jut=0, bite=.8, erode=.1, crumble=.35, top=17)
seat(112, "SKEPTIC", lambda X,Y,Z: both(np.abs(X)-(2.6+.4*np.sin(Z*.3)), np.abs(Y)-1.5, between(Z,-1,20-.45*np.abs(X-.8)), -both(np.abs(np.abs(X)-1.15)-.72, np.abs(Z-14.4+.42*(1.15-np.abs(X)))-.34, Y+.2), -both(np.abs(X-.12*np.sin(Z))-.12, Z-9, Y+.6)), (-3.2,3.2,-1.6,1.6,-1,20), basalt(), vox=.17, jut=0, bite=.5, erode=.08)
seat(152, "MINIMALIST", lambda X,Y,Z: np.sqrt((X/2.7)**2+(Y/2.2)**2+((Z-6)/7.4)**2)*2.3-2.3, (-2.9,2.9,-2.5,2.5,-1.6,13.6), pale(), vox=.2, jut=0, bite=0, erode=.05)
aged("Decision table", [(-2.6,2.6,-1.6,1.6,-1,2.3),(-3,3,-2,2,-1,.6)], H, pale(), M=Matrix.Translation((AX,AY+1,0)))
sl = (Vector((1,0,0)), Vector((0,.72,.69)).normalized()); carve("DECISION", [("DECISION",1.0,0,.55),("REPO RULES",.62,0,-.75)], 5.0, 2.7, (AX,AY+.6,3.35), sl, C, depth=.18, thick=.5)
panel("AGENT CHAT", [("AGENT CHAT",1.7,0,0)], 12.5, 2.8, (AX,AY-9.3,.55), "UP")
wonders.document_hall(H, C, gW, gM); tick("planning quarter")
# ---------- Task service: a wall of niches, one for each task ----------
mass("Task service", 40,84,57,74,27,H,1,m=green(),crumble=.25,top=27)
aged("Niche wall", [(40,84,55.2,57.2,-2,4.4),(40,84,55.2,57.2,24.4,27.4)]+[(40+i*4.4-.42,40+i*4.4+.42,55.2,57.2,4.4,24.4) for i in range(11)]+[(40,84,55.2,57.2,4.3+j*4,4.4+j*4+.75) for j in range(1,5)], H, lime(), vox=.2, jut=.07, bite=.5, erode=.12)
niche_glow = emission_mat("Lit niche", CYAN, 1.6)
for i in range(10):
    for j in range(5):
        x, z = 42.2+i*4.4, 5.5+j*4.0
        boxes("Task stone", [(x-1.05,x+1.05,55.8,56.9,z-.4,z+1.5)], C, [slab_mat()], bevel=.1)
        if rnd.random() < .34: boxes("Task light", [(x-1.1,x+1.1,55.66,55.8,z-.42,z-.2),(x-1.5,x+1.5,56.86,56.98,z-.6,z+2.3)], C, [niche_glow]); point("Niche lamp", (x,56.2,z+2.1), L, CYAN, 26, .15)
panel("TASK SERVICE", [("TASK SERVICE",2.5,0,0)], 25, 3.5, (62,54.85,2.35), "S", depth=.35)
# ---------- Scheduler: tide gates in the order the admission pass checks a task. Each is higher than the last ----------
GATES = [("KILL SWITCH",7.6),("OUTSIDE SYSTEMS",11.8),("GOAL",16.4),("BUDGET",21.4),("FILES",26.9),("AVAILABLE TASK SANDBOX",32.8)]
for i, (t, top) in enumerate(GATES):
    x = 64+6*i; aged(f"Gate {t}", [(x-1.3,x+1.3,42.6-i*.35,46.2,-2,top+3.6),(x-1.3,x+1.3,53.4,55.1+(i > 2)*1.2*(i-2),-2,top+3.6),(x-1.3,x+1.3,42.6-i*.35,55.1,top,top+3.7),(x-1.7,x+1.7,42.2-i*.35,46.5,-2,1),(x-1.6,x+1.6,42.3-i*.35,55.3,top+3.1,top+4.0)], H, [lime,green,sand_stone,giant,pale,basalt][i](), vox=.27, bite=.8)
    panel(f"GATE {t}", [(t,1.75 if len(t) < 12 else 1.45,0,0)] if len(t) < 20 else [("AVAILABLE",.95,0,.60),("TASK SANDBOX",1.05,0,-.55)], 10.6, 2.5, (x-1.62,49.7,top+1.75), "W", depth=.28)
mass("Scheduler south", 88,102,34,43,24,H,2,m=giant(),crumble=.4,top=24); mass("Scheduler north", 88,102,58,67,26,H,2,m=giant(),crumble=.3,top=26)
panel("SCHEDULER", [("SCHEDULER",1.9,0,0)], 12.6, 2.8, (57.0,42.2,2.3), (Vector((.80,-.60,0)),UP), depth=.28); aged("Scheduler sign", [(-6.8,6.8,-3.6,1.8,-1.2,-.05)], H, giant(), M=frame((57.0,42.2,2.3),(Vector((.80,-.60,0)),UP)))
relief("Kill switch wheel", [arc(0,0,1.35,0,360,40)]+[[(0,0),(1.35*math.cos(a),1.35*math.sin(a))] for a in [i*math.pi/3 for i in range(6)]], frame((62.45,44.4,4.6),"W"), C, r=.17, mat=brass())
tick("the Scheduler")
# ---------- Temporal: a nautilus. The animal moves on, and every chamber it has left stays sealed behind it ----------
NM = frame((128,50,19.5), (Vector((.6,-.8,0)), UP)); KG = math.log(3)/(2*math.pi); TE = math.radians(200); RE = 26
def nau(t): r = RE*math.exp(KG*(t-TE)); return r*2/3, r/3*1.03
def nacre():
    m, n = material("Mother of pearl")
    if n:
        p = n("ShaderNodeNewGeometry").outputs["Position"]; f = n("ShaderNodeTexNoise", Vector=p, Scale=.7, Detail=7.0, Roughness=.6).outputs[0]; r = n("ShaderNodeValToRGB", Fac=f); e = r.color_ramp; e.elements[0].position = .3; e.elements[0].color = srgb("#5e6f6a"); e.elements[1].position = .7; e.elements[1].color = srgb("#c8b8a4"); q = e.elements.new(.5); q.color = srgb("#8fa7a2")
        b = n("ShaderNodeBsdfPrincipled", Base_Color=r.outputs[0], Roughness=.32, IOR=1.35, Normal=n("ShaderNodeBump", Strength=.35, Distance=.1, Height=f).outputs[0]); b.inputs["Coat Weight"].default_value = .35; b.inputs["Coat Tint"].default_value = (.75,.95,1,1); n("ShaderNodeOutputMaterial", Surface=b.outputs[0])
    return m
T1 = TE-2*math.pi*2.85; NS, NP = 420, 28; ts = [T1+(TE-T1)*i/NS for i in range(NS+1)]
def shell(name, k, add, mt, flip):
    V, F = [], []
    for t in ts:
        c, r = nau(t); r = r*k+add*(r/8.7); er = Vector((math.cos(t),math.sin(t),0))
        for j in range(NP+1): a = math.pi*j/NP; rb = 1+(.012*math.sin(t*46) if flip else 0); V.append(er*(c+r*rb*math.cos(a))+Vector((0,0,-r*rb*.92*math.sin(a)))); 
    w = NP+1
    for i in range(NS): F += [(i*w+j, (i+1)*w+j, (i+1)*w+j+1, i*w+j+1)[::(-1 if flip else 1)] for j in range(NP)]
    return V, F
Vi, Fi = shell("in", 1, 0, None, 0); Vo, Fo = shell("out", 1, .85, None, 1); b = len(Vi); w = NP+1
rim = [(i*w, b+i*w, b+(i+1)*w, (i+1)*w) for i in range(NS)]+[(i*w+NP, (i+1)*w+NP, b+(i+1)*w+NP, b+i*w+NP) for i in range(NS)]+[(NS*w+j, b+NS*w+j, b+NS*w+j+1, NS*w+j+1) for j in range(NP)]
o = mesh("Temporal shell", Vi+Vo, Fi+[tuple(i+b for i in f) for f in Fo]+rim, H, [nacre(), sea_stone("Shell", srgb("#4a3a2c"), srgb("#c0ab86"), "strata", block=(3,2.2), weed=.4, wander=.3)], smooth=True); o.matrix_world = NM
o.data.polygons.foreach_set("material_index", [0]*len(Fi)+[1]*(len(o.data.polygons)-len(Fi)))
SE = [TE-math.radians(58)]
while SE[-1] > T1+.5: SE.append(SE[-1]-math.radians(36 if len(SE) < 8 else 24))
V, F = [], []
for t in SE:
    c, r = nau(t); er = Vector((math.cos(t),math.sin(t),0)); tn = Vector((-math.sin(t),math.cos(t),0))
    for off in (0, .035*r+.05):
        b = len(V)
        for s in range(7):
            for j in range(NP+1): a = math.pi*j/NP; q = s/6; V.append(er*(c+q*r*math.cos(a))+Vector((0,0,-q*r*.92*math.sin(a)))-tn*(.34*r*(1-q*q)-off))
        F += [(b+s*w+j, b+(s+1)*w+j, b+(s+1)*w+j+1, b+s*w+j+1)[::(1 if off else -1)] for s in range(6) for j in range(NP)]
o = mesh("Temporal chambers", V, F, H, [nacre()], smooth=True); o.matrix_world = NM
STEPS = ["MERGE","FIX","REVIEW","CHECKS","PUBLISH","RUN","ROUTE"]
for i, t in enumerate(STEPS):
    a = (TE-math.radians(24)) if i == 0 else (SE[i-1]+SE[i])/2; c, r = nau(a); at = NM @ Vector((math.cos(a)*c, math.sin(a)*c, -r*.30)); carve(f"STEP {t}", [(t,r*.36,0,0)], r*1.22, r*.46, tuple(at), (Vector((.6,-.8,0)),UP), C, depth=.2, thick=.4)
    if i >= 3: point(f"Step lamp {i}", tuple(NM @ Vector((math.cos(a)*(c-r*.2), math.sin(a)*(c-r*.2), -r*.62))), L, CYAN, 26*r*r, .4)
pts = [Vector((math.cos(t)*nau(t)[0]*.985, math.sin(t)*nau(t)[0]*.985, -nau(t)[1]*.55)) for t in ts if t < SE[2]]; v, f = tube_xy(pts, [.10+.045*nau(t)[1] for t in ts if t < SE[2]], 10); o = mesh("Temporal thread", v, f, C, [gW], smooth=True); o.matrix_world = NM; al = 0; Ls = [0]*10
for a, q in zip(pts, pts[1:]): al += (q-a).length; Ls += [al]*10
set_len(o, Ls)
aged("Temporal plinth", [(-21,22,-2,5.2,-9,1.2),(-22,23,-2,1.2,-10,2.2)], H, giant(), M=frame((128,50,0),(Vector((.6,-.8,0)),UP)), bite=1.2)
carve("TEMPORAL", [("TEMPORAL",2.6,-0,.5),("EVERY STEP IS SAVED",.85,0,-1.45)], 17, 4.0, tuple(NM @ Vector((3,-16.2,1.75))), (Vector((.6,-.8,0)),UP), C, depth=.34)
tick("Temporal")
# ---------- Run service: the worker. The router is a room inside it, because ai-api-unified is a library in the worker ----------
mass("Run service", 113,157,97,127,27,H,2,m=lime(),crumble=.3,top=27); aged("Run service link", [(97,115,100,119,-2,15),(97,115,99.4,119.6,13.6,14.8),(78.6,158,96,128,-2,1.3)], H, lime())
panel("RUN SERVICE", [("RUN SERVICE",3.4,0,0)], 27, 4.8, (135,96.1,4.8), "S", depth=.42)
relief("Run service gears", [arc(cx,cy,r,0,360,48) for cx, cy, r in ((-9,0,4.4),(-9,0,1.5),(1.2,1.4,3.4),(1.2,1.4,1.1),(9.6,-.6,4.0),(9.6,-.6,1.3))]+
    [[(cx+r*math.cos(a),cy+r*math.sin(a)),(cx+(r+.9)*math.cos(a),cy+(r+.9)*math.sin(a))] for cx,cy,r,k in ((-9,0,4.4,16),(1.2,1.4,3.4,13),(9.6,-.6,4.0,15)) for a in [2*math.pi*i/k for i in range(k)]], frame((135,96.3,16.6),"S"), C, r=.34, mat=brass())
aged("Run service field", [(114.5,155.5,96.4,98,9.6,23.6)], H, slab_mat(), jut=0, bite=.35, erode=.1, vox=.26)
mass("Router", 80,99,98,120,24,H,1,m=pale(),crumble=.2,top=24)
panel("ROUTER", [("ROUTER",2.7,0,.75),("AI-API-UNIFIED",1.05,0,-1.5)], 15, 5.0, (89.5,97.0,19.4), "S", depth=.4)
for x, t in ((83.4,"EASY"),(89.5,"STANDARD"),(95.6,"COMPLEX")): panel(f"TIER {t}", [(t,1.15,0,0)], 5.3, 1.9, (x,97.0,3.6), "S", depth=.22)
relief("Router fork", [[(0,7.0),(0,4.4),(-6.1,4.4),(-6.1,-1.6)],[(0,4.4),(0,-1.6)],[(0,4.4),(6.1,4.4),(6.1,-1.6)]], frame((89.5,97.2,9.4),"S"), C, r=.46, glow=gW, mat=copper())
for x in (83.4,89.5,95.6): relief("Valve", [arc(0,0,1.15,0,360,28)]+[[(0,0),(1.15*math.cos(a),1.15*math.sin(a))] for a in (0,2.1,4.2)], frame((x,96.5,9.4),"S"), C, r=.16, mat=brass())
tick("execution quarter")
# ---------- Sandboxes: stone boxes of sand under sealed glass, one for each run, cut off from the city by water ----------
def sandbox(X, Y, Z):
    m = np.maximum(np.abs(X), np.abs(Y)); post = np.maximum(np.abs(np.abs(X)-4.75)-.72, np.abs(np.abs(Y)-4.75)-.72)
    return any_(both(m-5.2, -(m-4.25), between(Z, -2, 3.1)), both(m-5.55, between(Z, -2, .6)), both(post, between(Z, -2, 3.75)))
walls = [field(f"Sandbox walls {i}", sandbox, (-5.8,5.8,-5.8,5.8,-2,4.6), H, [mt], vox=.17, jut=.05, bite=.30, erode=.08, block=(1.9,.95), seed=i*5+1, top=9.6) for i, mt in enumerate((lime(), pale(), giant()))]
k_ = np.linspace(-4.5, 4.5, 61); X_, Y_ = np.meshgrid(k_, k_, indexing="ij"); Z_ = 1.95+.10*np.sin(X_*3.4+1.3*np.sin(Y_*.9))+.28*np.exp(-((X_-2.6)**2+(Y_-2.4)**2)/3)+.22*np.exp(-((X_+3)**2+(Y_-1)**2)/2.4)
bed = mesh("Sandbox sand", [tuple(v) for v in np.stack([X_.ravel(), Y_.ravel(), Z_.ravel()], 1)], [(i*61+j, (i+1)*61+j, (i+1)*61+j+1, i*61+j+1) for i in range(60) for j in range(60)], C, [box_sand()], smooth=True)
A_, R_, T_ = 4.72, .10, 8.6            # half the width of the glass, half the width of its brass edges, and its top
glass = mesh("Sandbox glass", [(x,y,z) for z in (.5,T_) for x, y in ((-A_,-A_),(A_,-A_),(A_,A_),(-A_,A_))], [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)], C, [pane()])          # closed under the sand, so the guide cannot reach in
edges = boxes("Sandbox edges", [(p*A_-R_, p*A_+R_, q*A_-R_, q*A_+R_, 3.0, T_+R_) for p in (-1,1) for q in (-1,1)]+[(-A_, A_, q*A_-R_, q*A_+R_, T_-R_, T_+R_) for q in (-1,1)]+[(q*A_-R_, q*A_+R_, -A_, A_, T_-R_, T_+R_) for q in (-1,1)], C, [brass()])
ag = [boxes("Agent block", [(-1.35,1.35,-.35,2.35,.5,3.1)], H, [slab_mat()], bevel=.09), carve("AGENT", [("AGENT",.72,0,0)], 2.55, 1.3, (0,1.0,3.22), "UP", C, depth=.14, thick=.2, border=False), carve("SANDBOX front", [("SANDBOX",1.15,0,0)], 6.8, 1.9, (0,-5.35,3.5), "S", C, depth=.2, thick=.6)]
lamp = boxes("Agent light", [(-1.42,1.42,-.42,2.42,1.5,1.72)], C, [glowc]); parts = ag+[lamp, bed, glass, edges]+[o for o in C.objects if o.name.startswith("SANDBOX front border")]
SB = [(90+i*13+rnd.uniform(-.8,.8), 143.5+j*13+rnd.uniform(-.7,.7)) for j in range(5) for i in range(6)]; SV = [(191.5+i*12.5+rnd.uniform(-.8,.8), 136+j*13+rnd.uniform(-1,1)) for j in range(6) for i in range(3)]
for i, (x, y) in enumerate(SB+SV):
    quiet = i % 5 == 3 or (i >= 30 and i % 3 == 1); M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rnd.uniform(-9,9)), 4, "Z") @ Matrix.Rotation(math.radians(rnd.uniform(-2,2)), 4, "X")
    for o in [walls[rnd.randrange(3)]]+parts:
        if o is lamp and quiet: continue
        q = bpy.data.objects.new(f"{o.name} {i}", o.data); o.users_collection[0].objects.link(q); q.matrix_world = M @ o.matrix_world
        if o is glass: q.visible_shadow = q.visible_diffuse = q.visible_glossy = q.visible_transmission = q.visible_volume_scatter = False          # only the camera sees the glass: light passes it freely, and the frames render much faster
    if not quiet: point(f"Agent lamp {i}", (x+1.5, y-2.2, 4.0), L, CYAN, 300 if i < 30 else 200, .25)
bare = [o for o in walls+parts]
for t, y in (("SERVER 1",149),("SERVER 2",188)):          # each added server brings an egress proxy of its own
    aged(f"{t} gate", [(181.4,184.2,y-5.2,y-1.9,-3,12.4),(181.4,184.2,y+1.9,y+5.2,-3,12.4),(181.2,184.4,y-5.4,y+5.4,8.4,12.6),(181.0,184.6,y-5.6,y+5.6,12.2,13.2)], H, giant(), crumble=.2, top=13); panel(t, [(t,1.45,0,.75),("EGRESS PROXY",.8,0,-.8)], 8.6, 3.2, (181.0,y,10.5), "W", depth=.24)
# ---------- Egress proxy: the one strait between the sandboxes and everything else. Four openings are allowed ----------
aged("Egress proxy", [(62,72,157,172,-3,24),(62,72,176.4,191,-3,24),(62,72,172,176.4,15,24),(61.4,72.6,156.4,172.3,-3,1.4),(61.4,72.6,176.1,191.6,-3,1.4),(61.4,72.6,156.4,191.6,22.4,23.8)], H, giant(), crumble=.18, top=24, vox=.34)
panel("EGRESS PROXY", [("EGRESS PROXY",2.4,0,.8),("ALLOWLIST",1.2,0,-1.75)], 21, 6.0, (72.9,174.2,18.9), "E", depth=.38)
for y, t in ((160.6,""),(164.9,""),(169.2,"GITHUB"),(179.6,"PACKAGES"),(184,"TEMPORAL"),(188.4,"")):
    if t: boxes("Allowed opening", [(72.2,72.75,y-1.0,y+1.0,4.4,11.5)], C, [cut_mat()]); panel(f"ALLOW {t}", [(t,.8,0,0)], 3.7, 1.25, (73.0,y,3.1), "E", depth=.16, thick=.5)
    else: aged("Sealed opening", [(71.8,73.1,y-1.7,y+1.7,1.6,12.2)], H, basalt(), vox=.17, jut=.2, block=(1.3,.9))
# ---------- ai-api-unified: one library under both places that call models. The same stone lies under each ----------
def foundation(name, x0, x1, y0, y1, face):
    aged(f"{name} foundation", [(x0-2.6,x1+2.6,y0-2.6,y1+2.6,-3,4.2),(x0-3.2,x1+3.2,y0-3.2,y1+3.2,-3,.7)], H, pale(), vox=.3, erode=.12, bite=.4, block=(5.2,3.3))
    for q in ([(x0-2.7,y0-2.7,4.32),(x1+2.7,y0-2.7,4.32)],[(x1+2.7,y0-2.7,4.32),(x1+2.7,y1+2.7,4.32)],[(x1+2.7,y1+2.7,4.32),(x0-2.7,y1+2.7,4.32)],[(x0-2.7,y1+2.7,4.32),(x0-2.7,y0-2.7,4.32)]):
        n_ = 24; T = [Vector(q[0]).lerp(Vector(q[1]), i/n_) for i in range(n_+1)]; v, f = tube_xy(T, .17, 8); set_len(mesh(f"{name} foundation light", v, f, C, [gM], smooth=True), [(T[i]-T[0]).length for i in range(n_+1) for _ in range(8)])
foundation("Gateway", 6, 36, 160, 192, "E"); panel("AI-API-UNIFIED", [("AI-API-UNIFIED",2.75,0,0)], 29, 3.4, (38.75,176,2.3), "E", depth=.42); panel("AI-API-UNIFIED S", [("AI-API-UNIFIED",2.6,0,0)], 27, 3.4, (21,157.25,2.3), "S", depth=.42)
foundation("Router", 80, 99, 98, 120, "S"); panel("AI-API-UNIFIED router", [("AI-API-UNIFIED",2.2,0,0)], 21, 3.2, (89.5,95.25,2.35), "S", depth=.4)
# ---------- HTTP Gateway: the vault. It holds the provider keys ----------
mass("HTTP Gateway", 6,36,160,192,28,H,1,m=giant(),crumble=.2,top=28)
panel("HTTP GATEWAY", [("HTTP GATEWAY",2.6,0,0)], 22, 4.0, (37.1,176,6.6), "E", depth=.38)
relief("Vault door", [arc(0,0,r,0,360,56) for r in (7.4,6.6,5.6)]+[[(5.6*math.cos(a),5.6*math.sin(a)),(7.4*math.cos(a),7.4*math.sin(a))] for a in [i*math.pi/6 for i in range(12)]], frame((36.4,176,16),"E"), C, r=.32, mat=brass())
relief("Key", [arc(-2.6,0,1.35,0,360,30),[(-1.25,0),(4.0,0)],[(2.4,0),(2.4,-1.5)],[(3.7,0),(3.7,-1.9)]], frame((36.6,176,16),"E"), C, r=.36, glow=gM, mat=brass())
# Model providers: past the edge of the city, in the dark
for x, h, t, tw in ((-8,96,"ANTHROPIC",.010),(22,118,"OPENAI",-.008),(52,88,"GOOGLE",.012)):
    def fn(X, Y, Z, h=h, tw=tw): a = tw*(Z+44); u, v = X*np.cos(a)-Y*np.sin(a), X*np.sin(a)+Y*np.cos(a); return both(np.maximum(np.abs(u), np.abs(v))-(10.5-.055*(Z+44)-.9*np.floor(np.clip(Z,0,None)/27)), between(Z, -46, h-.4*np.abs(u+3)))
    field(f"Provider {t}", fn, (-14,14,-14,14,-46,h), H, [giant() if t == "OPENAI" else basalt()], vox=.62, M=Matrix.Translation((x,257,0)), bite=2.2, jut=.35, block=(5,3), erode=.5); panel(t, [(t,2.6,0,0)], 15, 4.2, (x,245.0,h*.25-4.5), "S", depth=.35); aged(f"{t} ledge", [(x-9,x+9,245.4,250,-46,h*.25-1)], H, basalt(), vox=.5)
panel("MODEL PROVIDERS", [("MODEL PROVIDERS",3.0,0,0)], 32, 4.8, (11,244.2,40), "S", depth=.38); aged("Provider lintel", [(-6.5,28.5,244.8,250,36.6,43.6)], H, basalt(), vox=.5, crumble=.5, top=43.6); aged("Provider wall", [(-24,68,240.4,244,-46,12.5)], H, basalt(), vox=.55, crumble=.3, top=12.5)
tick("model quarter")
# ---------- The code host: another island. One bridge, and only the worker's pipe crosses it ----------
aged("Bridge", [(-24,-13,144.6,155.4,-2.4,-.05),(-24,-13,144,145.2,-1,1),(-24,-13,154.8,156,-1,1),(-20,-17,146,154,-46,-2)], H, lime(), bite=1)
aged("Code host arch", [(-27,-23.5,137,141,-2,14),(-27,-23.5,159,163,-2,14),(-27.4,-23.1,136.6,163.4,14,20),(-28,-22.5,136,164,20,21)], H, pale(), crumble=.15, top=21)
panel("CODE HOST", [("CODE HOST",2.6,0,.55),("GITHUB",1.1,0,-1.75)], 20, 5.2, (-22.85,150,17), "E", depth=.35)
def pr_block(x, y, z, c=C, sub=None):
    o = boxes("Pull request block", [(-1.5,1.5,-3.1,3.1,-1.5,1.5)], c, [slab_mat()], bevel=.12); o.location = (x,y,z)
    a = carve("PULL REQUEST", [("PULL REQUEST",.95,0,.5),(sub,.62,0,-.7)] if sub else [("PULL",1.2,0,.6),("REQUEST",.95,0,-.75)], 5.4, 2.5, (x+1.62,y,z), "E", c, depth=.2, thick=.25, border=False)
    b = boxes("Pull request seam", [(-1.56,1.56,-3.16,3.16,-.07,.07)], c, [glowc]); b.location = (x,y,z-1.2)
    e = bpy.data.objects.new("Pull request", None); c.objects.link(e); e.location = (x,y,z); bpy.context.view_layer.update()
    for q in (o, a, b): q.parent = e; q.matrix_parent_inverse = e.matrix_world.inverted()
    return e
aged("Checks arch", [(-50,-42,136,143,-2,17),(-50,-42,157,164,-2,17),(-50,-42,143,157,12,17),(-50.6,-41.4,135.4,164.6,16.8,18),(-50,-42,143,157,17,22.5)], H, green(), crumble=.2, top=22.5)
panel("CHECKS", [("CHECKS",2.8,0,.5),("THE REPO'S OWN CI",.95,0,-1.7)], 13, 5.4, (-41.0,150,16.2), "E", depth=.38)
for i in range(4): relief("Check mark", [[(-.9,.1),(-.25,-.7),(1.0,.95)]], frame((-41.5,[138.6,141.3,158.9,161.7][i],8),"E"), C, r=.17, glow=gW)
aged("Review gate", [(-80,-70,134,142.5,-2,22),(-80,-70,157.5,166,-2,22),(-80,-70,142.5,157.5,14.5,22),(-80.6,-69.4,133.4,166.6,20.8,22),(-79,-71,135,141,22,29)], H, sand_stone(), crumble=.3, top=29)
panel("REVIEW", [("REVIEW",2.8,0,.9),("DOES IT MAKE MAIN WORSE?",.95,0,-1.5)], 17, 5.6, (-69.0,150,17.9), "E", depth=.38)
relief("Scales", [[(0,-3.4),(0,3.0)],[(-3.2,2.6),(3.2,2.6)],[(-3.2,2.6),(-4.2,-.4),(-2.2,-.4),(-3.2,2.6)],[(3.2,2.6),(2.2,.4),(4.2,.4),(3.2,2.6)],[(-1.4,-3.4),(1.4,-3.4)]], frame((-69.5,138.2,8.4),"E"), C, r=.2, glow=gW)
panel("FIX RUN", [("FIX RUN",1.2,0,0)], 6.2, 2.0, (-69.3,138.2,2.6), "E", depth=.2); panel("FOLLOW-UP", [("FOLLOW-UP",1.0,0,0)], 6.6, 2.0, (-69.3,161.8,2.6), "E", depth=.2)
# ---------- Main: one block for each merged pull request. The old courses are crusted over, and the newest are clean ----------
rows, bx = 9, 6.4; k = 0; clean = stone("Main stone", srgb("#7a7263"), srgb("#d6caaf"), block=(12,12)); worn = sea_stone("Main stone, worn", srgb("#5d5a4d"), srgb("#bdb399"), "plain", weed=.38)
for r in range(rows):
    x1 = -122-r*2.1; z0 = 5.2+r*3.0; ncol = 12-(0 if r < 5 else (r-4)*2)
    for i in range(ncol):
        y = 150+(i-(ncol-1)/2)*bx
        if (r, i) == (6, ncol//2): GAPP = (x1-1.5, y, z0+1.5); continue
        b_ = (x1-7,x1,y-3.12,y+3.12,z0+.04,z0+2.96)
        if r < 6: ruin("Merged block", [b_], H, [lime() if r < 3 else worn], vox=.22, jut=0, bite=[1.1,.9,.7,.5,.35,.2][r], erode=[.3,.26,.2,.16,.12,.08][r], seed=k)
        else: boxes("New merged block", [b_], C, [clean], bevel=.13)
        carve(f"merged {k}", [(MERGED[len(MERGED)-1-k % len(MERGED)],.8,0,0)], 5.4, 1.35, (x1+(.24 if r < 6 else .06),y,z0+1.5), "E", C, depth=.14, thick=.45, gold=False, res=2, border=False); k += 1
aged("Main plinth", [(-156,-120,110,190,-3,5.2),(-156,-119.2,109,191,-3,1.2)], H, giant(), vox=.42)
aged("Main core", [(-156,-133,118,182,-3,20),(-156,-140,130,170,-3,31)], H, giant(), vox=.42, crumble=.3, top=31)
panel("MAIN", [("MAIN",3.4,0,0)], 15, 4.4, (-119.0,150,2.9), "E", depth=.4)
aged("Deploy tower", [(-156,-146,143,157,20,41),(-157,-145,142,158,41,42.2)], H, pale()); panel("DEPLOY", [("DEPLOY",2.4,0,0)], 12.6, 3.6, (-144.9,150,37.4), "E", depth=.34)
ball("Deploy lantern", (-151,150,45.6), 2.1, C, emission_mat("Deploy light", (1,.60,.22,1), 22))
for a in range(3): relief("Deploy cage", [arc(0,0,3.0,0,360,40)], frame((-151,150,45.6),(Vector((math.cos(a*1.047),math.sin(a*1.047),0)),UP)), C, r=.16, mat=brass())
pr_block(-31,150,6.2); theirs = pr_block(-58.6,146.4,5.4, sub="BY A PERSON"); theirs.name = "A person's pull request"
tick("code host quarter"); wonders.health(H, C, gW); tick("Muxxy Health")
# ---------- Event service: one line of record, in order, winding up out of Postgres ----------
EV = "GOAL CREATED · PLAN REQUESTED · PLAN SAVED · PLAN REVIEW STARTED · PLAN REVIEW FINISHED · PLAN APPROVED · ISSUE ADDED · ISSUE SIZED · TASK CREATED · TASK ADMITTED · TASK ROUTED · RUN PROMPT · ATTEMPT FINISHED · PULL REQUEST OPENED · PULL REQUEST CHECKS · REVIEW SUBMITTED · REVIEW ROUND · TASK DRIVEN · PULL REQUEST REVIEWED · PULL REQUEST MERGED · MERGE CHECKS · GOAL MET · "
CR = 4.2
for i in range(13): drum("Event column drum", CX, CY, CR, -27+i*5.6, -27+(i+1)*5.6, H, slab_mat(), bev=.08)
drum("Event column cap", CX, CY, 5.8, 45.8, 47.4, H, lime()); drum("Event column cap 2", CX, CY, 6.6, 47.4, 48.6, H, lime())
pit = 3.1; tot = (45-(-22))/pit*2*math.pi*CR
rec = wrap_text("Event record", EV*2, 1.62, CR, -22, 0, C, pitch=pit/(2*math.pi)); rec.location = (CX, CY, 0); print("RECORD top", max(v.co.z for v in rec.data.vertices))
V, F, La = [], [], []; pts = [Vector((CX+(CR+.05)*math.cos(a), CY+(CR+.05)*math.sin(a), -23.45+pit*a/(2*math.pi))) for a in [i*math.pi/18 for i in range(int(36*67/pit))]]
v, f = tube_xy(pts, .13, 8); o = mesh("Event thread", v, f, C, [gE], smooth=True); set_len(o, [i*CR*math.pi/18 for i in range(len(pts)) for _ in range(8)])
for deg in (270, 180, 90, 0):
    a = math.radians(deg); nrm = Vector((math.cos(a),math.sin(a),0)); u = Vector((0,0,1))
    carve(f"EVENT SERVICE {deg}", [("EVENT SERVICE",1.7,0,0)], 13.6, 2.9, tuple(Vector((CX,CY,2.75))+nrm*(OR+1.5)), (u.cross(nrm),u), C, depth=.28)
# ---------- Postgres: the hall under everything. The services that keep their state here stand on their own shafts ----------
m_ = 96; RR = 42
def wall_pt(j, z): a = 2*math.pi*j/m_; return (max(-12.5, CX+RR*math.cos(a)), CY+RR*math.sin(a), z)
mesh("Cistern wall", [wall_pt(j, z) for z in np.linspace(-30,-4,9) for j in range(m_)], [(q*m_+j, (q+1)*m_+j, (q+1)*m_+(j+1)%m_, q*m_+(j+1)%m_) for q in range(8) for j in range(m_)], U, [basalt()])
mesh("Cistern vault", [(CX+OR*math.cos(2*math.pi*j/m_), CY+OR*math.sin(2*math.pi*j/m_), -4) for j in range(m_)]+[wall_pt(j, -4) for j in range(m_)], [(j,(j+1)%m_,m_+(j+1)%m_,m_+j) for j in range(m_)], U, [lime()])
mesh("Brine pool", [wall_pt(j, -25.6) for j in range(m_)], [tuple(range(m_))], U, [water()])
mesh("Opening shaft", [(CX+(OR+.05)*math.cos(2*math.pi*j/m_), CY+(OR+.05)*math.sin(2*math.pi*j/m_), z) for z in (-4,-1.5) for j in range(m_)], [(j,(j+1)%m_,m_+(j+1)%m_,m_+j) for j in range(m_)], U, [lime()])
SH = [("PLANNER",238),("TASK SERVICE",302),("SCHEDULER",350),("RUN SERVICE",38),("AGENT CHAT",190)]; shafts = []
for t, deg in SH:
    a = math.radians(deg); x, y = CX+20.5*math.cos(a), CY+20.5*math.sin(a); shafts.append((x, y)); field(f"Shaft {t}", lambda X, Y, Z: any_(both(hexp(X, Y, 2.5), between(Z, -27, -3.6)), both(hexp(X, Y, 3.2), between(Z, -7, -3.6)), both(hexp(X, Y, 3.2), between(Z, -27, -24.6))), (-3.8,3.8,-3.8,3.8,-27,-3.6), U, [giant()], M=Matrix.Translation((x,y,0)), vox=.27, block=(3,2.2)); carve(f"SHAFT {t}", [(t,1.0,0,0)], 5.0, 1.7, (x,y-3.0,-10.4), "S", C, depth=.2, thick=.6)
names = ["GOALS","PLANS","TASKS","SETTINGS","COSTS","EVENTS","LOCKS"]; q = 0; pil = []
for i in range(-4,5):
    for j in range(-4,5):
        x, y = CX+i*9.5+rnd.uniform(-.5,.5), CY+j*9.5; d = math.hypot(x-CX,y-CY)
        if d > RR-3 or d < 15 or (i == 0 and j < 0) or x < -9.5 or any(math.hypot(x-a, y-b) < 5.4 for a, b in shafts): continue
        lean = rnd.uniform(-.5,.5); field(f"Cistern pillar {i}{j}", lambda X, Y, Z, l=lean: any_(both(np.hypot(X-.12*np.sin(np.floor(Z/3.1)*2.7+l*9), Y-.12*np.cos(np.floor(Z/3.1)*1.9))-(1.75-.02*(Z+26)), between(Z, -27, -3.7)), both(np.maximum(np.abs(X), np.abs(Y))-2.5, between(Z, -6.6, -3.7)), both(np.maximum(np.abs(X), np.abs(Y))-2.3, between(Z, -27, -24.9))), (-2.6,2.6,-2.6,2.6,-27,-3.7), U, [lime()], vox=.24, M=Matrix.Translation((x,y,0)), jut=.06, bite=.6, seed=(i*7+j) % 31)
        if d < 33: carve(f"STATE {i}{j}", [(names[q % 7],1.05,0,0)], 5.2, 1.8, (x,y-2.15,-17.2), "S", C, depth=.2, thick=.6); q += 1
drum("Postgres base", CX, CY, 8.4, -26, -22.6, U, lime())
for deg in (270,200,340,90): nrm, fc = round_face(deg); carve(f"POSTGRES {deg}", [("POSTGRES",2.1,0,0)], 11.2, 2.7, tuple(Vector((CX,CY,-20.9))+nrm*8.5), fc, C, depth=.3)
tick("records")

# ---------- connections: links.py holds the table, waterworks.py builds them ----------
def floor_z(x, y):
    """What a cable rests on: the sea floor, the curb round the opening, or a foundation stone."""
    x, y = np.asarray(x, float), np.asarray(y, float); z = depth(x, y); r = np.hypot(x-CX, y-CY); z = np.where(r < OR+3, np.minimum(z, .1), z)
    for a, b, c_, d in ((6,36,160,192),(80,99,98,120)): z = np.where((x > a-3.4) & (x < b+3.4) & (y > c_-3.4) & (y < d+3.4), 4.35, z)
    return np.where((r > OR-.2) & (r < OR+1.9), 1.15, z)
FL = {"work": gW, "model": gM, "events": gE, "stopped": flow("Flow: stopped", (1,.06,.01,1), base=2.2, peak=1.2), "work water": flow("Flow: work water", (.10,.62,.70,1), base=.16, peak=1.5, speed=5, gap=13), "stopped water": flow("Flow: stopped water", (1,.06,.01,1), base=.5, peak=.4)}
waterworks.build(H, C, floor_z, FL, (CX, CY, OR)); waterworks.stubs(H, C, [(x, y, i//6, 143.5+(i//6)*13) for i, (x, y) in enumerate(SB)], FL, 83.6); waterworks.stubs(H, C, [(x, y, 10+i//3, 136+(i//3)*13) for i, (x, y) in enumerate(SV)], FL, 185.6, {10:149,11:149,12:149,13:188,14:188,15:188})
tick("aqueducts and cables")
ed = [(a, b, abs(place[a][0]-place[b][0])+abs(place[a][1]-place[b][1])) for a in place for b in DATA[a]["imports"] if b in place]; ed.sort(key=lambda e: e[2]); used = {}
cnt = 0; IV, IF, IL, IT = [], [], [], []; stones_ = np.array([place[k] for k in place])
for a, b, d in ed:
    if cnt >= 520 or used.get(a,0) >= 4 or used.get(b,0) >= 5: continue
    pa, pb = np.array(place[a]), np.array(place[b]); L_ = np.linalg.norm(pb-pa)
    if L_ > 26: continue
    t = np.clip(((stones_-pa)@(pb-pa))/L_**2, 0, 1); q = np.linalg.norm(stones_-pa-t[:,None]*(pb-pa), axis=1); q[[list(place).index(a), list(place).index(b)]] = 99
    if q.min() < pit*.44: continue                         # it would run through another stone
    za, zb = (height[k]*rnd.uniform(.5,.82) for k in (a, b)); m_ = 16; sag = min(.13*L_, min(za, zb)-1); T = [Vector((*(pa+(pb-pa)*i/m_), za+(zb-za)*i/m_-sag*4*(i/m_)*(1-i/m_))) for i in range(m_+1)]
    v, f = tube_xy(T, rnd.choice((.11,.14,.19)), 8); n0 = len(IV); IV += v; IF += [tuple(i+n0 for i in x) for x in f]; IL += [L_*i/m_ for i in range(m_+1) for _ in range(8)]; IT += [j/8 for _ in T for j in range(8)]; used[a] = used.get(a,0)+1; used[b] = used.get(b,0)+1; cnt += 1
o = mesh("Import cables", IV, IF, P, [waterworks.armour()], smooth=True); set_len(o, IL); o.data.attributes.new("turn", "FLOAT", "POINT").data.foreach_set("value", IT)
tick(f"{cnt} real imports as hanging cables")

json.dump({"place":place,"placed":len(place),"modules":len(DATA),"imports_drawn":cnt,"gap":GAPP}, open(f"{ROOT}/data/layout.json","w"))

# ---------- the name, after the brand wordmark ----------
w_ = wonders.wordmark(C)

# ---------- time and sea water: nothing stays straight, and everything is grown over ----------
bpy.context.view_layer.update(); PR_ = bpy.data.objects["Pull request"]; keep = {PR_, w_, *PR_.children, theirs, *theirs.children}; al = [o for c in (H, C, G, P, U, Mo) for o in c.objects if o not in keep and o not in bare]
warp_objects(al); 
for o in L.objects: o.location = warp(o.location)
for o in bare: o.hide_render = True
tick("warped")
K = kit(Kt); Kt.hide_render = True; rs = np.random.RandomState(5)
one = lambda c: [o for o in c.objects if o.type == "MESH" and o.data.users == 1 and len(o.data.polygons) and o not in keep and o not in bare]
A_ = surface(one(H)+one(Mo)+[o for o in one(U) if o.name.startswith(("Shaft","Cistern pillar"))]); C_, N1, Ar = A_; hz = np.maximum(C_[:,2]+(C_[:,2] < -3)*26, 0)
WB = np.array([(*np.min(q, 0), *np.max(q, 0)) for q in (np.array([tuple(o.matrix_world @ Vector(v)) for v in o.bound_box]) for o in C.objects if o.type == "MESH" and len(o.data.polygons) and "light" not in o.name.lower() and "channel" not in o.name and not o.name.startswith(("Import", "name ")))])
WB = WB[(WB[:,3:]-WB[:,:3]).max(1) < 60]
def off_words(P, pad=.5, below=0.0):
    """True where growth would not cover a carved word or picture. below: how far the growth hangs down."""
    ok = np.ones(len(P), bool); I = np.argsort(P[:,0]); xs = P[I,0]
    for q in WB: k = I[np.searchsorted(xs, q[0]-pad):np.searchsorted(xs, q[3]+pad)]; w = P[k]; ok[k] &= ~((w[:,1] > q[1]-pad) & (w[:,1] < q[4]+pad) & (w[:,2] > q[2]-pad) & (w[:,2] < q[5]+pad+below))
    return ok
wd = off_words(C_, 1.25); wd2 = off_words(C_, 2.5)*~((C_[:,0] > 57) & (C_[:,0] < 79) & (C_[:,1] > 170.5) & (C_[:,1] < 177.5) & (C_[:,2] > 4) & (C_[:,2] < 18))
cl = noise_pts(C_, .22, 3)*.6+noise_pts(C_, .85, 8)*.4; dn = np.clip((cl-.50)*8, 0, 1)**1.3*np.exp(-hz/45)*(N1[:,2] > -.7)*wd
sg = sight(C_, .9, far=.97); p, nn, _ = pick(C_, N1, Ar, 52000, dn*sg); instances("Barnacles", K["barnacle"], p, nn, .16+.62*rs.rand(len(p))**2.6, Gr)
dn = np.clip((noise_pts(C_, .19, 13)-.36)*5, 0, 1)*np.clip(N1[:,2]-.1, 0, 1)*(C_[:,2] > -3)*wd2; p, nn, _ = pick(C_, N1, Ar, 60000, dn*sg, 1); instances("Tufts", K["tuft"], p, nn, .6+1.5*rs.rand(len(p)), Gr, upright=.6)
dn = np.clip((noise_pts(C_, .15, 23)-.52)*8, 0, 1)*np.clip(N1[:,2]+.1, 0, 1)*(C_[:,2] > -3)*wd2; p, nn, _ = pick(C_, N1, Ar, 3600, dn*sg, 2); instances("Wall coral", K["coral"]+K["sponge"], p, nn, .5+1.5*rs.rand(len(p)), Gr, upright=.35)
# algae hangs in curtains from ledges, arches and channel sides
dn = (np.clip((noise_pts(C_, .13, 77)-.42)*6, 0, 1)*((N1[:,2] < -.45) & (C_[:,2] > 5.0)) + .35*np.clip((noise_pts(C_, .17, 91)-.5)*6, 0, 1)*((np.abs(N1[:,2]) < .35) & (C_[:,2] > 7.0)))*off_words(C_, .8, 4.5)
p, nn, _ = pick(C_, N1, Ar, 7000, dn*sight(C_, 1.3, far=.95), 4); instances("Algae", K["curtain"], p, nn, .55+1.0*rs.rand(len(p))**1.5, Gr, upright=1.0)
C_, N1, Ar = surface([floor]); inn = (C_[:,0] > -175) & (C_[:,0] < 235) & (C_[:,1] > -95) & (C_[:,1] < 225); road = np.zeros(len(C_), bool)
for a, b, c, d in ((-6,6,-90,60),(40,102,46.5,53.4),(-118,8,146,154),(100,108,20,96),(-26,34,40,57)): road |= (C_[:,0] > a) & (C_[:,0] < b) & (C_[:,1] > c) & (C_[:,1] < d)
tall_ = sight(C_, 6.2, True, 1.0, VIEW2); low_ = sight(C_, 2.2, True); flat = low_*inn*np.clip((N1[:,2]-.45)*3, 0, 1)*(C_[:,2] > -38); gc = np.clip((noise_pts(C_, .10, 5)-.5)*6, 0, 1); wf = off_words(C_, 4.5)
for nm, md, ct, dn, s0, s1, sd in (("Coral",K["coral"],5200,flat*gc*np.where(road,.05,1)*wf,.7,2.2,3),("Sponges",K["sponge"],1700,wf*flat*gc*np.where(road,.1,1),.7,1.6,4),("Kelp",K["kelp"],900,tall_*flat*np.clip((noise_pts(C_,.05,41)-.50)*9,0,1)*~road*wf,.9,2.1,5),("Rubble",K["rubble"],5200,flat*np.where(road,.12,1),.25,1.5,6),("Floor weed",K["tuft"],26000,wf*flat*np.clip((noise_pts(C_,.16,61)-.5)*6,0,1)*np.where(road,.25,1),.5,1.3,7)):
    p, nn, _ = pick(C_, N1, Ar, ct, dn, sd, .8); instances(nm, md, p, nn, s0+s1*rs.rand(len(p))**2, Gr, upright=.0 if nm == "Rubble" else .8, seed=sd)
tick("overgrown")

# ---------- the guide ----------
rig = octopus.make("Octopus"); octopus.pose(rig, 0)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=os.environ.get("CITY_OUT") or f"{ROOT}/scenes/muxxy-city.blend")
tick(f"saved: {len(bpy.data.objects)} objects, {sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH')/1e6:.2f}M faces")
