"""The guide: Muxxy's octopus as a rigged 3D character. Pointed mantle, heavy brow, cyan eyes and eight arms, after the logo.
Build with make(); pose or animate with pose(rig, t, ...). The face looks down local -Y and the mantle tip points up local +Z."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Quaternion, noise
from muxxy_film.core.common import *

ARMS, BONES, LEN, PITCH = 8, 14, 5.3, math.radians(-20); WEB = 2.9          # how far out the skin between the arms reaches
SWIM_W = [(1 - i / BONES) ** 2.2 for i in range(BONES)]; SWIM_W = [w / sum(SWIM_W) for w in SWIM_W]
def arm_dir(k):
    a = math.radians(22.5 + 45 * k)
    return Vector((math.cos(a) * math.cos(PITCH), math.sin(a) * math.cos(PITCH), math.sin(PITCH)))
def arm_org(k):
    a = math.radians(22.5 + 45 * k); return Vector((math.cos(a) * .32, math.sin(a) * .30, -.18))
def arm_rad(u): return .40 * (1 - u) ** 1.15 + .022

# z, half width, half depth, squareness (2 is round, below 2 comes to a point at the sides)
KEYS = [(-.55,.30,.30,2.0),(-.30,.62,.60,2.0),(0,.74,.70,2.1),(.30,.76,.70,2.1),(.58,.70,.64,2.0),(.80,.80,.62,1.7),
        (1.02,1.02,.60,1.25),(1.18,1.04,.58,1.2),(1.45,.78,.50,1.3),(1.80,.44,.34,1.5),(2.12,.17,.15,1.8),(2.30,.02,.02,2.0)]
def section(z):
    for a, b in zip(KEYS, KEYS[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0]); t2 = t * t * (3 - 2 * t) * .6 + t * .4
            return [a[i] + (b[i] - a[i]) * t2 for i in (1, 2, 3)]
    return KEYS[-1][1:]

def tube(path, radii, seg=20, squash=1.0):
    V, F = [], []
    up = Vector((0, 0, 1))
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        sx = d.cross(up).normalized() if abs(d.dot(up)) < .98 else Vector((1, 0, 0)); sy = sx.cross(d)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            V.append(p + sx * math.cos(a) * radii[i] + sy * math.sin(a) * radii[i] * squash)
    n = len(path)
    for i in range(n - 1):
        for j in range(seg):
            F.append((i*seg+j, i*seg+(j+1)%seg, (i+1)*seg+(j+1)%seg, (i+1)*seg+j))
    F.append(tuple(reversed(range(seg)))); F.append(tuple((n-1)*seg+j for j in range(seg)))
    return V, F

def skin():
    """Skin that only shows the light that falls on it. No glow and no lights of its own."""
    m, n = material("Octopus skin")
    if not n: return m
    co = n("ShaderNodeTexCoord").outputs["Object"]
    big = n("ShaderNodeTexNoise", Vector=co, Scale=2.0, Detail=7.0, Roughness=.66).outputs[0]; spots = n("ShaderNodeTexVoronoi", Vector=co, Scale=9.0).outputs[0]
    fine = n("ShaderNodeTexVoronoi", Vector=co, Scale=30.0).outputs[0]; warts = n("ShaderNodeTexNoise", Vector=co, Scale=7.0, Detail=5.0, Roughness=.7).outputs[0]
    ramp = n("ShaderNodeValToRGB", Fac=big); r = ramp.color_ramp
    r.elements[0].position = .33; r.elements[0].color = srgb("#2b0f55"); r.elements[1].position = .70; r.elements[1].color = srgb("#8a4fd0"); e = r.elements.new(.52); e.color = srgb("#5a22a6")
    dk = n("ShaderNodeMapRange", Value=spots, From_Min=.10, From_Max=.34, To_Min=.45, To_Max=1.0).outputs[0]
    z = n("ShaderNodeSeparateXYZ", Vector=n("ShaderNodeNewGeometry").outputs["Normal"]).outputs[2]
    col = n("ShaderNodeMix", {"data_type":"RGBA","blend_type":"MULTIPLY"}, Factor=1.0, i6=ramp.outputs[0], i7=n("ShaderNodeCombineColor", i0=dk, i1=dk, i2=dk).outputs[0]).outputs[2]
    pale = n("ShaderNodeValue"); pale.name = "Blanch"; pale.outputs[0].default_value = 0.0          # a startled octopus goes pale
    col = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=pale.outputs[0], i6=col, i7=n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=dk, i6=srgb("#8f7fb0"), i7=srgb("#e9e0f2")).outputs[2]).outputs[2]
    h = n("ShaderNodeMath", {"operation": "MULTIPLY_ADD"}, i0=warts, i1=1.4, i2=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=fine, i1=.5).outputs[0]).outputs[0]
    b = n("ShaderNodeBsdfPrincipled", Base_Color=col, Roughness=.42, IOR=1.2, Normal=n("ShaderNodeBump", Strength=.55, Distance=.05, Height=h).outputs[0])
    b.inputs["Subsurface Weight"].default_value = .22; b.inputs["Subsurface Radius"].default_value = (.35, .12, .45); b.inputs["Subsurface Scale"].default_value = .22
    n("ShaderNodeOutputMaterial", Surface=b.outputs[0]); return m

def sucker_mat():
    m, n = material("Octopus suckers")
    if n: n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=srgb("#bfa3d6"), Roughness=.5, IOR=1.2).outputs[0])
    return m

def arm_weights(co):
    """Nearest arm, distance along it, and how much of the vertex the head keeps."""
    (d1, best), (d2, second) = sorted((((co - arm_org(k)) - arm_dir(k) * max(0, (co - arm_org(k)).dot(arm_dir(k)))).length, k) for k in range(ARMS))[:2]
    y = min(1, (d2 - d1) / max(1e-6, d2 + d1) / .60); other = .5 * (1 - y * y * (3 - 2 * y))          # the skin between two arms follows both
    s = (co - arm_org(best)).dot(arm_dir(best)); L = LEN / BONES
    t = max(0, min(1, (s - .10) / .75)); arm = t * t * (3 - 2 * t)
    if co.z > .15: arm *= max(0, 1 - (co.z - .15) / .25)
    x = max(0, min(BONES - 1, s / L - .5)); i = int(x); f = x - i
    w = [(f"arm{n}.{i:02d}", arm * (1 - f) * g) for n, g in ((best, 1 - other), (second, other))]
    if i + 1 < BONES: w += [(f"arm{n}.{i+1:02d}", arm * f * g) for n, g in ((best, 1 - other), (second, other))]
    return [("head", 1 - arm)] + w

def bind(o, rig, rigid=None):
    g = {}
    for v in o.data.vertices:
        for name, w in ([(rigid, 1)] if rigid else arm_weights(v.co)):
            if w > .001: g.setdefault(name, []).append((v.index, w))
    for name, vs in g.items():
        vg = o.vertex_groups.new(name=name)
        for i, w in vs: vg.add([i], w, "REPLACE")
    o.parent = rig; m = o.modifiers.new("Rig", "ARMATURE"); m.object = rig

def make(name="Octopus", c=None):
    c = c or coll(name)
    # body: mantle loft + brows + arms, joined into one skin by a voxel remesh
    V, F, seg, lev = [], [], 72, 90
    z0, z1 = KEYS[0][0], KEYS[-1][0]
    for i in range(lev + 1):
        z = z0 + (z1 - z0) * i / lev; rx, ry, p = section(z)
        for j in range(seg):
            a = 2 * math.pi * j / seg; ca, sa = math.cos(a), math.sin(a)
            x = math.copysign(abs(ca) ** (2 / p), ca) * rx; y = math.copysign(abs(sa) ** (2 / p), sa) * ry
            if sa < 0:  # a raised plate down the front, as in the logo
                y *= 1 + .10 * math.exp(-(x / .20) ** 2) * max(0, min(1, (z - .5) / .4))
            V.append(Vector((x, y - .10 * max(0, z - .6), z)))
    for i in range(lev):
        for j in range(seg): F.append((i*seg+j, i*seg+(j+1)%seg, (i+1)*seg+(j+1)%seg, (i+1)*seg+j))
    F.append(tuple(reversed(range(seg)))); F.append(tuple(lev*seg+j for j in range(seg)))
    def add(v, f):
        b = len(V); V.extend(v); F.extend(tuple(i + b for i in q) for q in f)
    for s in (-1, 1):  # heavy brow, low at the middle and high outside
        pts = [Vector((s * x, y, z)) for x, y, z in ((.02,-.74,.22),(.18,-.80,.31),(.38,-.76,.46),(.58,-.62,.60),(.78,-.36,.72),(.90,-.12,.80))]
        path = [pts[i].lerp(pts[i+1], t / 6) for i in range(5) for t in range(6)] + [pts[-1]]
        add(*tube(path, [.05 + .115 * math.sin(math.pi * min(1, (i + 3) / 34)) for i in range(len(path))], 14, 1.0))
        pts = [Vector((s * x, y, z)) for x, y, z in ((.12,-.72,-.06),(.34,-.74,.02),(.56,-.60,.16),(.70,-.40,.30))]  # cheek under the eye
        path = [pts[i].lerp(pts[i+1], t / 6) for i in range(3) for t in range(6)] + [pts[-1]]
        add(*tube(path, [.045 + .06 * math.sin(math.pi * i / 18) for i in range(len(path))], 12))
    for k in range(ARMS):
        o, d = arm_org(k), arm_dir(k); n = 60
        add(*tube([o + d * LEN * i / n for i in range(n + 1)], [arm_rad(i / n) for i in range(n + 1)], 22, .92))
    for k in range(ARMS):          # skin stretched between each arm and the next, with a hollow edge
        nu, nv = 12, 14; v, f = [], []; A0, D0 = arm_org(k), math.radians(22.5+45*k)
        for top in (1, -1):
            for i in range(nu+1):
                s = i/nu; a = D0+math.radians(45)*s; d = Vector((math.cos(a)*math.cos(PITCH), math.sin(a)*math.cos(PITCH), math.sin(PITCH))); o = A0.lerp(arm_org((k+1) % ARMS), s); edge = WEB*(1-.36*(4*s*(1-s))**.7)
                for j in range(nv+1): r = j/nv; v.append(o+d*edge*r+Vector((0, 0, top*(.060-.018*r)-.03)))
        w = nv+1; b = (nu+1)*w; q = lambda i, j, t: t*b+i*w+j
        for i in range(nu):
            for j in range(nv): f.append((q(i,j,0), q(i+1,j,0), q(i+1,j+1,0), q(i,j+1,0))); f.append((q(i,j,1), q(i,j+1,1), q(i+1,j+1,1), q(i+1,j,1)))
            f.append((q(i,nv,0), q(i+1,nv,0), q(i+1,nv,1), q(i,nv,1))); f.append((q(i,0,0), q(i,0,1), q(i+1,0,1), q(i+1,0,0)))
        for j in range(nv): f.append((q(0,j,0), q(0,j+1,0), q(0,j+1,1), q(0,j,1))); f.append((q(nu,j,0), q(nu,j,1), q(nu,j+1,1), q(nu,j+1,0)))
        add(v, f)
    body = mesh(name + " body", V, F, c, [skin()])
    m = body.modifiers.new("Remesh", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .034; m.use_smooth_shade = True
    m = body.modifiers.new("Smooth", "SMOOTH"); m.factor = .5; m.iterations = 5
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(body.evaluated_get(dg)); body.modifiers.clear(); body.data = me; me.shade_smooth()
    # suckers in two rows on the underside
    SV, SF = [], []
    prof = [(1.0, -.10), (1.08, .25), (.86, .48), (.55, .30), (.30, .02)]
    for k in range(ARMS):
        o, d = arm_org(k), arm_dir(k); side = d.cross(Vector((0, 0, 1))).normalized(); down = d.cross(side).normalized()
        if down.z > 0: down = -down
        s = .75; row = 0
        while s < LEN * .965:
            r = arm_rad(s / LEN); sz = r * .40
            nrm = (down * .86 + side * (.5 if row else -.5)).normalized(); cen = o + d * s + nrm * r * .88
            t1 = d; t2 = nrm.cross(t1).normalized(); b = len(SV)
            for pr, ph in prof:
                for j in range(12):
                    a = 2 * math.pi * j / 12; SV.append(cen + (t1 * math.cos(a) + t2 * math.sin(a)) * sz * pr + nrm * sz * ph)
            for i in range(len(prof) - 1):
                for j in range(12): SF.append((b+i*12+j, b+i*12+(j+1)%12, b+(i+1)*12+(j+1)%12, b+(i+1)*12+j))
            SF.append(tuple(b + 48 + j for j in range(12)))
            s += max(.05, sz * 1.25); row ^= 1
    suck = mesh(name + " suckers", SV, SF, c, [sucker_mat()], smooth=True)
    # eyes: slanted almonds set under the brow
    eye_m = emission_mat("Octopus eye", CYAN, 3.2); dark, n = material("Octopus socket")
    if n: n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=INK, Roughness=.2).outputs[0])
    eyes = []
    for s in (-1, 1):
        for kind, mat, sc, off in (("socket", dark, (.27, .10, .135), 0), ("eye", eye_m, (.205, .09, .062), -.045)):
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1)
            for v in bm.verts: v.co.z *= (1 - .55 * v.co.x * s * -1) if kind == "eye" else 1
            me = bpy.data.meshes.new(kind); bm.to_mesh(me); bm.free(); me.shade_smooth()
            e = obj(f"{name} {kind}{s}", me, c, [mat])
            M = Matrix.Translation((s * .37, -.655 + off, .235)) @ Matrix.Rotation(s * math.radians(24), 4, "Z") @ Matrix.Rotation(-s * math.radians(27), 4, "Y") @ Matrix.Diagonal((*sc, 1))
            me.transform(M); eyes.append(e)
    # rig
    arm = bpy.data.armatures.new(name + " rig"); rig = bpy.data.objects.new(name, arm); c.objects.link(rig)
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
    root = arm.edit_bones.new("head"); root.head = (0, 0, -.2); root.tail = (0, 0, 1.0)
    for k in range(ARMS):
        prev = root; o, d = arm_org(k), arm_dir(k)
        for i in range(BONES):
            b = arm.edit_bones.new(f"arm{k}.{i:02d}"); b.head = o + d * LEN * i / BONES; b.tail = o + d * LEN * (i + 1) / BONES
            b.parent = prev; b.use_connect = i > 0; b.align_roll(Vector((0, 0, 1))); prev = b   # local Z is up, so X bends up and down
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in rig.pose.bones: b.rotation_mode = "QUATERNION"
    arm.display_type = "STICK"; rig.show_in_front = True
    bind(body, rig); bind(suck, rig)
    for e in eyes: bind(e, rig, "head")
    return rig

# ---------- movement: a soft body in moving water. Nothing here repeats on a fixed beat ----------
def drift(t, a=0.0, b=0.0):
    """Slow wandering between about -1 and 1 that never repeats. a and b pick a separate wander."""
    return 1.7*noise.noise(Vector((t+a*17.13, a*3.71+.37, b*5.13+.61)))
def _h(k, s=0): r = math.sin(k*127.1+s*311.7)*43758.5453; return r-math.floor(r)
ease_ = lambda x: .5-.5*math.cos(math.pi*max(0.0, min(1.0, x)))
# Timing follows a live octopus tracked in 3D (Kazakidi, Zabulis and Tsakiris, ICRA 2015): arms open slowly to nearly square with the body in .66 s, close to nearly
# straight behind it in .44 s, base first and tip last, all eight almost together, and the animal surges as they close and then glides. Slowed here because this one is far larger.
STROKE, OPEN, SHUT = 5.3, 2.3, 1.25          # seconds between strokes on average, then how long the arms take to open and to close
def stroke(k):
    """When stroke k begins and how wide it opens. The gaps between strokes vary, and so does the effort."""
    return (k+.30*_h(k))*STROKE, .60+.40*_h(k, 1)
def beat(t):
    """0 is open, 1 is shut. The arms are shut most of the time, gliding. Also how hard it is jetting."""
    w = jet = 0.0; k0 = math.floor(t/STROKE)
    for k in (k0-1, k0):
        T, a = stroke(k); p = t-T; w = max(w, a*(ease_(p/OPEN) if p < OPEN else 1-ease_((p-OPEN)/SHUT))); jet = max(jet, a*math.sin(math.pi*max(0, min(1, (p-OPEN)/(SHUT*1.2)))))
    return 1-w, jet
def surge(t):
    """How far the last stroke has carried the body ahead of an even pace: a push as the arms close, then a long glide back. 0 to 1."""
    d = 0.0; k0 = math.floor(t/STROKE)
    for k in (k0-2, k0-1, k0): T, a = stroke(k); p = t-T-OPEN*.92; d += a*ease_(p/(SHUT*1.35))*(1-ease_((p-SHUT*1.2)/4.4)) if p > 0 else 0
    return d
def pose(rig, t=0.0, mode="hover", point_at=None, point_arms=(), spread=1.0, wave=1.0, seed=0, calm=0.0, flow=None, flare=0.0, dash=0.0):
    """t is seconds. swim: mantle first, arms trailing, with a stroke now and then. hover: no strokes at all. It hangs in the water and breathes, and the water does the moving.
    flow(u) is the water moving past the arms, in the rig's own axes, as it reaches the part of an arm that is u of the way to its tip.
    flare: startled, every arm thrown wide. dash: fleeing, arms shut tight behind."""
    bpy.context.view_layer.update(); X, Z = Vector((1, 0, 0)), Vector((0, 0, 1)); inv = rig.matrix_world.inverted(); S = seed*3.1
    F = [flow(i/(BONES-1)) if flow else Vector((.6*drift(t*.15-.12*i/BONES, 91+S), .6*drift(t*.15-.12*i/BONES, 92+S), 0)) for i in range(BONES)]
    for k in range(ARMS):
        d = arm_dir(k); R = Vector((d.x, d.y, 0)).normalized(); side = Vector((-R.y, R.x, 0)); q_pt = None; own = .8+.45*_h(k, 3); late = .26*_h(k, 7); reach = .72+.28*_h(k, 9); a = k+1+S
        if point_at is not None and k in point_arms: q_pt = d.rotation_difference(((inv @ Vector(point_at))-arm_org(k)).normalized())
        curl = 1+.75*drift(t*.13*own, a, 4)                                    # each arm winds and unwinds its tip in its own time
        for i in range(BONES):
            u = i/(BONES-1); b = rig.pose.bones[f"arm{k}.{i:02d}"]; g = (.35+1.3*u)/BONES
            ux = drift(t*.27*own-u*1.05, a, 1); uz = drift(t*.23*own-u*.95, a, 2)        # a slow bend that travels from the body out to the tip
            if q_pt is not None:
                rest = b.bone.matrix_local.to_quaternion(); part = Quaternion().slerp(q_pt, .2) if i < 5 else Quaternion(); q = rest.inverted() @ part @ rest
                b.rotation_quaternion = q @ Quaternion(X, .15*wave*ux*(.2+u)*.6-(.05*max(0, u-.8)/.2)) @ Quaternion(Z, .10*wave*uz*u); continue
            fx, fz, fd = F[i].dot(R), F[i].dot(side), F[i].z
            if mode == "swim":
                lag = 1-(1-beat(t-late-.85*u)[0])*reach; lag += (1.12-lag)*dash                       # the stroke runs out along the arm, and each arm is a little early or late
                rx = -math.radians(30+62*lag)*SWIM_W[i]+math.radians(4.0+7*(1-lag))*math.sin(math.pi*min(1, max(0, (u-.12)/.88)))*(.7+.5*curl)
                rx += wave*math.radians(9)*ux*(.2+u)+math.radians(30)*fx*g; rz = wave*math.radians(9)*uz*(.2+u)+math.radians(38)*fz*g
            else:
                lift = [.6, .15, .15, .6, 1.0, .35, .35, 1.0][k]+.45*drift(t*.12*own, a, 3)
                rx = math.radians(-8.5+6*lift)*(1-u)**1.2*1.5*spread+math.radians(6+27*u)*max(0, (u-.22))*(1.1+.35*lift)*1.25*curl
                rx += wave*math.radians(9)*ux*(.2+u)+math.radians(36)*fx*g+math.radians(24)*fd*g; rz = wave*math.radians(9)*uz*(.2+u)+math.radians(44)*fz*g
            if flare: rx = rx*(1-.75*flare)+math.radians(66)*flare*SWIM_W[i]-math.radians(3.2)*flare*u; rz *= 1-.5*flare
            if calm: rx = rx*(1-.18*calm)-math.radians(36)*calm*SWIM_W[i]; rz *= 1-.10*calm          # the others drop away, so the one that points stands clear
            b.rotation_quaternion = Quaternion(X, rx) @ Quaternion(Z, rz)
    sh, jet = beat(t-.1); h = rig.pose.bones["head"]; sw = (.75-sh)*.8 if mode == "swim" else .30*(.75-sh)+.12*drift(t*.35, 77+S); h.scale = (1+.07*sw, 1-.045*sw, 1+.07*sw)
    bpy.context.view_layer.update()

if __name__ == "__main__":
    import sys; sys.path.insert(0, os.path.abspath(f"{__file__}/../../.."))
