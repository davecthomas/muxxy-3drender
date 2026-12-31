"""The city: Muxxy's architecture as carved stone blocks, streets and pipes. Metres, x east, y north, z up.
Small blocks are the real modules in data/modules.json. Their height follows line count, and the small pipes are real imports."""
import json, random
from muxxy_film.core.common import *

DATA = json.load(open(f"{ROOT}/data/modules.json"))["modules"]
MERGED = [l.strip().upper() for l in open(f"{ROOT}/data/merged.txt") if l.strip()]
rnd = random.Random(7)

# ---------- plan of the city ----------
# Chasms are network boundaries. Each has one crossing, so where a thing stands says what it can reach.
CHASMS = {"edge":(-420,420,9,29.5),"west":(-22.6,-14.8,96,186),"egress":(73.6,81.6,130,218),"cells":(73.6,166,129.4,135.6),"servers":(163,177,118,226)}
STREETS = [(-9,9,6,44),(-30,36,37.4,60),(34,88,43,55),(100,164,16,97),(99.5,112.5,90,142),(80,162,136,212),(36,84,163,185),
           (-122,12,140,160),(-13,45,89,147),(-124,-94,112,188),(-24,12,84,142),(76,104,76,98),(-44,92,200,250),(162,240,118,226)]+list(CHASMS.values())
HEROES = {"edge":(-22,22,-6,6),"rampart":(-300,260,29.5,36.4),"planner":(-23,23,60,84),"plan":(22,31,40,47),"tower":(23,37,68,82),"tasks":(40,84,55,74),"scheduler":(86,102,34,66),
          "temporal":(106,150,28,72),"run":(113,157,97,127),"router":(80,99,98,120),"link":(99,113,98,120),"egress":(62,72,157,191),"gateway":(6,36,160,192),
          "config":(-43,-24.5,67,85),"document":(-50,-25,39,64),"watch":(-46,-22,28,37),"health":(-14,4,117,136),"chat":(-93,-45,42,93),"main":(-156,-122,108,192),"checks":(-50,-42,136,164),"review":(-80,-70,134,166)}
ANCHOR = {"planner":(-20,60),"tasks":(62,80),"scheduler":(94,30),"supervisor":(34,90),"run_service":(150,110),"edge":(20,40),"events":(52,118),
          "chatroom":(-70,40),"config":(-40,90),"costs":(-60,100),"trackers":(-40,40),"code_hosts":(-10,196),"health":(66,40),"stop_steps":(56,96),
          "outbound":(60,150),"core":(40,40)}

