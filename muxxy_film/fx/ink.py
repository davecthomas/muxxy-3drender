"""Ink from the guide: thousands of particles thrown out of the siphon, slowed by the water, rolled over by eddies and carried off by the current. They are drawn as one dark cloud."""
from muxxy_film.core.common import *; import numpy as np
def cloud_mat():
    m, n = material("Ink")
    if not n: return m
    tc = n("ShaderNodeTexCoord").outputs["Object"]; W = n("ShaderNodeValue"); W.name = "Roll"; L = n("ShaderNodeValue"); L.name = "Level"; A = n("ShaderNodeAttribute"); A.attribute_name = "density"
    z = n("ShaderNodeTexNoise", {"noise_dimensions":"4D"}, Vector=tc, W=W.outputs[0], Scale=.75, Detail=4.0, Roughness=.62, Distortion=.8).outputs[0]
    k = n("ShaderNodeMapRange", Value=z, From_Min=.40, From_Max=.60, To_Min=.02, To_Max=1.6).outputs[0]; M = lambda a, b: n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=a, i1=b).outputs[0]; d = M(M(A.outputs["Fac"], k), L.outputs[0])
    ab = n("ShaderNodeVolumeAbsorption", Color=(.10,.06,.16,1), Density=d); sc = n("ShaderNodeVolumeScatter", Color=(.10,.05,.16,1), Density=M(d, .22), Anisotropy=.3); n("ShaderNodeOutputMaterial", Volume=n("ShaderNodeAddShader", i0=ab.outputs[0], i1=sc.outputs[0]).outputs[0]); return m
class Ink:
    def __init__(s, c, t0, src, way, tide, n=2400, dur=.55, speed=13.0, drag=1.45, secs=5.0, seed=3):
        r = np.random.RandomState(seed); s.t0 = t0; s.dt = 1/24; s.b = np.sort(r.rand(n)**1.2*dur); X = np.zeros((n, 3)); wy = np.array(way)/np.linalg.norm(way); V = wy*(speed*(.35+.65*r.rand(n)))[:, None]+r.normal(0, 1, (n, 3))*speed*.13; s.F = []; K = r.normal(0, 1, (26, 3)); K *= (r.uniform(.35, 1.9, 26)/np.linalg.norm(K, axis=1))[:, None]; Q = np.cross(K, r.normal(0, 1, (26, 3))); Q /= np.linalg.norm(Q, axis=1)[:, None]*np.linalg.norm(K, axis=1)[:, None]**.7; ph = r.rand(26)*6.28; om = r.normal(0, .5, 26)
        X += np.array([src(t0+b) for b in s.b]) if callable(src) else np.array(src); s.r0 = .30+.30*r.rand(n)
        for f in range(int(secs/s.dt)):
            t = f*s.dt; on = t >= s.b; a = np.maximum(0, t-s.b); eddy = (np.cos(X @ K.T+ph+om*t) @ Q)*(.62*(1-np.exp(-a*2.2))*(.35+.65*np.exp(-a*.35)))[:, None]; X = X+(V*np.exp(-drag*a)[:, None]+eddy+(tide.speed(X, t0+t) if tide else 0)+np.array([0, 0, .10]))*on[:, None]*s.dt; s.F.append((X.copy(), on, s.r0*(1+1.9*(1-np.exp(-a*.9)))))
        me = bpy.data.meshes.new("Ink"); s.o = obj("Ink", me, c); m = cloud_mat(); s.m = m; md = s.o.modifiers.new("Cloud", "NODES"); T = bpy.data.node_groups.new("Ink cloud", "GeometryNodeTree"); T.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); T.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); g = N(T)
        i, o = g("NodeGroupInput"), g("NodeGroupOutput"); a = g("GeometryNodeInputNamedAttribute", {"data_type":"FLOAT"}); a.inputs[0].default_value = "r"; mp = g("GeometryNodeMeshToPoints"); pv = g("GeometryNodePointsToVolume"); st = g("GeometryNodeSetMaterial"); st.inputs["Material"].default_value = m; L = T.links.new
        L(i.outputs[0], mp.inputs["Mesh"]); L(a.outputs[0], mp.inputs["Radius"]); L(mp.outputs[0], pv.inputs["Points"]); L(a.outputs[0], pv.inputs["Radius"]); pv.inputs["Density"].default_value = 1.0
        for x in pv.inputs:
            if x.name == "Resolution Mode": x.default_value = "Size"
        if hasattr(pv, "resolution_mode"): pv.resolution_mode = "VOXEL_SIZE"
        pv.inputs["Voxel Size"].default_value = .30; L(pv.outputs[0], st.inputs["Geometry"]); L(st.outputs[0], o.inputs[0]); md.node_group = T
    def at(s, t, level):
        f = round((t-s.t0)/s.dt); s.o.hide_render = f < 1 or f >= len(s.F) or level < .01; me = s.o.data; me.clear_geometry()
        if s.o.hide_render: me.update(); return
        X, on, r = s.F[f]; me.vertices.add(int(on.sum())); me.vertices.foreach_set("co", X[on].astype(np.float32).ravel()); a = me.attributes.get("r") or me.attributes.new("r", "FLOAT", "POINT"); a.data.foreach_set("value", r[on].astype(np.float32)); me.update(); v = s.m.node_tree.nodes; v["Level"].outputs[0].default_value = level; v["Roll"].outputs[0].default_value = t*.22
