"""Things that act out the narration: stone tablets that write themselves, a laptop, seahorses in harness, reins of light and loose blocks."""
import os, random, re, numpy as np, xml.etree.ElementTree as ET
from muxxy_film.core.common import *; from muxxy_film.sets import city; from muxxy_film.characters import life; from muxxy_film.sets.ruin import grower
from muxxy_film.fx.water import dots, fill
GLOW = dict(cyan=(.13,.72,1.0), amber=(1.0,.40,.07), red=(1.0,.05,.015), violet=(.42,.14,1.0), gold=(1.0,.66,.20), green=(.16,1.0,.45))
clamp = lambda x: min(1.0, max(0.0, x))
def ease(x): x = clamp(x); return x*x*(3-2*x)
def ramp(t, a, d=.6): return ease((t-a)/d)
def pop(t, a, d=.5):
    """0 to 1 with a small overshoot, for things that arrive."""
    x = clamp((t-a)/d); return 1+2.2*(x-1)**3+1.2*(x-1)**2 if x > 0 else 0.0
def track(t, *K):
    """Eased position through (time, place) pairs."""
    if t <= K[0][0]: return Vector(K[0][1])
    for (a, p), (b, q) in zip(K, K[1:]):
        if t < b: return Vector(p).lerp(Vector(q), ease((t-a)/max(1e-3, b-a)))
    return Vector(K[-1][1])
def arc(p, q, u, h): return Vector(p).lerp(Vector(q), u)+Vector((0,0,4*h*u*(1-u)))
def glow_mat():
    """One material for every lit mark. Each object sets its own color and strength."""
    m, n = material("Prop light")
    if n: i = n("ShaderNodeObjectInfo"); n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeEmission", Color=i.outputs["Color"], Strength=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=i.outputs["Alpha"], i1=2.8).outputs[0]).outputs[0]); m.cycles.emission_sampling = "NONE"
    return m
def lit(o, col, k): o.color = (*(GLOW[col] if isinstance(col, str) else col), max(0.0, k)); o.hide_render = k <= .004
def moving(m):
    """The same stone, but with its grain fixed to the object, so it does not slide when the object moves."""
    q = bpy.data.materials.get(m.name+", loose")
    if q: return q
    q = m.copy(); q.name = m.name+", loose"; t = q.node_tree; tc = t.nodes.new("ShaderNodeTexCoord"); L = [l for l in t.links if l.from_node.type == "NEW_GEOMETRY" and l.from_socket.name == "Position"]
    for l in L: s = l.to_socket; t.links.new(tc.outputs["Object"], s)
    return q
class Group:
    def __init__(s, name, c): s.on = False; s.name, s.c, s.root, s.kids = name, c, bpy.data.objects.new(name, None), []; c.objects.link(s.root); s.root.rotation_mode = "XYZ"
    def add(s, o):
        o.parent = s.root; s.kids.append(o)
        for i, m in enumerate(o.data.materials if o.type == "MESH" else ()): 
            if m and any(x.type == "NEW_GEOMETRY" for x in m.node_tree.nodes): o.data.materials[i] = moving(m)
        return o
    def put(s, p, rz=0.0, k=1.0, rx=0.0, ry=0.0): s.root.location = p; s.root.rotation_euler = (rx, ry, rz); s.root.scale = (max(.001, k),)*3; s.show(k > .01)
    def out(s, p): return Matrix.LocRotScale(s.root.location, s.root.rotation_euler, s.root.scale) @ Vector(p)
    def show(s, on):
        for o in s.kids:
            if o.type == "LIGHT" or not o.get("mark"): o.hide_render = not on
        s.on = on