# ---------- materials ----------
def stone(name, a, b, block=(2.2, .95), mortar=.03, rough=.82, bump=.55, tint=.35):
    m, n = material(name)
    if not n: return m
    g = n("ShaderNodeNewGeometry"); p = n("ShaderNodeSeparateXYZ", Vector=g.outputs["Position"]); nn = n("ShaderNodeSeparateXYZ", Vector=g.outputs["True Normal"])
    ax = n("ShaderNodeMath", {"operation":"ABSOLUTE"}, i0=nn.outputs[0]).outputs[0]; az = n("ShaderNodeMath", {"operation":"ABSOLUTE"}, i0=nn.outputs[2]).outputs[0]
    fx = n("ShaderNodeMath", {"operation":"GREATER_THAN"}, i0=ax, i1=.6).outputs[0]; fz = n("ShaderNodeMath", {"operation":"GREATER_THAN"}, i0=az, i1=.6).outputs[0]
    u = n("ShaderNodeMix", Factor=fx, i2=p.outputs[0], i3=p.outputs[1]).outputs[0]; v = n("ShaderNodeMix", Factor=fz, i2=p.outputs[2], i3=p.outputs[1]).outputs[0]
    uv = n("ShaderNodeCombineXYZ", X=u, Y=v).outputs[0]
    br = n("ShaderNodeTexBrick", {"offset":.5}, Vector=uv, Color1=(1,1,1,1), Color2=(.45,.45,.45,1), Mortar=(0,0,0,1), Scale=1.0, Mortar_Size=mortar, Mortar_Smooth=.35, Bias=0.0, Brick_Width=block[0], Row_Height=block[1])
    big = n("ShaderNodeTexNoise", Vector=g.outputs["Position"], Scale=.35, Detail=6.0, Roughness=.62).outputs[0]
    fine = n("ShaderNodeTexNoise", Vector=g.outputs["Position"], Scale=5.5, Detail=8.0, Roughness=.7).outputs[0]
    oi = n("ShaderNodeObjectInfo").outputs["Random"]
    t = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=br.outputs["Color"], i1=.42, i2=n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=big, i1=.62, i2=-.12).outputs[0]).outputs[0]
    col = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=t, i6=a, i7=b).outputs[2]
    dark = n("ShaderNodeMix", {"data_type":"RGBA","blend_type":"MULTIPLY"}, Factor=1.0, i6=col, i7=n("ShaderNodeValToRGB", Fac=br.outputs["Fac"]).outputs[0]).outputs[2]
    r = n.t.nodes[-1] if False else [x for x in n.t.nodes if x.type == "VALTORGB"][-1].color_ramp; r.elements[0].color = (1,1,1,1); r.elements[1].color = (.18,.16,.15,1)
    h = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=br.outputs["Fac"], i1=-1.0, i2=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=fine, i1=.55).outputs[0]).outputs[0]
    bp = n("ShaderNodeBump", Strength=bump, Distance=.09, Height=h).outputs[0]
    b_ = n("ShaderNodeBsdfPrincipled", Base_Color=dark, Roughness=rough, Normal=bp)
    n("ShaderNodeOutputMaterial", Surface=b_.outputs[0]); return m

def slab_mat():
    from muxxy_film.sets.ruin import sea_stone
    return sea_stone("Carved stone", srgb("#4d493d"), srgb("#b5ab90"), "plain", weed=.34, pale=.22, bump=.7)
def gilt():
    """Inlay that was gold once. Most of it has gone green, and it still catches the light."""
    m, n = material("Gold leaf")
    if n:
        p = n("ShaderNodeNewGeometry").outputs["Position"]; f = n("ShaderNodeTexNoise", Vector=p, Scale=2.4, Detail=8.0, Roughness=.72).outputs[0]; t = n("ShaderNodeMapRange", Value=f, From_Min=.55, From_Max=.70).outputs[0]
        c = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=t, i6=(.46,.21,.05,1), i7=(.018,.06,.048,1)).outputs[2]; me = n("ShaderNodeMapRange", Value=t, To_Min=.85, To_Max=.05).outputs[0]; ro = n("ShaderNodeMapRange", Value=t, To_Min=.40, To_Max=.85).outputs[0]
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=c, Metallic=me, Roughness=ro, Normal=n("ShaderNodeBump", Strength=.5, Distance=.05, Height=f).outputs[0]).outputs[0])
    return m
def block_face(): from muxxy_film.sets.ruin import sea_stone; return sea_stone("Block face", srgb("#3a3b33"), srgb("#8f8a76"), "plain", weed=.38, pale=.3)
def cut_mat():
    m, n = material("Carving, plain")
    if n: n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=(.012,.010,.009,1), Roughness=.9).outputs[0])
    return m
def copper():
    m, n = material("Copper pipe")
    if n:
        g = n("ShaderNodeNewGeometry").outputs["Position"]; f = n("ShaderNodeTexNoise", Vector=g, Scale=1.6, Detail=7.0, Roughness=.7).outputs[0]
        c = n("ShaderNodeValToRGB", Fac=f); r = c.color_ramp; r.elements[0].position=.40; r.elements[0].color=(.55,.20,.09,1); r.elements[1].position=.66; r.elements[1].color=(.07,.13,.11,1)
        q = n("ShaderNodeMapRange", Value=f, From_Min=.4, From_Max=.66, To_Min=.28, To_Max=.75).outputs[0]
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=c.outputs[0], Metallic=.92, Roughness=q).outputs[0])
    return m
