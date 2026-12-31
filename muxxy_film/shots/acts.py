"""What physically happens in each scene, timed from the spoken words. An act owns its props, says where the guide's arms go, and can dim or light the city."""
import numpy as np
from muxxy_film.shots import moods
from muxxy_film.core.common import *; from muxxy_film.props import props; from muxxy_film.sets import city; from muxxy_film.props.props import *; from muxxy_film.sets.ruin import warp
STAGE = (-2,-60,12); S_ = bpy.context.scene
def shift(): return warp(STAGE)-Vector(STAGE)
def line_of(name):
    """The centre line of a channel or cable, read back from the light that runs in it."""
    o = bpy.data.objects[name]; n = len(o.data.vertices); L = np.empty(n, np.float32); o.data.attributes["len"].data.foreach_get("value", L); P = np.empty(n*3, np.float32); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); k = np.round(L*2); u = np.unique(k); M = np.array(o.matrix_world); Q = np.array([P[k == q].mean(0) for q in u]); return Q @ M[:3,:3].T+M[:3,3]
def along(P, d):
    """Points d metres along a line. Past the ends it gives nothing."""
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d = np.asarray(d, float); d = d[(d > 0) & (d < L[-1])]; return np.stack([np.interp(d, L, P[:, i]) for i in range(3)], 1) if len(d) else np.zeros((0, 3))
class Motes:
    """Bright beads of light that run along a cable."""
    def __init__(s, name, c, col, r=.55):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r); me = bpy.data.meshes.new("mote"); bm.to_mesh(me); bm.free(); m = emission_mat(f"Mote {name}", (*GLOW[col], 1), 9.0); m.cycles.emission_sampling = "NONE"; s.o = dots(f"Motes {name}", c, obj(f"kit mote {name}", me, coll("Kit"), [m]))
    def set(s, P, Z=None): fill(s.o, P, np.ones(len(P)) if Z is None else Z, True); s.o.hide_render = not len(P)
class Act:
    pools = (); lamps = (); sun = None; points = None
    def __init__(s, sh, c, w): s.sh, s.c, s.w = sh, c, w; s.build()
    def arms(s, t): return {}
    def at(s, t, tip): pass
    def city(s, t): return 1.0
    def day(s, t): return 1.0
    def dawn(s, t): return 0.0                  # 1 opens the whole surface to the light
    def dodge(s, t): return None               # a dash off its mark: (how far, in the world; how hard it is swimming)
    def nerves(s, t): return {}
    gasp = None
    def skin(s, t):
        """The color changes and pulses of moods.py."""
        if not hasattr(s, "mood"): s.mood = moods.plan(s.sh.n, s.w)
        return moods.at(s.mood, t)                  # charge [(start, seconds, strength)], cloud, stone (how far it has spread, how far it has gone again), flash
