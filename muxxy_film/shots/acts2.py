"""What physically happens in sections 2 to 10, phrase by phrase."""
from muxxy_film.shots import acts; from muxxy_film.characters import life; from muxxy_film.fx import ink; from muxxy_film.shots.acts import *; from muxxy_film.sets.ruin import warp as W
class Sc(Act):
    """Places things by where they sit in a storyboard frame, so every action is in view and turned to the camera."""
    more = ()
    def __init__(s, sh, c, w): s.n = sh.n; super().__init__(sh, c, w); s.points = sorted([p for p in sh.P]+[q for q in s.more if q[0]], key=lambda q: q[0]) if s.more else None
    def T(s, q, d=0.0):
        t = s.w(s.n, q); assert t is not None, (s.n, q); return t+d
    def P(s, i, x, y, d): sh = s.sh; h = 18/sh.L[i]*d; return sh.C[i]+sh.Q[i] @ Vector((x*h, y*h*.5625, -d))
    def face(s, i): f = s.sh.Q[i] @ Vector((0,0,-1)); return math.atan2(f.y, f.x)-math.pi/2, .8*math.asin(f.z)
    def turn(s, t):
        f = s.sh.camera(t)[1] @ Vector((0,0,-1)); return math.atan2(f.y, f.x)-math.pi/2, .8*math.asin(f.z)
    def slab(s, title, w, h, lines=0, seed=0, **k): return Slab(f"{(title or 'Lines').replace(chr(10), ' ')} {seed} s{s.n}", title, w, h, s.c, lines, seed, **k)
    def named(s, text, size, w, c, face="S"):
        """The letters of a name already carved in the city, ready to fill with light when it is spoken."""
        me = city.text_mesh(text, size, -.24, .03, 3); xs = [v.co.x for v in me.vertices]; k = min(1.0, w*.90/(max(xs)-min(xs))); me.transform(city.frame(c, face) @ Matrix.Diagonal((k,k,1,1)))
        for v in me.vertices: v.co = W(v.co)
        return obj(f"Lit {text}", me, s.c, [glow_mat()])
    def go(s, o, t, *K, rz=0.0, bob=.07, sd=0.0, up=0.0):
        """Move a thing through (time, place, size) stops. It turns to the camera and drifts a little. Returns its size now."""
        if t <= K[0][0]: p, k = Vector(K[0][1]), K[0][2]
        elif t >= K[-1][0]: p, k = Vector(K[-1][1]), K[-1][2]
        else:
            for (a, p0, k0), (b, p1, k1) in zip(K, K[1:]):
                if t < b: u = ease((t-a)/max(1e-3, b-a)); p = Vector(p0).lerp(Vector(p1), u)+Vector((0,0,4*up*u*(1-u))); k = k0+(k1-k0)*u; break
        z, x = s.turn(t); p = p+Vector((bob*math.sin(t*.9+sd), 0, bob*math.sin(t*1.25+sd*2)))
        if hasattr(o, "root"): o.put(p, z+rz+.05*math.sin(t*.7+sd), k, rx=x)
        else: o.location = p
        return k
    def tie(s, r, a, b, t, t0, col="cyan", k=.8, sag=.25, end=1e9, d=.4): r.draw(a, b, t, col, k*ramp(t, t0, .1)*(1-ramp(t, end, .3)), sag, ramp(t, t0, d))
    def sweep(s, o, t, a, b, t0, d=1.0, col="gold"): u = (t-t0)/d; o.location = Vector(a).lerp(Vector(b), clamp(u)); lit(o, col, 1.0 if 0 < u < 1 else 0)
    def bar(s, name, h=4.0): return boxes(name, [(-.05,.05,-.05,.05,-h/2,h/2)], s.c, [glow_mat()])
class Hand(Sc):
    """2. Each thing you can hand over comes off its standing stone. They become one goal, the Edge checks who sent it, and it goes through the arch."""
    def build(s):
        s.idea = s.slab("IDEA", 3.6, 1.7, 1, 3, size=.72); s.doc = s.slab("DESIGN", 3.0, 3.7, 8, 5, size=.60); s.iss = [s.slab("ISSUE", 2.5, 1.35, 1, 11+i, size=.56) for i in range(3)]; s.pr = s.slab("PULL REQUEST", 3.9, 2.9, 5, 9, size=.58); s.lab = s.slab("LABEL", 2.6, 1.05, 0, 0, size=.62)
        s.many = [s.slab("ISSUE", 2.2, 1.35, 1, 21+i, size=.5) for i in range(7)]; s.goal = s.slab("GOAL", 4.6, 2.2, 0, 1, size=1.35, thick=.6); s.id = s.slab("WHO YOU ARE", 4.4, 1.15, 0, 2, size=.66); s.ro = s.slab("YOUR ROLE", 4.4, 1.15, 0, 3, size=.66); s.k1, s.k2 = Mark("Known", "tick", s.c), Mark("Allowed", "tick", s.c); s.scan = s.bar("Sign-in light", 6.4); s.pf = Puff("Goal made", s.c, 2, 14)
        # the field of task sandboxes, seen from above: the main server's sandboxes first, then three rows on the added servers
        B = [tuple(o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector())/8)) for o in sorted(bpy.data.objects, key=lambda o: o.name) if o.name.startswith("Agent block") and o.name != "Agent block" and o.type == "MESH"]
        near = sorted((p for p in B if p[0] < 170), key=lambda p: (round((p[1]-143)/13), p[0])); far = sorted((p for p in B if p[0] > 170), key=lambda p: (round((p[0]-191.5)/12.5), p[1])); s.B = near+far; s.nn = len(near); s.row = [round((p[0]-191.5)/12.5) for p in far]
        s.sw = Swarm("Tasks for the field", s.c, (3.4,.8,2.5)); s.lm = [point(f"Task sandbox at work {i}", (p[0]+.6,p[1]-2.6,p[2]+3.4), s.c, (.25,.85,1) if i < s.nn else (1,.62,.25), 0, .8) for i, p in enumerate(s.B)]
        for l in s.lm: l.visible_volume_scatter = False
        s.fd = s.slab("TASK SANDBOXES", 9.4, 1.7, 0, 40, size=1.0, thick=.6); s.au = s.slab("AUTO-SCALING", 7.8, 1.7, 0, 41, size=1.0, thick=.6); s.gl = [s.slab("GOAL", 3.4, 1.6, 0, 50+i, size=.9) for i in range(6)]
    def day(s, t): return 1-.42*ramp(t, s.T("in task sandboxes")-.55, .2)          # dimmer over the field, so each light that comes on is seen
    def field(s, t):
        """One task to a sandbox. When more people bring goals, the next row of added servers takes their tasks."""
        T, P = s.T, s.P; rz, rx = s.turn(t); a = T("in task sandboxes")-.45; d = T("auto-scaling"); e = T("adds more"); m = T("more people"); X, Z = [], []
        for i, p in enumerate(s.B):
            k = i-s.nn; t0 = a+i*.035 if k < 0 else (e-.55, e+.15, m+.55)[s.row[k]]+(k % 6)*.07; u = clamp((t-t0)/1.0); land = t0+1.0
            if 0 < u < 1:
                q0 = np.array(P(2,-.9+.09*(i % 10),1.12+.05*(i % 3),22)) if k < 0 else np.array(P(2,.25+.12*(k % 6),1.12,24)) if s.row[k] < 2 else np.array(P(2,-.05+.16*(k % 6),.40,26)); q = q0+(np.array(p)+np.array((0,-2.2,3.0))-q0)*ease(u); X.append(q); Z.append(min(1, u*6)*(1-.4*u))
            s.lm[i].data.energy = (7000 if k < 0 else 9000)*ramp(t, land-.1, .3)*(1+.8*(1-ramp(t, land+.2, .7)))
        s.sw.set(np.array(X) if X else np.zeros((0,3)), np.array(Z))
        s.fd.put(P(2,-.47,.70,8.5), rz, .60*pop(t, a+.35, .4), rx=rx); s.fd.title(1.2, "cyan"); s.au.put(P(2,.50,.70,8.5), rz, .60*pop(t, d-.1, .4), rx=rx); s.au.title(1.2, "amber")
        for i, o in enumerate(s.gl): x = -.05+.16*i; t0 = m-.45+i*.09; s.go(o, t, (t0, P(2,1.25-.1*i,.14,17), 0), (t0+.55, P(2,x,.36,22), 1), (m+.45+i*.07, P(2,x,.38,24), .9), (m+.75+i*.07, P(2,x,.36,26), 0), sd=i, bob=.03); o.title(1.0, "amber")
    def at(s, t, tip):
        T, P = s.T, s.P; j = T("The Edge", -1.5); C = P(1,-.24,.22,16); a = [T(q) for q in ("An idea","A design document","Issues from","A pull request","Or a label")]; rise = lambda x, t0: ((t0-.15, P(0,x,-.05,24), 0), (t0+.75, P(0,x*1.02,.44,13), 1))
        off = lambda i, x: ((j+i*.07, P(0,x*1.02,.44,13), 1), (j+.7+i*.07, C, 0))
        s.go(s.idea, t, *rise(-.72, a[0]), *off(0,-.72), sd=1); s.idea.title(.9, "amber"); s.idea.write(clamp((t-T("in one sentence"))/.8), "amber")
        s.go(s.doc, t, *rise(-.41, a[1]), *off(1,-.41), sd=2); s.doc.title(.9); s.doc.write(clamp((t-a[1]-.4)/.9))
        for i, o in enumerate(s.iss): x, y = .13+.03*i, .60-.19*i; s.go(o, t, (a[2]-.1+i*.18, P(0,1.25,y,13), 0), (a[2]+.55+i*.18, P(0,x,y,13-.25*i), 1), (j+.14, P(0,x,y,13-.25*i), 1), (j+.84, C, 0), sd=i); o.title(.8); o.write(ramp(t, a[2]+.6+i*.15, .3), "amber")
        s.go(s.pr, t, *rise(.46, a[3]), *off(3,.46), sd=4); s.pr.title(.9); s.pr.write(clamp((t-a[3]-.4)/.9), "green", 1.0, {1: ("red",1.0,ramp(t, a[3]+.6, .3)), 3: ("red",1.0,ramp(t, a[3]+.9, .3))})
        L = P(0,.78,.50,12.5); s.go(s.lab, t, *rise(.76, a[4]), *off(4,.76), sd=5); s.lab.title(1.1, "violet")
        b = T("Muxxy takes every")                    # every issue that gets the label comes in, now and later
        for i, o in enumerate(s.many): t0 = b-.2+i*.42; k = ramp(t, t0, .3); s.go(o, t, (t0, P(0,1.3,.12-.12*(i % 3),13), 0), (t0+.7, P(0,.80,.16-.14*(i % 3),12.6), 1), (t0+1.0, P(0,.80,.16-.14*(i % 3),12.6), 1), (t0+2.0, P(0,-.02,-.02,15), .25), (t0+2.15, P(0,-.10,-.02,16), 0), sd=i); q = ramp(t, t0+.7, .15); o.title(.8, "violet" if q > .5 else "gold"); o.write(1, "violet" if q > .5 else "cyan")
        # the goal, checked and sent on
        e = T("checks who you"); g = T("The work then"); m = j+.75; s.field(t); Z = P(1,-.24,-.12,13); s.pf.at(C, t-m, 1.1); s.goal.title(1.1, "amber" if t < g else "cyan"); s.go(s.goal, t, (m-.05, C, 0), (m+.35, C, 1.1), (m+.5, C, 1.05), (e-.4, Z, .9), (g-.1, Z, .9), (g+.9, W((0,-7,8)), .85), (g+1.9, W((-2.6,12,7.6)), .85), (g+4, W((-1,46,10)), 1.0), sd=3)
        s.sweep(s.scan, t, P(1,-.55,-.08,12), P(1,.72,-.08,12), e-.1, 1.1); q = T("what your role")
        out = 1-ramp(t, g, .5)
        for o, mk, y, t0 in ((s.id, s.k1, .50, e), (s.ro, s.k2, .18, q)): p = P(1,-.70,y,13); o.put(p, s.turn(t)[0], pop(t, t0-.15, .4)*out, rx=s.turn(t)[1]); o.title(.9); mk.set(P(1,-.46,y,12.7), .95*pop(t, t0+.65, .35)*out, "green", 1.0, *s.turn(t))