def brass():
    m, n = material("Brass fitting")
    if n: n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=(.62,.36,.10,1), Metallic=1.0, Roughness=.33).outputs[0])
    return m
def box_sand():
    """Pale sand, golden enough to stay warm in green water."""
    m, n = material("Sandbox sand")
    if n:
        p = n("ShaderNodeNewGeometry").outputs["Position"]; f = n("ShaderNodeTexNoise", Vector=p, Scale=26.0, Detail=5.0, Roughness=.7).outputs[0]; q = n("ShaderNodeTexNoise", Vector=p, Scale=.7, Detail=4.0).outputs[0]
        c = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=q, i6=srgb("#b9822f"), i7=srgb("#f2bf62")).outputs[2]; b = n("ShaderNodeBump", Strength=.5, Distance=.05, Height=f)
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", **{"Base Color":c, "Roughness":.95, "Normal":b.outputs[0]}).outputs[0])
    return m
def pane():
    """Thin glass: clear from the front, bright at a low angle. It does not bend light, so what is inside stays sharp."""
    m, n = material("Sandbox glass")
    if n:
        k = n("ShaderNodeFresnel", IOR=1.32).outputs[0]; t = n("ShaderNodeBsdfTransparent", Color=(.92,.985,.97,1)); g = n("ShaderNodeBsdfGlossy", Color=(.7,1,.96,1), Roughness=.08)
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeMixShader", i0=k, i1=t.outputs[0], i2=g.outputs[0]).outputs[0])
    return m
def flow(name, color, base=.6, peak=9, speed=7.0, gap=16.0):
    """Light that runs along a pipe. 'len' is metres along the pipe, so the pulses move with the frame number."""
    m, n = material(name)
    if n:
        a = n("ShaderNodeAttribute", {"attribute_name":"len"}).outputs["Fac"]
        tv = n("ShaderNodeValue"); d = tv.outputs[0].driver_add("default_value"); d.driver.expression = f"frame/24*{speed/gap}"
        x = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=a, i1=1/gap, i2=0.0).outputs[0]
        fr = n("ShaderNodeMath", {"operation":"FRACT"}, i0=n("ShaderNodeMath", {"operation":"SUBTRACT"}, i0=x, i1=tv.outputs[0]).outputs[0]).outputs[0]
        pw = n("ShaderNodeMath", {"operation":"POWER"}, i0=fr, i1=5.0).outputs[0]
        st = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=pw, i1=float(peak), i2=float(base)).outputs[0]
        lv = n("ShaderNodeValue", {"name":"Level"}); lv.outputs[0].default_value = 1.0; st = n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=st, i1=lv.outputs[0]).outputs[0]
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeEmission", Color=color, Strength=st).outputs[0])
    return m
def paving():
    m, n = material("Wet paving")
    if n:
        g = n("ShaderNodeNewGeometry").outputs["Position"]
        br = n("ShaderNodeTexBrick", {"offset":.37}, Vector=g, Color1=(.055,.05,.047,1), Color2=(.02,.019,.02,1), Mortar=(.004,.004,.004,1), Scale=1.0, Mortar_Size=.035, Mortar_Smooth=.3, Brick_Width=1.7, Row_Height=1.1)
        pud = n("ShaderNodeTexNoise", Vector=g, Scale=.16, Detail=4.0, Roughness=.55).outputs[0]; fine = n("ShaderNodeTexNoise", Vector=g, Scale=4.0, Detail=7.0).outputs[0]
        ro = n("ShaderNodeMapRange", Value=pud, From_Min=.44, From_Max=.60, To_Min=.05, To_Max=.62).outputs[0]
        h = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=br.outputs["Fac"], i1=-1.0, i2=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=fine, i1=.35).outputs[0]).outputs[0]
        bs = n("ShaderNodeMapRange", Value=pud, From_Min=.44, From_Max=.60, To_Min=.05, To_Max=.5).outputs[0]
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=br.outputs["Color"], Roughness=ro, Normal=n("ShaderNodeBump", Strength=bs, Distance=.05, Height=h).outputs[0]).outputs[0])
    return m