class Slab(Group):
    """A stone tablet that faces the camera. It can write itself, line by line, and each line can change color."""
    def __init__(s, name, title, w, h, c, lines=0, seed=0, size=.62, thick=.42):
        super().__init__(name, c); before = set(c.objects); ty = h/2-size*.95 if lines else 0; s.words = []; W_ = [(q, ty-(i-.5*title.count("\n"))*size*1.28) for i, q in enumerate(title.split("\n"))] if title else []
        for tr in range(4):              # some letters defeat the cutter at one size and not at the next
            o = city.carve(name, [(q, size*(1-.03*tr), 0, y) for q, y in W_] if title and tr < 3 else [("·", .3, 0, 0)], w, h, (0,0,0), "S", c, depth=.16, thick=thick)
            if not title or tr == 3 or len(o.data.polygons) >= 12: break
            [bpy.data.objects.remove(q) for q in list(c.objects) if q not in before]
        for title_, ty in W_:
            me = city.text_mesh(title_, size, -.10, -.035, 3); xs = [v.co.x for v in me.vertices]; k = min(1.0, w*.90/(max(xs)-min(xs))); me.transform(Matrix.Translation((0,ty,0)) @ Matrix.Diagonal((k,k,1,1))); me.materials.clear(); g = obj(f"{name} letters", me, c, [glow_mat()]); g["mark"] = 1; g.matrix_world = city.frame((0,0,0), "S"); s.words.append(g)
        [s.add(o) for o in list(c.objects) if o not in before and o is not s.root]
        r = random.Random(seed); s.lines = []; s.w, s.h = w, h; y = h/2-(size*1.9 if title else .35); st = (y+h/2-.22)/max(1, lines)
        for i in range(lines):
            ind = r.choice((0,.09,.18,.18))*w; ln = min(w*.86-ind, w*r.uniform(.34, .80)); z = y-st*(i+.5); o = boxes(f"{name} line {i}", [(0,ln,-.07,.0,-st*.20,st*.20)], c, [glow_mat()]); o["mark"] = 1; s.add(o); o.location = (-w*.43+ind, 0, z); s.lines.append((o, r.random()))
    def title(s, k=.8, col="gold"):
        """Light the carved name."""
        for o in s.words: lit(o, col, k if s.on else 0)
    def write(s, u, col="cyan", k=1.0, special=None):
        """u is how much is written. special maps a line to its own (color, strength, written)."""
        n = len(s.lines)
        for i, (o, _) in enumerate(s.lines):
            c_, k_, v = (special or {}).get(i, (col, k, clamp(u*n-i))); o.scale.x = max(.001, v); lit(o, c_, (k_ if v > .01 else 0) if s.on else 0)
def seahorse_mesh():
    P = [(-.80,1.36,.062),(-.62,1.38,.070),(-.44,1.43,.095),(-.26,1.50,.185),(-.06,1.52,.205),(.10,1.38,.165),(.12,1.18,.150),(.02,.96,.215),(-.10,.72,.285),(-.14,.44,.300),(-.08,.16,.255),(.04,-.12,.185),(.12,-.42,.135),(.12,-.72,.105),(.02,-.98,.085),(-.16,-1.12,.070),(-.34,-1.08,.058),(-.42,-.92,.047),(-.36,-.78,.038),(-.24,-.76,.030),(-.19,-.85,.020)]
    pts, rad = [], []; n = len(P)
    for i in range(n-1):
        for q in range(5):
            t = q/5; a, b, c_, d = (P[max(0, min(n-1, i+k))] for k in (-1,0,1,2)); f = lambda k: .5*(2*b[k]+(c_[k]-a[k])*t+(2*a[k]-5*b[k]+4*c_[k]-d[k])*t*t+(3*b[k]-a[k]-3*c_[k]+d[k])*t**3); pts.append(Vector((0, f(0), f(1)))); rad.append(f(2))
    V, F = [], []; seg = 16
    for i, p in enumerate(pts):
        d = (pts[min(i+1, len(pts)-1)]-pts[max(0, i-1)]).normalized(); sx = Vector((1,0,0)); sy = sx.cross(d); ring = 1+(.10 if i % 3 == 0 and i > 27 else 0)
        for j in range(seg): a = 2*math.pi*j/seg; sq = 1+.10*abs(math.cos(2*a))*(i > 27); V.append(p+(sx*math.cos(a)*.82+sy*math.sin(a))*rad[i]*ring*sq)
    F = [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(len(pts)-1) for j in range(seg)]+[tuple(reversed(range(seg))), tuple((len(pts)-1)*seg+j for j in range(seg))]
    for x, y, z, h, w in ((0,-.02,1.68,.30,.07),(.07,.06,1.64,.22,.05),(-.07,.06,1.64,.22,.05),(0,.14,1.58,.18,.05)):      # the crown
        b = len(V); V += [Vector((x+w*math.cos(k*1.57), y+w*math.sin(k*1.57), z)) for k in range(4)]+[Vector((x*1.6, y+.05, z+h))]; F += [(b+k, b+(k+1) % 4, b+4) for k in range(4)]
    return V, F
