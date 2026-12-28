"""What lives in the city now: fish, jellyfish, manta rays, eels, crabs, an anglerfish and a whale far off, and weed torn loose by the current. Each scene names its own. They move on set paths, and every path is checked for clear water."""
import random, numpy as np; from mathutils import Euler
from muxxy_film.core.common import *; from muxxy_film.sets.ruin import grower, flat_mat, srgb
from muxxy_film.fx.water import dots
TAU = 2*math.pi
def loft(prof, seg=14, flip=1.0):
    """A body from (y, width, height, z) rings, nose at -y."""
    V = [(w*math.cos(TAU*j/seg), y, z+h*math.sin(TAU*j/seg)) for y, w, h, z in prof for j in range(seg)]; n = len(prof)
    return V, [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(n-1) for j in range(seg)]+[tuple(reversed(range(seg))), tuple((n-1)*seg+j for j in range(seg))]
def skin(name, dark, light, rough=.45, spots=6.0):
    m, n = material(name)
    if n:
        g = n("ShaderNodeNewGeometry"); z = n("ShaderNodeSeparateXYZ", Vector=g.outputs["Normal"]).outputs[2]; t = n("ShaderNodeTexNoise", Vector=n("ShaderNodeTexCoord").outputs["Object"], Scale=spots, Detail=3.0).outputs[0]
        k = n("ShaderNodeMapRange", Value=n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=t, i1=.9, i2=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=z, i1=.55).outputs[0]).outputs[0], From_Min=.1, From_Max=.75).outputs[0]
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=k, i6=srgb(light), i7=srgb(dark)).outputs[2], Roughness=rough).outputs[0])
    return m
def gel(name, col, glow):
    m, n = material(name)
    if n:
        f = n("ShaderNodeLayerWeight", Blend=.45).outputs["Facing"]; k = n("ShaderNodeMapRange", Value=f, To_Min=.10, To_Max=.75).outputs[0]
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeMixShader", i0=k, i1=n("ShaderNodeBsdfTransparent", Color=(.9,.97,1,1)).outputs[0], i2=n("ShaderNodeAddShader", i0=n("ShaderNodeBsdfDiffuse", Color=(*col, 1)).outputs[0], i1=n("ShaderNodeEmission", Color=(*col, 1), Strength=glow).outputs[0]).outputs[0]).outputs[0])
    return m
class Animal:
    """A mesh that is bent anew on each frame."""
    def __init__(s, name, V, F, mats, c, idx=None):
        s.o = mesh(name, V, F, c, mats, smooth=True); s.P = np.array([tuple(v) for v in V], np.float32); s.o.rotation_mode = "QUATERNION"
        if idx is not None: s.o.data.polygons.foreach_set("material_index", idx)
    def bend(s, Q): s.o.data.vertices.foreach_set("co", Q.astype(np.float32).ravel()); s.o.data.update()
    def put(s, at, way, roll=0.0, size=1.0):
        s.o.location = at; s.o.rotation_quaternion = Vector(way).to_track_quat("-Y", "Z") @ Quaternion((0,1,0), roll); s.o.scale = (size,)*3
