"""One sun, shining through one rippling surface. The same moving pattern makes the beams in the water and the net of light on the stone, and it is the surface you see when you look up."""
import numpy as np
from muxxy_film.core.common import *
SURF, FAR, SPAN, TILE, FR, MASK = 96.0, 1500.0, 720.0, 44.0, 192, 512; MID = Vector((22, 78, 0))
def fbm(x, y, seed, octs=4):
    """Smooth noise from sums of waves, 0 to 1."""
    r = np.random.RandomState(seed); o = np.zeros_like(x); amp = 1.0
    for k in range(octs):
        for _ in range(7): a, p = r.rand(2)*6.283; f = 2**k*r.uniform(.7, 1.4); o += amp*np.sin((x*math.cos(a)+y*math.sin(a))*f*6.283+p)
        amp *= .5
    return .5+.5*np.tanh(o/3.2)
GUARD, GUARD_R = float(os.environ.get("GUARD", "3.0")), 3.6      # brightest light on the guide (1 is average), and how far around him it holds
class Sea:
    def __init__(s, c, power=1.0):
        s.c = c; w = bpy.data.worlds.get("Sea") or bpy.data.worlds.new("Sea"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N(w.node_tree); n("ShaderNodeOutputWorld", Surface=n("ShaderNodeBackground", Color=(.03,.16,.20,1), Strength=.006).outputs[0])
        # the water is a block with a top, so daylight only travels through the part below the surface
        m, n = material("Sea water")
        if n:
            vs = n("ShaderNodeVolumeScatter", Color=(.38,.90,.88,1), Density=float(os.environ.get("DENS", ".0036")), Anisotropy=.62); va = n("ShaderNodeVolumeAbsorption", Color=(.10,.80,.84,1), Density=float(os.environ.get("ABS", ".0085")))
            n("ShaderNodeOutputMaterial", Volume=n("ShaderNodeAddShader", i0=vs.outputs[0], i1=va.outputs[0]).outputs[0])
        s.box = boxes("Water body", [(-900,900,-900,900,-160,SURF)], c, [m])
        s.img = bpy.data.images.load(f"{ROOT}/assets/textures/caustics/sea_0001.png"); s.img.source = "SEQUENCE"; s.img.colorspace_settings.name = "Non-Color"
        s.mask = bpy.data.images.new("Openings", MASK, MASK, float_buffer=True); s.mask.colorspace_settings.name = "Non-Color"
        s.swap = []; s.lamp = True; s.pattern(power); s.lamp = False; s.surface(); s.fill = s.sky()
    def clear(s, scatter=float(os.environ.get("DENS", ".0036")), absorb=float(os.environ.get("ABS", ".0085")), top=SURF):
        """How far one can see, and how deep the water is. A shot from high up needs clearer and deeper water than one in the streets."""
        k = (top+160)/(SURF+160); s.box.scale.z = k; s.box.location.z = 160*(k-1); s.top.location.z = top-SURF
        for x in bpy.data.materials["Sea water"].node_tree.nodes:
            if x.type in ("VOLUME_SCATTER","VOLUME_ABSORPTION"): x.inputs["Density"].default_value = scatter if x.type == "VOLUME_SCATTER" else absorb
    def seq(s, n, vec, off=0):
        if s.lamp:
            i = bpy.data.images.load(f"{ROOT}/assets/textures/caustics/sea_0001.png", check_existing=False); i.colorspace_settings.name = "Non-Color"; s.swap.append((i, off)); return n("ShaderNodeTexImage", {"image":i,"interpolation":"Linear","extension":"REPEAT"}, Vector=vec).outputs["Color"]
        t = n("ShaderNodeTexImage", {"image":s.img,"interpolation":"Linear","extension":"REPEAT"}, Vector=vec); u = t.image_user; u.frame_duration = FR; u.frame_start = 1; u.frame_offset = off; u.use_cyclic = True; u.use_auto_refresh = True; return t.outputs["Color"]
    def light_of(s, n, u, v, k=1.0, turn=0.0, off=0):
        """How bright the ripples make each point, 1.0 on average."""
        cr, sr = math.cos(turn)*FAR/TILE*k, math.sin(turn)*FAR/TILE*k; M = lambda a, b, c_, d: n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=a, i1=b, i2=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=c_, i1=d).outputs[0]).outputs[0]
        r = n("ShaderNodeSeparateColor", Color=s.seq(n, n("ShaderNodeCombineXYZ", X=M(u, cr, v, -sr), Y=M(u, sr, v, cr)).outputs[0], off)).outputs[0]; return n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=r, i1=r).outputs[0], i1=8.0).outputs[0]
    def pattern(s, power):
        s.sun = spot("Sun through the surface", (0,0,FAR), (0,0,0), s.c, (1,.93,.76), power*FAR*FAR*105, 2*math.degrees(math.atan(SPAN/2/FAR)), .05, float(os.environ.get("SOFT", ".22"))); l = s.sun.data; l.use_nodes = True; l.node_tree.nodes.clear(); n = N(l.node_tree); s.sun.rotation_mode = "QUATERNION"
        I = n("ShaderNodeNewGeometry").outputs["Incoming"]; s.ax = [n("ShaderNodeVectorMath", {"operation":"DOT_PRODUCT"}, i0=I) for _ in range(3)]; d = [a.outputs["Value"] for a in s.ax]; u, v = (n("ShaderNodeMath", {"operation":"DIVIDE"}, i0=d[k], i1=d[2]).outputs[0] for k in (0, 1))
        A, B = s.light_of(n, u, v), s.light_of(n, u, v, .37, 1.1, 71); m = lambda op, a, b: n("ShaderNodeMath", {"operation":op}, i0=a, i1=b).outputs[0]
        rip = m("MULTIPLY", A, m("ADD", m("MULTIPLY", m("POWER", B, 1.35), .80), .06)); f = FAR/SPAN; at = lambda q: m("ADD", m("MULTIPLY", q, f), .5)
        k = n("ShaderNodeSeparateColor", Color=n("ShaderNodeTexImage", {"image":s.mask,"extension":"EXTEND"}, Vector=n("ShaderNodeCombineXYZ", X=at(u), Y=at(v)).outputs[0]).outputs["Color"]); s.rest = n("ShaderNodeValue"); s.rest.outputs[0].default_value = 1; s.level = n("ShaderNodeValue"); s.level.outputs[0].default_value = 1
        # ripples sometimes focus right on the guide and turn him white, so the light around him has a ceiling that lifts away from him
        s.gu, s.gv = n("ShaderNodeValue"), n("ShaderNodeValue"); s.gu.outputs[0].default_value = s.gv.outputs[0].default_value = 9; du, dv = m("MULTIPLY", m("SUBTRACT", u, s.gu.outputs[0]), FAR), m("MULTIPLY", m("SUBTRACT", v, s.gv.outputs[0]), FAR)
        cap = m("ADD", m("MULTIPLY", m("MAXIMUM", m("SUBTRACT", m("ADD", m("MULTIPLY", du, du), m("MULTIPLY", dv, dv)), GUARD_R**2), 0.0), 1.2), GUARD)
        n("ShaderNodeOutputLight", Surface=n("ShaderNodeEmission", Strength=m("MULTIPLY", s.level.outputs[0], m("MINIMUM", cap, m("MULTIPLY", rip, m("ADD", m("MULTIPLY", k.outputs[0], s.rest.outputs[0]), k.outputs[1]))))).outputs[0])
    def guard(s, p):
        """Keep the light on the guide, who is at p, below GUARD."""
        a, b = s.on(p); s.gu.outputs[0].default_value = a/FAR; s.gv.outputs[0].default_value = b/FAR
    def surface(s):
        m, n = material("Sea surface"); m.cycles.emission_sampling = "NONE"; g = n("ShaderNodeNewGeometry"); vec = n("ShaderNodeVectorMath", {"operation":"SCALE"}, i0=g.outputs["Position"], Scale=1/TILE).outputs[0]; v2 = n("ShaderNodeVectorMath", {"operation":"SCALE"}, i0=g.outputs["Position"], Scale=.31/TILE).outputs[0]
        a, b = (n("ShaderNodeSeparateColor", Color=s.seq(n, q, o)) for q, o in ((vec, 0), (v2, 90))); M = lambda op, *q: n("ShaderNodeMath", {"operation":op}, **{f"i{i}":x for i, x in enumerate(q)}).outputs[0]
        sl = [M("MULTIPLY", M("SUBTRACT", M("ADD", a.outputs[k], b.outputs[k]), 1.0), 1.7) for k in (1, 2)]; nr = n("ShaderNodeVectorMath", {"operation":"NORMALIZE"}, i0=n("ShaderNodeCombineXYZ", X=sl[0], Y=sl[1], Z=-1.0).outputs[0]).outputs[0]
        up = n("ShaderNodeVectorMath", {"operation":"SCALE"}, i0=g.outputs["Incoming"], Scale=-1).outputs[0]; T = n("ShaderNodeVectorMath", {"operation":"REFRACT"}, i0=up, i1=nr, Scale=1.333).outputs[0]; z = n("ShaderNodeSeparateXYZ", Vector=T).outputs[2]; s.sd = n("ShaderNodeVectorMath", {"operation":"DOT_PRODUCT"}, i0=T, i1=(0,0,1)); q = M("MAXIMUM", s.sd.outputs["Value"], 0.0)
        sky = M("ADD", M("ADD", M("MULTIPLY", M("POWER", q, 260.0), 90.0), M("MULTIPLY", M("POWER", q, 9.0), 3.2)), .55); see = n("ShaderNodeMapRange", {"interpolation_type":"SMOOTHSTEP"}, Value=z, From_Min=.0, From_Max=.45).outputs[0]; k = M("ADD", M("MULTIPLY", sky, see), .035)
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeEmission", Color=(.50,.93,.90,1), Strength=M("MULTIPLY", k, float(os.environ.get("TOP", ".55")))).outputs[0]); o = s.top = mesh("Water surface", [(-900,-900,SURF-.05),(900,-900,SURF-.05),(900,900,SURF-.05),(-900,900,SURF-.05)], [(0,1,2,3)], s.c, [m]); o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = False
    def sky(s):
        d = bpy.data.lights.new("Surface", "AREA"); d.shape = "DISK"; d.size = 460; d.energy = float(os.environ.get("FILL", "24000")); d.color = (.10,.62,.74); o = bpy.data.objects.new("Surface", d); s.c.objects.link(o); o.location = (20,90,SURF+4); o.visible_camera = o.visible_volume_scatter = False; return o
    def at(s, frame):
        """Move the ripples to this frame, at 24 a second."""
        for i, off in s.swap: i.filepath = f"{ROOT}/assets/textures/caustics/sea_{(int(frame)+off) % FR+1:04d}.png"; i.reload()
    def aim(s, az, tilt):
        """az is where the sun is, tilt is its angle from straight up, both as seen under water."""
        a, t = math.radians(az), math.radians(tilt); d = s.dir = Vector((math.sin(t)*math.sin(a), math.sin(t)*math.cos(a), math.cos(t))); s.org = MID+d*FAR; s.sun.location = s.org; s.sun.rotation_quaternion = (-d).to_track_quat("-Z","Y"); R = s.sun.rotation_quaternion.to_matrix(); s.R = [Vector(R.col[k]) for k in range(3)]
        for q, v in zip(s.ax, s.R): q.inputs[1].default_value = v
        ta = math.asin(min(.97, 1.333*math.sin(t))); s.sd.inputs[1].default_value = (math.sin(ta)*math.sin(a), math.sin(ta)*math.cos(a), math.cos(ta))
    def on(s, p): d = Vector(p)-s.org; z = d.dot(s.R[2]); return d.dot(s.R[0])/z*FAR, d.dot(s.R[1])/z*FAR
    def openings(s, rest, own, floor=float(os.environ.get("FLOOR", ".05")), seed=3):
        """Where daylight gets down. Each opening is (place, radius, light), with a ragged edge. rest can be dimmed on its own."""
        g = ((np.arange(MASK)+.5)/MASK-.5)*SPAN; x, y = np.meshgrid(g, g); wx = x+(fbm(x/85, y/85, seed)-.5)*30; wy = y+(fbm(x/85, y/85, seed+1)-.5)*30; base = floor+.52*np.clip((fbm(x/150, y/150, seed+2, 3)-.52)*3.4, 0, 1)**1.4
        def add(L, B):
            for p, r, k in L:
                u, v = s.on(p); i, j = int(np.argmin(abs(g-u))), int(np.argmin(abs(g-v))); d = np.hypot(wx-wx[j, i], wy-wy[j, i]); e = np.clip((1.45-d/r)/.9, 0, 1); B = np.maximum(B, k*e*e*(3-2*e))
            return B
        A = np.ones((MASK, MASK, 4), np.float32); A[..., 0] = add(rest, base); A[..., 1] = add(own, np.zeros_like(base)); A[..., 1] = np.maximum(A[..., 1]-A[..., 0], 0); A[..., 2] = 0; s.mask.pixels.foreach_set(A.ravel()); s.mask.update()