class Seahorse(Group):
    """A coding agent. The harness is the bronze gear strapped on to it, with a ring for a rein."""
    def __init__(s, name, c, look=("#6b3f16","#e3b566"), seed=0):
        super().__init__(name, c); V, F = seahorse_mesh(); s.seed = seed; s.add(mesh(f"{name} body", V, F, c, [life.skin(f"Seahorse {look[0]}", *look, .42, 9.0)], smooth=True)); G = glow_mat()
        fin = [(0,.22,.72),(0,.62,.86),(0,.70,.62),(0,.66,.38),(0,.52,.20),(0,.16,.28)]; s.fin = s.add(mesh(f"{name} fin", fin, [(0,1,2,3,4,5)], c, [life.gel("Seahorse fin", (.95,.75,.42), .25)])); br = city.brass()
        for sx in (-1, 1):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.062); me = bpy.data.meshes.new("eye"); bm.to_mesh(me); bm.free(); me.materials.append(G); e = s.add(obj(f"{name} eye {sx}", me, c)); e["mark"] = 1; e.location = (sx*.155, -.10, 1.56); s.__dict__.setdefault("eyes", []).append(e)
        def band(y, z, r, tilt, w=.055, mat=br, k=1.0):
            V, F = [], []; n = 28
            for i in range(n):
                a = 2*math.pi*i/n; ct = Vector((math.cos(a)*r*.90, math.sin(a)*r, 0)); no = Vector((math.cos(a), math.sin(a), 0))
                for dx, dz in ((0,-w),(.035,-w),(.035,w),(0,w)): q = ct+no*dx*k; V.append(Matrix.Translation((0,y,z)) @ Matrix.Rotation(tilt, 4, "X") @ Vector((q.x, q.y, dz)))
            return V, [(i*4+j, i*4+(j+1) % 4, ((i+1) % n)*4+(j+1) % 4, ((i+1) % n)*4+j) for i in range(n) for j in range(4)]
        s.gear = []
        for i, (y, z, r, t) in enumerate(((.01,.98,.27,.42),(-.11,.70,.335,.12),(-.12,.34,.335,-.14))): s.gear.append(s.add(mesh(f"{name} strap {i}", *band(y, z, r, t), c, [br], smooth=True))); o = s.add(mesh(f"{name} strap light {i}", *band(y, z, r+.036, t, .016), c, [G])); o["mark"] = 1; s.gear.append(o)
        o = s.add(boxes(f"{name} saddle", [(-.10,.10,.17,.30,.30,1.02)], c, [br], bevel=.03)); s.gear.append(o); bpy.ops.mesh.primitive_torus_add(major_radius=.13, minor_radius=.032, major_segments=20, minor_segments=8); o = bpy.context.object; o.name = f"{name} ring"; [k.objects.unlink(o) for k in list(o.users_collection)]; c.objects.link(o); o.data.materials.append(br); s.add(o); o.location = (0,.33,1.06); o.rotation_euler = (0,math.pi/2,0); s.gear.append(o); s.ring_at = Vector((0,.33,1.19)); s.home = [g.location.copy() for g in s.gear]
    def pose(s, p, t, k=1.0, yaw=0.0, work=0.0, gear=1.0, power=1.0, col="cyan"):
        """work makes it nod at its tablet. gear is how far the harness has closed on it. power lights the harness."""
        u = t*1.0+s.seed*1.7; q = Vector(p)+Vector((.10*math.sin(u*.8), .08*math.sin(u*.6+1), .16*math.sin(u*1.3)))*k; s.put(q, yaw+.10*math.sin(u*.5), k, rx=.07*math.sin(u*1.1)+work*.13*math.sin(t*11+s.seed)); s.fin.scale = (1,1+.10*math.sin(t*34),1); s.fin.rotation_euler = (0,0,.34*math.sin(t*31+s.seed))
        for e in s.eyes: lit(e, "cyan" if power > .05 else (.7,.8,.8), (.30+.55*power) if s.on else 0)
        for i, (g, h) in enumerate(zip(s.gear, s.home)):
            side = (-1)**(i//2); a = clamp(gear*1.6-(i//2)*.15); g.location = h+Vector((side*2.6*(1-ease(a)), -.6*(1-ease(a)), .9*(1-ease(a)))); g.rotation_euler = (g.rotation_euler.x, g.rotation_euler.y, (1-ease(a))*3*side)
            if g.get("mark"): lit(g, col, .85*power*ease(a) if s.on else 0)
            else: g.hide_render = a <= .01 or not s.on
        bpy.context.view_layer.update()
    def ring(s): return s.root.matrix_world @ s.ring_at
class Rein:
    """A line of light with slack in it, from an arm to a harness."""
    def __init__(s, name, c, r=.045, n=26, seg=6): s.n, s.seg, s.r = n, seg, r; s.o = mesh(name, [(0,0,0)]*(n*seg), [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(n-1) for j in range(seg)], c, [glow_mat()], smooth=True)
    def draw(s, a, b, t, col="cyan", k=1.0, sag=.9, grow=1.0):
        lit(s.o, col, k if grow > .01 else 0)
        if k <= .004 or grow <= .01: return
        a, b = np.array(a), np.array(b); u = np.linspace(0, grow, s.n)[:, None]; P = a+(b-a)*u; P[:, 2] -= (sag*4*u*(1-u))[:, 0]; P[:, 0] += (.16*np.sin(u*7+t*2.2)*4*u*(1-u))[:, 0]; d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9; e = np.cross(d, (.3,1,.1)); e /= np.linalg.norm(e, axis=1)[:, None]; f = np.cross(d, e); g = np.arange(s.seg)*2*np.pi/s.seg; r = s.r*(1+1.3*np.exp(-((u-((t*.9) % 1.25))/.05)**2))
        s.o.data.vertices.foreach_set("co", (P[:, None]+r[:, None]*(e[:, None]*np.cos(g)[None, :, None]+f[:, None]*np.sin(g)[None, :, None])).astype(np.float32).ravel()); s.o.data.update()
class Laptop(Group):
    def __init__(s, name, c, w=3.4, d=2.3):
        super().__init__(name, c); m, n = material("Laptop shell"); s.w, s.d = w, d
        if n: n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=(.20,.21,.22,1), Metallic=.75, Roughness=.38).outputs[0])
        s.add(boxes(f"{name} base", [(-w/2,w/2,-d,0,0,.15)], c, [m], bevel=.05, seg=2)); k, n = material("Laptop keys")
        if n: n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=(.015,.017,.02,1), Roughness=.5).outputs[0])
        s.add(boxes(f"{name} keys", [(-w*.42+i*w*.0845, -w*.42+i*w*.0845+w*.07, -d*.20-j*.24-.19, -d*.20-j*.24, .15, .185) for i in range(10) for j in range(4)]+[(-w*.13,w*.13,-d*.93,-d*.68,.15,.158)], c, [k])); s.lid = bpy.data.objects.new(f"{name} lid", None); c.objects.link(s.lid); s.lid.parent = s.root; s.lid.location = (0,0,.17)
        def on(o): o.parent = s.lid; s.kids.append(o); return o
        on(boxes(f"{name} lid shell", [(-w/2,w/2,-.10,0,0,d)], c, [m], bevel=.045, seg=2)); G = glow_mat(); s.scr = on(boxes(f"{name} screen", [(-w*.455,w*.455,-.112,-.101,.12,d-.12)], c, [G])); s.scr["mark"] = 1; r = random.Random(4); s.rows = []
        for i in range(9): x = r.choice((0,.1,.2,.2,.1))*w*.8; ln = r.uniform(.25,.62)*w*.8; o = on(boxes(f"{name} row {i}", [(-w*.41+x,min(w*.41,-w*.41+x+ln),-.125,-.114,d-.36-i*.205-.075,d-.36-i*.205)], c, [G])); o["mark"] = 1; s.rows.append(o)
        l = bpy.data.lights.new(f"{name} glow", "AREA"); l.shape = "RECTANGLE"; l.size = w*.9; l.size_y = d*.85; l.color = (.35,.85,1); s.lamp = bpy.data.objects.new(f"{name} glow", l); c.objects.link(s.lamp); s.lamp.parent = s.lid; s.lamp.location = (0,-.16,d/2); s.lamp.rotation_euler = (math.radians(90),0,0); s.lamp.visible_camera = False; s.kids.append(s.lamp)
    def set(s, open_, k, rows=1.0, energy=900):
        s.lid.location.z = .17+.13*(1-open_); s.lid.rotation_euler = (math.radians(90)*(1-open_)-math.radians(18)*open_, 0, 0); lit(s.scr, (.03,.20,.27), .10*k); s.lamp.data.energy = energy*k*open_
        for i, o in enumerate(s.rows): lit(o, "cyan" if i % 4 else "amber", .55*k if rows > i/9 else 0)