class Documents(Sc):
    """3. A design, a spec and a PRD come in. One is read, its faults turn red, and Muxxy fixes them in a pull request."""
    def build(s):
        s.d = s.slab("DESIGN", 4.4, 5.3, 11, 31, size=.80); s.sp = s.slab("SPEC", 2.8, 3.3, 7, 32, size=.62); s.prd = s.slab("PRD", 2.8, 3.3, 7, 33, size=.62); s.pb = [s.slab(q, 3.1, 3.3, 6, 34+i, size=.66) for i, q in enumerate(("PLAN","BUILD"))]; s.bad = [s.slab(q, 2.9, 1.0, 0, i, size=.66) for i, q in enumerate(("WRONG","LATE","UNSAFE"))]; s.R = [Rein(f"Fault {i}", s.c, .035) for i in range(3)]; s.scan = [s.bar(f"Reading light {i}", 5.6) for i in range(2)]; s.pr = s.slab("PULL REQUEST", 4.6, 1.15, 0, 4, size=.70); s.ok = Mark("Document is good", "tick", s.c); s.loose = [boxes(f"Line that goes on {i}", [(-.7,.7,-.04,.04,-.09,.09)], s.c, [glow_mat()]) for i in range(11)]
    def at(s, t, tip):
        T, P = s.T, s.P; a = T("a technical design"); r = T("reviews the document"); f = T("it fixes"); g = T("in a pull"); r2 = T("reviews the document again"); st = T("Stop there"); go = T("Or keep going"); D0, D1 = P(0,.44,-.02,8.6), P(1,.26,.0,8.2); rz, rx = s.turn(t)
        s.go(s.d, t, (a-.3, P(0,.10,1.3,10), 0), (a+.5, P(0,.10,.12,10), .72), (r-.5, P(0,.10,.12,10), .72), (r+.3, D0, .92), (f-.6, D0, .92), (f+1.2, D1, .82), (go+.45, D1, .82), (go+1.4, P(1,.30,1.5,11), .6), (go+1.45, P(1,.30,1.5,11), 0), sd=1); s.d.title(1.0)
        for o, q, x in ((s.sp, "a spec", .44), (s.prd, "a PRD", .76)): b = T(q); s.go(o, t, (b-.3, P(0,x,1.3,10.5), 0), (b+.45, P(0,x,.12,10.5), 1), (r-.5, P(0,x,.12,10.5), 1), (r+.5, P(0,x+.3,.75,16), .8), (r+1.1, P(0,x+.5,1.2,18), 0), sd=x*5); o.title(.9); o.write(1, "cyan", .55)
        q = [T(x) for x in ("wrong","late","unsafe")]; row = (2, 5, 8); sp = {}
        for i, (o, y) in enumerate(zip(s.bad, (.38,0,-.38))):
            fx = f+.7+i*.45; k = pop(t, q[i]-.1, .35)*(1-ramp(t, fx, .3)); here = P(0,-.02,y,8.6).lerp(P(1,-.26,y*1.05,8.4), ramp(t, f-.6, 1.8)); o.put(here, rz, k, rx=rx); o.title(1.2, "red"); lp = s.d.out(s.d.lines[row[i]][0].location+Vector((0,-.42,0))); s.R[i].draw(o.out(Vector((1.42,-.62,0))) if k > .01 else here, lp, t, "red", .8*k, .06); red = q[i] < t; fixed = t > fx; sp[row[i]] = ("green" if fixed else "red", 1.0, 1.0 if not fixed else ramp(t, fx, .4)) if red else ("cyan",.7,1.0)
        up = ramp(t, go, .5); s.d.write(1-up, "green" if t > r2+1 else "cyan", .7, sp if up < .1 else None)
        h = lambda i: (P(i,.12,-.02,7.9), P(i,.78,-.02,7.9)) if i == 0 else (P(1,-.10,0,7.5), P(1,.62,0,7.5)); s.sweep(s.scan[0], t, *h(0), r+.4, 1.6); s.sweep(s.scan[1], t, *h(1), r2-.1, 1.1)
        s.pr.put(P(1,.26,-.74,7.6), rz, pop(t, g-.1, .45)*(1-ramp(t, go+.4, .4))*.8, rx=rx); s.pr.title(1.1, "green"); s.ok.set(P(1,.56,.52,7.4), 1.25*pop(t, r2+1.0, .4)*(1-ramp(t, go+.4, .4)), "green", 1.0, rz, rx)
        TW = ((T("plans it"), P(1,.02,.08,8.4)), (T("builds it"), P(1,.56,.08,8.4)))
        for o, (b, p) in zip(s.pb, TW): s.go(o, t, (b-.35, p+Vector((0,0,-.5)), 0), (b+.2, p, .95), sd=b); o.title(1.1); o.write(ramp(t, b, .7), "cyan" if o is s.pb[0] else "green", .75)
        for i, o in enumerate(s.loose): b, p = TW[i > 5]; u = clamp((t-go-i*.06)/(b+.15-go-i*.06)); v = ease(u); A = s.P(1,.20+.02*(i % 3),.42-.085*i,8.0); o.location = A.lerp(p+Vector((0,0,.8-.3*(i % 6))), v)+Vector((0,0,1.2*math.sin(math.pi*v))); o.rotation_euler = (0, .4*math.sin(u*9+i), rz); lit(o, "cyan", .95 if 0 < u < 1 else 0)
