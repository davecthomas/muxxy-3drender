"""Section 20, played between sections 4 and 5. One task crosses the whole city as a light, seen from high enough to show how the buildings connect.
It runs in the same channels as everywhere else (muxxy_film/sets/links.py), so the route on screen is the route in Muxxy's technical design."""
import numpy as np
from muxxy_film.core.common import *; from muxxy_film.sets import city; from muxxy_film.props.props import *; from muxxy_film.sets.ruin import warp; from muxxy_film.shots import acts
from muxxy_film.shots.acts import Act, line_of
length = lambda P: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
def even(P, step=1.2, soft=4):
    """The same line with evenly spaced points and rounded corners."""
    P = np.asarray(P, float); L = length(P); keep = np.concatenate([[True], np.diff(L) > 1e-4]); P, L = P[keep], L[keep]; u = np.linspace(0, L[-1], max(4, int(L[-1]/step))); Q = np.stack([np.interp(u, L, P[:, i]) for i in range(3)], 1)
    w = np.hanning(2*soft+3)[1:-1]; w /= w.sum(); R = np.stack([np.convolve(np.pad(Q[:, i], soft, mode="edge"), w, "valid") for i in range(3)], 1); R[0], R[-1] = Q[0], Q[-1]; return R
class Trail:
    """A line of light. It fills up to a head, burns brightest just behind it, and stays lit."""
    def __init__(s, name, P, c, col, r=.7, seg=8):
        s.P = P = even(P); s.L = length(P); n = len(P); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9; e = np.cross(d, (.31,.2,1.0)); e /= np.linalg.norm(e, axis=1)[:, None]+1e-9; f = np.cross(d, e); g = np.arange(seg)*2*np.pi/seg
        V = (P[:, None]+r*(e[:, None]*np.cos(g)[None, :, None]+f[:, None]*np.sin(g)[None, :, None])).reshape(-1, 3); s.o = mesh(name, V, [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(n-1) for j in range(seg)], c, smooth=True)
        s.o.data.attributes.new("run", "FLOAT", "POINT").data.foreach_set("value", np.repeat(s.L, seg).astype(np.float32)); m, k = material(f"Trail: {name}"); M = lambda op, a, b: k("ShaderNodeMath", {"operation":op}, i0=a, i1=b).outputs[0]
        s.head, s.base, s.peak = (k("ShaderNodeValue") for _ in range(3)); d = M("SUBTRACT", s.head.outputs[0], k("ShaderNodeAttribute", {"attribute_name":"run"}).outputs["Fac"]); on = k("ShaderNodeClamp", Value=d).outputs[0]
        k("ShaderNodeOutputMaterial", Surface=k("ShaderNodeEmission", Color=(*(GLOW[col] if isinstance(col, str) else col), 1), Strength=M("MULTIPLY", on, M("ADD", s.base.outputs[0], M("MULTIPLY", s.peak.outputs[0], M("POWER", 2.718, M("MULTIPLY", d, -1/11)))))).outputs[0]); m.cycles.emission_sampling = "NONE"; s.o.data.materials.append(m); s.set(0)
    def set(s, u, base=1.6, peak=9.0):
        """u is how much of the line is lit, 0 to 1."""
        u = float(u)
        s.head.outputs[0].default_value = u*(s.L[-1]+1); s.base.outputs[0].default_value = base; s.peak.outputs[0].default_value = peak*(1 if u < 1 else 0)+0; s.o.hide_render = bool(u <= .0005)
    def at(s, d): return Vector([float(np.interp(d, s.L, s.P[:, i])) for i in range(3)])