class Fish:
    """A school. Each fish keeps its own place and its own small wander, and they turn together."""
    def __init__(s, c, n=90, size=.55, seed=0, look=("#25343a","#b9c6c2")):
        V, F = loft([(-1,.03,.05,0),(-.72,.13,.20,0),(-.3,.19,.31,0),(.15,.15,.27,0),(.6,.06,.11,0),(.78,.025,.06,0)], 10); b = len(V); V += [(0,.74,0),(0,1.12,.33),(0,.98,0),(0,1.12,-.33),(0,-.25,.29),(0,.2,.5),(0,.35,.22)]; F += [(b,b+1,b+2),(b,b+2,b+3),(b+4,b+5,b+6)]
        s.m = mesh(f"kit fish {seed}", V, F, coll("Kit"), [skin(f"Fish {seed}", *look, .3)], smooth=True); s.o = dots(f"School {seed}", c, s.m); r = np.random.RandomState(seed+11); s.k = r.normal(0, 1, (n, 3)); s.k *= np.minimum(1, 1.9/np.linalg.norm(s.k, axis=1))[:, None]; s.ph = r.rand(n, 3)*TAU; s.sz = size*(.7+.6*r.rand(n)); s.spread = np.array([3.0,2.2,1.5])*size/.45
    def at(s, path, t):
        h = .12; T = lambda u: np.array([tuple(path(u-.10*k)) for k in (0,)])[0]
        def P(u):
            c0, c1 = np.array(path(u)), np.array(path(u+.3)); d = (c1-c0)/max(1e-6, np.linalg.norm(c1-c0)); side = np.cross(d, (0,0,1)); side /= max(1e-6, np.linalg.norm(side)); w = np.sin(u*np.array([.9,1.1,.7])+s.ph)*.35
            q = (s.k+w)*s.spread; return c0+q[:, :1]*d+q[:, 1:2]*side+q[:, 2:3]*np.array([0,0,1.0])
        a, b = P(t), P(t+h); v = b-a; yaw = np.arctan2(v[:,0], -v[:,1]); pitch = np.arcsin(np.clip(v[:,2]/np.maximum(1e-6, np.linalg.norm(v, axis=1)), -1, 1)); wig = .22*np.sin(t*11+s.ph[:,0]*3); rot = np.stack([-pitch, np.zeros(len(a)), yaw+wig], 1); me = s.o.data
        if len(me.vertices) != len(a): me.clear_geometry(); me.vertices.add(len(a)); me.attributes.new("rot", "FLOAT_VECTOR", "POINT"); me.attributes.new("scl", "FLOAT", "POINT").data.foreach_set("value", s.sz.astype(np.float32))
        me.vertices.foreach_set("co", a.astype(np.float32).ravel()); me.attributes["rot"].data.foreach_set("vector", rot.astype(np.float32).ravel()); me.update()
class Jelly(Animal):
    def __init__(s, c, seed=0):
        r = random.Random(seed); seg = 28; V, F = [], []; prof = [(.02,1),(.35,.95),(.68,.78),(.92,.46),(1.0,.12),(.93,-.05),(.80,.10),(.5,.52),(.02,.72)]
        V += [(q*math.cos(TAU*j/seg), q*math.sin(TAU*j/seg), z) for q, z in prof for j in range(seg)]; F += [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(len(prof)-1) for j in range(seg)]; s.nb = len(V)
        for k in range(26):
            inner = k > 17; a = TAU*k/18 if not inner else TAU*k/8; q0 = .92 if not inner else .22; L = r.uniform(2.4, 4.6) if not inner else r.uniform(1.8, 2.6); w = .014 if not inner else .10; b = len(V); m = 16
            for i in range(m+1): t = i/m; V += [(q0*math.cos(a)-math.sin(a)*w*(1-.6*t), q0*math.sin(a)+math.cos(a)*w*(1-.6*t), -L*t+(.1 if not inner else .5)), (q0*math.cos(a)+math.sin(a)*w*(1-.6*t), q0*math.sin(a)-math.cos(a)*w*(1-.6*t), -L*t+(.1 if not inner else .5))]
            F += [(b+2*i, b+2*i+1, b+2*i+3, b+2*i+2) for i in range(m)]
        col = ((.35,.75,.95),(.62,.45,.95),(.95,.62,.45))[seed % 3]; super().__init__(f"Jellyfish {seed}", V, F, [gel(f"Jelly {seed % 3}", col, .55)], c); s.ph = r.random()*9; s.f = r.uniform(.34, .5)
    def pose(s, path, t, size=1.0):
        p = (t*s.f+s.ph) % 1; q = math.sin(math.pi*min(1, p/.35)) if p < .35 else 0; q = q*q; P = s.P.copy(); bell = P[:s.nb]; k = np.clip(1-bell[:,2], 0, 1.05); bell[:, :2] *= (1-.30*q*k)[:, None]; bell[:, 2] = bell[:, 2]*(1+.14*q)+.05*q
        T = P[s.nb:]; d = np.maximum(0, .4-T[:,2]); a = np.arctan2(T[:,1], T[:,0]); T[:, :2] *= (1-.22*q*np.exp(-d))[:, None]; T[:,0] += .13*d*np.sin(t*1.3+d*1.2+a+s.ph); T[:,1] += .13*d*np.cos(t*1.1+d*1.4+a*2); s.bend(P); s.o.location = Vector(path(t))+Vector((0,0,.3*math.sin(TAU*(p-.2)))); s.o.rotation_quaternion = Euler((.18*math.sin(t*.4+s.ph), .18*math.cos(t*.33), 0)).to_quaternion(); s.o.scale = (size,)*3
