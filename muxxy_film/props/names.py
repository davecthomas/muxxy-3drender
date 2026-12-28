"""Names carved in the city fill with light as they are spoken. Each entry: spoken phrase, letters, size, slab width, centre, face. Read from the panels in build.py and wonders.py."""
from muxxy_film.core.common import *; from muxxy_film.sets import city; from muxxy_film.props.props import *; from muxxy_film.sets.ruin import warp
from muxxy_film.sets.wonders import turned
UP = Vector((0,0,1)); SLOPE = (Vector((1,0,0)), Vector((0,.72,.69)).normalized()); NAUT = (Vector((.6,-.8,0)), UP)
def off(c, face, v): u = Vector(city.FACE[face][1]) if isinstance(face, str) else face[1]; return Vector(c)+u*v
def rows(q, w, c, face, *L): return [(q, t, z, w, off(c, face, v), face) for t, z, v in L]
GATE = lambda q, t, x, z: rows(q, 10.6, (x,49.7,z), "W", (t, 1.75 if len(t) < 12 else 1.45, 0))
HN = Vector((.24,-.97,0)); HF = turned((-5.5,126.5,0), HN)[0]; NC = city.frame((128,50,19.5), NAUT) @ Vector((3,-16.2,1.75))
EDGE = ((0,-7,19.2),"S",("EDGE",4.0,.9)); PLAN = ((0,59.1,5.2),"S",("PLANNER",3.6,0)); REV = ((-69,150,17.9),"E",("REVIEW",2.8,.9)); MAIN = ((-119,150,2.9),"E",("MAIN",3.4,0)); DEP = ((-144.9,150,37.4),"E",("DEPLOY",2.4,0))
NAMES = {
 1: rows("violet ones", 13.6, (16,105.0,2.75), "S", ("EVENT SERVICE",1.7,0))+rows("plans the work", 25, *PLAN)+rows("reviews it", 17, *REV)+rows("merges it", 15, *MAIN)+rows("watches it deploy", 12.6, *DEP),
 2: rows("The Edge", 18, *EDGE)+rows("a private network", 5.2, (-10,29.2,8.5), "S", ("PRIVATE",1.15,.55), ("NETWORK",1.15,-.85)),
 4: rows("a planning agent", 25, *PLAN)+rows("You approve", 12.8, (32.3,50,14.7), "W", ("YOU APPROVE",1.75,0)),
 5: rows("Every task", 25, (62,54.85,2.35), "S", ("TASK SERVICE",2.5,0))+GATE("The kill switch", "KILL SWITCH", 62.38, 9.35)+GATE("outside systems", "OUTSIDE SYSTEMS", 68.38, 13.55)+GATE("the goal", "GOAL", 74.38, 18.15)+GATE("its budget", "BUDGET", 80.38, 23.15)+GATE("the files", "FILES", 86.38, 28.65)+GATE("a free sandbox", "FREE SANDBOX", 92.38, 34.55),
 6: rows("Temporal saves", 17, NC, NAUT, ("TEMPORAL",2.6,.5), ("EVERY STEP IS SAVED",.85,-1.45)),
 7: rows("The router", 15, (89.5,97,19.4), "S", ("ROUTER",2.7,.75))+[r for q, t, x in (("Easy work","EASY",83.4),("Hard work","COMPLEX",95.6),("the next pair","STANDARD",89.5)) for r in rows(q, 5.3, (x,97,3.6), "S", (t,1.15,0))],
 10: rows("the gateway", 22, (37.1,176,6.6), "E", ("HTTP GATEWAY",2.6,0))+rows("the stone under", 29, (38.75,176,2.3), "E", ("AI-API-UNIFIED",2.75,0)),
 11: rows("own checks", 13, (-41,150,16.2), "E", ("CHECKS",2.8,.5), ("THE REPO'S OWN CI",.95,-1.7)),
 12: rows("a different model", 17, *REV)+rows("Smaller findings", 17, (-69,150,17.9), "E", ("DOES IT MAKE MAIN WORSE?",.95,-1.5)),
 13: rows("can merge", 15, *MAIN)+rows("deploy reports", 12.6, *DEP),
 14: rows("Agent Chat", 12.5, (-68,56.7,.55), "UP", ("AGENT CHAT",1.7,0))+rows("You decide", 5.0, (-68,66.6,3.35), SLOPE, ("DECISION",1.0,.55)),
 15: [r for f, p in (("W",(23.9,75,46)),("S",(30,68.9,46))) for r in rows("the Task Manager", 9.6, p, f, ("TASK",2.5,1.7), ("MANAGER",1.7,-1.5))],
 16: rows("a label to", 15.5, (-34,29.1,7.2), "S", ("LABEL WATCH",2.0,.75))+rows("Every five minutes", 15.5, (-34,29.1,7.2), "S", ("EVERY FIVE MINUTES",.95,-1.25)),
 18: rows("Muxxy Health", 9.6, Vector((-5.5,126.5,3.4))+HN*6.0, HF, ("MUXXY HEALTH",1.35,.55)),
}
def shifted(c, d, k): a = warp(c); return Matrix.Translation(warp(Vector(c)+Vector(d))) @ Matrix.Scale(k, 4) @ Matrix.Translation(-a)
# signs moved clear of what stands in front of them: the aqueduct from the trackers, the first gate, the arm of the statue
MOVED = {"LABEL WATCH": shifted((-34,29.1,7.2), (2.7,0,0), .70), "TASK SERVICE": shifted((62,54.85,2.35), (-6.0,0,0), .54), "MUXXY HEALTH": shifted(Vector((-5.5,126.5,3.4))+HN*6.0, Vector(HF[0])*2.1+HN*.25, .72)}
ON = {"EVERY FIVE MINUTES": "LABEL WATCH"}
def settle():
    for n, M in MOVED.items(): bpy.data.objects[n].matrix_world = M
def letters(text, size, w, c, face, coll_):
    """The letters alone, just inside the carving, bent with the city around them."""
    me = city.text_mesh(text, size, -.24, .03, 3); xs = [v.co.x for v in me.vertices]; k = min(1.0, w*.90/(max(xs)-min(xs))); me.transform(city.frame(c, face) @ Matrix.Diagonal((k,k,1,1)))
    for v in me.vertices: v.co = warp(v.co)
    o = obj(f"Lit {text}", me, coll_, [glow_mat()]); o.matrix_world = MOVED.get(ON.get(text, text), Matrix.Identity(4)); return o
class Names:
    def __init__(s, n, c, when):
        s.L = [(when(n, q), letters(t, z, w, p, f, c)) for q, t, z, w, p, f in NAMES.get(n, ()) if when(n, q) is not None]
        if n == 8:                    # every bell in the near rows carries the same word, so all of them light in turn
            me = city.text_mesh("SANDBOX", 1.15, -.18, .03, 3); xs = [v.co.x for v in me.vertices]; k = min(1.0, 6.8*.90/(max(xs)-min(xs))); me.transform(Matrix.Diagonal((k,k,1,1))); g = glow_mat()
            for i in range(18): o = obj(f"Lit SANDBOX {i}", me if i == 0 else me.copy(), c, [g]); o.matrix_world = bpy.data.objects[f"SANDBOX front {i}"].matrix_world.copy(); s.L.append((when(8, "a sandbox of")+.13*(i % 6)+.2*(i//6), o))
    def at(s, t):
        for t0, o in s.L: lit(o, "gold", 1.1*ramp(t, t0-.1, .5))