# ---------- the big cloud, for a shot that is about the ink
KINDS = (("black", (.006,.005,.008), .42), ("purple", (.050,.012,.115), .35), ("brown", (.066,.026,.009), .23))          # the ink is three colors of particle, and each keeps its own density. Name, color in the light, share of the puffs
def plume_mat():
    m, n = material("Ink plume")
    if not n: return m
    M = lambda op, a, b=0.0, c=0.0: n("ShaderNodeMath", {"operation":op}, i0=a, i1=b, i2=c).outputs[0]; V = lambda op, a, b: n("ShaderNodeVectorMath", {"operation":op}, i0=a, i1=b).outputs[0]
    W = n("ShaderNodeValue"); W.name = "Roll"; L = n("ShaderNodeValue"); L.name = "Level"; tc = n("ShaderNodeTexCoord").outputs["Object"]; tot = col = sh = None; noise = lambda w, **k: n("ShaderNodeTexNoise", {"noise_dimensions":"4D"}, Vector=tc, W=M("ADD", W.outputs[0], w), **k).outputs[0]
    for j, (k, rgb, _) in enumerate(KINDS):          # the colors are marbled: each one is strong in its own streaks
        a = n("ShaderNodeAttribute"); a.attribute_name = "ink_"+k; f = a.outputs["Fac"]; tot = f if tot is None else M("ADD", tot, f); q = noise(j*7.3, Scale=1.15, Detail=5.0, Roughness=.58, Distortion=1.9); g = M("MULTIPLY", M("ADD", f, .10), M("ADD", M("POWER", n("ShaderNodeMapRange", Value=q, From_Min=.36, From_Max=.66, To_Min=0.0, To_Max=1.0).outputs[0], 2.0), .03)); sh = g if sh is None else M("ADD", sh, g)
        sc = n("ShaderNodeVectorMath", {"operation":"SCALE"}, i0=rgb); m.node_tree.links.new(g, sc.inputs["Scale"]); col = sc.outputs[0] if col is None else V("ADD", col, sc.outputs[0])
    z = noise(40.0, Scale=2.1, Detail=7.0, Roughness=.64, Distortion=.6); e = n("ShaderNodeMapRange", {"interpolation_type":"SMOOTHSTEP"}, Value=M("SUBTRACT", M("MULTIPLY", tot, .95), M("MULTIPLY", M("SUBTRACT", z, .28), 1.7)), From_Min=0.0, From_Max=.52, To_Min=0.0, To_Max=1.0).outputs[0]; d = M("MULTIPLY", M("MULTIPLY", e, 7.0), L.outputs[0])          # the noise eats into the edges, so they curl and fray
    dv = n("ShaderNodeVectorMath", {"operation":"SCALE"}, i0=col); m.node_tree.links.new(M("DIVIDE", 1.0, M("MAXIMUM", sh, .0005)), dv.inputs["Scale"])
    sc = n("ShaderNodeVolumeScatter", Color=dv.outputs[0], Density=M("MULTIPLY", d, 1.0), Anisotropy=.15); ab = n("ShaderNodeVolumeAbsorption", Color=(.02,.015,.03,1), Density=M("MULTIPLY", d, 1.0)); em = n("ShaderNodeEmission", Color=dv.outputs[0], Strength=M("MULTIPLY", d, .42)); em.name = "Fill"          # a little light of its own, or the shaded side of the cloud is one flat black
    n("ShaderNodeOutputMaterial", Volume=n("ShaderNodeAddShader", i0=n("ShaderNodeAddShader", i0=sc.outputs[0], i1=ab.outputs[0]).outputs[0], i1=em.outputs[0]).outputs[0]); return m
