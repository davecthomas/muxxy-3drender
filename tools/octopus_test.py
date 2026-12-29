"""Test renders of the guide on his own: blender -b -P tools/octopus_test.py -- OUT KIND FIRST LAST [STEP] [SIZE] [SAMPLES] [face or skin]
KIND is old, muscle, flesh, rubber or goo. They all do the same thing under the same light: drift, reach for a mark, then draw in and jet away. 24 frames a second."""
import bpy, math, os, sys, time, numpy as np
sys.path.insert(0, os.getcwd()); from mathutils import Vector, Matrix
from muxxy_film.core.common import *
A = sys.argv[sys.argv.index("--")+1:]; OUT, KIND, F0, F1 = A[0], A[1], int(A[2]), int(A[3]); STEP, SIZE, SMP = (int(A[i]) if len(A) > i else d for i, d in ((4, 1), (5, 640), (6, 24))); FPS = 24; FACE = len(A) > 7 and A[7] == 'face'; SKIN = len(A) > 7 and A[7] == 'skin'; os.makedirs(OUT, exist_ok=True)
reset(); s = bpy.context.scene; c = coll("Test")
s.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices(); [setattr(d, "use", d.type == "METAL") for d in p.devices]; s.cycles.device = "GPU"; s.cycles.samples = SMP; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.render.use_persistent_data = True
s.render.resolution_x = s.render.resolution_y = SIZE; s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 93; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
# ---- light: one sun through rippling water, a cool rim from behind, and dark water all round
w = bpy.data.worlds.new("Deep"); s.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N(w.node_tree); z = n("ShaderNodeSeparateXYZ", Vector=n("ShaderNodeTexCoord").outputs["Generated"]).outputs[2]; r = n("ShaderNodeValToRGB", Fac=n("ShaderNodeMapRange", Value=z, From_Min=-.8, From_Max=1.0).outputs[0]); r.color_ramp.elements[0].color = srgb("#010608"); r.color_ramp.elements[1].color = srgb("#1d8c86"); e = r.color_ramp.elements.new(.55); e.color = srgb("#063a38"); n("ShaderNodeOutputWorld", Surface=n("ShaderNodeBackground", Color=r.outputs[0], Strength=1.5).outputs[0])
key = spot("Sun", (-9, -9, 15), (0, 0, -1), c, color=(.86, 1, .95), power=30000, angle=46, blend=.6, radius=.5); key.data.use_nodes = True; key.data.node_tree.nodes.clear(); n = N(key.data.node_tree); img = bpy.data.images.load(f"{ROOT}/assets/textures/caustics/sea_0001.png"); img.colorspace_settings.name = "Non-Color"
uv = n("ShaderNodeMapping", Vector=n("ShaderNodeTexCoord").outputs["Normal"], Scale=(1.9, 1.9, 1.9)).outputs[0]; tx = n("ShaderNodeTexImage", {"image":img, "extension":"REPEAT"}, Vector=uv).outputs[0]; st = n("ShaderNodeMapRange", Value=tx, From_Min=.05, From_Max=.8, To_Min=.45, To_Max=2.3).outputs[0]; n("ShaderNodeOutputLight", Surface=n("ShaderNodeEmission", Color=(.86, 1, .95, 1), Strength=st).outputs[0])
spot("Rim", (8, 11, 7), (0, 0, -1), c, color=(.25, .95, 1), power=9000, angle=50, blend=.7, radius=1.2); spot("Fill", (10, -14, -4), (0, 0, -2), c, color=(.62, .42, 1), power=2600, angle=55, blend=.8, radius=3).visible_glossy = False          # no round reflection of the fill lamp in his eyes
# ---- the same twelve seconds for each of them: hold his place while the surge pushes him about, reach for a mark, then leave
ease = lambda x: .5-.5*math.cos(math.pi*max(0, min(1, x))); MARK = Vector((4.6, -4.6, 1.5)); REACH = 7; T_REACH, T_BACK, T_OPEN, T_JET = 5.2, 7.9, 9.5, 10.6; HOME = Vector((.2, 0, .7)); GO = Vector((-.62, .42, .66)).normalized()
def water(P, t):
    """A slow swell that carries everything one way and then back, over a steady drift, with small eddies in it. The same water moves his body and each part of every arm."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; g = .62+.38*np.sin(t*.13+1); return np.stack([1.45*g*np.sin(t*.80-x*.10-z*.04)+.22+.30*np.sin(t*1.9+z*.7+y*.4), .55*g*np.sin(t*.71+1.1-y*.10)+.22*np.sin(t*1.6+x*.6), .34*np.sin(t*.93+x*.16+.5)+.18*np.sin(t*2.2+x*.7+y*.3)], -1)
body = None
def scene(t, dt):
    """Where his head is and what his arms are doing at time t."""
    global body
    from muxxy_film.characters.soft_octopus import Swimmer
    if body is None: body = Swimmer(HOME)
    amt = 0 if SKIN else ease((t-T_REACH)/2.2)*(1-ease((t-T_BACK)/1.8)); M, a = body.go(t, dt, HOME, water, math.radians(12+10*math.sin(t*.3))); a["amt"] = amt
    if t > T_OPEN and not SKIN:          # the one stroke that is planned: a wide gather, then away
        w = ease((t-T_OPEN)/1.1)*(1-ease((t-T_JET)/.5)); u = ease((t-T_JET)/1.1); a.update(wide=max(w, a["wide"]*(1-u)), shut=max(u, a["shut"]*(1-w)), jet=math.sin(math.pi*max(0, min(1, (t-T_JET)/1.1))), fill=w, glide=ease((t-T_JET-1)/1.0)); q = max(0, t-T_JET-.12); turn = ease((t-T_OPEN+.2)/1.6); R = M.to_3x3(); tip = (R @ Vector((0, 0, 1))).lerp(GO, .92*turn).normalized(); M = Matrix.Translation(M.translation+GO*7.5*(1-math.exp(-q*1.25))) @ ((R @ Vector((0, 0, 1))).rotation_difference(tip).to_matrix() @ R).to_4x4()
    return M, a
def cam_at(t): return Vector((1.2, -19.0, .2)), Vector((.3, 0, -1.4))+Vector((-1.9, .8, 2.4))*ease((t-T_JET-.1)/1.9)*(not SKIN)
close = lambda t: ease((t-4.0)/2.2)*(1-ease((t-9.0)/2.2)) if SKIN else 0.0          # the skin test moves in on him while he is the color of stone
cam = camera("Cam", *cam_at(0), 43, c); s.camera = cam
if KIND == "old":
    from muxxy_film.characters import octopus; rig = octopus.make("Octopus", c); rig.scale = (1.28,)*3
else:
    from muxxy_film.characters.soft_octopus import Soft; live = None
    if SKIN:          # the skin test: he holds his place in front of a drowned wall. Two charges run through him, he takes on the stone, and a third charge wipes it off
        from muxxy_film.characters.living_skin import Living; from muxxy_film.sets import city; import random; live = Living(); rr = random.Random(4); z = -9.5; bs = []
        while z < 9:
            hh = rr.uniform(1.7, 2.5); x = -13-rr.random()*2
            while x < 13: ww = rr.uniform(2.2, 4.2); d = rr.uniform(0, .5); bs.append((x+.05, x+ww-.05, 5.6-d, 8.6, z+.05, z+hh-.05)); x += ww
            z += hh
        city.aged("Wall", bs, c, city.giant(), vox=.14); spot("Wall wash", (-13, -6, 9), (1, 4, -1), c, color=(.80, 1, .90), power=9000, angle=70, blend=1, radius=2); bloom(.5, 1.2, .5)
    o = Soft("Muxxy", c, KIND, living=live, firm=float(os.environ["FIRM"]) if os.environ.get("FIRM") else None)
t0 = time.time(); shot = 0; M_now = [None]
def move(f, dt):
    t = f/FPS; M, a = scene(t, dt); M_now[0] = M; mark = M.inverted() @ MARK
    if KIND == "old":
        rig.matrix_world = M @ Matrix.Diagonal((1.28, 1.28, 1.28, 1)); bpy.context.view_layer.update(); g = max(0, t-T_OPEN); octopus.pose(rig, t if g == 0 else t, mode="swim" if t > T_OPEN else "hover", point_at=MARK if a["amt"] > .3 else None, point_arms=(REACH,) if a["amt"] > .3 else (), seed=1)
    else:
        if SKIN:
            run = lambda a, d: (None, 0) if not a <= t <= a+d else ((t-a)/d, 1.0); up = max(0, min(1, (t-4.8)/1.7)); off = max(0, min(1, (t-9.2)/1.9)); live.set(run(.7, 1.9) if t < 6 else run(9.2, 1.9), run(1.7, 2.1), .8*ease((t-2.4)/1.0)*(1-ease((t-4.4)/.8))+.6*ease((t-11.0)/.8)*(1-ease((t-13)/1)), (up if off < 1 else 0, off if off < 1 else 0))
            bpy.data.materials["Soft octopus eye"].node_tree.nodes["Glow"].outputs[0].default_value = 1.0-.72*up*(1-ease((t-9.2)/.4))+1.6*math.exp(-((t-9.6)/.35)**2); bpy.data.materials["Soft octopus eye"].node_tree.nodes["Hide"].outputs[0].default_value = ease((t-5.0)/.5)*(1-ease((t-9.3)/.4))
        o.step(t, dt, M, dict(wide=a["wide"], shut=a["shut"], jet=a["jet"], fill=a["fill"], glide=a["glide"], reach=[(REACH, mark, a["amt"])]), water)
pre = 72
for f in range(-pre, F1+1):          # a body in water has a past, so it runs from the start even when only some frames are wanted
    if KIND in ("old", "muscle") and (f < F0 or (f-F0) % STEP): scene(f/FPS, 1/FPS); continue
    move(f, 1/FPS)
    if f < F0 or (f-F0) % STEP: continue
    t = f/FPS; loc, aim = cam_at(t); k = close(t)
    if k: near = Vector(M_now[0].translation)+Vector((0, 0, -.55)); aim = aim.lerp(near, k); loc = loc.lerp(near+Vector((.9, -8.2, .5)), k)
    if FACE: H = (rig.matrix_world if KIND == 'old' else o.eyes[0].matrix_world); aim = H @ Vector((0, 0, .9)); loc = H @ Vector((-.9, -19, 1.6)); cam.data.lens = 165
    cam.location = loc; cam.rotation_quaternion = (aim-loc).to_track_quat("-Z", "Y"); img.filepath = f"{ROOT}/assets/textures/caustics/sea_{(f*2) % 192+1:04d}.png"; img.reload(); s.frame_set(f if f > 0 else 0); s.render.filepath = f"{OUT}/{f:04d}.jpg"
    if os.path.exists(s.render.filepath): continue
    q = time.time(); bpy.ops.render.render(write_still=True); shot += 1; print(f"TEST {KIND} frame {f}: {time.time()-q:.1f} s", flush=True)
print(f"TEST {KIND} done: {shot} frames in {time.time()-t0:.0f} s")
