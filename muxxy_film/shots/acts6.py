"""What physically happens in section 22, phrase by phrase. It was added after the others, so it has its own file."""
from muxxy_film.shots import acts; from muxxy_film.shots.acts2 import *; from muxxy_film.shots.acts2 import Sc
def where(t, *K):
    """The place and size at time t, through (time, place, size) stops."""
    if t <= K[0][0]: return Vector(K[0][1]), K[0][2]
    for (a, p, k), (b, q, l) in zip(K, K[1:]):
        if t < b: u = ease((t-a)/max(1e-3, b-a)); return Vector(p).lerp(Vector(q), u), k+(l-k)*u
    return Vector(K[-1][1]), K[-1][2]
class Talk(Sc):
    """22. The Talk with Muxxy button is pressed, and stays on while page after page lifts away behind it. Your voice is an amber wave, and Muxxy's is a violet one. What you ask for happens: answers come, a form fills in, a plan is approved, work stops, and a change waits for your yes. Then you talk over Muxxy, and the violet wave falls."""
    sun = (302, 33); BARS = 19; spots = False          # what he points at here glows by itself
    def build(s):
        T, P = s.T, s.P; s.tb = TalkButton("Talk button", 4.4, s.c); s.sg = s.slab("TALK WITH MUXXY", 8.2, 1.5, 0, 4, size=.92, thick=.6); s.ss = s.slab("SPEECH TO SPEECH", 8.2, 1.5, 0, 5, size=.90, thick=.6)
        s.pg = [s.slab(q, 7.4, 7.2, 6, 400+i, size=1.0) for i, q in enumerate(("OVERVIEW","GOALS","REPOS","HEALTH"))]
        s.v, s.w2 = ([boxes(f"{q} {i}", [(-.10,.10,-.06,.06,-1,1)], s.c, [glow_mat()]) for i in range(s.BARS)] for q in ("Your voice","The voice of Muxxy")); s.say, s.ans = Motes("your words", s.c, "amber", .095), Motes("the answer", s.c, "violet", .095)
        for q in ("your words","the answer"): next(x for x in bpy.data.materials[f"Mote {q}"].node_tree.nodes if x.type == "EMISSION").inputs["Strength"].default_value = 2.4
        s.nd = [s.slab(q, w, h, 0, 410+i, size=z, thick=.6) for i, (q, w, h, z) in enumerate((("NEEDS YOU",5.6,1.5,1.0),("APPROVE A PLAN",6.0,1.2,.72),("MERGE A CHANGE",6.0,1.2,.72)))]
        s.any = [s.slab(q, 3.0, 2.3, 2, 420+i, size=.86) for i, q in enumerate(("GOAL","PLAN","TASK"))]; s.fm = s.slab("NEW GOAL", 5.6, 4.5, 5, 431, size=.86)
        s.do = [s.slab(q, 3.0, 2.5, 3, 440+i, size=z) for i, (q, z) in enumerate((("PLAN",.86),("WORK",.86),("CHANGE",.66)))]; s.k = Mark("Plan approved", "tick", s.c, .24); s.ps = Group("Paused", s.c); o = s.ps.add(boxes("Pause bars", [(-.36,-.12,-.06,.06,-.5,.5),(.12,.36,-.06,.06,-.5,.5)], s.c, [glow_mat()])); o["mark"] = 1; s.pso = o
        s.ask = s.slab("MERGE IT?", 5.4, 1.6, 0, 450, size=1.05, thick=.6); s.yes = s.slab("YES", 2.8, 1.4, 0, 451, size=1.0, thick=.6); s.mg = s.slab("MERGED", 3.6, 2.5, 3, 452, size=.78); s.k2 = Mark("Merged on your word", "tick", s.c, .24); s.ls = s.slab("LISTENING", 5.8, 1.5, 0, 453, size=.95, thick=.6)
        s.h = T("Press Talk")+.55; s.cut = T("at any time")+.12
        # who is speaking, and when
        s.you = [(T("You talk")-.05, T("and Muxxy talks")+.05), (T("Ask what")-.05, T("needs you")+.40), (T("Ask about")-.05, T("or task")+.75), (T("Say make")-.05, T("new goal")+.45), (T("fills in")-.35, T("you answer")+.60), (T("Tell it")-.05, T("change Before")+.45), (T("yes Talk")-.12, T("yes Talk")+.35), (s.cut-.12, s.sh.end+1)]
        s.bot = [(T("Muxxy talks back")-.05, T("back Ask")+.60), (T("needs you")+.10, T("Ask about")+.10), (T("it asks")-.05, T("and waits")-.05), (T("Talk over")-.35, s.cut)]
        s.more = [(T("Press Talk")-.1, P(0,.30,-.08,15), "the button"), (T("Muxxy talks back"), P(1,.10,-.05,15), "its answer"), (T("any goal"), P(2,.05,.12,15.5), "GOAL"), (T("approve the"), P(4,.05,.10,15.5), "PLAN"), (T("it asks"), P(4,.20,.42,15), "MERGE IT?")]
        s.pools = [(P(0,-.55,.10,12.5), 7, 1.35), (P(0,.36,.0,11), 8, 1.2), (P(2,.34,.15,11.5), 9, 1.2), (P(5,.40,.0,11), 8, 1.2)]
    def day(s, t): return .82
    def on(s, L, t, d=.12): return max([ramp(t, a, d)*(1-ramp(t, b, d)) for a, b in L]+[0.0])
    def wave(s, B, a, b, t, L, col, k, seed, rz, rx, fall=None):
        """A row of bars from a to b that rise and fall with a voice. The sound starts at a and runs along the row. After `fall`, the bars drop."""
        n = len(B); u_ = max(0.0, t-fall) if fall else 0.0
        for i, o in enumerate(B):
            u = i/(n-1); e = s.on(L, (min(t, fall) if fall else t)-u*.30, .16); z = .10+1.45*e*(.30+.70*abs(math.sin(t*8.3+i*1.9+seed)*math.sin(t*3.7+i*.83+seed*2)))*math.sin(math.pi*(i+.7)/(n+.4))**.6; o.location = Vector(a).lerp(Vector(b), u)+Vector((0,0,-5.5*u_*u_*(.7+.6*((i*7) % 5)/5))); o.rotation_euler = (rx, u_*1.4*(1 if i % 2 else -1), rz); o.scale = (1, 1, z); lit(o, col, k*.46*e*(1-ramp(u_, .15, .55)))
    def stream(s, m, a, b, t, L, high=1.0):
        """Beads that carry words from a to b while somebody speaks."""
        X = []
        for t0, t1 in L:
            for j in range(int(max(0, t1-t0)/.13)+1): u = (t-t0-j*.13)/.75; X += [arc(a, b, ease(u), high*(.7+.5*math.sin(j*2.4)))] if 0 < u < 1 else []
        return X
    def at(s, t, tip):
        T, P = s.T, s.P; rz, rx = s.turn(t); f = s.sh.camera(t)[1] @ Vector((0,0,-1)); g = s.sh.body(t)[0]; mouth = g+Vector((0,-.6,-.2)); b0 = T("by talking")-.25; th = T("This is"); aw, ab = T("Ask what"), T("Ask about"); sy = T("Say make"); tl = T("Tell it"); bm_ = T("Before a merge"); ov = T("Talk over"); you, bot = s.on(s.you, t), s.on(s.bot, t)
        # the button: beside the guide, then under whatever is being talked about, then back
        p, k = where(t, (th-.35, P(0,.36,-.06,11), 1.25), (th+.55, P(1,.64,.0,11), .95), (aw-.75, P(1,.64,.0,11), .95), (aw+.15, P(2,.35,-.73,11), .58), (sy-.6, P(2,.35,-.73,11), .58), (sy+.4, P(3,.35,-.73,11), .58), (tl-.6, P(3,.35,-.73,11), .58), (tl+.4, P(4,.35,-.73,11), .58), (ov+.25, P(4,.35,-.73,11), .58), (ov+1.05, P(5,.64,.0,11), .95)); s.btn = p
        live = t > s.h; beat = lambda i: .12+.88*abs(math.sin(t*6.2-i*.9)); sh_ = lambda e, o: 1-.70*live*(o*(1-e)); a_, r_ = sh_(you, max(bot, you)), sh_(bot, max(bot, you)); s.tb.set(p+f*.45*math.exp(-((t-s.h)/.11)**2), k*pop(t, b0, .5), rz, rx, ramp(t, s.h, .2), ((t-s.h) % 1.4)/1.4 if live and bot < .5 else 1.0, {"person": a_, "person-wave-1": a_*(1-you*(1-beat(0))), "person-wave-2": a_*(1-you*(1-beat(1))), "robot": r_, "robot-wave-1": r_*(1-bot*(1-beat(0))), "robot-wave-2": r_*(1-bot*(1-beat(1)))})
        an = T("on any"); s.sg.put(P(0,.36,.52,11), rz, pop(t, T("run Muxxy")-.2, .5)*(1-ramp(t, an-.55, .3)), rx=rx); s.sg.title(1.2, "gold")
        # a stack of pages stands behind the button. One after another lifts away, and the button stays
        for i, o in enumerate(s.pg):
            last = i == len(s.pg)-1; t0 = an-.35; go = an+.17+i*.50; x = P(0,.36,.02,17+.55*i); u = ramp(t, go, .38); o.put(x+Vector((0,0,0 if last else 13*u*u)), rz, 1.3*pop(t, t0+.03*i, .3)*((1-ramp(t, th-.35, .35)) if last else 1.0 if u < 1 else 0), rx=rx); o.title(1.2, "gold"); o.write(1, "cyan", .5)
        # speech to speech
        s.ss.put(P(1,.33,.58,11), rz, pop(t, T("speech to speech")-.1, .4)*(1-ramp(t, aw-.65, .35)), rx=rx); s.ss.title(1.2, "gold"); row = max(ramp(t, th+.2, .4)*(1-ramp(t, aw-.7, .3)), ramp(t, ov-.1, .3)); i = 5 if t > ov-1 else 1; A, B = P(i,.33,.0,11), P(i,-.24,.0,11); late = t > ov-1
        s.wave(s.v, A, B, t, [q for q in s.you if (q[0] > ov) == late], "amber", row, 1.0, rz, rx); s.wave(s.w2, B+f*.25, A+f*.25, t, [q for q in s.bot if (q[0] > ov-1) == late], "violet", row*(1 if late or t > T("Muxxy talks back")-.2 else 0), 2.6, rz, rx, s.cut if late else None)
        # what needs you
        n_ = T("needs you"); q = 1-ramp(t, T("any goal")+.05, .3)
        for i, (o, y, z, c_) in enumerate(zip(s.nd, (.60,.25,-.04), (11,11,11), ("amber","gold","gold"))): o.put(P(2,.35,y,z), rz, .86*pop(t, n_-.05+i*.20, .35)*q, rx=rx); o.title(1.25, c_)
        for i, (o, w) in enumerate(zip(s.any, ("goal plan","plan or","task Say"))): t0 = T(w); o.put(P(2,-.02+.37*i,.18,12), rz, .84*pop(t, max(t0-.22, T("any goal")+.25), .35)*(1-ramp(t, sy-.45, .3)), rx=rx); o.title(1.2, "gold"); o.write(clamp((t-t0-.1)/.6), "violet", 1.0)
        # a form that fills in
        t0 = T("fills in"); full = t0+1.75; s.fm.put(P(3,.35,.16,11), rz, pop(t, T("new goal")-.35, .45)*(1-ramp(t, tl-.30, .35)), rx=rx); s.fm.title(1.2, "green" if t > full else "gold"); s.fm.write(clamp((t-t0+.05)/1.75), "green" if t > full else "amber", 1.0)
        # approve, pause, merge
        ap, pa, me_ = T("approve the")+.42, T("pause the")+.40, T("merge the")+.15; X = [P(4,-.02+.37*i,.14,12) for i in range(3)]; out = 1-ramp(t, bm_-.35, .35); C = P(4,.35,-.05,10.8); y_ = T("yes Talk"); done = y_+.42
        for i, o in enumerate(s.do[:2]): still = i == 1 and t > pa; o.put(X[i]+Vector((0,0,0 if still else .10*math.sin(t*2.1+i))), rz, .84*pop(t, tl-.1+i*.12, .4)*out, rx=rx); o.title(1.2, "green" if i == 0 and t > ap else "amber" if still else "gold"); o.write(1, "green" if t > ap else "cyan", .9) if i == 0 else o.write(((min(t, pa)-tl)*.8) % 1.0+.05, "amber" if still else "cyan", 1.0)
        corner = Vector((math.cos(rz), math.sin(rz), 0))*1.05-f*.8+Vector((0,0,1.25)); s.k.set(X[0]+corner, .95*pop(t, ap, .3)*out, "green", 1.0, rz, rx); s.ps.put(X[1]+corner, rz, 1.0*pop(t, pa, .3)*out, rx=rx); lit(s.pso, "amber", 1.1 if t > pa and out > .02 else 0)
        o = s.do[2]; s.go(o, t, (tl+.14, X[2], 0), (tl+.54, X[2], .84), (bm_-.35, X[2], .84), (bm_+.40, C, 1.30), (done-.05, C, 1.30), (done, C, 0), sd=2, bob=.05 if t < bm_ else .0); o.title(1.2, "violet" if t > me_ else "gold"); o.write(1, "violet" if t > me_ else "cyan", .9 if t < bm_ else .45)
        s.ask.put(P(4,.35,.60,10.8), rz, pop(t, T("it asks")-.05, .4)*(1-ramp(t, done-.05, .3)), rx=rx); s.ask.title(1.2+.35*math.sin((t-T("it asks"))*4.2), "violet"); Y0 = P(4,.35,-.22,10.0); s.go(s.yes, t, (y_-.10, Y0, 0), (y_+.12, Y0, 1.0), (y_+.24, Y0, 1.0), (done, C+f*-.7, .5), (done+.05, C, 0), bob=0); s.yes.title(1.5, "amber")
        M = P(5,.62,.62,11.5); s.go(s.mg, t, (done-.05, C, 0), (done+.10, C, 1.12), (ov+.05, C, 1.12), (ov+.60, M, .85), (T("stops to")-.35, M, .85), (T("stops to"), M+Vector((0,0,1.5)), 0), sd=4, bob=.05); s.mg.title(1.3, "green"); s.mg.write(1, "green", .9); s.k2.set(s.mg.out(Vector((1.35,-.5,1.0))), 1.0*s.mg.root.scale.x*pop(t, done+.10, .3), "green", 1.0, rz, rx)
        s.ls.put(P(5,.33,.58,11), rz, pop(t, T("stops to")+.05, .4), rx=rx); s.ls.title(1.25, "cyan")
        # the words themselves, from the button to what they act on, and from the guide to its answers
        top = p+Vector((0,0,.7*k)); X_ = []
        for (a, b), to in zip(s.you[1:6], (mouth, mouth, P(3,.35,.10,11), P(3,.35,.05,11), None)): X_ += s.stream(s.say, top, to if to is not None else (X[0] if t < T("pause the")-.2 else X[1] if t < T("merge the")-.2 else X[2]), t, [(a, b)])
        X_ += s.stream(s.say, top, C, t, [s.you[6]]); s.say.set(np.array([tuple(x) for x in X_]) if X_ else np.zeros((0,3))); Y_ = s.stream(s.ans, mouth, P(2,.12,.30,11), t, [s.bot[1]])+s.stream(s.ans, mouth, P(4,.10,.52,10.8), t, [s.bot[2]])+[x for w, i in (("goal plan",0),("plan or",1),("task Say",2)) for x in s.stream(s.ans, mouth, P(2,-.02+.37*i,.10,12), t, [(T(w)-.45, T(w)+.05)])]; s.ans.set(np.array([tuple(x) for x in Y_]) if Y_ else np.zeros((0,3)))
acts.ACTS.update({22: Talk})