class Tagline(Group):
    """The one line that matters most, cut across a great stone. Each word fills with light as it is spoken."""
    def __init__(s, name, rows, c, w=21.5, h=4.7, size=1.30, layout=None):
        super().__init__(name, c); before = set(c.objects); LY = layout or [(size, (len(rows)/2-.5-i)*size*1.62) for i in range(len(rows))]; city.carve(name, [(t, z, 0, y) for t, (z, y) in zip(rows, LY)], w, h, (0,0,0), "S", c, depth=.22, thick=1.3); [s.add(o) for o in list(c.objects) if o not in before and o is not s.root]; s.words = []; G = glow_mat()
        for t, (z, y) in zip(rows, LY):
            full = city.text_mesh(t, z, -.12, -.06, 3); xs = [v.co.x for v in full.vertices]; k = min(1.0, w*.90/(max(xs)-min(xs))); full.transform(Matrix.Diagonal((k,k,1,1))); full.transform(Matrix.Translation((0, y, 0)))
            # split the line into words at the wide gaps
            bm = bmesh.new(); bm.from_mesh(full); left = set(bm.verts); isl = []
            while left:
                q = [left.pop()]; I = set(q)
                while q:
                    for e in q.pop().link_edges:
                        for v in e.verts:
                            if v in left: left.discard(v); I.add(v); q.append(v)
                isl.append((min(v.co.x for v in I), max(v.co.x for v in I), I))
            isl.sort(key=lambda z: z[0]); merged = []
            for a, b, I in isl:
                if merged and a < merged[-1][1]+.01: merged[-1] = (merged[-1][0], max(b, merged[-1][1]), merged[-1][2] | I)
                else: merged.append((a, b, set(I)))
            gaps = sorted(((merged[j+1][0]-merged[j][1], j) for j in range(len(merged)-1)), reverse=True)[:len(t.split())-1]; ends = sorted(j for _, j in gaps)+[len(merged)-1]; p = 0
            for e in ends:
                I = set().union(*(m[2] for m in merged[p:e+1])); p = e+1; ix = {v: n for n, v in enumerate(I)}; me = bpy.data.meshes.new("word"); me.from_pydata([tuple(v.co) for v in ix], [], [tuple(ix[v] for v in f.verts) for f in bm.faces if f.verts[0] in ix]); o = obj(f"{name} word {len(s.words)}", me, c, [G]); o["mark"] = 1; o.matrix_world = city.frame((0,0,0), "S"); s.add(o); s.words.append(o)
            bm.free()
    def say(s, levels, col="gold", tint={}):
        for i, (o, k) in enumerate(zip(s.words, levels)): lit(o, tint.get(i, col), k if s.on else 0)
