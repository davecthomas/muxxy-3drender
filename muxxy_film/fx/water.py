"""The sea around the shot: water, daylight, drifting specks and the guide's bubbles. The bubbles also set the sound: each one keeps the time it left the guide."""
import numpy as np
from muxxy_film.core.common import *
from muxxy_film.sets.ruin import warp, warp_pts, grower
from muxxy_film.characters import octopus; from muxxy_film.shots import film; from muxxy_film.fx import sunlight
SEA = None
def stage(W, smp):
    bpy.ops.preferences.addon_enable(module="cycles"); S = bpy.context.scene; c = coll("Shot"); setup_render("CYCLES", W, round(W*9/16), smp, exposure=float(__import__("os").environ.get("EXPO", ".45"))); bloom(.16, 1.5, .5); S.render.use_persistent_data = True
    S.cycles.max_bounces = 6; S.cycles.transmission_bounces = 4; S.cycles.transparent_max_bounces = 16          # enough to see through rows of glass sandboxes
    global SEA; SEA = sunlight.Sea(c, 1.7); return S, c
def place(rig, g, at, cp, pt=None):
    rig.location = at; m = g["mode"]
    if m == "hover": d = cp-at; rig.rotation_euler = (math.radians(g.get("lean", 0)), 0, math.atan2(d.y, d.x)+math.pi/2+math.radians(g.get("turn", 0)))
    else: rig.rotation_euler = (math.radians(g["lean"]), 0, math.radians(-g["face"]))
    octopus.pose(rig, g["t"], m)
    if pt is not None:
        q = (rig.matrix_world.inverted() @ pt).normalized(); arms = sorted(range(8), key=lambda k: -octopus.arm_dir(k).dot(q))[:g.get("arms", 1)]; octopus.pose(rig, g["t"], m, point_at=pt, point_arms=arms)
def air():
    m, n = material("Bubble")
    if n:
        fc = n("ShaderNodeLayerWeight", Blend=.5).outputs["Facing"]; tr = n("ShaderNodeBsdfTransparent", Color=(.97,1,1,1)).outputs[0]      # clear in the middle, silver at the edge, where the light turns back inside it
        sil = n("ShaderNodeMixShader", i0=.45, i1=n("ShaderNodeBsdfDiffuse", Color=(.88,.97,1,1)).outputs[0], i2=n("ShaderNodeBsdfGlossy", Color=(.95,1,1,1), Roughness=.22).outputs[0]).outputs[0]; sil = n("ShaderNodeAddShader", i0=sil, i1=n("ShaderNodeEmission", Color=(.35,.80,.88,1), Strength=.05).outputs[0]).outputs[0]
        glint = n("ShaderNodeBsdfGlossy", Color=(1,1,1,1), Roughness=.12).outputs[0]; k = n("ShaderNodeMapRange", {"interpolation_type":"SMOOTHSTEP"}, Value=fc, From_Min=.42, From_Max=.86, To_Min=.05, To_Max=.92).outputs[0]
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeMixShader", i0=k, i1=n("ShaderNodeMixShader", i0=.10, i1=tr, i2=glint).outputs[0], i2=sil).outputs[0])
    return m
def dots(name, c, model):
    me = bpy.data.meshes.new(name); o = obj(name, me, c); o.modifiers.new("Grow", "NODES").node_group = grower(model); return o
def fill(o, P, S, squash=None):
    me = o.data; me.clear_geometry()
    if len(P): me.vertices.add(len(P)); me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    for n in ("rot", "scl"):
        a = me.attributes.get(n)
        if a: me.attributes.remove(a)
    if len(P): me.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.random.RandomState(1).rand(len(P)*3).astype(np.float32)*(.25 if squash else 6)); me.attributes.new("scl", "FLOAT", "POINT").data.foreach_set("value", np.asarray(S, np.float32))
    me.update()
