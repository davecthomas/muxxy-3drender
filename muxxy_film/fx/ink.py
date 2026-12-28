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