class Swarm:
    """Many small lit blocks. Each one follows its own time along the same kind of path."""
    def __init__(s, name, c, size=(1.0,.34,.72), flat=False):
        k = coll("Kit"); w, d, h = size; o = boxes(f"kit {name}", [(-w/2,w/2,-d/2,d/2,-h/2,h/2)], k, [moving(city.block_face())], bevel=.05); g = boxes(f"kit {name} lines", [((-w*.38,-w*.38+w*q,d*(.24-.24*i)-d*.05,d*(.24-.24*i)+d*.05,h/2-.02,h/2+.05) if flat else (-w*.38,-w*.38+w*q,-d/2-.03,d/2+.03,h*(.24-.24*i)-h*.05,h*(.24-.24*i)+h*.05)) for i, q in enumerate((.72,.5,.62))], k, [emission_mat("Swarm light", (*GLOW["cyan"], 1), 5.0)]); bpy.data.materials["Swarm light"].cycles.emission_sampling = "NONE"
        s.a, s.b = dots(name, c, o), dots(name+" lines", c, g)
    def set(s, P, Z):
        for o in (s.a, s.b): fill(o, P, Z, True); o.hide_render = not len(P)
def silt(c):
    """A puff of sand where something lands or closes."""
    m, n = material("Silt")
    if n: f = n("ShaderNodeLayerWeight", Blend=.5).outputs["Facing"]; i = n("ShaderNodeObjectInfo").outputs["Alpha"]; n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeMixShader", i0=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=n("ShaderNodeMath", {"operation":"POWER"}, i0=n("ShaderNodeMath", {"operation":"SUBTRACT"}, i0=1.0, i1=f).outputs[0], i1=2.2).outputs[0], i1=i).outputs[0], i1=n("ShaderNodeBsdfTransparent").outputs[0], i2=n("ShaderNodeBsdfDiffuse", Color=(.55,.52,.42,1)).outputs[0]).outputs[0])
    return m