def water():
    m, n = material("Cistern water")
    if n:
        g = n("ShaderNodeNewGeometry").outputs["Position"]; f = n("ShaderNodeTexNoise", {"noise_dimensions":"4D"}, Vector=g, Scale=.55, Detail=3.0)
        d = f.inputs["W"].driver_add("default_value"); d.driver.expression = "frame/90"
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=(.002,.004,.006,1), Roughness=.03, Normal=n("ShaderNodeBump", Strength=.22, Distance=.25, Height=f.outputs[0]).outputs[0]).outputs[0])
    return m

# ---------- carving ----------
FACE = {"S":((1,0,0),(0,0,1)),"N":((-1,0,0),(0,0,1)),"E":((0,1,0),(0,0,1)),"W":((0,-1,0),(0,0,1)),"UP":((1,0,0),(0,1,0))}
def frame(center, face):
    r, u = (Vector(v) for v in FACE[face]) if isinstance(face, str) else face
    M = Matrix((r, u, r.cross(u))).transposed().to_4x4(); M.translation = Vector(center); return M
FONT = None
def shop():
    w = bpy.data.scenes.get("Workshop") or bpy.data.scenes.new("Workshop"); return w
def baked(o):
    w = shop(); vl = w.view_layers[0]; vl.update(); return bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph))
def text_mesh(text, size, z0, z1, res=3):
    global FONT
    FONT = FONT or bpy.data.fonts.load(f"{ROOT}/assets/fonts/Cinzel-Bold.ttf")
    cu = bpy.data.curves.new("t", "FONT"); cu.body = text; cu.font = FONT; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.extrude = (z1 - z0) / 2; cu.resolution_u = res; cu.space_character = 1.06
    o = bpy.data.objects.new("t", cu); shop().collection.objects.link(o)
    me = baked(o); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bm.normal_update(); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Translation((0, 0, (z0 + z1) / 2))); return me

def carve(name, lines, w, h, center, face, c, depth=.3, thick=.6, gold=True, res=3, border=True, fit=True, M=None):
    """A stone slab with the words cut into it. lines: (text, letter size, x, y) on the slab."""
    V, F = box_data(-w/2, w/2, -h/2, h/2, -thick, 0); sc = shop().collection; o = mesh(name, V, F, sc)
    tmp = []
    for text, size, u, v in lines:
        me = text_mesh(text, size, -depth, .1, res)
        wide = max((x.co.x for x in me.vertices), default=1) - min((x.co.x for x in me.vertices), default=0)
        if fit and wide > w * .90: me.transform(Matrix.Diagonal((w * .90 / wide,) * 2 + (1, 1)))
        me.transform(Matrix.Translation((u, v, 0))); t = bpy.data.objects.new("cut", me); sc.objects.link(t); tmp.append(t)
        m = o.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.solver = "MANIFOLD"; m.object = t
    me = baked(o)
    old = o.data; o.modifiers.clear(); sc.objects.unlink(o); c.objects.link(o); o.data = me; bpy.data.meshes.remove(old)
    for t in tmp: d = t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(d)
    me.materials.clear(); me.materials.append(slab_mat() if gold else block_face()); me.materials.append(gilt() if gold else cut_mat())
    if len(me.polygons) < 12 and lines: print("CARVE FAILED", name)
    for p in me.polygons:
        ct = p.center
        if -thick + .01 < ct.z < -.004 and abs(ct.x) < w/2 - .01 and abs(ct.y) < h/2 - .01: p.material_index = 1
    o.matrix_world = (M or Matrix.Identity(4)) @ frame(center, face)
    if border:
        b = .28 if gold else .12; e = .22 if gold else .08
        f = boxes(name + " border", [(-w/2-b, w/2+b, h/2, h/2+b, -thick, e), (-w/2-b, w/2+b, -h/2-b, -h/2, -thick, e), (-w/2-b, -w/2, -h/2, h/2, -thick, e), (w/2, w/2+b, -h/2, h/2, -thick, e)], c, [lime()], bevel=.05)
        f.matrix_world = o.matrix_world
    return o