class Plan(Sc):
    """4. An agent reads the repositories and splits the goal into tasks. A second model finds a mistake in the plan. You approve it, and it goes through."""
    def build(s):
        s.ag = Seahorse("Planning agent", s.c, ("#2a6a70","#a5e8e0"), 4); s.rv = Seahorse("Plan reviewer", s.c, ("#5a1f2e","#e08a7a"), 9); s.repo = [s.slab("REPO", 3.0, 2.3, 4, 41+i, size=.62) for i in range(2)]; s.R = [Rein(f"Reading {i}", s.c, .05) for i in range(2)]; s.goal = s.slab("GOAL", 4.4, 2.1, 0, 1, size=1.3, thick=.6); s.tk = [s.slab("ABCDE"[i], 1.9, 2.0, 2, 50+i, size=.90) for i in range(5)]; s.L = [Rein(f"Order {i}", s.c, .04) for i in range(4)]; s.plan = s.slab("PLAN", 4.4, 3.9, 6, 61, size=.85); s.scan = s.bar("Plan review light", 4.2); s.ok = Mark("You approve", "tick", s.c, .24)
    def at(s, t, tip):
        T, P = s.T, s.P; a = T("a planning agent"); b = T("breaks the goal"); m = T("a second model"); h = T("hunts for mistakes"); f = T("before any code"); y = T("You approve"); w = T("From there"); rz, rx = s.turn(t); A = P(0,.33,-.44,9.0); out = 1-ramp(t, m-1.4, .6)
        s.ag.pose(A, t, 1.75*pop(t, a-.6, .6)*out, .75, 1.0 if t > a+.5 else 0, ramp(t, a-.3, .5), ramp(t, a, .3))
        for i, (o, x) in enumerate(zip(s.repo, (.58,.86))): t0 = T("your repositories")+i*.25-.3; k = s.go(o, t, (t0, P(0,x,-1.2,9.5), 0), (t0+.6, P(0,x,-.48+.08*i,9.5), 1), (m-1.6, P(0,x,-.48+.08*i,9.5), 1), (m-1.0, P(0,x,-1.3,9.5), 0), sd=i); o.title(.9); o.write(1, "cyan", .55+.4*math.sin(t*6+i*2)**2); s.tie(s.R[i], o.root.location+Vector((0,-.2,0)), A+Vector((.3,0,1.6)), t, t0+.6, "cyan", .9, .3, m-1.7)
        G = P(0,.36,.38,11.5); s.go(s.goal, t, (.2, P(0,.36,1.2,14), 0), (1.4, G, 1), (b+.25, G, 1), (b+.45, G, 0)); s.goal.title(1.1, "amber")
        one = T("each sized"); fl = m-1.4
        for i, o in enumerate(s.tk): x = -.08+.235*i; t0 = T("in order")-.35+i*.14; Q = P(0,x,.36,11.5); k0 = (1.25,.8,1.4,.7,1.1)[i]; kk = k0+(1-k0)*ramp(t, one-.1+i*.08, .35); s.go(o, t, (b+.25, G, 0), (b+.7+i*.05, G.lerp(Q, .55)+Vector((0,0,(-1)**i*1.0)), kk), (t0+.3, Q, kk), (fl, Q, kk), (fl+1.5, P(1,.46,-.10,9.8), .25), (fl+1.6, P(1,.46,-.10,9.8), 0), sd=i, bob=.05); o.title(1.0); o.write(1, "cyan", .7)
        for i, r in enumerate(s.L): s.tie(r, s.tk[i].root.location+Vector((.9,-.1,0)), s.tk[i+1].root.location+Vector((-.9,-.1,0)), t, T("in order")+.2+i*.14, "gold", .9, .12, fl-.1, .2)
        B = P(1,.46,-.10,9.6); k = s.go(s.plan, t, (m-.6, B, 0), (m, B, .95), (w-.2, B, .95), (w+.9, W((29,50.6,10.6)), .95), (w+3.0, W((60,50,12.0)), .95), sd=2); s.plan.title(1.0, "gold" if t < y+.5 else "green"); bad = t > h+.75; fx = t > f+.1; s.plan.write(ramp(t, m-.2, .6), "cyan", .8, {3: ("green" if fx else "red", 1.0, ramp(t, f+.1, .5) if fx else 1.0)} if bad else None)
        s.rv.pose(P(1,.86,-.02,8.6), t, 1.9*pop(t, m-.3, .5)*(1-ramp(t, w, .5)), 1.75, 1.0 if h < t < f+.8 else 0, ramp(t, m-.1, .5), ramp(t, m+.2, .3), "amber"); s.sweep(s.scan, t, P(1,.16,-.12,9.0), P(1,.76,-.12,9.0), h-.1, 1.0); s.ok.set(P(1,.46,-.06,8.8), 2.1*pop(t, y+.25, .4)*(1-ramp(t, w, .4)), "green", 1.0, rz, rx)
class Gates(Sc):
    """5. One task climbs through every gate in order, and each gate says its name. Then tasks that touch different files go together."""
    SG = ((62.9,50.6,8.9),(69.5,50.8,13.2),(76.0,50.9,17.9),(82.4,50.9,23.0),(88.6,50.6,28.6),(94.5,50.1,34.6)); NM = ("KILL SWITCH","OUTSIDE SYSTEMS","GOAL","BUDGET","FILES","AVAILABLE\nTASK SANDBOX")
    def build(s): s.t0 = s.slab("TASK", 3.0, 2.1, 2, 71, size=.80); s.q = [s.slab("TASK", 2.6, 1.9, 2, 72+i, size=.7) for i in range(3)]; s.tk = [Mark(f"Gate passed {i}", "tick", s.c, .22) for i in range(6)]; s.st = [s.slab(q, 5.2, 1.9 if "\n" in q else 1.15, 0, 90+i, size=.62) for i, q in enumerate(s.NM)]; s.f = [s.slab(q, 3.2, 2.1, 2, 80+i, size=.78) for i, q in enumerate(("API","UI","DATA","DOCS"))]; s.many = Swarm("Many fronts", s.c, (1.5,.6,1.0)); r = np.random.RandomState(8); s.o = np.stack([r.uniform(-16,16,70), r.uniform(-7,7,70), r.uniform(0,2.4,70)], 1); had = set(bpy.data.objects); city.carve("GATE TASK SANDBOX", [("AVAILABLE",.95,0,.60),("TASK SANDBOX",1.05,0,-.55)], 10.6, 2.5, (92.38,49.7,34.55), "W", s.c, depth=.28); [setattr(v, "co", W(v.co)) for o in set(bpy.data.objects)-had if o.type == "MESH" for v in o.data.vertices]          # the top gate's sign, in place of the older one in the city file
    def at(s, t, tip):
        T, P = s.T, s.P; rz, rx = s.turn(t); g = [T(q) for q in ("The kill switch","outside systems","the goal","its budget","the files","an available task")]; a = T("Every task"); d = T("Tasks that touch"); N = P(0,-.16,.22,14.5); F = P(0,.09,.26,9.5); S = [(-.66+.035*i, -.70+.255*i) for i in range(6)]; K = [(a-.3, N, 0), (a+.5, F, 1), (g[0]-1.0, F, 1)]; out = 1-ramp(t, d-.7, .5)
        for i, x in enumerate(g): p = P(1,S[i][0]+.33,S[i][1]+.02,6.0); K += [(x+.05, p, .32), (max(x+.1, (g[i+1] if i < 5 else x+1.1)-.45), p, .32)]
        K += [(g[5]+1.9, Vector(s.SG[5])+Vector((14,0,5)), 1.8), (g[5]+2.0, Vector(s.SG[5])+Vector((15,0,5)), 0)]; s.go(s.t0, t, *K, up=.3, sd=1, bob=.02); s.t0.title(1.1); s.t0.write(1, "cyan", .9); o0 = T("the same gates")-.3
        for i, (o, m, p) in enumerate(zip(s.st, s.tk, S)): o.put(P(1,*p,6.2), rz, .517*pop(t, g[i]-.25, .4)*out, rx=rx); o.title(1.3, "green" if t > g[i]+.45 else "gold"); m.set(Vector(s.SG[i])+Vector((-.9,6.2,1.0)), (1.6+.3*i)*pop(t, g[i]+.35, .35), "green", 1.0, rz, rx)
        for i, o in enumerate(s.q): X = P(0,.02-.23*i,-.10-.05*i,10.5+1.5*i); s.go(o, t, (o0+i*.3, N+Vector((0,0,.6*i)), 0), (o0+.6+i*.3, X, 1), (g[0]-1.2, X, 1), (g[0]-.2, X+Vector((0,0,-7)), 0), sd=i+2); o.title(.8); o.write(1, "cyan", .5)
        e = T("run at the")
        for i, o in enumerate(s.f): y = (-.48,-.12,.24,.60)[i]; s.go(o, t, (d-.2+i*.14, P(1,y,-1.2,10), 0), (d+.5+i*.14, P(1,y,-.68,10), 1), (e, P(1,y,-.68,10), 1), (e+2.6, P(1,y*.55,.42,50), 2.6), (e+2.8, P(1,y*.55,.5,54), 0), sd=i, bob=.04); o.title(1.1, ("cyan","amber","violet","green")[i]); o.write(1, ("cyan","amber","violet","green")[i], .9)
        m = T("a big goal")-.2; u = (t-m-s.o[:,2])/3.2; ok = (u > 0) & (u < 1); X = [np.array(P(1, x/16*.95*(1-.35*v), -.55+1.05*v+.02*y, 9+44*v)) for (x, y, _), v in zip(s.o[ok], u[ok])]; s.many.set(np.array(X) if len(X) else np.zeros((0,3)), np.minimum(1, u[ok]*8)*(1+1.2*u[ok]))
