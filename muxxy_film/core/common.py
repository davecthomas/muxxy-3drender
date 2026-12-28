"""Shared helpers: materials, meshes, lights, compositor. Colors come from the Muxxy brand art."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Quaternion

ROOT = os.path.abspath(f"{__file__}/../../..")
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1.0,)
PURPLE, CYAN, INK = srgb("#670fdc"), srgb("#20d9ff"), srgb("#0a0a14")
AMBER = srgb("#ff9a2e"); VIOLET = srgb("#8a35ff")

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for a in ("cycles",):
        try: bpy.ops.preferences.addon_enable(module=a)
        except Exception as e: print("addon", a, e)

def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
    return c

def obj(name, data, c, mats=()):
    o = bpy.data.objects.new(name, data); c.objects.link(o)
    for m in mats: data.materials.append(m)
    return o

def mesh(name, verts, faces, c, mats=(), smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate(); me.update()
    if smooth: me.shade_smooth()
    return obj(name, me, c, mats)

def box_data(x0, x1, y0, y1, z0, z1, base=0):
    v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return v, [tuple(i + base for i in q) for q in f]

def boxes(name, bs, c, mats=(), bevel=0.0, seg=1):
    V, F = [], []
    for b in bs:
        v, f = box_data(*b, base=len(V)); V += v; F += f
    o = mesh(name, V, F, c, mats)
    if bevel:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, affect='EDGES', clamp_overlap=True)
        bm.to_mesh(o.data); bm.free()
    return o

class N:
    """Tiny node-tree writer."""
    def __init__(s, tree): s.t = tree; s.n = tree.nodes; s.l = tree.links
    def __call__(s, kind, props=None, **inp):
        n = s.n.new(kind)
        for k, v in (props or {}).items(): setattr(n, k, v)
        for k, v in inp.items():
            k = k.replace("_", " ")
            sock = n.inputs[int(k[1:])] if k[0] == "i" and k[1:].isdigit() else n.inputs[k]
            if hasattr(v, "links"): s.l.new(v, sock)
            else: sock.default_value = v
        return n

def material(name):
    m = bpy.data.materials.get(name)
    if m: return m, None
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear()
    return m, N(m.node_tree)

def emission_mat(name, color, strength):
    m, n = material(name)
    if n:
        e = n("ShaderNodeEmission", Color=color, Strength=strength)
        n("ShaderNodeOutputMaterial", Surface=e.outputs[0])
    return m

def spot(name, loc, target, c, color=(1, .62, .32), power=20000, angle=30, blend=.15, radius=.25):
    d = bpy.data.lights.new(name, "SPOT"); d.color = color[:3]; d.energy = power
    d.spot_size = math.radians(angle); d.spot_blend = blend; d.shadow_soft_size = radius
    o = obj(name, d, c) if False else bpy.data.objects.new(name, d); c.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

def point(name, loc, c, color, power, radius=.2):
    d = bpy.data.lights.new(name, "POINT"); d.color = color[:3]; d.energy = power; d.shadow_soft_size = radius
    o = bpy.data.objects.new(name, d); c.objects.link(o); o.location = loc
    return o

def camera(name, loc, target, lens, c, fstop=None, focus=None, roll=0):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_width = 36; d.clip_end = 3000; d.clip_start = .05
    o = bpy.data.objects.new(name, d); c.objects.link(o); o.location = loc
    q = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q @ Quaternion((0, 0, 1), math.radians(roll))
    if fstop:
        d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
    return o

def setup_render(engine="CYCLES", w=1600, h=900, samples=96, exposure=0.0):
    s = bpy.context.scene; r = s.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.engine = "CYCLES" if engine == "CYCLES" else "BLENDER_EEVEE"
    if engine == "CYCLES":
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
        for d in p.devices: d.use = d.type == "METAL"
        s.cycles.device = "GPU"; s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03
        s.cycles.use_denoising = True
        try: s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.denoising_use_gpu = True
        except Exception as e: print("denoise", e)
        if __import__("os").environ.get("DEV") == "CPU": s.cycles.device = "CPU"; s.cycles.denoising_use_gpu = False      # a test beside the final render must not take its graphics memory
        s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 3; s.cycles.volume_bounces = 0
        s.cycles.sample_clamp_indirect = 4; s.cycles.use_light_tree = True
        s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    else:
        e = s.eevee; e.taa_render_samples = samples; e.use_raytracing = True; e.volumetric_tile_size = "4"; e.volumetric_samples = 96
        e.use_volumetric_shadows = True; e.volumetric_end = 260; e.volumetric_start = .5
    s.view_settings.view_transform = "AgX"
    try: s.view_settings.look = "AgX - High Contrast"
    except Exception as e: print("look", e)
    s.view_settings.exposure = exposure
    r.image_settings.file_format = "PNG"; r.film_transparent = False

def bloom(strength=.35, threshold=1.0, size=.5):
    s = bpy.context.scene
    g = bpy.data.node_groups.new("Grade", "CompositorNodeTree"); s.compositing_node_group = g
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = g.nodes.new("CompositorNodeRLayers"); gl = g.nodes.new("CompositorNodeGlare"); out = g.nodes.new("NodeGroupOutput")
    for k, v in (("Type", "Bloom"), ("Strength", strength), ("Threshold", threshold), ("Size", size), ("Quality", "High")):
        try: gl.inputs[k].default_value = v
        except Exception as e: print("glare", k, e)
    g.links.new(rl.outputs["Image"], gl.inputs["Image"]); g.links.new(gl.outputs["Image"], out.inputs[0])
    s.render.use_compositing = True

# ---------- the sea ----------
SUN = (1, .90, .66)
def sea(density=.0105, absorb=1.0):
    """One body of water for everything in it. It eats red first, so far things turn blue-green, the guide included."""
    s = bpy.context.scene; w = bpy.data.worlds.get("Sea") or bpy.data.worlds.new("Sea"); s.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); n = N(t)
    bg = n("ShaderNodeBackground", Color=(.03,.16,.20,1), Strength=.006)
    vs = n("ShaderNodeVolumeScatter", Color=(.38,.90,.88,1), Density=density, Anisotropy=.55); va = n("ShaderNodeVolumeAbsorption", Color=(.10,.80,.84,1), Density=.0060*absorb)
    n("ShaderNodeOutputWorld", Surface=bg.outputs[0], Volume=n("ShaderNodeAddShader", i0=vs.outputs[0], i1=va.outputs[0]).outputs[0]); return w
def shaft(name, target, c, az=200, tilt=28, dist=70, radius=9, power=1.0, color=SUN, ripple=.5, scale=None, soft=.35):
    """Daylight that has come down through the surface: a hard-edged beam, broken up by the ripples above.
    az is where it comes from, tilt is degrees off vertical. power is the light on the target, whatever the distance."""
    T = Vector(target); a, t = math.radians(az), math.radians(tilt); d = Vector((math.sin(t)*math.sin(a), math.sin(t)*math.cos(a), math.cos(t)))
    o = spot(name, T+d*dist, T, c, color, power*dist*dist*105, math.degrees(2*math.atan(radius/dist)), .30, soft)
    l = o.data; l.use_nodes = True; tr = l.node_tree; tr.nodes.clear(); n = N(tr); I = n("ShaderNodeNewGeometry").outputs["Incoming"]; R = o.rotation_euler.to_matrix()
    dots = [n("ShaderNodeVectorMath", {"operation":"DOT_PRODUCT"}, i0=I, i1=tuple(R.col[k])).outputs["Value"] for k in range(3)]
    u, v = (n("ShaderNodeMath", {"operation":"DIVIDE"}, i0=dots[k], i1=dots[2]).outputs[0] for k in (0, 1)); k = scale or dist/4.2
    vec = n("ShaderNodeCombineXYZ", X=u, Y=v).outputs[0]; wob = n("ShaderNodeTexNoise", {"noise_dimensions":"4D"}, Vector=vec, Scale=k*.6, Detail=2.0)
    q = n("ShaderNodeVectorMath", {"operation":"MULTIPLY_ADD"}, i0=wob.outputs["Color"], i1=(.55/k,)*3, i2=vec).outputs[0]
    vo = n("ShaderNodeTexVoronoi", {"voronoi_dimensions":"4D","feature":"DISTANCE_TO_EDGE"}, Vector=q, Scale=k)
    for x, r in ((wob, 70), (vo, 46)): f = x.inputs["W"].driver_add("default_value"); f.driver.expression = f"frame/{r}"
    m = n("ShaderNodeMapRange", {"interpolation_type":"SMOOTHSTEP"}, Value=vo.outputs[0], From_Min=.0, From_Max=.17, To_Min=1+ripple*2.6, To_Max=1-ripple*.72).outputs[0]
    n("ShaderNodeOutputLight", Surface=n("ShaderNodeEmission", Strength=m).outputs[0]); return o
def skylight(c, power=1.0, z=170, at=(20,90)):
    """The faint blue-green glow of the surface far above. It keeps the shadows from going to paper black."""
    d = bpy.data.lights.new("Surface", "AREA"); d.shape = "DISK"; d.size = 420; d.energy = 420000*power; d.color = (.10,.62,.74); o = bpy.data.objects.new("Surface", d); c.objects.link(o); o.location = (at[0], at[1], z); return o