class Puff:
    def __init__(s, name, c, seed=0, n=26):
        s.r = np.random.RandomState(seed); s.d = s.r.normal(0,1,(n,3)); s.d[:,2] = np.abs(s.d[:,2])*.35; s.O = []
        for i in range(n): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); me = bpy.data.meshes.new("puff"); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(silt(c)); s.O.append(obj(f"{name} {i}", me, c))
    def at(s, p, u, size=1.0):
        """u is seconds since it happened."""
        for o, d in zip(s.O, s.d):
            on = 0 < u < 3.2; o.hide_render = not on
            if on: q = 1-math.exp(-u*2.2); o.location = Vector(p)+Vector(d)*size*(.35+1.5*q); o.scale = (size*(.18+.65*q),)*3; o.color = (1,1,1,.30*math.exp(-u*1.25)*min(1, u*9))
def bars(name, segs, w, c, mats, d=.14):
    """Flat strokes in the picture plane, for marks and keys."""
    V, F = [], []
    for (x0, z0), (x1, z1) in segs:
        a, b = Vector((x0,0,z0)), Vector((x1,0,z1)); u = (b-a).normalized(); n = Vector((-u.z,0,u.x))*w/2; e = u*w*.35; k = len(V)
        for y in (-d/2, d/2): V += [a-e+n+Vector((0,y,0)), b+e+n+Vector((0,y,0)), b+e-n+Vector((0,y,0)), a-e-n+Vector((0,y,0))]
        F += [(k,k+1,k+2,k+3),(k+7,k+6,k+5,k+4)]+[(k+i,k+4+i,k+4+(i+1) % 4,k+(i+1) % 4) for i in range(4)]
    return mesh(name, V, F, c, mats)
ring_ = lambda x, z, r, n=18: [((x+r*math.cos(2*math.pi*i/n), z+r*math.sin(2*math.pi*i/n)), (x+r*math.cos(2*math.pi*(i+1)/n), z+r*math.sin(2*math.pi*(i+1)/n))) for i in range(n)]
SHAPE = dict(tick=[((-.45,.02),(-.12,-.36)),((-.12,-.36),(.52,.46))], cross=[((-.4,-.4),(.4,.4)),((-.4,.4),(.4,-.4))], key=ring_(-.72,0,.36)+[((-.36,0),(1.05,0)),((.72,0),(.72,-.32)),((1.0,0),(1.0,-.40))], ring=ring_(0,0,1.0,40), arrow=[((-.7,0),(.6,0)),((.2,.4),(.62,0)),((.2,-.4),(.62,0))])
class Mark(Group):
    """A lit sign: tick, cross, key, ring or arrow."""
    def __init__(s, name, kind, c, w=.20): super().__init__(name, c); s.o = s.add(bars(name, SHAPE[kind], w, c, [glow_mat()])); s.o["mark"] = 1
    def set(s, p, k, col="green", g=1.0, rz=0.0, rx=0.0): s.put(p, rz, k, rx=rx); lit(s.o, col, g if k > .01 else 0)
def svg_path(d):
    """The points along an SVG path made of straight lines and curves, such as the ones in assets/ui."""
    P, x, y, cx, cy = [], 0.0, 0.0, 0.0, 0.0; TAKE = dict(m=2, l=2, h=1, v=1, c=6, s=4)
    for op, body in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        N_ = [float(q) for q in re.findall(r"-?(?:\d+\.\d*|\.\d+|\d+)", body)]; k = TAKE[op.lower()]; rel = op.islower()
        for i in range(0, len(N_), k):
            a = N_[i:i+k]; ox, oy = (x, y) if rel else (0.0, 0.0); o = op.lower()
            if o in "ml": x, y = ox+a[0], oy+a[1]; P.append((x, y))
            elif o == "h": x = ox+a[0]; P.append((x, y))
            elif o == "v": y = oy+a[0]; P.append((x, y))
            else:
                p0 = (x, y); p1 = (ox+a[0], oy+a[1]) if o == "c" else (2*x-cx, 2*y-cy); p2, p3 = ((ox+a[k-4], oy+a[k-3]), (ox+a[k-2], oy+a[k-1])); cx, cy = p2
                P += [tuple((1-u)**3*p0[j]+3*u*(1-u)**2*p1[j]+3*u*u*(1-u)*p2[j]+u**3*p3[j] for j in (0,1)) for u in (q/10 for q in range(1, 11))]; x, y = p3
            if o not in "cs": cx, cy = x, y
    return P