UP = np.array((0,0,1.0))
def channel(id, back=False, lift=1.9): P = line_of(f"aq {id} light a")+UP*lift; return P[::-1] if back else P
def cable(id, k="00", lift=.6): return line_of(f"cable {id} light {k}")+UP*lift
class Journey(Act):
    """The task is a bead of light. Each building's name comes up as it arrives, an amber line goes to the models, and a violet one goes to the Event service."""
    sun = (256, 34); water = (.0012, .0038, 190); reach = 520
    # name, where its letters hang, letter size, the spoken words that bring it, seconds after them
    SIGNS = [("PLANNER",(12,62,36),6.4,"one task",-.5),("TASK SERVICE",(58,60,44),4.6,"The Scheduler",-.75),("SCHEDULER",(86,50,49),6.4,"The Scheduler",.25),("TEMPORAL",(130,66,50),4.8,"starts it",.35),("RUN SERVICE",(136,104,35),5.2,"writes the code",-.1),
             ("SANDBOXES",(124,176,22),8.0,"a sandbox",.1),("GATEWAY",(10,182,45),8.0,"the gateway",.1),("TESTS",(-38,152,33),8.0,"own tests",.1),("REVIEW",(-74,152,37),8.0,"Another agent",.45),("MAIN",(-118,150,36),8.6,"merges into main",.55),("DEPLOY",(-141,150,57),8.6,"it deploys",.25)]
    FOOT = {"PLANNER":(4,60,27),"GATEWAY":(20,172,22),"SANDBOXES":(118,172,8),"DEPLOY":(-145,150,40),"EVENT SERVICE":(16,111,53),"SCHEDULER":(92,50,37)}          # where the thin line under a name touches its building
    def build(s):
        c, w = s.c, s.w; T = s.T = lambda q, d=0.0: w(20, q)+d; box = np.array(warp((104,172,7.5)))
        # the route, leg by leg: each leg is a run of points and the moment the task reaches its end
        go = [("Planner", [np.array(warp((0,60,20)))[None]], T("one task",.1)), ("Task service", [channel("planner-tasks")], T("The Scheduler",-.7)), ("Scheduler", [channel("tasks-scheduler-0", lift=4.2)], T("The Scheduler",.3)), ("Temporal", [channel("scheduler-temporal")], T("starts it",.4)),
              ("Run service", [channel("temporal-worker")], T("writes the code",0)), ("Sandbox", [channel("worker-egress"), channel("egress-sandboxes"), box[None]], T("a sandbox",.2)),
              ("Code host", [channel("egress-sandboxes", True, 2.6), channel("worker-egress", True, 2.6), channel("worker-host")], T("own tests",-.35)), ("Checks", [np.array(warp((-41,157.4,3.5)))[None]], T("own tests",.15)), ("Review", [np.array(warp((-69,157.4,3.5)))[None]], T("Another agent",.5)),
              ("Main", [np.array(warp((-117,157.4,3.5)))[None], np.array(warp((-124,152,20)))[None]], T("merges into main",.6)), ("Deploy", [np.array(warp((-145,150,39)))[None]], T("it deploys",.3))]
        P = []; s.stop = []
        for nm, L, t in go: P += [q for l in L for q in np.atleast_2d(l)]; s.stop.append((nm, np.array(P[-1]), t))
        s.path = Trail("The task", np.array(P), c, (.42,.86,1.0), .85); q = s.path; near = 0; s.key = []
        for nm, p, t in s.stop:             # how far along the smoothed line each building is
            i = near+int(np.argmin(np.linalg.norm(q.P[near:]-p, axis=1)+.002*np.arange(len(q.P)-near))); near = i; s.key.append((t, q.L[i]))
        s.key[-1] = (s.key[-1][0], q.L[-1]); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); me = bpy.data.meshes.new("task bead"); bm.to_mesh(me); bm.free(); s.bead = obj("Task bead", me, c, [glow_mat()]); s.lamp = point("Task light", (0,0,0), c, (.45,.85,1), 0, 1.0); s.lamp.visible_volume_scatter = False
        s.amb = [Trail("Model turns", cable("egress-gateway"), c, "amber", .8)]+[Trail(f"Model calls {i}", cable(f"gateway-providers-{i}"), c, "amber", .85) for i in range(3)]
        s.rec = [(Trail(f"Record {i}", cable(id), c, "violet", .75), [T(q, d) for q, d in L]) for i, (id, L) in enumerate((("planner-events", [("one task",.2)]),("tasks-events", [("The Scheduler",-.6)]),("scheduler-events", [("The Scheduler",.4)]),("worker-events", [("writes the code",.1),("a sandbox",.6),("own tests",.4),("Another agent",.8),("merges into main",.9),("it deploys",.6)])))]
        s.high = spot("High sun", (-255,5,190), (4,112,0), c, (.98,.90,.86), float(os.environ.get("HIGH", "1.5e7")), 58, .75, 6.0); s.high.visible_volume_scatter = False; s.high.hide_render = True          # one wide pool of slanting light, so that each building has a bright side and a long shadow, and the far sea floor stays dark
        s.sign = []; g = glow_mat()
        for nm, p, z, q, d in s.SIGNS+[("EVENT SERVICE",(20,110,61),5.0,"one task",1.2)]:
            me = city.text_mesh(nm, z, -.12*z/3, .0, 4); o = obj(f"Sign {nm}", me, c, [g]); low = warp(s.FOOT.get(nm, (*p[:2], max(4.0, p[2]-z*.75-13)))); p = warp(p); k = Rein(f"Sign line {nm}", c, .10, 8, 5); s.sign.append((o, k, p, low, z, T(q, d), "violet" if nm == "EVENT SERVICE" else "gold"))
        s.pools = [(warp((0,56,14)), 20, 1.2), (warp((60,54,14)), 18, 1.0), (warp((92,48,24)), 16, 1.1), (warp((122,48,20)), 20, 1.0), (warp((133,98,14)), 16, 1.0), (warp((110,170,4)), 34, 1.0), (warp((26,176,14)), 20, 1.1), (warp((-22,146,14)), 14, 1.0), (warp((-41,150,12)), 12, 1.0), (warp((-70,148,14)), 13, 1.1), (warp((-122,150,14)), 24, 1.1), (warp((-145,150,34)), 10, 1.1), (warp((16,112,2)), 13, 1.0)]
    def far(s, t):
        """How far the task has travelled."""
        K = s.key
        if t <= K[0][0]: return K[0][1]*ramp(t, K[0][0]-.8, .8)
        for (a, x), (b, y) in zip(K, K[1:]):
            if t < b: d = min(b-a, max(1.15, (y-x)/95)); return x+(y-x)*ramp(t, b-d, d)
        return K[-1][1]
    def city(s, t): return .30
    def day(s, t): return .42
    def at(s, t, tip):
        if s.high.hide_render:          # first frame: the slanting light comes on, and the statue's cracks stop glowing, because nobody talks about them here
            s.high.hide_render = False; e = next(x for x in bpy.data.materials["Mending stone"].node_tree.nodes if x.type == "EMISSION").inputs["Strength"].links[0].from_node; e.inputs["To Min"].default_value = e.inputs["To Max"].default_value = .15
        d = s.far(t); L = s.path.L[-1]; end = s.key[-1][0]; done = ramp(t, end+.1, .7); s.path.set(min(.9995, d/L) if t < end else .9999, 1.5+2.3*done, 10*(1-done)); p = s.path.at(d); cp = s.sh.camera(t)[0]; far = (cp-p).length; k = ramp(t, s.key[0][0]-.8, .5)
        s.bead.location = p; s.bead.scale = ((.75+.0072*far)*(1+.12*math.sin(t*9)),)*3; lit(s.bead, (.55,.90,1.0), 3.4*k); s.lamp.location = p+Vector((0,-3,5)); s.lamp.data.energy = 16000*k*(.12+.88*clamp((d-20)/30)); s.lamp.hide_render = k < .01
        a = s.T("the gateway"); s.amb[0].set(ramp(t, a-1.1, 1.1), 2.6, 9)
        for i, m in enumerate(s.amb[1:]): m.set(ramp(t, a+.15+.12*i, 1.0), 2.4, 9)
        for m, W in s.rec:
            on = [x for x in W if t >= x]; u = ramp(t, on[-1], 1.0) if on else 0.0; first = len(on) == 1
            m.set(u if first or not on else .9999, 1.7 if first or not on else 1.7+2.6*math.sin(math.pi*u), 7 if first else 0)
        q = s.sh.camera(t)[1]
        for o, line, p, low, z, a, col in s.sign:
            u = ramp(t, a-.1, .4); o.location = p; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.scale = (.86+.14*u,)*3; lit(o, col, u*((1.9 if col == "gold" else 1.7)+1.0*(1-ramp(t, a+.2, .9))+.5*done))
            line.draw(p-Vector((0,0,z*.75)), low, t, col, .5*u, sag=0)
acts.ACTS.update({20: Journey})