def wrap_text(name, text, size, r, z, a0, c, pitch=0, height=.14, mat=None):
    """Raised letters on a round column. pitch is the climb per radian, so a long text winds up the column."""
    me = text_mesh(text, size, -.08, height, 2); x0 = min(v.co.x for v in me.vertices)
    bm = bmesh.new(); bm.from_mesh(me)
    for v in bm.verts:
        a = a0 + (v.co.x - x0) / r; rr = r + v.co.z
        v.co = Vector((math.cos(a) * rr, math.sin(a) * rr, z + v.co.y + pitch * (a - a0)))
    bm.to_mesh(me); bm.free(); return obj(name, me, c, [mat or gilt()])

def relief(name, paths, M, c, r=.22, glow=None, mat=None):
    """Raised strokes on a wall, half sunk into it, with an optional thread of light."""
    from muxxy_film.characters.octopus import tube
    for kind, rad, lift, mt in [("stone", r, .02, mat or slab_mat())] + ([("light", r * .34, r * .86, glow)] if glow else []):
        V, F, L = [], [], []
        for p in paths:
            pts = [Vector((x, y, lift)) for x, y in p]; v, f = tube_xy(pts, rad); b = len(V); V += v; F += [tuple(i + b for i in q) for q in f]
            s = 0; acc = [0]
            for a, d in zip(pts, pts[1:]): s += (d - a).length; acc.append(s)
            for k in acc: L += [k] * 10
        o = mesh(f"{name} {kind}", V, F, c, [mt], smooth=True); o.matrix_world = M; set_len(o, L)
def set_len(o, L):
    if len(L) == len(o.data.vertices): o.data.attributes.new("len", "FLOAT", "POINT").data.foreach_set("value", L)
def tube_xy(pts, r, seg=10):
    V, F = [], []
    for i, p in enumerate(pts):
        d = (pts[min(i+1, len(pts)-1)] - pts[max(i-1, 0)]).normalized(); up = Vector((0,0,1)) if abs(d.z) < .9 else Vector((1,0,0))
        s = d.cross(up).normalized(); t = s.cross(d)
        rr = r[i] if isinstance(r, list) else r
        V += [p + (s * math.cos(2*math.pi*j/seg) + t * math.sin(2*math.pi*j/seg)) * rr for j in range(seg)]
    for i in range(len(pts)-1): F += [(i*seg+j, i*seg+(j+1)%seg, (i+1)*seg+(j+1)%seg, (i+1)*seg+j) for j in range(seg)]
    F += [tuple(reversed(range(seg))), tuple((len(pts)-1)*seg+j for j in range(seg))]
    return V, F
