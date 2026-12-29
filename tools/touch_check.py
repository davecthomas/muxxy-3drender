"""Moves the soft guide through whole sections without drawing them, and reports how much of his arms is in stone, before and after touch.py, and how smoothly they move.
GUIDE=new blender -b scenes/muxxy-city.blend -P tools/touch_check.py -- x 64 1 24 999 SECTION ...   Times are in seconds of the section."""
import sys, os, time, numpy as np
ROOT_ = os.path.abspath(f"{__file__}/../.."); os.chdir(ROOT_); sys.path.insert(0, ROOT_); src = open("muxxy_film/render/animate.py").read(); src = src[:src.index("# ---------- everything that moves besides")]; __file__ = f"{ROOT_}/muxxy_film/render/animate.py"; exec(compile(src, "animate_head", "exec"))
from muxxy_film.characters.guide import SIZE; from muxxy_film.characters.soft_octopus import radius, U_
for sh in SH:
    act, g = ACT.get(sh.n), SOFT; t0 = time.time(); g.begin(sh, act); J, C, A, B, G, THRU, THRA, NIL = [], [], [], [], [], [], [], []; R = np.tile(radius(U_)*SIZE, (8, 1)); spent = 0.0
    for f in range(-72, int(sh.end*24)+1):
        PR.location = pr_at(sh, max(0, f/24)); t1 = time.time(); g.step(f, False); spent += time.time()-t1
        if act and f >= 0: act.at(f/24, tip)
        if not np.isfinite(g.o.joints).all(): print("  not a number at", round(f/24, 2))
        NIL.append(f) if f >= 0 and (np.linalg.norm(np.diff(g.o.joints, axis=1), axis=2) < .02).any() else 0
        J.append(np.array(g.o.joints)*SIZE); G.append(np.array(getattr(g, "free", g.o.joints))*SIZE); C.append(np.array(g.at))
        if f >= 0 and f % 6 == 0: B.append((f, *g.stone.inside(g.free*SIZE, R, g.held))); A.append((f, *g.stone.inside(J[-1], R, g.held))); THRU.append(g.stone.through(G[-1], g.held)); THRA.append(g.stone.through(J[-1], g.held))
    A, B, J, C, G = (np.array(x, float) for x in (A, B, J, C, G)); jerk = lambda X: np.linalg.norm(np.diff(X-C[:, None, None], 2, axis=0)[72:], axis=3).max(axis=(1, 2)); extra = jerk(J)-jerk(G); v = np.diff(J-C[:, None, None], axis=0); a = np.linalg.norm(np.diff(v[:, :, -1], axis=0), axis=2)[72:]; tip_ = np.linalg.norm(v[:, :, -1], axis=2)[72:]*24
    print(f"TOUCH {sh.n}: moments with arms in stone {np.mean(B[:,1]>0)*100:.0f}% before, {np.mean(A[:,1]>0)*100:.0f}% after; deepest {B[:,2].min():.2f} m before, {A[:,2].min():.2f} m after; shake p99 {np.percentile(a, 99):.2f} worst {a.max():.2f}; tips up to {tip_.max():.0f} m/s; {spent/len(J)*1000:.0f} ms a step, {time.time()-t0:.0f} s in all")
    k = np.argsort(-extra)[:6]; print(f"  twitch added by the stone (metres in one frame): p99 {np.percentile(extra, 99):.2f}; largest", [(round(float(i+1)/24, 2), round(float(extra[i]), 2)) for i in sorted(k)], f"| his own p99 {np.percentile(jerk(G), 99):.2f}")
    print("  a piece has no length in", len(NIL), "frames", NIL[:6])
    print(f"  arms that go through a surface, share of all moments: {np.mean(THRU)*100:.1f}% before, {np.mean(THRA)*100:.1f}% after; at", [round(i/4, 1) for i in np.flatnonzero(THRA)][:24])
    if os.environ.get("WHO"):
        import collections; who = collections.Counter()
        for f in range(0, int(sh.end*24)+1, 6):
            PR.location = pr_at(sh, f/24); act.at(f/24, tip) if act else None
            mv = [q for q in g.stone.shot if q.place() or q.on]
            for k in range(8):
                Q = J[f+72, k]
                for o in g.stone.about(Q.min(0), Q.max(0), mv):
                    for i in range(6, 48, 3):
                        h = o.near(Vector(Q[i]), 1.2) if np.isfinite(Q[i]).all() else None
                        if h and o.shut and h[0] < -.04: who[(o.o.name, "loose" if o.moves else "city", round(f/24))] += 1
        print("  in", who.most_common(24)); nn = np.argwhere(~np.isfinite(J).all(axis=(2, 3))); print("  not a number:", len(nn), [(round((f-72)/24, 2), int(k)) for f, k in nn[:8]])
    bad = [(round(float(x[0])/24, 1), int(x[1]), round(float(x[2]), 2)) for x in A if x[1] > 1]; print("  still in stone at", bad[:14], "..." if len(bad) > 14 else "")
    was = [(round(float(x[0])/24, 1), int(x[1]), round(float(x[2]), 2)) for x in B if x[1] > 4]; print("  was in stone at", was[:14], "..." if len(was) > 14 else "")