class Manta(Animal):
    def __init__(s, c, seed=0):
        V, F = [], []; nx, ny = 30, 12
        for top in (1, -1):
            for i in range(nx+1):
                u = 2*i/nx-1; a = abs(u); lead, trail = -1.0+.95*a**1.25, .95-.75*a**.55; th = .30*(1-a)**1.4+.012
                for j in range(ny+1): v = j/ny; V.append((u*2.7, lead+(trail-lead)*v, top*th*math.sin(math.pi*min(1, v*1.02+.0))**.6*(1 if top > 0 else .55)))
        w = ny+1; F += [(i*w+j, (i+1)*w+j, (i+1)*w+j+1, i*w+j+1) for i in range(nx) for j in range(ny)]; b = (nx+1)*w; F += [(b+i*w+j, b+i*w+j+1, b+(i+1)*w+j+1, b+(i+1)*w+j) for i in range(nx) for j in range(ny)]
        def rod(P, R):
            from muxxy_film.sets.ruin import _tube; v, f = _tube([Vector(p) for p in P], R, 6); n0 = len(V); V.extend(tuple(x) for x in v); F.extend(tuple(i+n0 for i in q) for q in f)
        rod([(0,.85,0),(0,1.6,0),(0,2.6,0),(0,3.9,0)], [.06,.035,.02,.008]); [rod([(q*.42,-.85,0),(q*.46,-1.15,-.03),(q*.36,-1.42,-.08)], [.09,.07,.03]) for q in (-1,1)]; super().__init__(f"Manta {seed}", V, F, [skin("Manta", "#10171b", "#8f9a96", .5, 2.0)], c); s.ph = seed*1.7
    def pose(s, path, t, size=1.0):
        P = s.P.copy(); a = np.abs(P[:,0])/2.7; w = TAU*.27*t+s.ph; P[:,2] += .95*a**1.7*np.sin(w-a*1.1-P[:,1]*.25)+.05*np.sin(w+1); P[:,0] *= 1-.10*np.abs(np.sin(w))*a; s.bend(P); d = Vector(path(t+.2))-Vector(path(t-.2)); e = Vector(path(t+.9))-Vector(path(t+.5)); s.put(Vector(path(t)), d, max(-.5, min(.5, -2.2*(d.normalized().cross(e.normalized())).z)), size)
class Eel(Animal):
    def __init__(s, c, seed=0):
        n = 40; V, F = loft([(-2.6+5.2*i/n, .17*(1-.85*max(0, i/n-.12)**1.2)*(1 if i > 2 else .4+.3*i), .21*(1-.8*max(0, i/n-.12)**1.2)*(1 if i > 2 else .4+.3*i), 0) for i in range(n+1)], 12); super().__init__(f"Eel {seed}", V, F, [skin("Eel", "#1a2414", "#8b8a4c", .35, 9.0)], c); s.ph = seed*2.1
    def pose(s, path, t, size=1.0):
        P = s.P.copy(); y = P[:,1]+2.6; k = y*1.9-t*4.2+s.ph; P[:,0] += .32*np.minimum(1, .25+y/3.5)*np.sin(k); P[:,2] += .09*np.sin(k*.6); s.bend(P); s.put(Vector(path(t)), Vector(path(t+.1))-Vector(path(t-.1)), 0, size)