def round_rect(w, h, r, n=8):
    """The corners of a rectangle with rounded corners, around its middle."""
    return [(sx*(w/2-r)+r*math.cos(a), sy*(h/2-r)+r*math.sin(a)) for sx, sy, q in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for a in ((q+i/n)*math.pi/2 for i in range(n+1))]
def stroke(name, lines, r, c, mats, flat=.35):
    """Round-ended strokes in the picture plane, r thick each way, as an icon draws them. A line whose first and last points meet is closed."""
    bm = bmesh.new()
    for L in lines:
        L = [q for i, q in enumerate(L) if i == 0 or math.dist(q, L[i-1]) > 1e-4]
        for (x0, z0), (x1, z1) in zip(L, L[1:]):
            d = Vector((x1-x0,0,z1-z0)); bmesh.ops.create_cone(bm, cap_ends=False, segments=12, radius1=r, radius2=r, depth=d.length, matrix=Matrix.Translation(((x0+x1)/2,0,(z0+z1)/2)) @ d.to_track_quat("Z","Y").to_matrix().to_4x4())
        for x, z in L: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation((x,0,z)))
    for v in bm.verts: v.co.y *= flat
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); return obj(name, me, c, mats)
def plate(name, w, h, r, y0, y1, c, mats):
    P = round_rect(w, h, r); n = len(P); return mesh(name, [(x,y0,z) for x, z in P]+[(x,y1,z) for x, z in P], [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], c, mats)
def screen_mat(name, fade=False):
    """What a screen shows: a flat color that the sea does not light. With fade, the object's strength is how solid it is."""
    m, n = material(name)
    if n:
        i = n("ShaderNodeObjectInfo"); e = n("ShaderNodeEmission", Color=i.outputs["Color"], Strength=1.0 if fade else i.outputs["Alpha"]).outputs[0]
        if fade: e = n("ShaderNodeMixShader", i0=i.outputs["Alpha"], i1=n("ShaderNodeBsdfTransparent").outputs[0], i2=e).outputs[0]
        n("ShaderNodeOutputMaterial", Surface=e); m.cycles.emission_sampling = "NONE"
    return m
class TalkButton(Group):
    """Muxxy's own Talk with Muxxy button: a person and a robot, face to face, both speaking. Its picture is assets/ui/talk-with-muxxy.svg."""
    def __init__(s, name, w, c):
        super().__init__(name, c); u = w/64.3; h = 34*u; s.w, s.h = w, h; r = 6*u; at = lambda x, y: ((x-29)*u*20/24, (12-y)*u*20/24); G, F_ = screen_mat("Screen light"), screen_mat("Screen glow", True); s.part = {}
        s.wave = s.add(plate(f"{name} throb", w, h, r, .20, .22, c, [F_])); s.face = s.add(plate(f"{name} face", w, h, r, -.08, .18, c, [G])); e = round_rect(w, h, r); s.edge = s.add(stroke(f"{name} edge", [e+e[:1]], .62*u, c, [G])); s.edge.location.y = -.08
        for g in ET.parse(os.path.join(ROOT, "assets/ui/talk-with-muxxy.svg")).getroot():
            if not g.get("id"): continue
            L = []
            for q in g:
                f = lambda k: float(q.get(k)); tag = q.tag.split("}")[-1]
                if tag == "path": L.append([at(*p) for p in svg_path(q.get("d"))])
                elif tag == "circle": L += [[at(f("cx")+f("r")*k*math.cos(a), f("cy")+f("r")*k*math.sin(a)) for a in (i*math.pi/6 for i in range(13))] for k in (.4, 1.0)]
                else: e = round_rect(f("width"), f("height"), f("rx")); X, Y = f("x")+f("width")/2, f("y")+f("height")/2; L.append([at(X+x, Y+y) for x, y in e+e[:1]])
            o = s.add(stroke(f"{name} {g.get('id')}", L, 20/24*u, c, [G])); o.location.y = -.13; s.part[g.get("id")] = o
        for o in s.kids: o["mark"] = 1
    def set(s, p, k, rz=0.0, rx=0.0, on=0.0, throb=1.0, shine={}):
        """on: 0 as it rests, 1 while a conversation is on. throb: how far the ring around it has spread, 0 to 1, where it is gone. shine: how bright a part is drawn, 1 if it is not named."""
        s.put(p, rz, k, rx=rx); v = 1.0 if k > .01 else 0.0; mix = lambda a, b: tuple(x+(y-x)*on for x, y in zip(a, b)); lit(s.face, mix((.026,.026,.027), (.028,.030,.046)), v); lit(s.edge, mix((.17,.17,.18), (.17,.21,.50)), v)
        for q, o in s.part.items(): lit(o, (1.0,1.0,1.0), v*1.15*shine.get(q, 1.0))
        g = 2*8/34*s.h*throb; s.wave.scale = ((s.w+g)/s.w, 1, (s.h+g)/s.h); lit(s.wave, (.10,.17,.95), v*.55*(1-throb)**1.4)
