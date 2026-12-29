"""Section 21, the first shot of the film, before the opening on black. Muxxy swims along a coral reef and the camera goes with him. He sees it, stops, and throws ink over the lens. The ink is the black that the opening text comes up on."""
import numpy as np
from muxxy_film.core.common import *; from muxxy_film.characters import life; from muxxy_film.fx import ink; from muxxy_film.sets import reef; from muxxy_film.shots import acts; from muxxy_film.shots.acts import Act
ease = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); SEES, INK, AGAIN, FLEE, DARK = 4.0, 6.0, 7.0, 8.0, 10.5          # seconds: he notices the camera, throws ink, throws more, darts away behind it, and the cloud has rolled over the lens
SIPHON = Vector((1.02, -1.15, -.14))          # at the side of his neck, just under the eye, on our right as he faces us
class Track:
    """Where he and the camera are. The camera follows him a moment late, as an operator would, and drifts closer once he has stopped."""
    AT = (-92.0, -98.0)
    def __init__(s):
        T = s.T = np.arange(-4, 13, 1/48); v = (5.5-2.3*np.exp(-((T-1.75)/.42)**2)+2.6*np.exp(-((T-2.62)/.50)**2))*(1-ease((T-SEES+.25)/1.0)); x = np.cumsum(v)/48; x -= np.interp(SEES, T, x); a = np.maximum(0, T-FLEE); away = 13*(a-(1-np.exp(-2.0*a))/2.0); back = sum(.42*(1-np.exp(-3.2*np.maximum(0, T-q))) for q in (INK, AGAIN))          # each jet pushes him back a little
        s.G = np.stack([s.AT[0]+6+x+(-away)*.42, s.AT[1]+.9*np.sin(T*.7+1)+away*.76+back, 10.3+.9*np.sin(T*.95+.4)*(1-ease((T-SEES)/1.2))-.5*ease((T-SEES)/1.2)+away*.50], 1)
        still = s.G.copy(); still[:, 0] += away*.42; still[:, 1] -= away*.76+back; still[:, 2] -= away*.50; w = np.exp(-np.arange(0, 1.2, 1/48)/.20); w /= w.sum(); lag = np.stack([np.convolve(np.pad(still[:, i], (len(w)-1, 0), mode="edge"), w, "valid") for i in range(3)], 1)
        near = ease((T-SEES-.1)/2.0); kick = np.maximum(0, T-INK-.15); s.C = lag+np.stack([1.6-1.9*near+.05*np.sin(T*1.7), -13.2+4.9*near-.7*(1-np.exp(-1.6*kick)), -.9+.5*near+.06*np.sin(T*2.1)], 1); s.L = still*.35+lag*.65+np.array([.9, 0, -.35])*(1-near)[:, None]+np.array([0, 0, -.9])*near[:, None]
    def of(s, A, t): return Vector([float(np.interp(t, s.T, A[:, i])) for i in range(3)])
    def guide(s, t): return s.of(s.G, t)
    def camera(s, t): p, q = s.of(s.C, t), s.of(s.L, t); return p, (q-p).to_track_quat("-Z", "Y"), 27.0
class Reef(Act):
    track = Track(); sun = (232, 30); water = (.0085, .020, 46)
    def build(s):
        T = s.track; s.rock = reef.build(s.c, T.AT, [tuple(T.guide(t)) for t in np.arange(-1, 9.6, .25)]); s.ink = None; s.base = S_.view_settings.exposure
        s.fish = [life.Fish(s.c, 70, .30, 211, ("#6b2d08","#ffb347")), life.Fish(s.c, 110, .24, 212, ("#1c2f4a","#8fd0ff")), life.Fish(s.c, 26, .55, 213, ("#25343a","#e6e2c0"))]
        a = np.array(T.AT); s.ways = [lambda t: Vector((a[0]+14-2.2*t, a[1]+6.5+.7*np.sin(t*.8), 9.0+.5*np.sin(t*1.1))), lambda t: Vector((a[0]-22+3.4*t, a[1]+15+np.sin(t*.5), 17+.8*np.sin(t*.7))), lambda t: Vector((a[0]+17-2.9*t, a[1]+3.6, 5.2+.4*np.sin(t*.9)))]
        s.pools = [(T.guide(t), 6.0, 1.3) for t in (.5, 2, 3.5, 4.6, 5.6)]+[(Vector((a[0]+x, a[1]+y, 8)), 5.5, 1.2) for x, y in ((-20,9),(-6,8),(9,10),(20,8))]
    def stroke(s, t): f = lambda a, d: float(ease((t-a)/d)); return .95*f(1.15, .80)*(1-f(2.05, .42)), f(2.05, .25)*(1-f(2.45, .8))          # one full stroke on the way: the arms open like an umbrella and snap shut behind him
    def gasp(s): r = np.random.RandomState(9); return [(2.10+.4*x, .03+.12*y*y, *r.normal(0, 1.0, 3), 6.28*z) for x, y, z in r.rand(60, 3)]+[(FLEE+.05+.6*x, .03+.17*y*y, *r.normal(0, 1.4, 3), 6.28*z) for x, y, z in r.rand(150, 3)]
    def skin(s, t): return dict(cloud=.55*float(1-ease((t-1.2)/1.6)), charge=[(1.5, 1.3, .8), (SEES+.05, .8, 1.3), (INK-.12, .7, 1.2), (AGAIN-.10, .7, 1.0)], flash=1.1*float(ease((t-SEES)/.22)*(1-ease((t-SEES-.8)/.8))))
    def at(s, t, tip):
        for f, w in zip(s.fish, s.ways): f.at(w, t)
        if s.ink is None: [setattr(o, "hide_render", False) for o in [*s.c.objects] if o.name.startswith(("Reef ","School "))]          # an act's things start out hidden
        if s.ink is None:
            T = s.track; mouth = lambda b: np.array(T.guide(b)+SIPHON); lens = np.array(T.camera(AGAIN)[0]); side = np.array((1.0, 0, 0)); to = lambda b, x, z: (lens-mouth(b))/np.linalg.norm(lens-mouth(b))*.62+side*x+np.array((0, 0, z))
            def pull(X, t, a): d = lens+np.array((0, 1.6, 0))-X; return d/np.maximum(1.5, np.linalg.norm(d, axis=1))[:, None]*(2.4*ease((t-FLEE+.4)/2.0))+np.array((0, 0, .16))          # the water he pushed carries the cloud on to us
            s.ink = ink.Plume(s.c, mouth, [(INK, INK+.60, 95, 6.6, .09, lambda b: to(b, .74, -.20)), (AGAIN, AGAIN+.80, 150, 6.4, .15, lambda b: to(b, .10, -.26)), (FLEE, FLEE+.85, 80, 3.2, .15, lambda b: to(b, .05, -.1))], pull, s.sh.tide, 11.6)
        s.ink.at(t); S_.view_settings.exposure = s.base-14*float(ease((t-DARK+.35)/.60)**2)
S_ = acts.S_; acts.ACTS[21] = Reef