class Angler(Animal):
    def __init__(s, c, seed=0):
        V, F = loft([(-1.0,.42,.34,-.05),(-.86,.62,.62,0),(-.35,.80,.88,0),(.25,.62,.70,.04),(.8,.26,.30,.05),(1.05,.10,.16,.05)], 18); b = len(V); V += [(0,1.0,.05),(0,1.75,.62),(0,1.5,.05),(0,1.75,-.5)]; F += [(b,b+1,b+2),(b,b+2,b+3)]; idx = [0]*len(F)
        for j in range(18):
            for up in (1, -1): a = math.pi*(j+.5)/18; x, z = .44*math.cos(a), -.05+up*.36*math.sin(a); b = len(V); V += [(x-.03,-.99,z),(x+.03,-.99,z),(x*.92,-1.08,z-up*.26)]; F.append((b,b+1,b+2)); idx.append(1)
        for q in (-1,1): b = len(V); V += [(q*.50+.07*math.cos(TAU*j/10)*.6, -.72-.03*(j % 2), .36+.07*math.sin(TAU*j/10)) for j in range(10)]; F.append(tuple(range(b, b+10))); idx.append(2)
        super().__init__(f"Anglerfish {seed}", V, F, [skin("Angler", "#0f0d0b", "#4c4236", .6, 5.0), flat_mat("Teeth", srgb("#b8ae92"), srgb("#e4dcc4"), .4), emission_mat("Angler eye", (.4,.8,.9,1), .8)], c, idx)
        from muxxy_film.sets.ruin import _tube; v, f = _tube([Vector((0,-.55,.78)),Vector((0,-.9,1.35)),Vector((0,-1.5,1.5)),Vector((0,-1.85,1.12))], [.05,.035,.025,.02], 6); s.rod = mesh("Angler rod", [tuple(x) for x in v], f, c, [skin("Angler", "#0f0d0b", "#4c4236")]); s.rod.parent = s.o; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.12); me = bpy.data.meshes.new("lure"); bm.to_mesh(me); bm.free(); s.lure = obj("Angler lure", me, c, [emission_mat("Lure", (.45,1,.75,1), 14)]); s.lure.location = (0,-1.88,1.02); s.lure.parent = s.o; s.l = point("Lure light", (0,-2.1,.95), c, (.45,1,.75), 160, .1); s.l.parent = s.o
    def pose(s, path, t, size=1.0):
        P = s.P.copy(); P[:,0] += .16*np.maximum(0, P[:,1])**1.6*math.sin(t*3.1); s.bend(P); s.l.data.energy = 160*size*size*(1+.25*math.sin(t*2.3)); s.put(Vector(path(t))+Vector((0,0,.12*math.sin(t*.8))), Vector(path(t+.4))-Vector(path(t-.4)), 0, size)