class Orb(Group):
    """A model: a ball of light in a thin brass cage."""
    def __init__(s, name, c, r=.55):
        super().__init__(name, c); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(glow_mat()); s.o = s.add(obj(name, me, c)); s.o["mark"] = 1; s.add(bars(name+" cage", [((x*1.22*r, z*1.22*r), (x2*1.22*r, z2*1.22*r)) for (x, z), (x2, z2) in ring_(0,0,1.0,24)], .09, c, [city.brass()])); o = s.add(bars(name+" cage 2", [((x*1.22*r, z*1.22*r), (x2*1.22*r, z2*1.22*r)) for (x, z), (x2, z2) in ring_(0,0,1.0,24)], .09, c, [city.brass()])); o.rotation_euler = (0,0,math.pi/2)
    def set(s, p, k, col="cyan", g=.9, t=0.0): s.put(p, t*.9, k); lit(s.o, col, g if k > .01 else 0)
class Gauge(Group):
    """A stone trough that fills with light up to a limit line."""
    def __init__(s, name, title, w, c, h=1.9):
        super().__init__(name, c); before = set(c.objects); city.carve(name, [(title, .56, 0, .42)], w, h, (0,0,0), "S", c, depth=.16, thick=.42); [s.add(o) for o in list(c.objects) if o not in before and o is not s.root]; G = glow_mat(); s.w = w; me = city.text_mesh(title, .56, -.10, -.035, 3); xs = [v.co.x for v in me.vertices]; k = min(1.0, w*.90/(max(xs)-min(xs))); me.transform(Matrix.Translation((0,.42,0)) @ Matrix.Diagonal((k,k,1,1))); me.materials.clear(); s.t = s.add(obj(name+" letters", me, c, [G])); s.t["mark"] = 1; s.t.matrix_local = city.frame((0,0,0), "S")
        s.back = s.add(boxes(name+" trough", [(-w*.42,w*.42,-.05,.02,-.62,-.18)], c, [city.brass()])); s.bar = s.add(boxes(name+" fill", [(0,w*.82,-.12,-.05,-.56,-.24)], c, [G])); s.bar["mark"] = 1; s.bar.location.x = -w*.41
    def set(s, p, k, u, col="cyan", rz=0.0, rx=0.0, g=.8): s.put(p, rz, k, rx=rx); s.bar.scale.x = max(.001, clamp(u)); lit(s.bar, col, 1.0 if k > .01 and u > .004 else 0); lit(s.t, "gold", g if k > .01 else 0)
class Dial(Group):
    """How hard is it? A half ring in three colors with a needle."""
    def __init__(s, name, c, r=1.5):
        super().__init__(name, c); s.r = r; G = glow_mat(); A = [(math.pi*(1-i/18), math.pi*(1-(i+1)/18)) for i in range(18)]; s.arcs = []
        for j, col in enumerate(("cyan","amber","violet")): o = s.add(bars(f"{name} arc {j}", [((r*math.cos(a), r*math.sin(a)), (r*math.cos(b), r*math.sin(b))) for a, b in A[j*6:j*6+6]], .26, c, [G])); o["mark"] = 1; s.arcs.append((o, col))
        s.nd = s.add(bars(f"{name} needle", [((0,0),(0,r*.86))], .13, c, [G])); s.nd["mark"] = 1; s.add(bars(f"{name} hub", ring_(0,0,.16,10), .16, c, [city.brass()]))
    def set(s, p, k, u, rz=0.0, rx=0.0):
        """u from 0, easy, to 1, hard."""
        s.put(p, rz, k, rx=rx); s.nd.rotation_euler = (0, math.radians(-80+160*u), 0); j = min(2, int(u*3)); [lit(o, col, (1.0 if i == j else .22) if k > .01 else 0) for i, (o, col) in enumerate(s.arcs)]; lit(s.nd, "gold", 1.0 if k > .01 else 0)