class Survive(Sc):
    """6. Each finished step is saved as a pearl. The server goes dark, and the task starts again from the last pearl."""
    def build(s): s.k = s.slab("TASK", 2.9, 2.0, 2, 91, size=.80); s.o = [Orb(f"Saved step {i}", s.c, .62) for i in range(6)]; s.th = [Rein(f"Saved thread {i}", s.c, .04) for i in range(5)]; s.sv = s.slab("SERVER", 3.6, 1.25, 0, 3, size=.80); s.x = Mark("Server down", "cross", s.c, .22); s.shark = life.Shark(s.c); s.ink = None
    # The bad night is a shark. The guide startles, goes pale, throws ink and is gone. The ink is the blackout, and it clears on the first saved step.
    HUNT = ((.0,(.66,.90,38)),(1.1,(.46,.62,24)),(2.0,(.34,.30,15)),(2.8,(.22,.14,9.2)),(3.5,(.72,.14,5.4)),(4.2,(1.9,.25,3.0)),(5.0,(4.4,.5,2.0)))
    def hunt(s, t):
        K = [(a, np.array(s.P(0, *p))) for a, p in s.HUNT]; i = max(0, min(len(K)-2, sum(a <= t for a, _ in K)-1)); (a, p), (b, q) = K[i], K[i+1]; u = (t-a)/(b-a); g = lambda j: (K[min(len(K)-1, j+1)][1]-K[max(0, j-1)][1])/(K[min(len(K)-1, j+1)][0]-K[max(0, j-1)][0])*(b-a); return Vector(p*(2*u**3-3*u*u+1)+g(i)*(u**3-2*u*u+u)+q*(3*u*u-2*u**3)+g(i+1)*(u**3-u*u))
    def nerves(s, t): n = s.T("a bad night"); return dict(flare=ramp(t, n+.15, .28)*(1-ramp(t, n+.62, .22)), dash=ramp(t, n+.60, .2)*(1-ramp(t, n+1.9, .7)))
    def dodge(s, t):
        n = s.T("a bad night")+.62; k = ramp(t, n, 1.0)*(1-ramp(t, n+1.7, 1.7)); q = s.sh.Q[0]; return (q @ Vector((-.40,.45,-.80)))*6.0*k, ramp(t, n, .2)*(1-ramp(t, n+1.2, .8))
    def gasp(s): r = np.random.RandomState(6); n = s.T("a bad night")+.62; return [(n+.4*x, .03+.16*y*y, *r.normal(0, 1.3, 3), 6.28*z) for x, y, z in r.rand(130, 3)]
    def day(s, t): a = s.T("a bad night"); return 1-.45*ramp(t, a+.5, .6)*(1-ramp(t, a+2.6, 1.0))
    def city(s, t): a, b = s.T("a bad night"), s.T("a server restarts"); return 1-.75*ramp(t, a+.2, .3)*(1-ramp(t, a+2.7, .7))-.8*ramp(t, b, .15)*(1-ramp(t, b+2.6, .6))
    def at(s, t, tip):
        n0 = s.T("a bad night")+.60; s.shark.o.hide_render = t > 4.9; s.shark.pose(s.hunt, min(t, 4.95))
        if s.ink is None: g = s.sh.body(n0)[0]; w = (s.sh.C[0]-g).normalized()*.85+(s.hunt(n0+.1)-g).normalized()*.35; s.ink = ink.Ink(s.c, n0, lambda b: tuple(s.sh.body(b)[0]+Vector((0,0,-.4))), w, s.sh.tide)
        s.ink.at(t, 1.5*(1-.84*ramp(t, n0+.35, 1.1))*(1-ramp(t, n0+1.3, 2.1)))
        T, P = s.T, s.P; a = T("saves every step"); r = T("a server restarts"); n = T("are not run"); c = T("the last one"); mv = ramp(t, r-1.9, 1.9); rz, rx = s.turn(t); X = [(-.62+.235*i, -.34+.035*i) for i in range(6)]; pos = [P(0,x,y+.62,13).lerp(P(1,x,y,11), mv) for x, y in X]; st = [a-.1+i*.62 for i in range(4)]; g = T("the task goes on"); st += [c+.35, c+1.0]; upv = Vector((0,0,2.1))
        i = max([0]+[j for j, x in enumerate(st) if t >= x-.45]); p = pos[max(0, i-1)].lerp(pos[i], ease((t-st[i]+.45)/.45)) if i else pos[0]; dead = ramp(t, r+.1, .5)*(1-ramp(t, g-.2, .5)); p = p+upv-Vector((0,0,2.6*dead)); s.k.put(p, rz+.10*math.sin(t)+.6*dead, pop(t, 1.0, .6), rx=rx+.5*dead); on = 1-ramp(t, r, .12)*(1-ramp(t, g-.1, .3)); s.k.title(1.1*on, "gold"); s.k.write(1, "cyan", .9*on)
        for j, (o, x) in enumerate(zip(s.o, st)): keep = 1+.35*math.sin(6*(t-n))*(n < t < n+1.4); o.set(pos[j], pop(t, x, .35), "green" if n-.1 < t and j < 4 else "cyan", .95*keep, t)
        for j, th in enumerate(s.th): s.tie(th, pos[j], pos[j+1], t, st[j+1]-.05, "cyan", .8, .1, 1e9, .25)
        s.sv.put(P(1,.0,.62,11.5), rz, pop(t, r-.5, .4)*(1-ramp(t, c+1.2, .4)), rx=rx); back = t > g-.2; s.sv.title(1.0 if back or t < r+.1 else .0, "gold"); s.x.set(P(1,.24,.62,11), 1.0*pop(t, r+.15, .3)*(1-ramp(t, g-.3, .3)), "red", 1.0, rz, rx)
class Models(Sc):
    """7. The router weighs the task and makes a pair: a model and a harness. When a run fails, the task hops to the next pair. When the judge goes dark, another one takes its place."""
    def build(s):
        s.first = [s.slab("TASK", 2.5, 1.7, 2, 101+i, size=.66) for i in range(3)]; s.fo = [Orb(f"Right model {i}", s.c, (.40,.55,.75)[i]) for i in range(3)]; s.task = s.slab("TASK", 2.4, 1.7, 3, 105, size=.60); s.dial = Dial("How hard", s.c, 1.45); L = (("#6b3f16","#e3b566"),("#1f4a55","#8fd3cf"),("#5a1f2e","#e08a7a")); s.a = [Seahorse(f"Pair {i}", s.c, L[i], i*3+2) for i in range(3)]; s.o = [Orb(f"Model {i}", s.c, (.30,.42,.60)[i]) for i in range(3)]; s.tg = [s.slab(q, 2.9, .95, 0, i, size=.60) for i, q in enumerate(("EASY","STANDARD","COMPLEX"))]
        s.x = [Mark(f"Run failed {i}", "cross", s.c, .24) for i in range(2)]; s.done = Mark("Run passed", "tick", s.c, .24); s.j = s.slab("JUDGE", 2.7, .95, 0, 7, size=.60); s.jb = s.slab("BACKUP", 2.7, .95, 0, 8, size=.60); s.jo = [Orb(f"Judge {i}", s.c, .46) for i in range(2)]; s.jx = Mark("Judge down", "cross", s.c, .22); s.l = Rein("Judging", s.c, .05); s.fl = [s.slab("TASK", 1.9, 1.3, 1, 110+i, size=.52) for i in range(5)]
    def at(s, t, tip):
        T, P = s.T, s.P; rz, rx = s.turn(t); r = T("The router"); gone = 1-ramp(t, r-1.7, .8); C = ("cyan","amber","violet")
        for i, (o, m) in enumerate(zip(s.first, s.fo)): x = (-.74,-.36,.02)[i]; s.go(o, t, (.1+i*.12, P(0,x,-1.2,11), 0), (.7+i*.12, P(0,x,-.36,11), 1), sd=i); o.put(o.root.location, o.root.rotation_euler.z, max(.001, o.root.scale.x*gone), rx=rx); o.title(.9); o.write(1, C[i], .8); t0 = T("gets the right")+i*.18; m.set(P(0,x+.25*(1-ramp(t, t0, .5)),.02+1.0*(1-ramp(t, t0, .5)),11), ramp(t, t0, .2)*gone, C[i], 1.0, t)
        # judge the task, then make the pair
        h = T("how hard"); pk = T("picks a model"); hn = T("the harness to"); pr = T("as a pair"); ez, hd, fa, nx, ti = T("Easy work"), T("Hard work"), T("a run fails"), T("the next pair"), T("the next tier"); X = (-.76,-.34,.24); Y = (-.30,-.24,-.16); Z = (.95,1.2,1.52)
        D = P(1,-.20,.10,9.5).lerp(P(1,-.03,.27,10.5), ramp(t, pk-.4, .8)); sw = .5+.46*math.sin((t-h)*5.2)*(1-ramp(t, T("task is"), .5)); jd = T("a model from another"); u = sw if t < ez-.4 else .5-.38*ramp(t, ez-.3, .4) if t < hd-.4 else .12+.74*ramp(t, hd-.3, .4) if t < T("the judging")-.8 else .86-.5*ramp(t, T("the judging")-.6, .5)+.3*math.sin((t-jd)*4)*(1-ramp(t, T("the judging")+.6, .6))
        s.dial.set(D, pop(t, h-.8, .5), u, rz, rx)
        tab = lambda i: P(1,X[i]+(.155,.175,.20)[i],Y[i]-.02,8.6); hop = lambda a, b, t0: arc(a, b, ramp(t, t0, .8), 1.3); q0 = P(1,-.60,.10,9.3); p = q0 if t < pk else q0.lerp(tab(0), ramp(t, ez-.2, .9)) if t < nx-.3 else hop(tab(0), tab(1), nx-.2) if t < ti-.2 else hop(tab(1), tab(2), ti-.1); bad0, bad1 = t > fa-.1 and t < nx+.4, T("After that")-.3 < t < ti+.5; ok = T("task allows it"); k = pop(t, h-1.0, .5)*(1-.18*ramp(t, ez-.2, .9)); s.task.put(p, rz+(.10*math.sin(t*38) if (0 < t-fa < .5) or (0 < t-T("After that")+.3 < .5) else 0), k, rx=rx); s.task.title(.9); base = ti+.6 if t > ti else nx+.6 if t > nx else ez+.8; s.task.write(clamp((t-base)/1.6) if t > ez+.6 else 1, "red" if bad0 or bad1 else "green" if t > ok else "cyan", 1.0)
        for i, (a, o, g, t0) in enumerate(zip(s.a, s.o, s.tg, (ez-.1, hn-.5, hd-.1))):
            on = pop(t, (ez-.2, pk+.1, hd-.2)[i], .5); act = 1.0 if (i == 0 and ez+.8 < t < fa) or (i == 1 and nx+.6 < t < T("After that")-.3) or (i == 2 and ti+.6 < t < ok+.4) else 0; H = P(1,X[i],Y[i],9.0); a.pose(H, t, Z[i]*on, 1.15, act, ramp(t, t0+.1, .7), ramp(t, t0+.7, .3), C[i]); src = P(1,X[i]-.5*(1-0),.5,9.0); u_ = ramp(t, (ez+.1, pk+.2, hd+.1)[i], .7); dk = H+Vector((0,0,Z[i]*2.15)); wob = .12*math.sin(t*9) if i == 1 and T("another model") < t < nx else 0; o.set(src.lerp(dk, u_)+Vector((0,0,wob)), (1+.35*(wob != 0))*ramp(t, (ez, pk, hd)[i], .2), C[i], 1.0, t)
            s.go(g, t, ((ez+.5, pr, hd+.5)[i], P(1,X[i],-1.3,8.1), 0), ((ez+.9, pr+.4, hd+.9)[i], P(1,X[i],-.80,8.1), .84), sd=i, bob=.03); g.title(1.1, C[i])
        for x, i, a, b in ((s.x[0], 0, fa, nx+.2), (s.x[1], 1, T("After that")-.3, ti+.3)): x.set(tab(i)+Vector((0,0,1.35)), 1.0*pop(t, a, .3)*(1-ramp(t, b, .3)), "red", 1.0, rz, rx)
        s.done.set(tab(2)+Vector((0,0,1.35)), 1.1*pop(t, ok, .35), "green", 1.0, rz, rx)
        # the judge fails and another one takes over
        j, bk, dn = T("The judge"), T("a backup"), T("goes down"); jp = D+Vector((0,0,.0)); A, B = P(1,-.74,.68,10.2), P(1,-.40,.68,10.2); off = t > dn-.1; live = B if t > jd+.3 else A
        for o, sl, p, t0, col, g in ((s.jo[0], s.j, A, j-.2, "red" if t > dn-.5 else "cyan", .06 if off else 1.0), (s.jo[1], s.jb, B, bk-.2, "amber", 1.0 if t > jd else .22)): sl.put(p, rz, pop(t, t0, .4), rx=rx); sl.title(.15 if (p is A and off) else 1.0); o.set(p-Vector((0,0,1.15)), pop(t, t0+.15, .4), col, g, t)
        s.jx.set(A+Vector((0,-.3,-1.15)), .85*pop(t, dn-.05, .3), "red", 1.0, rz, rx); s.l.draw(live-Vector((0,0,1.15)), D+Vector((0,0,.4)), t, "amber" if t > jd+.3 else "cyan", .9*ramp(t, j+.2, .2)*(1-(dn-.1 < t < jd+.3)), .15, 1.0)
        w = T("the work keeps")
        for i, o in enumerate(s.fl): u = clamp((t-w+.3-i*.42)/2.6); o.put(P(1,-1.25+2.6*u,-.06+.10*math.sin(u*9+i),8.0), rz, 1.0 if 0 < u < 1 else 0, rx=rx); o.title(.8); o.write(1, C[i % 3], .9)