class Whale(Animal):
    def __init__(s, c, seed=0):
        n = 34; pr = []
        for i in range(n+1): u = i/n; w = 2.1*math.sin(math.pi*min(1, u*1.02+.02)**.62)**.8*(1-.55*max(0, u-.45)/.55)+.02; pr.append((-10+20*u, w, w*(1.05-.25*u), -.25*w+.9*u*u))
        V, F = loft(pr, 24); b = len(V); V += [(0,8.8,.75),(3.3,11.0,.8),(2.6,11.5,.8),(0,10.4,.8),(-2.6,11.5,.8),(-3.3,11.0,.8)]; F += [(b,b+1,b+2,b+3),(b,b+3,b+4,b+5)]; b = len(V); V += [(1.7,-4.6,-.9),(6.2,-1.6,-2.2),(5.6,-.9,-2.2),(1.6,-3.0,-1.0),(-1.7,-4.6,-.9),(-6.2,-1.6,-2.2),(-5.6,-.9,-2.2),(-1.6,-3.0,-1.0)]; F += [(b,b+1,b+2,b+3),(b+4,b+7,b+6,b+5)]; super().__init__(f"Whale {seed}", V, F, [skin("Whale", "#1b262b", "#7f8c8a", .55, .6)], c)
    def pose(s, path, t, size=1.0):
        P = s.P.copy(); y = np.maximum(0, P[:,1]+4)/14; P[:,2] += 1.9*y**2*np.sin(TAU*.13*t-y*1.6)-.25*math.sin(TAU*.13*t); s.bend(P); s.put(Vector(path(t)), Vector(path(t+.5))-Vector(path(t-.5)), .10*math.sin(t*.2), size)
class Crab(Animal):
    def __init__(s, c, seed=0):
        V, F = loft([(-.42,.35,.10,.34),(-.30,.62,.20,.36),(0,.72,.26,.38),(.28,.58,.20,.36),(.4,.3,.08,.34)], 14); s.legs = []; from muxxy_film.sets.ruin import _tube
        def rod(P, R): v, f = _tube([Vector(p) for p in P], R, 6); n0 = len(V); V.extend(tuple(x) for x in v); F.extend(tuple(i+n0 for i in q) for q in f); return n0, len(V)
        for q in (-1,1):
            for k in range(4): y = -.22+k*.17; s.legs.append((*rod([(q*.55,y,.34),(q*1.05,y*1.5,.62),(q*1.38,y*1.9,.02)], [.07,.055,.015]), q, k))
            rod([(q*.5,-.35,.36),(q*.92,-.62,.42),(q*.70,-1.0,.38)], [.09,.08,.07]); rod([(q*.70,-.98,.38),(q*.58,-1.22,.42),(q*.44,-1.36,.38)], [.17,.15,.02]); rod([(q*.76,-.98,.32),(q*.80,-1.2,.30),(q*.56,-1.36,.34)], [.10,.08,.02]); rod([(q*.16,-.38,.45),(q*.17,-.43,.62)], [.03,.05])
        super().__init__(f"Crab {seed}", V, F, [skin("Crab", "#4a1a10", "#c06a3c", .5, 7.0)], c); s.ph = seed
    def pose(s, path, t, size=1.0):
        P = s.P.copy()
        for a, b, q, k in s.legs: w = TAU*1.7*t+k*1.9+(q > 0)*1.2; m = np.clip((np.abs(P[a:b,0])-.55)/.8, 0, 1); P[a:b,1] += .14*m*math.sin(w); P[a:b,2] += .16*m*max(0, math.cos(w))
        s.bend(P); d = Vector(path(t+.2))-Vector(path(t-.2)); d.z = 0; s.put(Vector(path(t)), d.cross(Vector((0,0,1))) if d.length > 1e-4 else Vector((0,-1,0)), 0, size)
