"""The opening, on black: section 0. blender -b -P muxxy_film/shots/opening.py -- OUT WIDTH SAMPLES FPS [seconds,seconds]
Work for AI agents piles up as the narrator lists it. The camera draws back, and all of it is inside a laptop screen. Its lines end where the laptop's lines are in the first frame of section 1, so one dissolves into the other."""
import bpy, json, math, os, sys, numpy as np
sys.path.insert(0, os.path.abspath(f"{__file__}/../../..")); from mathutils import Vector
from muxxy_film.core.common import *; from muxxy_film.sets import city; from muxxy_film.shots import cues
A = sys.argv[sys.argv.index("--")+1:]; OUT, W, SMP, FPS = A[0], int(A[1]), int(A[2]), int(A[3]); ONLY = [float(x) for x in A[4].split(",")] if len(A) > 4 else None; os.makedirs(OUT, exist_ok=True)
LEAD, TAIL = 1.0, 1.2; WORDS = json.load(open(f"{ROOT}/data/words.json"))["00"]; Q = json.load(open(f"{ROOT}/data/timeline.json"))["0"]; END = LEAD+Q["end"]-Q["start"]+TAIL; COUNT = int(round(END, 6)*FPS)+1
def T(p): q = [cues.norm(x) for x in p.split()]; t = [cues.norm(w[0]) for w in WORDS]; i = next(i for i in range(len(t)) if t[i:i+len(q)] == q); return LEAD+WORDS[i][1]
ease = lambda x: (lambda c: c*c*(3-2*c))(max(0.0, min(1.0, x))); ramp = lambda t, a, d: ease((t-a)/d); rng = np.random.RandomState(4)
reset(); S = bpy.context.scene; c = coll("Opening"); setup_render("CYCLES", W, round(W*9/16), SMP, exposure=0.0); bloom(.30, 1.0, .55); S.cycles.max_bounces = 0; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("Black"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
GOLD, CY, AM, RED, GRN = (1.0,.70,.34), (.42,.86,1.0), (1.0,.50,.16), (1.0,.16,.10), (.30,1.0,.50)
def glow():
    m, n = material("Opening light")
    if n: i = n("ShaderNodeObjectInfo"); n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeEmission", Color=i.outputs["Color"], Strength=i.outputs["Alpha"]).outputs[0])
    return m
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 95; G = glow(); FACE = Matrix.Rotation(math.radians(90), 4, "X")          # everything stands up and faces the camera, which looks along +Y
def quad(name, x0, x1, z0, z1, pivot=None): o = mesh(name, [(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1)], [(0,1,2,3)], c, [G]); return o
def words(text, size): me = city.text_mesh(text, size, 0, .001, 4); me.transform(FACE); return obj("Words "+text, me, c, [G])
def lit(o, col, k): o.color = (*col, max(0.0, k)); o.hide_render = bool(k < .004)
H0 = 11.57; W0 = H0*16/9; PX = W0/1920; at = lambda px, py: ((px-960)*PX, -(py-540)*PX)          # one unit of the picture plane at distance 20, and where a pixel of the first frame falls on it
CAM = camera("Opening camera", (0, -20, 0), (0, 0, 0), 35, c); S.camera = CAM

# ---- the laptop's own lines, measured from the first frame of section 1: left, right, height at each end, amber or not. Then its screen
LINES = [(680,829,623.5,622.5,1),(720,897,653.5,652.5,0),(635,750,684.5,684.0,0),(718,908,715.5,714.5,0),(717,947,747.0,745.5,1),(630,772,780.0,778.5,0),(671,836,812.1,810.1,0),(670,909,845.0,842.0,0),(712,855,877.8,876.0,1)]
SCREEN = [(600,900),(1093,894),(1080,581),(617,582)]          # its corners: bottom left, bottom right, top right, top left
mid = at(sum(p[0] for p in SCREEN)/4, sum(p[1] for p in SCREEN)/4); ZOOM = 3.75          # how much larger the screen is while we are inside it
def out(x, z): return (mid[0]+x/ZOOM, mid[1]+z/ZOOM)
rows = []
for a, b, y0, y1, am in LINES: p, q = at(a, y0), at(b, y1); h = 6.2*PX; rows.append((mesh("Line", [(p[0],0,p[1]-h),(q[0],0,q[1]-h),(q[0],0,q[1]+h),(p[0],0,p[1]+h)], [(0,1,2,3)], c, [G]), p[0], q[0], am))
P = [at(*p) for p in SCREEN]; edge = []
for i in range(4):
    (x0, z0), (x1, z1) = P[i], P[(i+1) % 4]; d = Vector((x1-x0, 0, z1-z0)).normalized(); s = Vector((d.z, 0, -d.x))*.020; edge.append(mesh("Screen edge", [Vector((x0,0,z0))-s, Vector((x1,0,z1))-s, Vector((x1,0,z1))+s, Vector((x0,0,z0))+s], [(0,1,2,3)], c, [G]))
back = mesh("Screen", [(x, .05, z) for x, z in P], [(0,1,2,3)], c, [G])

# ---- the work: panels that hold a name and the lines being written under it. They live on the screen, at its own size
KIND = ["TASK","BRANCH","REVIEW","TESTS","PULL REQUEST","DESIGN","BUG","DEPLOY","ISSUE","FIX"]; ASK = ["APPROVE?","MERGE?","RETRY?","WHICH MODEL?","SHIP IT?","REVERT?","WHO OWNS IT?","IS IT DONE?"]
class Panel:
    def __init__(s, name, x, z, k, t0, ask=False):
        s.x, s.z, s.k, s.t0, s.ask, s.p = x, z, k, t0, ask, rng.rand(4); s.name = words(name, .34*k/ZOOM); hw = 1.02*k/ZOOM; wide = max(v.co.x for v in s.name.data.vertices); s.name.data.transform(Matrix.Diagonal((min(1, .90*hw/wide),)*3).to_4x4()); hh = (.30 if ask else .62)*k/ZOOM; e = .012*k/ZOOM*2; s.box = mesh("Panel", sum([[(-hw,0,q-e),(hw,0,q-e),(hw,0,q+e),(-hw,0,q+e)] for q in (-hh, hh)]+[[(q-e,0,-hh),(q+e,0,-hh),(q+e,0,hh),(q-e,0,hh)] for q in (-hw, hw)], []), [tuple(range(i*4, i*4+4)) for i in range(4)], c, [G]); s.fill = quad("Panel dark", -hw, hw, -hh, hh)
        s.bars = [] if ask else [(quad("Bar", 0, 1, -.034*k/ZOOM, .034*k/ZOOM), .45+.5*rng.rand()) for _ in range(3)]; s.hw, s.hh = hw, hh; s.speed = .10+.22*rng.rand()
    def draw(s, t, rush, dim, gone):
        a = ramp(t, s.t0, .35)*(1-gone); X, Z = out(s.x+.10*math.sin(t*.5+s.p[0]*6), s.z+.08*math.sin(t*.43+s.p[1]*6)); y = -.02*s.k; near = 1.0
        clear = 1-dim*(1-ease((abs((Z-CAM.location.z-0)/VIEW)*2-.17)/.12))*(1-ease((abs((X-CAM.location.x)/VIEW)*2-1.15)/.3))          # panels behind the big words go dark, so the words can be read
        a *= .12+.88*clear; pop = 1+.25*(1-ramp(t, s.t0, .3)); f = a*(.75+.25*math.sin(t*2.1+s.p[2]*6)); col = AM if s.ask else CY; s.fill.location = (X, y+.004, Z); s.fill.color = (.010,.030,.034, min(1, a*2)); s.fill.hide_render = bool(a < .02)
        for o in (s.name, s.box): o.location = (X, y, Z+(0 if s.ask or o is s.box else .26*s.k/ZOOM)); o.scale = (pop,)*3
        lit(s.name, GOLD if not s.ask else AM, 1.5*f*(1.5 if s.ask else 1)); lit(s.box, col, .30*f*(2.0 if s.ask else 1))
        for i, (b, L) in enumerate(s.bars): g = ((t-s.t0)*s.speed*rush+s.p[3]+i*.31) % 1.25; b.location = (X-s.hw*.80, y-.002, Z-(.02+i*.19)*s.k/ZOOM); b.scale = (max(.001, s.hw*1.6*L*min(1, g)), 1, 1); lit(b, RED if (i+int(s.p[0]*9)) % 7 == 0 and s.p[1] > .45 else CY if g < 1 else GRN, 1.5*f)
TA, TL, TB, TM, TD, TO, TP, TS, TW = T("Coding"), T("another level"), T("But you"), T("too many things"), T("too many decisions"), T("keep your laptop"), T("so much work"), T("can't step"), T("What if"); PAN = []
spots = [(x, z) for z in np.arange(-5.0, 5.1, 1.62) for x in np.arange(-8.1, 8.2, 2.32)]; rng.shuffle(spots); first = sorted(spots, key=lambda p: abs(abs(p[1])-2.5)+abs(p[0])*.35); n = len(first)
for i, (x, z) in enumerate(first):
    t0 = TA+.55+i*.42 if i < 5 else TB+.35+(i-5)*.065 if i < 26 else TP-.1+(i-26)*.05; PAN.append(Panel(KIND[(i*7) % len(KIND)], x+rng.uniform(-.12, .12), z+rng.uniform(-.10, .10), .98, t0))
asks = [(-5.6,3.3),(5.4,2.9),(-3.0,-3.1),(3.4,-3.4),(-7.0,-1.9),(7.0,-1.7),(.4,3.9),(.2,-4.3)]
for i, (x, z) in enumerate(asks): PAN.append(Panel(ASK[i], x, z, 1.55, TD-.30+i*.13, ask=True))

# ---- the words he says, large and steady in the middle of the picture
class Say:
    def __init__(s, text, size, on, off, col=GOLD, z=0.0):
        s.on, s.off, s.col, s.z = on, off, col, z; s.o = words(text, size); s.o.parent = CAM; s.o.matrix_parent_inverse = Matrix(); s.o.rotation_euler = (math.radians(-90), 0, 0); s.o.location = (0, z, -10)
    def draw(s, t): k = ramp(t, s.on, .28)*(1-ramp(t, s.off, .35)); q = VIEW/H0; s.o.location = (0, s.z*q, -10*q); s.o.scale = (q*(.965+.012*(t-s.on)),)*3; lit(s.o, s.col, 2.3*k)          # they keep their size on the picture however far back the camera goes
SAY = [Say("CODING WITH AGENTS", .56, TA, TL-.35), Say("ANOTHER LEVEL", .92, TL-.05, TB-.1, CY), Say("TOO MUCH TO TRACK", .80, T("track too"), T("make too")-.12), Say("TOO MANY DECISIONS", .80, TD, T("and keep")-.05, AM), Say("LAPTOP OPEN", .92, T("laptop open"), TP-.35), Say("SO MUCH IN PARALLEL", .74, TP, T("that you")-.0), Say("CAN'T STEP AWAY", .86, TS-.05, TW-.75, AM), Say("WHAT IF YOU COULD?", .80, TW, TW+1.15, z=1.75)]
dust = [(quad("Speck", -.012, .012, -.012, .012), rng.uniform(-12, 12), rng.uniform(-9, 5), rng.uniform(-7, 7), rng.rand()) for _ in range(90)]
def cam_z(t):
    """How far the camera is: close inside the screen, then back until the screen is as large as the laptop's in the first frame."""
    a = .30*ramp(t, TB, 3.0); b = ramp(t, TO-.5, 2.2)*.36; d = ramp(t, TW-.9, 2.0); return a, b, d
for f in range(COUNT):
    t = f/FPS; path = f"{OUT}/00_{f:04d}.jpg"
    if (ONLY and not any(abs(t-x) < .5/FPS for x in ONLY)) or os.path.exists(path): continue
    a, b, d = cam_z(t); k = (1/ZOOM)*(.70+a+b); k = k*(1-d)+1.0*d; VIEW = H0*k; back_off = ramp(t, TW-.9, 2.0); cx = mid[0]*(1-d); cz = mid[1]*(1-d); CAM.location = (cx, -20*k, cz); bpy.context.view_layer.update()
    gone = ramp(t, TW-.75, .75); rush = 1+1.2*ramp(t, TP, 1.0); dim = max(ramp(t, s.on-.1, .3)*(1-ramp(t, s.off, .3)) for s in SAY); [p.draw(t, rush, dim, gone) for p in PAN]; [s.draw(t) for s in SAY]
    scr = ramp(t, TO-.15, .8); hold = ramp(t, TW-.4, .6); end = ramp(t, TW+.9, .7)
    for e in edge: lit(e, CY, 1.1*scr*(1-.55*hold)+.0*end)
    lit(back, (.004,.090,.095), .30*scr+.55*end)
    for i, (o, x0, x1, am) in enumerate(rows): lit(o, (1.0,.60,.33) if am else (.52,.88,1.0), 1.55*ramp(t, TW-.35+i*.085, .4))
    for o, x, y, z, q in dust: o.location = (x*.6+.25*math.sin(t*.4+q*6), y, (z+t*.10) % 14-7); lit(o, (.4,.8,.8), .22*(.5+.5*math.sin(t*.9+q*9)))
    S.frame_set(f); S.render.filepath = path; bpy.ops.render.render(write_still=True)
    if f % 24 == 0 or ONLY: print(f"OPENING frame {f} of {COUNT}", flush=True)
print("SCENE 0 done")