class Sandboxes(Sc):
    """8. Work comes down, one block to a sandbox, and an agent in each starts to write. When the sandboxes are full, the added servers light and take the rest. Inside one, the keys stay out."""
    sun = (205, 15)
    def day(s, t): return 1.12
    def build(s):
        B = [tuple(o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector())/8)) for o in sorted(bpy.data.objects, key=lambda o: o.name) if o.name.startswith("Agent block") and o.name != "Agent block" and o.type == "MESH"]
        near = sorted((p for p in B if p[0] < 170 and p[1] < 175), key=lambda p: (round((p[1]-143)/13), p[0])); far = sorted((p for p in B if p[0] > 170), key=lambda p: (p[0]//12, abs(p[1]-160))); s.B = [np.array(near), np.array(far)]; r = np.random.RandomState(5)
        s.off = [np.array([i*.075 for i in range(len(near))]), np.array([i*.07 for i in range(len(far))])]; s.sw = Swarm("Work for the sandboxes", s.c, (3.4,.8,2.5)); s.lm = [[point(f"Sandbox at work {g} {i}", (p[0]+.6,p[1]-2.6,p[2]+3.4), s.c, (.25,.85,1) if g == 0 else (1,.62,.25), 0, .8) for i, p in enumerate(b) if i < (14 if g == 0 else 12)] for g, b in enumerate(s.B)]
        for l in s.lm[0]+s.lm[1]: l.visible_volume_scatter = False
        F = [p for p in near if p[1] < 150]; look = (("#6b3f16","#e3b566"),("#274a52","#bfe6da"),("#6a2230","#f0a892"),("#5a5414","#e6dc6a")); s.crew = [(Vector(p), Seahorse(f"Agent at work {i}", s.c, look[i % 4], i), s.slab("", 2.7, 2.0, 5, 140+i)) for i, p in enumerate(F)]
        s.wait = s.slab("NO ROOM", 5.2, 1.5, 0, 9, size=.95, thick=.6); s.sv = [s.slab(f"SERVER {i+1}", 6.6, 1.7, 0, 30+i, size=1.15, thick=.6) for i in range(2)]
        s.ag = Seahorse("Agent in its sandbox", s.c, look[0], 5); s.tb = s.slab("CODE", 2.5, 2.3, 7, 121, size=.52); s.key = Mark("Provider key", "key", s.c, .24); s.kt = s.slab("PROVIDER KEY", 3.3, .85, 0, 4, size=.52); s.pu = s.slab("PUSH CODE", 3.3, .95, 0, 5, size=.56); s.no = [Mark(f"Not in here {i}", "cross", s.c, .24) for i in range(2)]
    def at(s, t, tip):
        T, P = s.T, s.P; rz, rx = s.turn(t); a = T("where the code")-.7; e = T("Each run"); m = T("When there"); d = T("Muxxy can")+.3; n = T("No agent"); par = T("in parallel"); X, Z = [], []; inside = ramp(t, n-.45, .35)
        for g, (b, off, t0) in enumerate(zip(s.B, s.off, (a, d-.1))):
            for i, (p, o) in enumerate(zip(b, off)):
                land = t0+o+1.25; u = clamp((t-t0-o)/1.25); seen = ramp(t, (t0-.5+o) if g == 0 else m+.1+i*.06, .4)
                if seen > 0 and u < 1:
                    q0 = np.array((p[0], p[1]-3, 30.0)) if g == 0 else np.array(P(1,-.84+.24*(i % 8)+.02*math.sin(t*.8+i),.88-.27*(i//8)+.03*math.sin(t*1.1+i*2),12.5))
                    if g == 1: back = np.array([170+(i % 6)*3.0, 140+(i % 6)*8.0, 20+2.0*(i//6)]); q0 = q0+(back-q0)*ease((t-d+.9)/1.0)
                    q = q0+(np.array(p)+np.array((0,-2.2,3.0))-q0)*ease(u); X.append(q); Z.append(seen*(1-.5*u))
                if i < len(s.lm[g]): s.lm[g][i].data.energy = (1700 if g == 0 else 9000)*ramp(t, land-.1, .3)*(1+.7*math.sin((t-par)*9)*(par-.2 < t < par+1.6))*(1-.75*inside)
        s.sw.set(np.array(X) if X else np.zeros((0,3)), np.array(Z))
        for i, (p, h, w) in enumerate(s.crew):
            j = next(k for k, q in enumerate(s.B[0]) if abs(q[0]-p.x) < .01 and abs(q[1]-p.y) < .01); on = pop(t, a+s.off[0][j]+1.2, .4)*(1-inside); h.pose(p+Vector((-1.7,-3.4,2.6)), t, 2.5*on, 1.2, .9, 1, 1); w.put(p+Vector((1.5,-3.8,3.4)), rz, 1.25*on, rx=rx); w.write(((t-a-1.2+i*.17) % 2.4)/1.9 if t < par-.2 else ((t-par) % 1.1)/.9, "cyan")
        w = T("than room"); s.wait.put(P(1,.06,.52,10), rz, pop(t, w-.5, .35)*(1-ramp(t, d-1.0, .3)), rx=rx); s.wait.title(1.2, "red")
        for i, o in enumerate(s.sv): o.put(P(2,(-.04,.54)[i],(.56,.40)[i],15), rz, pop(t, d+i*.35, .4)*(1-inside), rx=rx); o.title(1.2, "amber")
        k = ramp(t, n-.7, .4); A = P(3,-.02,.02,12.6); s.ag.pose(A, t, 2.2*k, 1.2, 1.0 if t > n-.3 else 0, 1, 1); s.tb.put(P(3,.22,-.10,11.6), rz, k, rx=rx); s.tb.title(1.0); s.tb.write(((t-n+1) % 3.2)/2.6)
        # the key is held up in front of the glass (q brings it nearer at the same size on screen), so no brass edge crosses its name
        kx, px = T("a provider key"), T("push code"); u = ramp(t, kx-.2, .55); b = ramp(t, kx+.9, 1.6); q = .66; K = P(3,-1.1,.50,9*q).lerp(P(3,-.52,.22,10*q), u).lerp(P(3,-1.0,.9,9*q), b); on = q*ramp(t, kx-.2, .2)*(1-ramp(t, kx+1.9, .4)); s.key.set(K, 1.25*on, "gold", 1.0, rz+.6*b, rx); s.kt.put(K+Vector((0,0,-1.15*q)), rz, on, rx=rx); s.kt.title(1.0); s.no[0].set(K+Vector((0,-.25*q,0)), q*1.35*pop(t, kx+.5, .3)*(1-ramp(t, kx+1.9, .4)), "red", 1.0, rz, rx)
        u = ramp(t, px-.6, .55); b = ramp(t, px+.6, 1.4); K = P(3,1.2,-.42,9.6).lerp(P(3,.62,-.42,9.6), u).lerp(P(3,1.1,-.6,9.6), b); on = ramp(t, px-.6, .2)*(1-ramp(t, px+1.7, .4)); s.pu.put(K, rz, on, rx=rx); s.pu.title(1.0, "red" if t > px+.2 else "gold"); s.no[1].set(K+Vector((0,-.3,1.3)), 1.2*pop(t, px+.2, .3)*(1-ramp(t, px+1.7, .4)), "red", 1.0, rz, rx)
class Keys(Sc):
    """9. Requests go through the openings on the list, and the rest are stopped. The gateway holds the keys, prices each turn and checks the spend."""
    sun = (112, 32)
    def day(s, t): m = s.T("Model calls"); return .92-.06*ramp(t, m, .8)
    def dawn(s, t): return .60*math.exp(-((t-s.T("Model calls")-.1)/.55)**2)     # light through the strait
    IN = ((74.6,170.4,7.3),(75.0,180.6,7.2),(75.1,184.9,7.2)); NO = ((76.4,175.4,10.0),(75.2,187.8,8.2))
    def build(s):
        s.rq = [s.slab(q, 2.7, 1.1, 0, i, size=.58) for i, q in enumerate(("GITHUB","PACKAGES","TEMPORAL"))]; s.un = [s.slab("UNKNOWN", 2.7, 1.1, 0, 5+i, size=.58) for i in range(2)]; s.x = [Mark(f"Not on the list {i}", "cross", s.c, .26) for i in range(2)]; s.k = [Mark(f"On the list {i}", "tick", s.c, .26) for i in range(3)]; s.mc = [s.slab("MODEL CALL", 3.2, 1.1, 0, 10+i, size=.56) for i in range(3)]; s.nm = [s.named("EGRESS PROXY", 2.4, 21, (72.9,174.2,19.7), "E"), s.named("ALLOWLIST", 1.2, 21, (72.9,174.2,17.15), "E"), s.named("HTTP GATEWAY", 2.6, 22, (37.1,176,6.6), "E")]; s.key = Mark("The keys", "key", s.c, .26); s.halo = Mark("Key halo", "ring", s.c, .05); s.ag = Seahorse("Agent with no key", s.c, ("#1f4a55","#8fd3cf"), 6)
        s.ga = Gauge("Spent", "SPENT", 5.2, s.c); s.tn = [s.slab(f"TURN {i+1}" if i < 3 else "NEXT TURN", 2.3 if i < 3 else 3.1, 1.0, 0, 20+i, size=.56) for i in range(4)]; s.ok = Mark("Within budget", "tick", s.c, .24); s.scan = s.bar("Spend check", 2.4)
    def at(s, t, tip):
        T, P = s.T, s.P; rz, rx = s.turn(t); a = T("connection in"); g = T("goes through"); al = T("allows only"); m = T("Model calls"); out = 1-ramp(t, m-.2, .4)
        for i, o in enumerate(s.rq+s.un):
            x = (.0,.37,.57,.18,.76)[i]; bad = i > 2; V = Vector((s.IN+s.NO)[i]); w = P(0,x,(.10,.10,-.20,-.20,.10)[i],9.8); hit = V+Vector((2.2,0,0)); t0 = g+.1+i*.16
            if not bad: s.go(o, t, (a-.4+i*.15, P(0,x*1.3,-1.3,6), 0), (a+.4+i*.15, w, 1), (t0, w, 1), (t0+1.5, hit, 1), (t0+2.2, V-Vector((5,0,0)), .9), (t0+2.3, V-Vector((6,0,0)), 0), sd=i)
            else: s.go(o, t, (a-.4+i*.15, P(0,x*1.3,-1.3,6), 0), (a+.4+i*.15, w, 1), (t0, w, 1), (t0+1.4, hit, 1), (t0+1.7, hit+Vector((1.6,0,.4)), 1), (al+1.9, hit+Vector((2.0,0,-.6)), 1), (al+3.0, hit+Vector((2.5,0,-6)), .8), (al+3.1, hit+Vector((2.5,0,-6)), 0), sd=i)
            hitat = t0+1.4; o.title(1.1, ("red" if t > hitat else "gold") if bad else ("green" if t > t0+1.3 else "cyan"))
            if bad: s.x[i-3].set(hit+Vector((.9,0,1.7)), 1.25*pop(t, hitat, .3)*out, "red", 1.0, rz, rx)
            else: s.k[i].set(V+Vector((.9,0,5.0)), 1.25*pop(t, al-.1+i*.25, .3)*out, "green", 1.0, rz, rx)
        for o, q in zip(s.nm, ("the egress proxy", "allows only", "the HTTP Gateway")): lit(o, "gold", 1.1*ramp(t, T(q)-.1, .5))
        h = T("the HTTP Gateway"); vt = Vector((40.6,176.3,11))
        for i, o in enumerate(s.mc): t0 = m-.3+i*.35; s.go(o, t, (t0, P(0,.25-.25*i,-1.2,7), 0), (t0+.6, P(0,.22-.22*i,-.12,8.5), 1), (h-.7, P(0,.10-.1*i,.0,12), 1), (h+.9, P(1,.02+.12*i,-.05-.05*i,13), 1), (h+2.0+i*.25, vt, .9), (h+2.1+i*.25, vt, 0), sd=i); o.title(1.1, "amber")
        ks = T("the keys"); kp = P(1,-.03,.31,14); on = pop(t, ks-.35, .5)*(1-ramp(t, T("prices every")-.4, .5)); s.key.set(kp, 2.3*on, "gold", 1.0, rz, rx); s.halo.set(kp, 2.9*on*(1+.06*math.sin(t*5)), "gold", .55, rz, rx)
        n = T("no agent ever"); s.ag.pose(P(1,.72,-.36,8.5), t, 1.9*pop(t, n-.3, .4)*(1-ramp(t, T("prices every")-.3, .4)), 1.1, 0, 1, 1)
        q = T("prices every"); c_ = T("checks what"); st = T("one starts"); G = P(1,.22,.34,9.5); price = [(q+.45+i*.62) for i in range(3)]; u = sum((.16,.24,.13)[i]*ramp(t, x, .3) for i, x in enumerate(price))+.17*ramp(t, st+.35, .3); s.ga.set(G, pop(t, q-.4, .4), u, "amber", rz, rx)
        for i, o in enumerate(s.tn):
            wait = i == 3; x0 = (q-.35+i*.62) if not wait else c_-.4; stop = price[i] if not wait else st+.1; hold = P(1,.22,-.12,9.0) if not wait else P(1,.66,-.12,9.0)
            K = [(x0, P(1,1.2,-.12,9), 0), (x0+.45, hold, 1)]+([(stop, P(1,.22,-.12,9.0), 1)] if not wait else [(stop, hold, 1), (stop+.35, P(1,.22,-.12,9), 1)])+[(stop+(.55 if not wait else .9), P(1,-.35,-.05,12), .8), (stop+(.7 if not wait else 1.2), P(1,-.45,0,14), 0)]; s.go(o, t, *K, sd=i, bob=.03); o.title(1.1, "amber" if t > stop else "gold")
        s.sweep(s.scan, t, P(1,-.08,.34,9.0), P(1,.52,.34,9.0), c_, 1.0); s.ok.set(P(1,.60,.36,8.8), 1.25*pop(t, T("has spent"), .35), "green", 1.0, rz, rx)
class AnyModel(Sc):
    """10. One foundation holds up the gateway and the router, and every model call runs through it. Models from many makers plug in to one place, and they can be swapped."""
    TW = ((-6,241,26.5),(23.3,241,32),(52.5,241,24.5))
    def build(s):
        s.pl = [s.slab(q, 3.5, .95, 0, 60+i, size=.56) for i, q in enumerate(("ANTHROPIC","OPENAI","GOOGLE","AND MORE"))]; s.nw = s.slab("NEW MODEL", 3.9, 1.0, 0, 70, size=.60)
        s.gw, s.rt = s.slab("GATEWAY", 4.2, 2.2, 0, 1, size=.78, thick=.8), s.slab("ROUTER", 4.2, 2.2, 0, 2, size=.78, thick=.8); s.lib = s.slab("AI-API-UNIFIED", 6.0, 1.5, 0, 3, size=.66, thick=1.0); s.op = s.slab("OPEN SOURCE", 4.4, 1.0, 0, 4, size=.66); s.call = Motes("calls through the library", s.c, "amber", .20); s.one = s.slab("ONE INTERFACE", 6.4, 1.5, 0, 5, size=.80, thick=.8); s.o = [Orb(f"Maker {i}", s.c, (.85,.85,.85,.55,.55,1.15,1.3,1.4)[i]) for i in range(8)]; s.R = [Rein(f"Plug {i}", s.c, .06) for i in range(8)]; s.set_ = s.slab("SETTING", 3.6, 1.7, 0, 6, size=.66); s.kn = Mark("Setting knob", "ring", s.c, .16); s.keep = [s.slab(q, 3.9, 1.6, 2, 130+i, size=.60) for i, q in enumerate(("PLANS","REVIEWS","LABEL WATCH"))]; s.key = Mark("Your own key", "key", s.c, .24); s.yk = s.slab("YOUR KEY", 2.9, .9, 0, 7, size=.58)
    def at(s, t, tip):
        T, P = s.T, s.P; rz, rx = s.turn(t); g = T("the gateway"); r = T("under the router"); l = T("This is AI"); mk = T("many makers"); out = 1-ramp(t, mk-1.8, .6); F = P(0,.30,-.30,10)
        for o, x, t0 in ((s.rt, .70, r-.4),): s.go(o, t, (t0, P(0,x,1.2,10), 0), (t0+.7, P(0,x,.0,10), 1), sd=x, bob=.02); o.put(o.root.location, rz, max(.001, o.root.scale.x*out), rx=rx); o.title(1.0)
        s.lib.put(P(0,.70,-1.3,10).lerp(P(0,.70,-.31,10), ramp(t, T("The same stone")-.4, 1.0)), rz, out*(1 if t > T("The same stone")-.4 else 0), rx=rx); s.lib.title(1.25*ramp(t, l+.2, .5), "amber"); s.op.put(P(0,-.05,-.60,9.6), rz, pop(t, T("open source")-.2, .4)*out, rx=rx); s.op.title(1.0, "green")
        e = T("every model call"); X = []
        for i in range(46):
            u = ((t-e)*.62-i*.045); 
            if 0 < u < 1 and out > .5: x = -.10 if i % 2 else .70; a, b, c_ = P(0,x,.9,9.4), P(0,x,-.30,9.3), P(0,1.25,-.30+.05*(i % 3),9.3); X.append(np.array(a.lerp(b, u*2) if u < .5 else b.lerp(c_, u*2-1)))
        s.call.set(np.array(X) if X else np.zeros((0,3)))
        # models from many makers plug in to one interface
        I = P(1,.0,-.22,12); s.one.put(I, rz, pop(t, mk+.3, .5), rx=rx); s.one.title(1.1, "amber"); nm = [T("Anthropic"), T("OpenAI"), T("Google"), T("And more"), T("And more")+.3]; seat = [(-.46,.24),(-.13,.38),(.25,.38),(.58,.24),(.84,.06)]; tied = T("never tied"); b1 = T("a better model"); cs = T("change a setting"); again = [T("will change"), T("again and"), T("and again")+.25]; rd = T("What you build"); col = ("cyan","green","amber","violet","cyan","gold","green","violet")
        frm = [Vector(q) for q in s.TW]+[P(1,.9,.5,60), P(1,1.1,.3,55)]; use = [0,1,2] ; cur = 1 if t < cs+.2 else 5 if t < again[0]+.1 else 6 if t < again[1]+.35 else 7 if t < again[2]+.1 else 5
        for i, o in enumerate(s.o):
            if i < 5: st = P(1,*seat[i],12.5); u = ramp(t, nm[i]-.1, 1.1); p = frm[i].lerp(st, u); k = ramp(t, nm[i]-.15, .25)*(2.2-1.2*u)
            else: t0 = (b1-.1, again[0]-.5, again[1]-.4)[i-5]; st = P(1,*((.06,.66),(-.50,.68),(.56,.68))[i-5],12.5); p = P(1,-.1+.2*(i-5),-1.0,30).lerp(st, ramp(t, t0, 1.1)); k = ramp(t, t0, .3)
            sel = i == cur; plug = (nm[i]+1.0) if i < 5 else 0; free = tied-.2 < t < b1; live = (t > plug and t < tied and i < 5) or (free and i < 5 and int((t-tied+.2)*2.6) % 5 == i) or (t >= b1 and sel); o.set(p+Vector((0,0,.12*math.sin(t*1.4+i))), k*(1.18 if live else 1), col[i], 1.0 if live or t < plug+.1 else .30, t); s.R[i].draw(I+Vector((0,0,.8)), p-Vector((0,0,1.75 if i < 4 else .8)), t, col[i], .95 if live else 0, .5)
            if i < 4: s.pl[i].put(p+Vector((0,-.2,-1.45+.12*math.sin(t*1.4+i))), rz, pop(t, nm[i]+.25, .4), rx=rx); s.pl[i].title(1.1 if live or t < nm[i]+1.6 else .7, "gold")
        s.nw.put(P(1,.37,.72,11.8), rz, pop(t, b1+.5, .4)*(1-ramp(t, again[0]-.6, .3)), rx=rx); s.nw.title(1.2, "gold")
        q = T("Your plans"); S_ = P(1,.68,-.36,10.5); s.set_.put(S_, rz, pop(t, cs-.5, .4)*(1-ramp(t, q-.1, .4)), rx=rx); s.set_.title(1.0); s.kn.set(S_+Vector((0,-.35,-.0))+Vector((math.cos(rz),math.sin(rz),0))*(-1.0+2.0*ramp(t, cs+.05, .3))+Vector((0,0,-.35)), .26*(t > cs-.2)*(1-ramp(t, q-.2, .3)), "green" if t > cs+.3 else "amber", 1.0, rz, rx)
        for i, o in enumerate(s.keep): t0 = T(("Your plans","your reviews","your label")[i]); o.put(P(1,-.62+.62*i,-.70,10.5), rz, pop(t, t0-.15, .4), rx=rx); o.title(1.0+.3*(t > rd)); o.write(.35+.65*abs(math.sin((t-t0)*.9)), "green" if t > rd else "cyan", 1.0)
        kb = T("bring your"); u = ramp(t, kb-.1, 1.5); on = ramp(t, kb-.2, .25)*(1-ramp(t, kb+1.6, .3)); K = P(1,1.0,.0,9).lerp(I+Vector((0,-.6,0)), u); s.key.set(K, 1.3*on, "gold", 1.0, rz, rx); s.yk.put(K+Vector((0,0,-1.1)), rz, on, rx=rx); s.yk.title(1.0)
class OpenPR(Sc):
    """11. The lines of a pull request write themselves, and it is stamped and sent. The checks tick. One fails, and an agent takes the log and fixes it."""
    def build(s): s.pr = s.slab("PULL REQUEST", 4.2, 3.4, 7, 141, size=.66); s.ck = [s.slab(q, 3.0, 1.0, 0, i, size=.62) for i, q in enumerate(("BUILD","LINT","TESTS","TYPES"))]; s.k = [Mark(f"Check {i}", "tick", s.c, .24) for i in range(4)]; s.x = Mark("Check failed", "cross", s.c, .24); s.log = s.slab("LOG", 2.6, 2.4, 6, 145, size=.62); s.ag = Seahorse("Fix run", s.c, ("#6b3f16","#e3b566"), 8)
    def at(s, t, tip):
        T, P = s.T, s.P; rz, rx = s.turn(t); o0 = T("opens the pull"); c_ = T("own checks"); f = T("one fails"); r = T("a fix run"); l = T("the failed job's"); e = T("own log"); s.go(s.pr, t, (.2, P(0,-.34,-1.3,9), 0), (.9, P(0,-.34,.05,9), 1), (c_-1.0, P(0,-.34,.05,9), 1), (c_+.5, P(1,-.42,-.02,9.5), 1), sd=1); s.pr.title(1.1, "green" if t > o0+.9 else "gold"); fx = t > e; bad = t > f+.05; s.pr.write(clamp((t-.7)/1.6), "cyan", .8, {4: ("green" if fx else "red", 1.0, 1.0)} if bad else None)
        for i, (o, k) in enumerate(zip(s.ck, s.k)): p = P(1,.05,.217-.155*i,10); o.put(p, rz, .80*pop(t, c_-.2+i*.12, .4), rx=rx); o.title(1.0, "red" if i == 2 and bad and not fx else "gold"); at_ = c_+.35+i*.22 if i != 2 else e+.1; k.set(P(1,.25,.217-.155*i,9.8), .78*pop(t, at_, .3), "green", 1.0, rz, rx)
        s.x.set(P(1,.25,-.093,9.8), .78*pop(t, f, .3)*(1-ramp(t, e-.05, .15)), "red", 1.0, rz, rx); s.go(s.log, t, (l-.5, P(1,.10,-.13,9.6), 0), (l+.25, P(1,-.45,-.69,8.8), 1), sd=2); s.log.title(1.0, "red" if t < e else "green"); s.log.write(clamp((t-l+.2)/.9), "amber", .9, {3: ("red",1.0,1.0)}); s.ag.pose(P(1,-.83,-.22,8.4), t, 2.1*pop(t, r-.3, .5), -1.4, 1.0 if t > l else 0, ramp(t, r-.1, .5), ramp(t, r+.3, .3))
class Review(Sc):
    """12. Another model asks one question, and the scales answer. The fault is fixed and read again. Small findings drift off as issues. Then the same for a person's pull request."""
    def build(s):
        s.ch = s.slab("CHANGE", 4.0, 3.6, 7, 151, size=.76); s.rv = Seahorse("Reviewer", s.c, ("#5a1f2e","#e08a7a"), 3); s.q = s.slab("DOES IT MAKE MAIN WORSE?", 9.4, 1.25, 0, 1, size=.72); s.scan = [s.bar(f"Review light {i}", 4.0) for i in range(2)]; s.ok = Mark("Review passed", "tick", s.c, .26); s.no = Mark("It would", "cross", s.c, .24); s.sm = [s.slab("ISSUE", 2.1, 1.1, 1, 160+i, size=.52) for i in range(3)]; s.lt = s.slab("LATER GOAL", 4.0, 1.1, 0, 2, size=.62); s.step = [s.slab(q, 2.9, 1.0, 0, 5+i, size=.60) for i, q in enumerate(("REVIEW","COMMENT","FIX","MERGE"))]; s.sk = [Mark(f"Step {i}", "tick", s.c, .22) for i in range(4)]; s.stop = Mark("Where it stops", "ring", s.c, .07)
    def at(s, t, tip):
        T, P = s.T, s.P; rz, rx = s.turn(t); a = T("a different model"); r = T("reviews the change"); q = T("one question"); w = T("If it would"); f = T("Muxxy fixes it"); r2 = T("reviews it again"); sm = T("Smaller findings"); no = T("never hold"); be = T("They become"); pe = T("a person wrote"); C = P(0,-.36,-.06,9.2); s.go(s.ch, t, (.1, P(0,-.36,-1.3,9.2), 0), (.8, C, 1), (no-.2, C, 1), (no+1.2, Vector((-72,150,9)), 1), (no+2.3, Vector((-82,150,9)), 1), (no+2.4, Vector((-83,150,9)), 0), sd=1); s.ch.title(1.0, "green" if t > r2+.9 else "gold"); bad = t > w; fx = t > f+.1; small = {i: ("amber", .9 if t < sm+.2 else 0, 1.0) for i in (0, 6)} if t > r2 else {}; s.ch.write(1, "cyan", .7, {**small, 3: ("green" if fx else "red", 1.0, ramp(t, f+.1, .5) if fx else 1.0)} if bad else None)
        s.rv.pose(P(0,-.80,-.08,8.8), t, 2.1*pop(t, a-.3, .5)*(1-ramp(t, sm, .6)), -1.4, 1.0 if r < t < q or r2 < t < r2+.8 else 0, 1, ramp(t, a, .3), "amber"); s.sweep(s.scan[0], t, P(0,-.62,-.06,8.6), P(0,-.10,-.06,8.6), r-.1, 1.0); s.sweep(s.scan[1], t, P(0,-.62,-.06,8.6), P(0,-.10,-.06,8.6), r2-.1, .8); s.q.put(P(0,-.42,-.70,9.4), rz, .84*pop(t, q-.2, .5)*(1-ramp(t, sm-.3, .4)), rx=rx); s.q.title(1.2 if t < f else .5, "amber" if t < w else "red" if t < f else "green"); s.no.set(P(0,-.10,.28,8.6), 1.1*pop(t, w, .3)*(1-ramp(t, f, .2)), "red", 1.0, rz, rx); s.ok.set(P(0,-.10,.28,8.6), 1.2*pop(t, r2+.8, .35)*(1-ramp(t, no-.2, .3)), "green", 1.0, rz, rx)
        L = P(0,-.42,.40,11)
        for i, o in enumerate(s.sm): t0 = sm-.1+i*.22; s.go(o, t, (t0, P(0,-.40+.05*i,-.25+.2*i,8.9), 0), (t0+.6, P(0,-.76+.32*i,-.56,7.4), .84), (no+.6+i*.1, P(0,-.76+.32*i,-.52,7.4), .84), (no+1.4+i*.1, P(0,-.74+.32*i,-.12,8.8), 1.15), (be-.1+i*.2, P(0,-.74+.32*i,-.10,8.8), 1.15), (be+1.0+i*.2, L+Vector((0,0,-1.4)), .8), (be+1.3+i*.2, L, 0), sd=i); o.title(1.0, "amber"); o.write(1, "amber", .9)
        s.lt.put(L, rz, pop(t, be+.2, .4)*(1-ramp(t, pe-1.4, .5)), rx=rx); s.lt.title(1.1, "amber"); w4 = [T(x) for x in ("It can review","comment on","fix it and","merge it You")]; w4[2] = T("comment on it")+1.0; st = T("where it stops"); S_ = lambda i: P(1,-.69+.46*i,.60,9.4); sel = 3 if t < T("You choose") else 3-1.0*ramp(t, T("You choose"), .5)-1.0*ramp(t, T("You choose")+.75, .4)+1.0*ramp(t, st+.35, .4); keep = int(round(sel))
        for i, (o, k) in enumerate(zip(s.step, s.sk)): o.put(S_(i), rz, pop(t, T("the same for")+.2+i*.12, .4) if t > T("the same for") else 0, rx=rx); past = t > T("You choose")+.2 and i > keep; o.title(.12 if past else 1.3 if t > w4[i] else .5, "green" if t > w4[i] else "gold"); k.set(S_(i)-Vector((0,0,1.0)), .75*pop(t, w4[i]+.15, .3)*(0 if past else 1), "green", 1.0, rz, rx)
        s.stop.set(P(1,-.69,.60,8.5).lerp(P(1,.69,.60,8.5), sel/3), 1.68*pop(t, T("You choose")-.2, .35), "amber", 1.0, rz, rx); s.stop.root.scale.z = max(.001, s.stop.root.scale.z*.45)
class Live(Sc):
    """13. The change merges. CI passes on the merge: its lantern flares and its sign turns green, and only then does the task get its tick. Then the wall grows, one block at a time, through day and night."""
    def build(s): s.tk = s.slab("TASK", 3.8, 2.5, 3, 171, size=.95); s.ok = Mark("Live", "tick", s.c, .26); s.R = Rein("CI reports", s.c, .09); s.ci = s.slab("CI PASSED", 5.2, 1.5, 0, 6, size=.92, thick=.6); s.pre = Mark("Clean review", "tick", s.c, .26); s.b = [s.slab("MERGED", 3.6, 2.5, 4, 180+i, size=.66, thick=1.4) for i in range(7)]; s.pf = [Puff(f"Seat {i}", s.c, i, 8) for i in range(3)]; s.lp = Vector((-151,148.6,45)); s.fl = point("Lantern flare", (-146.5,148.6,45), s.c, (1,.80,.42), 0, 1.5)
    def day(s, t): m = s.T("day and night"); return 1-.88*ramp(t, m-.9, .7)*(1-ramp(t, m+.45, .8))
    def at(s, t, tip):
        T, P = s.T, s.P; rz, rx = s.turn(t); c_ = T("a clean review"); d = T("The task is"); r = T("passes on the"); one = T("one pull request"); pr = bpy.data.objects["Pull request"].location; s.pre.set(pr+Vector((1.0,-.2,3.4)), 1.7*pop(t, c_+.1, .4)*(1-ramp(t, d-.6, .5)), "green", 1.0, rz, rx)
        s.go(s.tk, t, (d-.7, P(1,-.55,-1.3,9.5), 0), (d+.2, P(1,-.52,-.12,9.5), 1), (one-.2, P(1,-.52,-.12,9.5), 1), (one+.6, P(1,-.6,-1.4,9.5), 0), sd=1); s.tk.title(1.1, "green" if t > r+.7 else "gold"); s.tk.write(1, "green" if t > r+.7 else "cyan", .8); live = ramp(t, r-.1, .25); s.fl.data.energy = 60000*live*(.30+1.3*math.exp(-max(0, t-r)*2.2)); s.R.draw(s.lp, P(1,-.31,.14,9.1), t, "gold", 1.1*live*(1-ramp(t, one-.4, .4)), -1.0, ramp(t, r-.1, .6)); s.ok.set(P(1,-.30,.12,9.0), 1.5*pop(t, r+.6, .35)*(1-ramp(t, one-.2, .4)), "green", 1.0, rz, rx); q = T("CI passes"); s.ci.put(P(1,.27,.52,9.3), rz, pop(t, q-.1, .4)*(1-ramp(t, one-.2, .4)), rx=rx); s.ci.title(1.3, "green" if t > r+.1 else "gold")
        for i, o in enumerate(s.b): t0 = T("Main gets")+.1+i*.52; y = 134+3.0*i; end = Vector((-124.5+(i % 2)*-1.5, y+4*(i % 2), 24.6)); s.go(o, t, (t0, P(1,.10+.06*i,-.9,8), 0), (t0+.25, P(1,.05+.06*i,-.35,12), 1), (t0+1.1, end+Vector((0,0,5)), 1.1), (t0+1.45, end, 1.1), sd=i, bob=0); o.title(1.0, "gold"); o.write(1, "cyan", .8)
        for i, q in enumerate(s.pf): k = 2*i; q.at(Vector((-123,134+3.0*k,23)), t-(T("Main gets")+.1+k*.52+1.42), 1.3)
acts.ACTS.update({2: Hand, 3: Documents, 4: Plan, 5: Gates, 6: Survive, 7: Models, 8: Sandboxes, 9: Keys, 10: AnyModel, 11: OpenPR, 12: Review, 13: Live})