class Fronds:
    """Torn weed that hangs in the water near the camera and turns over in the current."""
    def __init__(s, c, n=42):
        r = random.Random(9); s.o = []; s.r = np.random.RandomState(21); s.K = []
        for v in range(3):
            V, F = [], []
            for q in range((1, 3, 2)[v]):
                h, w, a, x0 = r.uniform(1.1, 2.4), r.uniform(.06, .13), r.uniform(0, 6.3), r.uniform(-.12, .12); b = len(V); m = 14
                for i in range(m+1): t = i/m; ww = w*math.sin(math.pi*(.08+.9*t))**.6*(1+.2*math.sin(t*26+a)); x, z = x0+.30*math.sin(t*4+a)*t, h*(t-.5); V += [(x-ww, .22*math.sin(t*5+a+1)*t, z), (x+ww, .22*math.sin(t*5+a+1.4)*t, z)]
                F += [(b+2*i, b+2*i+1, b+2*i+3, b+2*i+2) for i in range(m)]
            k = mesh(f"kit frond {v}", V, F, coll("Kit"), [flat_mat("Loose weed", srgb("#2b3a12"), srgb("#8a8a34"), .5, 1.4, .4)], smooth=True); s.K.append((k, np.array(V, np.float32))); s.o.append(dots(f"Loose fronds {v}", c, k))
        s.P, s.A, s.W, s.S = s.r.rand(n, 3), s.r.rand(n, 3)*TAU, s.r.normal(0, .35, (n, 3)), .32+.62*s.r.rand(n)
    def around(s, cp, lk, t, size=30.0, tide=None):
        for v, (k, V) in enumerate(s.K): Q = V.copy(); Q[:,1] += .16*np.sin(t*1.5+V[:,2]*2.6+v); Q[:,0] += .10*np.sin(t*1.1+V[:,2]*2.1); k.data.vertices.foreach_set("co", Q.ravel()); k.data.update()
        c = np.array(cp)+np.array((Vector(lk)-Vector(cp)).normalized())*size*.5; P = ((s.P*size+(np.array([.16,.10,-.05]) if tide is None else tide.along([c])[0]*.9+np.array([0,0,-.04]))*t-c+size/2) % size)+c-size/2; P = P if tide is None else P+tide.shift(P, t-.2)*.95; P[:,2] += .3*np.sin(t*.5+s.A[:,0]); far = np.linalg.norm(P-np.array(cp), axis=1) > 5.0
        for v, o in enumerate(s.o):
            w = far & (np.arange(len(P)) % 3 == v); me = o.data; me.clear_geometry(); m = int(w.sum()); me.vertices.add(m); me.vertices.foreach_set("co", P[w].astype(np.float32).ravel())
            for n, ty, val in (("rot", "FLOAT_VECTOR", (s.A+s.W*t)[w]), ("scl", "FLOAT", s.S[w])):
                a = me.attributes.get(n) or me.attributes.new(n, ty, "POINT"); a.data.foreach_set("vector" if ty == "FLOAT_VECTOR" else "value", val.astype(np.float32).ravel())
            me.update()