class Plume:
    """Ink in puffs. Every puff leaves the siphon small and fast, slows in the water, swells, and rolls like a smoke ring, so the cloud has billows. jets: (from, to, puffs, speed, spread, direction as a function of time)."""
    def __init__(s, c, src, jets, pull, tide, t1, seed=8, per=420, voxel=.055):
        r = np.random.RandomState(seed); s.t0 = min(j[0] for j in jets); s.dt = 1/48; B, V, G = [], [], []
        for a, b, k, sp, spread, way in jets:
            u = np.sort(r.rand(k)**1.15); B.append(a+u*(b-a)); w = np.array([np.array(way(t))/np.linalg.norm(way(t)) for t in B[-1]]); w = w+r.normal(0, spread, (k, 3)); V.append(w*(sp*(.55+.45*r.rand(k))*(1-.45*u))[:, None]); G.append(np.full(k, b-a))
        s.b = np.concatenate(B); V = np.concatenate(V); K = len(s.b); X = np.array([src(b) for b in s.b], float); s.C = []; s.W = V/np.linalg.norm(V, axis=1)[:, None]; s.grow = .75+.6*r.rand(K)
        for f in range(int((t1-s.t0)/s.dt)+2):
            t = s.t0+f*s.dt; a = np.maximum(0, t-s.b); s.C.append(X.copy()); X = X+(V*np.exp(-2.3*a)[:, None]+(tide.speed(X, t)*.6 if tide else 0)+np.array(pull(X, t, a)))*(t >= s.b)[:, None]*s.dt
        q = r.multinomial(1, [k[2] for k in KINDS], K).argmax(1); n = K*per; s.p = np.repeat(np.arange(K), per); s.kind = np.where(r.rand(n) < .62, q[s.p], r.choice(3, n, p=[k[2] for k in KINDS])); s.th, s.ph, s.tu, s.sz = r.rand(n)*6.2832, r.rand(n)*6.2832, r.rand(n)**.6, .7+.6*r.rand(n); s.late = r.rand(n)*.10
        h = np.where(np.abs(s.W[:, 2:3]) < .9, [[0,0,1.0]], [[1.0,0,0]]); s.E1 = np.cross(s.W, h); s.E1 /= np.linalg.norm(s.E1, axis=1)[:, None]; s.E2 = np.cross(s.W, s.E1); s.spin = r.choice([-1, 1], K)*r.uniform(1.0, 2.4, K)
        F = r.normal(0, 1, (30, 3)); F *= (np.geomspace(.5, 8.0, 30)/np.linalg.norm(F, axis=1))[:, None]; A = np.cross(F, r.normal(0, 1, (30, 3))); s.Fq, s.Am = F, A/np.linalg.norm(A, axis=1)[:, None]/np.linalg.norm(F, axis=1)[:, None]**.85*.42; s.fp, s.fo = r.rand(30)*6.28, r.normal(0, .8, 30)
        s.m = plume_mat(); s.o = obj("Ink plume", bpy.data.meshes.new("Ink plume"), c); md = s.o.modifiers.new("Cloud", "NODES"); T = bpy.data.node_groups.new("Ink plume", "GeometryNodeTree")
        for io in ("INPUT","OUTPUT"): T.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry")
        g = N(T); L = T.links.new; i, o = g("NodeGroupInput"), g("NodeGroupOutput"); at = lambda name, ty: (lambda a: (setattr(a.inputs[0], "default_value", name), a.outputs[0])[1])(g("GeometryNodeInputNamedAttribute", {"data_type":ty})); rad, kd = at("r", "FLOAT"), at("kind", "INT"); vol = None
        for j, (k, _, _) in enumerate(KINDS):
            eq = g("FunctionNodeCompare", {"data_type":"INT","operation":"EQUAL"}); I = [x for x in eq.inputs if x.type == "INT"]; L(kd, I[0]); I[1].default_value = j; mp = g("GeometryNodeMeshToPoints"); L(i.outputs[0], mp.inputs["Mesh"]); L(eq.outputs[0], mp.inputs["Selection"]); L(rad, mp.inputs["Radius"])
            pv = g("GeometryNodePointsToVolume"); pv.inputs["Density"].default_value = 1.0; L(mp.outputs[0], pv.inputs["Points"]); L(rad, pv.inputs["Radius"]); pv.inputs["Resolution Mode"].default_value = "Size"; pv.inputs["Voxel Size"].default_value = voxel
            gg = g("GeometryNodeGetNamedGrid", {"data_type":"FLOAT"}); gg.inputs["Name"].default_value = "density"; gg.inputs["Remove"].default_value = True; L(pv.outputs[0], gg.inputs["Volume"]); sg = g("GeometryNodeStoreNamedGrid", {"data_type":"FLOAT"}); sg.inputs["Name"].default_value = "ink_"+k; L(gg.outputs["Volume"] if vol is None else vol, sg.inputs["Volume"]); L(gg.outputs["Grid"], sg.inputs["Grid"]); vol = sg.outputs[0]
        st = g("GeometryNodeSetMaterial"); st.inputs["Material"].default_value = s.m; L(vol, st.inputs["Geometry"]); L(st.outputs[0], o.inputs[0]); md.node_group = T
    def points(s, t):
        x = (t-s.t0)/s.dt; f = min(int(x), len(s.C)-2); C = s.C[f]+(s.C[f+1]-s.C[f])*min(1, x-f); a = (t-s.b)[s.p]-s.late; on = a > 0; p = s.p[on]; a = a[on]; R = (.045+(.78*(1-np.exp(-a/1.5))+.17*a)*s.grow[p]); ring, tube = R*.55, R*.62*s.tu[on]; ph = s.ph[on]+s.spin[p]*2.2*(1-np.exp(-a*.8)); q = (ring+tube*np.cos(ph))[:, None]
        X = C[p]+(s.E1[p]*np.cos(s.th[on])[:, None]+s.E2[p]*np.sin(s.th[on])[:, None])*q+s.W[p]*(tube*np.sin(ph))[:, None]; X = X+(np.sin(X @ s.Fq.T+s.fp+s.fo*t) @ s.Am)*(1-np.exp(-a*1.3))[:, None]; return X, s.kind[on], (.055+.085*R)*s.sz[on]
    def at(s, t, level=1.0):
        me = s.o.data; me.clear_geometry(); s.o.hide_render = t <= s.t0+.01
        if s.o.hide_render: me.update(); return
        X, k, r = s.points(t); me.vertices.add(len(X)); me.vertices.foreach_set("co", X.astype(np.float32).ravel())
        for name, ty, v in (("r","FLOAT",r.astype(np.float32)), ("kind","INT",k.astype(np.int32))): (me.attributes.get(name) or me.attributes.new(name, ty, "POINT")).data.foreach_set("value", v)
        me.update(); v = s.m.node_tree.nodes; v["Level"].outputs[0].default_value = level; v["Roll"].outputs[0].default_value = t*.20