class Drowned(Act):
    """1. The laptop closes and its work swims off. An idea becomes code. Agents get their harness, and Muxxy takes the reins. One goal is planned, written, reviewed, fixed and merged, and its CI finishes."""
    sun = (302, 33)
    def build(s):
        c, w = s.c, s.w; D = shift(); G = s.G = lambda x, y, z: Vector((x, y, z))+D; T = s.T = lambda q, d=0.0: w(1, q)+d
        s.lap = Laptop("Laptop", c); s.lp = G(-10,-63.2,3.25); pl = s.pl = Group("Plinth", c); [pl.add(o) for o in (boxes("Laptop plinth", [(-2.6,2.6,-3.1,.9,-5.2,-.35),(-3.0,3.0,-3.5,1.3,-.35,0)], c, [city.lime()], bevel=.12, seg=2),)]; pl.put(s.lp, -.36)
        s.rows = [boxes(f"Loose line {i}", [(-.42-.12*(i % 3),.42+.12*(i % 3),-.03,.03,-.045,.045)], c, [glow_mat()]) for i in range(9)]
        s.tag = Tagline("Tagline", ("MUXXY.WEB.APP","THE OPEN META-HARNESS FOR CONVERTING","IDEAS TO DEPLOYED CODE, AT SCALE"), c, h=5.2, layout=[(1.12,1.62),(1.30,.06),(1.30,-1.46)]); s.said = [T("Muxxy the open")]+[T(q) for q in ("the open meta-harness","open meta-harness for","meta-harness for","for converting","converting ideas","ideas to","to deployed","deployed code","code at","at scale","scale")]
        s.idea = Slab("Idea", "IDEA", 1.9, .95, c, 0, size=.52, thick=.26); s.code = Slab("Code", "CODE", 2.1, 1.7, c, 4, 3, size=.42, thick=.26); s.thread = Rein("Idea to code", c, .05); s.many = Swarm("Idea blocks", c); r = np.random.RandomState(6); s.r = r
        n = 90; s.src = np.stack([r.uniform(-30,26,n), r.uniform(-52,-20,n), np.full(n, -1.0)], 1)+np.array(D); s.off = r.uniform(0, 2.6, n); s.siz = r.uniform(.5, 1.25, n)
        looks = (("#6b3f16","#e3b566"),("#1f4a55","#8fd3cf"),("#5a1f2e","#e08a7a"),("#3c3f16","#c9c66a")); s.hx = (-12.6,-5.6,1.6,8.6); s.hs = (1.5,2.1,1.75,2.4); s.lead = [Rein(f"Label line {i}", c, .035) for i in range(2)]; s.H = [Seahorse(f"Agent {i}", c, looks[i], i*3+1) for i in range(4)]; s.R = [Rein(f"Rein {i}", c) for i in range(4)]
        s.tagH = Slab("Harness", "HARNESS", 4.6, 1.15, c, 0, size=.80, thick=.36); s.tagA = Slab("Coding agent", "CODING AGENT", 5.2, .95, c, 0, size=.62, thick=.36); s.work = Slab("Agent work", "", 2.7, 2.5, c, 6, 8); s.meta = Slab("Meta-harness", "META-HARNESS", 11.5, 1.8, c, 0, size=1.35, thick=.8); s.rail = Slab("Harness row", "HARNESS", 21, 1.25, c, 0, size=.95, thick=.6)
        s.stones = [Slab(f"Task stone {i}", "", (1.2,1.5,1.35,1.7)[i % 4], (.8,1.0,.9,1.15)[i % 4], c, 2, i+20, thick=.3) for i in range(8)]
        s.goal = Slab("Goal", "GOAL", 5.2, 2.5, c, 0, size=1.55, thick=.7); s.task = [Slab(f"Task {i}", "TASK "+"ABCD"[i], 3.1, 2.7, c, 5, i+40, size=.46) for i in range(4)]; s.links = [Rein(f"Plan link {i}", c, .05) for i in range(3)]; s.scan = boxes("Review light", [(-.05,.05,-.05,.05,-2.2,2.2)], c, [glow_mat()]); s.one = Slab("Merged", "MERGED", 5.4, 3.6, c, 8, 77, size=.72, thick=1.5); s.puff = Puff("Landing", c, 1); s.puff2 = Puff("Merge", c, 2); s.puff3 = Puff("Laptop dust", c, 3); s.ring = Rein("Merge ring", c, .07, 60)
        s.land = warp((-112.4,195.0,0))+Vector((0,0,1.9)); s.names = []
        for o in S_.objects:
            if o.name.startswith("name ") and o.type == "MESH":
                p = sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector())/8; d = (p-s.land).length
                if d < 46 and len(o.data.materials) > 1: o.data = o.data.copy(); o.data.materials[1] = glow_mat(); s.names.append((o, d))
        s.chan = line_of("aq planner-tasks light a")+np.array((0,1.6,.75)); s.amb = line_of("cable planner-gateway light 00")+np.array((0,0,.35)); s.vio = line_of("cable planner-events light 00")+np.array((0,0,.35)); s.box = Swarm("Work on the move", c, (1.7,1.0,1.1)); s.am, s.vi = Motes("model calls", c, "amber"), Motes("the record", c, "violet"); s.sweep = [point(f"Sweep {i}", (0,0,0), c, (.45,.85,1), 0, .5) for i in range(3)]; [setattr(l, "visible_volume_scatter", False) for l in s.sweep]
        s.pools = [(G(-10,-63,3), 6, 1.5), (G(-2,-60,12), 13, 1.35), (G(-2,-44,3), 13, .8), (s.land+Vector((-6,2,0)), 17, 1.6), (s.land+Vector((-15,1,8)), 9, 1.3), (warp((26,62.5,14)), 12, 1.4), (warp((40,62.5,14)), 12, 1.2), (warp((24,100,0)), 15, 1.0)]
        s.points = [(T("A harness is",.1), G(-5.6,-62.4,12.4), "HARNESS"), (T("a coding agent"), G(-5.4,-62,9.6), "the agent"), (T("It decides what",.5), G(-9.6,-62.5,17.2), "one task"), (T("reviews it"), G(1,-61.5,12.9), "a line under review"), (T("watches CI finish"), s.land+Vector((0,0,6)), "the merged work"), (T("small stone",-.1), s.land+Vector((-5.2,5.2,2.0)), "a module stone"), (T("The large buildings"), warp((0,59,12)), "PLANNER"), (T("Light in the"), warp((32,62.4,14.8)), "an aqueduct"), (T("Amber cables"), Vector(s.amb[len(s.amb)//4]), "a model cable"), (T("violet ones"), Vector(s.vio[len(s.vio)//3]), "an event cable")]
        b = T("The large buildings"); s.lamps = [(b+.35*i, warp(p), nm) for i, (p, nm) in enumerate((((58,55,11),"TASK SERVICE"),((89,49.5,26),"SCHEDULER"),((124,46,22),"TEMPORAL"),((133,96,14),"RUN SERVICE")))]
        for g in (s.code, s.tagA): pass
    def city(s, t): return .10+.90*ramp(t, s.T("keeps going"), 1.8)
    def skin(s, t):
        """He waits in the color of the stone. On his name a charge runs through him and his own color comes back."""
        a = s.T("This is Muxxy")-.05; return dict(charge=[(a, 1.7, 1.0), (s.T("at scale"), 1.9, .8), (s.T("Give Muxxy"), 1.8, .8), (s.T("merges it")-.1, 1.6, 1.0), (s.T("violet ones")+.3, 1.9, .8)], stone=(1.0, clamp((t-a)/1.75)), flash=1.5*math.exp(-((t-a-.35)/.35)**2))
    def arms(s, t):
        T = s.T; g = s.sh.body(t)[0]; q = {}; a, b = T("converting ideas"), T("A harness is"); w = ramp(t, a-.7, .7)*(1-ramp(t, b-.7, .6))
        if w > 0: q[4] = (g+Vector((-6,-2.2,-.6)), w)
        w = ramp(t, a+.6, .6)*(1-ramp(t, b-.7, .6))
        if w > 0: q[7] = (g+Vector((6,-2.2,-.6)), w)
        a, b = T("the layer above"), T("Give Muxxy"); w = ramp(t, a-.8, .8)*(1-ramp(t, b-1.2, .8))
        if w > 0: q.update({k: (s.H[i].ring() if s.H[i].on else g-Vector((0,0,5)), w) for i, k in enumerate((4,5,6,7))})
        a = T("Give Muxxy"); w = ramp(t, a-.3, .7)*(1-ramp(t, T("plans the work")+.1, .5))
        if w > 0: q.update({4: (g+Vector((-3.0,-3.0,-3.4)), w), 7: (g+Vector((3.0,-3.0,-3.4)), w)})
        a = T("merges it"); w = ramp(t, a-.5, .4)*(1-ramp(t, a+.7, .5))
        if w > 0: q.update({4: (g+Vector((-3.2,-3,-3)), w), 7: (g+Vector((3.2,-3,-3)), w)})
        return q
    def at(s, t, tip):
        T, G = s.T, s.G; g = s.sh.body(t)[0]; near = t < T("A meta-harness")+2
        # the laptop closes, and its lines swim away
        c0 = T("close your"); shut = ramp(t, c0, .75); early = t < T("A harness is")+1.5; s.lap.put(s.lp, -.41, 1.0 if early else 0); s.pl.show(early); s.lap.set(1-shut, (1-.0*shut)*(1-ramp(t, c0+.55, .25)), rows=1-ramp(t, c0+.1, .6)); s.lap.lamp.hide_render = shut > .98 or not early; s.puff3.at(s.lp+Vector((-.6,-1.6,.2)), t-c0-.72, .55)
        k0 = T("the work keeps")-.5
        for i, o in enumerate(s.rows):
            a = k0+i*.09; u = clamp((t-a)/1.9); on = 0 < u < 1; p0 = s.lp+Vector((-.5+.12*(i % 4), -.2, 2.1-.2*i)); v = ease(u); ang = v*7+i*.7; q = p0.lerp(g+Vector((0,-.3,.4)), v)+Vector((math.cos(ang), .5*math.sin(ang), .7*math.sin(ang*1.0)))*2.2*math.sin(math.pi*v)
            o.location = q; o.rotation_euler = (0, ang*.5, ang); o.scale = (1-.75*v,)*3; lit(o, "cyan" if i % 4 else "amber", .8 if on else 0)
        # the tagline rises behind the guide, and each word lights as it is spoken
        a, e = T("This is Muxxy"), T("A harness is"); u = ramp(t, a-.2, 1.5); v = ramp(t, e-2.0, 1.2); s.tag.put(G(-6.6,-58.5,13.3-14*(1-u)+16*v), 0, 1 if a-.3 < t < e-.6 else 0, rx=-.05*v); s.tag.say([(.95+.10*math.sin(t*2.4+i*.5))*ramp(t, q-.06, .22)*(1-v) for i, q in enumerate(s.said)], tint={0:"cyan"}); s.puff3.at(G(-6.6,-57,0), t-a-.1, 3.2) if t > a else None
        # an idea goes in, code comes out, and then it happens everywhere at once
        a, b, e = T("converting ideas"), T("deployed code"), T("A harness is"); out = 1-ramp(t, e-1.9, .4); s.idea.put(tip(4).lerp(g, .27)+Vector((0,-.8,.40)), .15*math.sin(t), pop(t, a-.35, .5)*out); lit_ = pop(t, b-.15, .5)*out; s.code.put(tip(7).lerp(g, .25)+Vector((0,-.8,.40)), -.12+.1*math.sin(t*1.2), lit_); s.code.write(ramp(t, b, .7)); s.idea.title(.9, "amber"); s.code.title(.9, "cyan"); s.thread.draw(tip(4), tip(7), t, "amber" if t < b else "cyan", .8*out if t > a else 0, sag=1.5, grow=ramp(t, a+.1, b-a))
        m0 = T("at scale")-.2; u = (t-m0-s.off)/6.5; ok = (u > 0) & (u < 1); P = s.src[ok].copy(); v = u[ok][:, None]; h = np.minimum(1, v*2.6); P[:, 2:3] += 15*h*h*(3-2*h)+8*v; P[:, 1:2] += 62*np.maximum(0, v-.12)**1.6; P[:, 0:1] += 1.2*np.sin(v*9+s.off[ok][:, None]*5); s.many.set(P, s.siz[ok]*np.minimum(1, u[ok]*9)*np.minimum(1, (1-u[ok])*5))
        # one agent gets its harness and goes to work; then there are four, with Muxxy above them
        a, b, m, x = T("A harness is"), T("a coding agent"), T("A meta-harness"), T("Give Muxxy"); r = ramp(t, m-.6, 1.5); show = ramp(t, a-.9, .8)
        gone = ramp(t, T("watches CI finish")-.2, 1.2)
        for i, h in enumerate(s.H):
            home = G(s.hx[i], -60, 10.0-1.6*ramp(t, x-.6, 1.0))
            if i == 1: p = G(6,-59,8).lerp(G(-6.4,-62.6,10.2), show).lerp(home, r); k = 2.7+(s.hs[1]-2.7)*r; gear = ramp(t, a-.1, .9); pw = ramp(t, a+.7, .4); on = show
            else: d = i*.12; p = home+Vector(((-1 if i < 2 else 1)*14*(1-ramp(t, m-.5+d, 1.4)), 3, -3*(1-ramp(t, m-.5+d, 1.4)))); k = s.hs[i]; gear = ramp(t, m+.2+d, .8); pw = ramp(t, m+.9+d, .4); on = ramp(t, m-.5+d, .3)
            wk = max(ramp(t, T("runs a coding"), .3)*(1-r) if i == 1 else 0, ramp(t, T("writes the code")-.2, .3)*(1-ramp(t, T("reviews it"), .3)), ramp(t, T("sees it through"), .3)*(1-ramp(t, x-.4, .4))); f = (-1.35 if i == 1 else -.8*(1 if i < 2 else -1)); yaw = f*(1-r)+(-.85 if i < 2 else .85)*r; h.pose(p-Vector((0,0,16*gone)), t, max(.001, k*on*(1-gone)), yaw, wk, gear, pw)
        q = show*(1-r); s.tagH.put(G(-.3,-63.2,12.7), .05, pop(t, a, .5)*(1-r)); s.tagA.put(G(-.1,-63.4,8.0), .05, pop(t, b-.1, .5)*(1-r)); s.tagH.title(1.0); s.tagA.title(1.0); s.work.put(G(-12.2,-62.8,11.2), .30, q); hh = s.H[1].root.matrix_world
        s.lead[0].draw(s.tagH.root.location+Vector((-2.4,-.1,0)), hh @ Vector((.28,-.1,.74)), t, "gold", .8*(1-r)*ramp(t, a+.25, .2), .1, ramp(t, a+.25, .35)); s.lead[1].draw(s.tagA.root.location+Vector((-2.7,-.1,0)), hh @ Vector((.15,-.05,-.35)), t, "gold", .8*(1-r)*ramp(t, b+.15, .2), .1, ramp(t, b+.15, .35)); s.work.write(clamp((t-T("runs a coding"))/2.0))
        a = T("the layer above"); lift = ramp(t, x-1.0, 1.0); s.meta.title(1.0); s.rail.title(.75); s.meta.put(G(-2,-61.2,20.9+7*lift+3.5*(1-ramp(t, m-.2, 1.2))), 0, pop(t, m-.2, .7)*(1-lift)); s.rail.put(G(-2,-62.2,7.5-5*lift), 0, pop(t, m+.4, .7)*(1-lift))
        for i, (h, R) in enumerate(zip(s.H, s.R)): kk = ramp(t, a-.1+i*.08, .3)*(1-ramp(t, x-1.2, .6)); R.draw(tip(4+i), h.ring(), t, "cyan", .75*kk, .7, ramp(t, a-.1+i*.08, .6))
        # it picks what to do next, sends each piece down the right rein, and stays until every piece is done
        d0, d1, d2 = T("It decides what"), T("gives each piece"), T("sees it through"); fade = 1-ramp(t, x-.9, .6)
        for i, st in enumerate(s.stones):
            an = i/8*2*math.pi+t*.55; orbit = G(-2+9.2*math.cos(an), -61.5+2.0*math.sin(an), 16.6+2.9*math.sin(an)); k = pop(t, d0-.5+i*.05, .5); chosen = i in (0,2,4,6); j = i//2
            if chosen: u = ramp(t, d1+j*.22, .95); dst = s.H[j].root.location+Vector(((-1.25 if j < 2 else 1.25)*s.hs[j]*.75,-1.0,.95*s.hs[j])); p = arc(orbit, dst, u, .8)
            else: u = ramp(t, d1-.2, 1.2); p = orbit+Vector((0,6*u,7*u)); k *= 1-u
            st.put(p, .2*math.sin(t+i), k*fade); on = ramp(t, d0+.45+j*.12, .25) if chosen else 0; dn = ramp(t, d2+j*.13, .3); st.write(1.0, "green" if dn > .5 else "amber" if chosen else "cyan", .12+.88*on if chosen else .10)
        # one goal, start to finish
        pl, wr, rv, fx, mg, dp = (T(q) for q in ("plans the work","writes the code","reviews it","fixes it","merges it","watches CI finish")); u = ramp(t, x-.2, .9); s.goal.put(G(-2-17*(1-u),-63,12.4+2.5*(1-u)), 0, (1 if t > x-.25 else 0)*(1-ramp(t, pl+.12, .22))); s.goal.title(1.0, "amber"); C = G(-2,-63,12.6); red = ramp(t, rv+.55, .15)*(1-ramp(t, fx+.12, .15)); mu = clamp((t-mg)/.42); mu = mu*mu
        for i, k in enumerate(s.task):
            v = pop(t, pl+.12+i*.03, .7); p = C.lerp(G(s.hx[i]*.92-.2,-62.6,15.1), min(1.06, v)).lerp(C+Vector(((i % 2-.5)*2.4, .3*i, (.5-i//2)*2)), mu); k.put(p, 0, (1 if t > pl+.12 else 0)*(1 if t < mg+.42 else 0)); sp = {2: ("red" if red > .5 else "green", 1.0, 1.0 if t < fx+.12 else ramp(t, fx+.2, .45))} if i == 2 and t > rv+.55 else None; k.write(clamp((t-wr-i*.07)/.85), "cyan", .9, sp)
        [k.title(.8) for k in s.task]; s.one.title(1.0, "green" if t < dp else "gold")
        for i, R in enumerate(s.links): kk = ramp(t, pl+.5+i*.12, .2)*(1-ramp(t, mg-.05, .1)); R.draw(s.task[i].root.location+Vector((1.6,-.1,0)), s.task[i+1].root.location+Vector((-1.6,-.1,0)), t, "gold", .7*kk, .25)
        u = clamp((t-rv+.05)/.85); s.scan.location = G(-14.6+25.2*u, -63.6, 15.1); lit(s.scan, "gold", 1.0 if 0 < u < 1 else 0)
        s.puff2.at(C+Vector((0,-1,-1)), t-mg-.42, 1.0); rr = (t-mg-.42)*9; s.ring.o.hide_render = True
        if 0 < rr < 9: an = np.linspace(0, 2*math.pi, 60); s.halo(C, rr, 1-rr/9)
        tc = s.sh.K[5]; cp, cq, _ = s.sh.camera(t); lens = cp+cq @ Vector((.25,.0,-2.3)); tl = T("stone here")+.05
        if t < tc: u = clamp((t-dp+.30)/(tc-dp+.30)); p = C.lerp(lens, u*u*u)+Vector((0,0,1.6*math.sin(math.pi*u))); rz, rx = .35*math.sin(math.pi*u), .25*math.sin(math.pi*u); kk = 1.0
        else: u = clamp((t-tc)/(tl-tc)); v = 1-(1-u)**2.2; p = lens.lerp(s.land, v)+Vector((0,0,5*math.sin(math.pi*v))); rz, rx = 2*math.pi*v*(1 if u < 1 else 0), .4*math.sin(math.pi*v); kk = 1-.24*v
        s.one.put(p, rz, (pop(t, mg+.40, .35) if t > mg+.40 else 0)*kk, rx=rx); s.one.write(1.0, "green" if t < dp else "cyan", 1.0); s.puff.at(s.land+Vector((0,0,-1.8)), t-tl, 1.9)
        # the city: names light as the wave passes, blocks ride the channel, beads run along the cables
        e0 = T("stone here")
        for i, l in enumerate(s.sweep): u = (t-e0-i*.35)/2.6; l.location = s.land+Vector((9*(i-1)+10*u*(i-1), 32*max(0, u), 7.0)); l.data.energy = 2600*max(0, math.sin(math.pi*clamp(u)))
        for o, d in s.names: k = ramp(t, e0-.35+(d-4)*.035, .22); lit(o, "cyan", .10+.62*k+.5*k*max(0, 1-(t-e0+.35-(d-4)*.035)/.6))
        a = T("The large buildings"); L = np.arange(0, 90, 6.2)+((t-a)*6.5 % 6.2); s.box.set(along(s.chan, L) if t > a else np.zeros((0,3)), np.ones(len(along(s.chan, L)) if t > a else 0))
        for M, P, q, sp in ((s.am, s.amb, "Amber cables", 13), (s.vi, s.vio, "violet ones", 9)): t0 = T(q)-.1; d = (t-t0)*sp-np.arange(0, 80, 3.4); X = along(P, d) if t > t0 else np.zeros((0,3)); M.set(X)
    def halo(s, C, r, k):
        o = s.ring.o; an = np.linspace(0, 2*math.pi, s.ring.n); P = np.stack([C.x+r*np.cos(an), np.full(len(an), C.y-.2), C.z+r*np.sin(an)], 1); g = np.arange(s.ring.seg)*2*np.pi/s.ring.seg; e = np.stack([np.cos(an), 0*an, np.sin(an)], 1); V = P[:, None]+.09*(e[:, None]*np.cos(g)[None, :, None]+np.array([0,1.0,0])*np.sin(g)[None, :, None]); o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); o.data.update(); lit(o, "cyan", .9*k)
ACTS = {1: Drowned}