KIND = dict(jelly=Jelly, manta=Manta, eel=Eel, angler=Angler, whale=Whale, crab=Crab)
class Shark(Animal):
    """Nose at -y. Dark above and pale below, so from underneath it is a shape against the light."""
    def __init__(s, c, seed=0):
        R = np.array([(-5.6,.04,.04,.06),(-5.35,.26,.20,.05),(-4.8,.56,.46,.02),(-3.8,.86,.82,-.02),(-2.4,1.05,1.10,-.03),(-.9,1.04,1.14,.0),(.7,.85,.95,.03),(2.1,.56,.64,.06),(3.3,.31,.35,.09),(4.2,.17,.21,.11),(4.9,.11,.15,.13)]); Y = np.linspace(-5.6, 4.9, 46); g = lambda k: np.convolve(np.pad(np.interp(Y, R[:,0], R[:,k]), 1, mode="edge"), (.25,.5,.25), "valid")
        V, F = loft([(y, max(.03, w), max(.03, h), z) for y, w, h, z in zip(Y, g(1), g(2), g(3))], 22); I = [0]*len(F)
        def fin(a, b, ta, tb, th, m=0):
            a, b, ta, tb = map(Vector, (a, b, ta, tb)); nr = (b-a).cross(ta-a).normalized(); n0 = len(V); nx, ny = 7, 7
            for sd in (1, -1):
                for i in range(nx+1):
                    u = i/nx; p, q = a.lerp(ta, u), b.lerp(tb, u); q = q+(p-q)*.16*math.sin(math.pi*u)
                    for j in range(ny+1): v = j/ny; V.append(tuple(p.lerp(q, v)+nr*sd*th*(1-.85*u)*max(0, math.sin(math.pi*v))**.6))
            w = ny+1; k = (nx+1)*w
            for i in range(nx):
                for j in range(ny): F.append((n0+i*w+j, n0+(i+1)*w+j, n0+(i+1)*w+j+1, n0+i*w+j+1)); F.append((n0+k+i*w+j, n0+k+i*w+j+1, n0+k+(i+1)*w+j+1, n0+k+(i+1)*w+j)); I.extend((m, m))
        fin((0,-1.2,1.0), (0,.75,.86), (0,.55,2.75), (0,.98,2.70), .13); fin((0,2.7,.45), (0,3.2,.36), (0,3.25,.85), (0,3.42,.80), .05); fin((0,4.35,.10), (0,5.0,.16), (0,6.5,2.35), (0,6.75,2.30), .09); fin((0,4.35,.16), (0,5.0,.08), (0,5.75,-1.55), (0,5.98,-1.48), .08)
        for q in (-1, 1): fin((q*.80,-2.5,-.42), (q*.80,-1.1,-.45), (q*3.35,-.35,-1.35), (q*3.15,.10,-1.33), .12); fin((q*.45,1.3,-.55), (q*.40,2.0,-.48), (q*1.05,2.15,-.95), (q*.95,2.4,-.92), .05)
        def bit(P, r, m):
            from muxxy_film.sets.ruin import _tube; v, f = _tube([Vector(p) for p in P], r, 6); n0 = len(V); V.extend(tuple(x) for x in v); F.extend(tuple(i+n0 for i in x) for x in f); I.extend([m]*len(f))
        for q in (-1, 1):
            for i in range(5): y = -3.35+.24*i; x = float(np.interp(y, Y, g(1))); bit([(q*x*.90, y, .42), (q*x*1.005, y+.05, .05), (q*x*.93, y+.02, -.38)], [.012,.030,.012], 1)
            x = float(np.interp(-4.65, Y, g(1))); bit([(q*(x-.03), -4.72, .16), (q*(x+.02), -4.65, .17), (q*(x-.03), -4.58, .16)], [.03,.085,.03], 1)
        A = np.linspace(-1.25, 1.25, 15); lip = [(.50*math.sin(a), -4.15-.80*math.cos(a)+.0, -.34-.05*math.cos(a)) for a in A]; bit(lip, [.035]*15, 1)
        for i, a in enumerate(np.linspace(-1.1, 1.1, 17)): x, y, z = .47*math.sin(a), -4.13-.77*math.cos(a), -.35-.05*math.cos(a); bit([(x, y, z), (x*.98, y+.02, z-.10)], [.032,.003], 2)
        dk, n = material("Shark, dark"); n and n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=(.004,.005,.006,1), Roughness=.12).outputs[0]); th, n = material("Shark, teeth"); n and n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=(.75,.74,.66,1), Roughness=.3).outputs[0])
        super().__init__(f"Shark {seed}", V, F, [skin("Shark", "#141d22", "#c3cbc6", .5, 1.3), dk, th], c, I)
    def pose(s, path, t, size=1.0):
        P = s.P.copy(); y = (P[:,1]+5.6)/12.3; w = TAU*.62*t; P[:,0] += (.05+.95*np.maximum(0, y)**2.3)*np.sin(w-y*3.6); s.bend(P); a, b, e = Vector(path(t-.12)), Vector(path(t+.12)), Vector(path(t+.5)); d = b-a; r = max(-.7, min(.7, -2.6*(d.normalized().cross((e-b).normalized())).z)) if (e-b).length > 1e-4 else 0; s.put(Vector(path(t)), d, r, size)
KIND["shark"] = Shark