class Bubbles:
    """Each jet of the guide throws out a burst of air. Big bubbles rise faster, and all of them wobble."""
    def __init__(s, c):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts: v.co.z *= .80
        me = bpy.data.meshes.new("bubble"); bm.to_mesh(me); bm.free(); me.shade_smooth(); k = coll("Kit"); s.ball = obj("kit bubble", me, k, [air()]); s.o = dots("Bubbles", c, s.ball); s.all = []
    @staticmethod
    def births(t0, t1, rate=1.0, seed=4):
        """Times, sizes and scatter of every bubble between two moments. The same list drives the picture and the sound."""
        rs = np.random.RandomState(seed); out = []; k0 = int(math.floor(t0/octopus.STROKE))-1
        for k in range(k0, int(t1/octopus.STROKE)+2):
            r2 = np.random.RandomState(seed*1000+k+500); T, amp = octopus.stroke(k); n = int(r2.randint(60, 95)*rate*amp); jet = T+octopus.OPEN+.35*octopus.SHUT
            for i in range(n): out.append((jet+abs(r2.normal(0, .26)), .030+.17*r2.rand()**2.8, *r2.normal(0, 1, 3), r2.rand()*6.3))
            for i in range(int(14*rate)): out.append(((k+r2.rand())*octopus.STROKE, .02+.05*r2.rand()**2, *r2.normal(0, 1, 3), r2.rand()*6.3))
        return sorted(b for b in out if t0 <= b[0] < t1)
    @staticmethod
    def at(b, t, src, back):
        """Where a bubble is at time t. src is where it left the guide, back is the way the jet pushed it."""
        tb, r, a, d, e, ph = b; u = t-tb; push = (1-math.exp(-u*2.6))/2.6; v = .55+7.5*r; rise = v*(u-(1-math.exp(-u*3))/3); w = .05+.55*r
        return Vector(src)+Vector(back)*(5.2+1.3*a)*push+Vector((a, d, e))*(.16+.42*push)+Vector((math.sin(u*7+ph)*w*min(1, u*2), math.cos(u*6.1+ph*2)*w*min(1, u*2), rise))
    @staticmethod
    def siphon(rig, mode="swim"):
        """Where the air leaves: behind the arms when it swims, and from the side of the head when it hangs still, as in a real octopus."""
        M = rig.matrix_world; at, way = ((0, -.62, -.18), (0, -.35, -1)) if mode == "swim" else ((.74, .10, .12), (1, .25, .35)); return M @ Vector(at), (M.to_3x3() @ Vector(way)).normalized()
    def still(s, rig, g, at):
        """For a single frame: the trail the guide would have left on its way here."""
        src, back = s.siphon(rig, g["mode"]); t = g["t"]+10; P, R = [], []; vel = -back*(2.4 if g["mode"] == "swim" else .25)
        for b in s.births(t-3.4, t): P.append(s.at(b, t, src-vel*(t-b[0]), back)); R.append(b[1]*min(1, .4+(t-b[0])*3))
        fill(s.o, P, R, True)
class Snow:
    """Specks that drift through all sea water. They only show where light falls on them."""
    def __init__(s, c):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); me = bpy.data.meshes.new("speck"); bm.to_mesh(me); bm.free(); s.m = obj("kit speck", me, coll("Kit"), [flat()]); s.o = dots("Specks", c, s.m); s.P = np.random.RandomState(8).rand(9000, 3)
    def around(s, cp, lk, frame, size=34.0, tide=None):
        c = np.array(cp)+np.array((Vector(lk)-Vector(cp)).normalized())*size*.42; dr = np.array([.05, .03, -.045])*frame/24 if tide is None else (tide.along([c])[0]+np.array([0, 0, -.03]))*frame/24
        P = ((s.P*size+dr-c+size/2) % size)+c-size/2+.12*np.sin(frame/31+s.P*40); P = P if tide is None else P+tide.shift(P, frame/24); far = np.linalg.norm(P-np.array(cp), axis=1) > 1.6; r = .006+.016*s.P[:, 0]**4; fill(s.o, P[far], r[far])
def flat():
    m, n = material("Speck")
    if n: n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfDiffuse", Color=(.75,.78,.70,1)).outputs[0])
    return m