def arc(cx, cy, r, a0, a1, n=24): return [(cx + r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy + r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]

# ---------- plumbing ----------
class Pipes:
    def __init__(s, name, glow): s.name, s.glow = name, glow; s.V, s.F, s.M, s.L = [], [], [], []
    def _tube(s, pts, r, mi, l0, seg):
        v, f = tube_xy(pts, r, seg); b = len(s.V); s.V += v; s.F += [tuple(i+b for i in q) for q in f]; s.M += [mi]*len(f); a = l0
        for i, p in enumerate(pts):
            if i: a += (p - pts[i-1]).length
            s.L += [a]*seg
    def run(s, pts, r=.35, windows=True, sleeve=4.2, window=1.7, seg=12):
        """An orthogonal pipe: copper sleeves, brass flanges, and glass lengths where the light shows."""
        pts = [Vector(p) for p in pts]; q = [pts[0]]
        for a, b, c in zip(pts, pts[1:], pts[2:]):   # round the elbows
            k = min(r*3.2, (a-b).length*.45, (c-b).length*.45); p0 = b+(a-b).normalized()*k; p1 = b+(c-b).normalized()*k
            q += [p0.lerp(b, t).lerp(b.lerp(p1, t), t) for t in [i/6 for i in range(7)]]
        q.append(pts[-1]); acc = [0]
        for a, b in zip(q, q[1:]): acc.append(acc[-1]+(b-a).length)
        def at(x):
            for i in range(len(q)-1):
                if x <= acc[i+1] or i == len(q)-2: return q[i].lerp(q[i+1], (x-acc[i])/max(1e-6, acc[i+1]-acc[i]))
        def sub(x0, x1): return [at(x0)] + [q[i] for i in range(len(q)) if x0+.01 < acc[i] < x1-.01] + [at(x1)]
        T = acc[-1]
        if windows: s._tube(sub(0, T), r*.74, 2, 0, seg)
        x = 0
        while x < T:
            e = min(T, x + (sleeve if windows else 8.0)); 
            if e - x > .05:
                s._tube(sub(x, e), r, 0, x, seg)
                for y in (x, e):
                    y0, y1 = max(0, y-r*.32), min(T, y+r*.32)
                    if y1-y0 > .02: s._tube([at(y0), at(y1)], r*1.42, 1, y0, seg)
            x = e + (window if windows else 0)
    def build(s, c):
        if not s.V: return
        o = mesh(s.name, s.V, s.F, c, [copper(), brass(), s.glow], smooth=True); o.data.polygons.foreach_set("material_index", s.M[:len(o.data.polygons)]); set_len(o, s.L); return o

# ---------- building masses ----------
def lime(): from muxxy_film.sets.ruin import sea_stone; return sea_stone("Limestone", srgb("#4a493e"), srgb("#a79f87"), "ashlar", weed=.5)
def basalt(): from muxxy_film.sets.ruin import sea_stone; return sea_stone("Basalt", srgb("#1b1f1d"), srgb("#585c50"), "ashlar", block=(2.1,1.0), weed=.6)
def green(): from muxxy_film.sets.ruin import sea_stone; return sea_stone("Greenstone", srgb("#17241f"), srgb("#5b7465"), "cyclopean", block=(3.2,2.1), weed=.42)
def sand_stone(): from muxxy_film.sets.ruin import sea_stone; return sea_stone("Sandstone", srgb("#4f4231"), srgb("#b39c74"), "strata", block=(3,1.7), weed=.4)
def giant(): from muxxy_film.sets.ruin import sea_stone; return sea_stone("Giant blocks", srgb("#3d3d36"), srgb("#96917f"), "cyclopean", block=(4.4,2.8), weed=.5)
def pale(): from muxxy_film.sets.ruin import sea_stone; return sea_stone("Bleached stone", srgb("#6a675a"), srgb("#cdc5ab"), "ashlar", block=(3.4,1.6), weed=.3, pale=.45)
STONES = dict(lime=lime, basalt=basalt, green=green, sand=sand_stone, giant=giant, pale=pale)
def mass(name, x0, x1, y0, y1, h, c, steps=2, butt=0, m=None, **k):
    """A landmark: battered, stepped courses with a cornice at each step."""
    b = []; z = -2
    for i in range(steps):
        q = i*1.3; z1 = h*(i+1)/steps if i < steps-1 else h; b.append((x0+q, x1-q, y0+q, y1-q, z, z1)); b.append((x0+q-.5, x1-q+.5, y0+q-.5, y1-q+.5, z1-1.2, z1-.1)); z = z1
    b.append((x0-.7, x1+.7, y0-.7, y1+.7, -2, 1.5)); return aged(name, b, c, m, **k)
def aged(name, bs, c, m=None, vox=None, **k):
    from muxxy_film.sets.ruin import ruin
    d = [max(b[2*i+1] for b in bs)-min(b[2*i] for b in bs) for i in range(3)]; v = vox or max(.16, min(.42, (d[0]*d[1]*d[2]/3.2e6)**(1/3), max(d)/70)); k.setdefault("seed", sum(map(ord, name)) % 37)
    if max(d) < 14: k.setdefault("jut", .1); k.setdefault("bite", .45); k.setdefault("erode", .13)
    return ruin(name, bs, c, [m or lime()], vox=v, **k)
