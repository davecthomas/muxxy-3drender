"""How the water moves, for everything that moves in it.
Swell: waves far above push the water back and forth. Deep down the push is almost level, weaker the deeper it is, and it crosses the scene, so things lean in turn.
Several swells of different lengths overlap, so the push comes in stronger and weaker sets and never repeats. Under it runs a slow steady drift, slower near the floor, and small eddies.
shift() is how far the water has carried something. speed() is how fast it is passing."""
import math, numpy as np
SURFACE, FLOOR, G = 128.0, -2.0, 9.81
def _number(T):
    w = 2*math.pi/T; k = w*w/G
    for _ in range(40): k = w*w/(G*math.tanh(k*(SURFACE-FLOOR)))
    return w, k
SWELL = [(*_number(T), A, turn, ph) for T, A, turn, ph in ((9.4,.60,.0,0.0),(7.9,.42,.30,1.9),(11.8,.36,-.35,4.1),(5.1,.10,.75,.7))]          # seconds, metres each way, angle off the heading, phase
class Tide:
    def __init__(s, heading=0.0, t0=0.0, drift=.17): s.h, s.t0, s.way, s.drift = heading, t0, np.array([math.cos(heading), math.sin(heading), 0.0]), drift
    def shift(s, P, t):
        P = np.atleast_2d(np.asarray(P, float)); t = np.asarray(t, float)+s.t0; x, y, z = P.T; d = np.maximum(0.0, z-FLOOR); o = np.zeros_like(P)
        for w, k, A, turn, ph in SWELL:
            c, q = math.cos(s.h+turn), math.sin(s.h+turn); a = A*np.minimum(2.0, (np.cosh(k*d)/math.cosh(k*22))**.35); p = k*(x*c+y*q)-w*t+ph
            o[:,0] += a*c*np.sin(p); o[:,1] += a*q*np.sin(p); o[:,2] -= .6*a*np.tanh(k*d)*np.cos(p)
        o[:,0] += .10*np.sin(.23*y+.31*z-.71*t)+.06*np.sin(.61*y-.47*x+1.13*t); o[:,1] += .10*np.sin(.27*x-.29*z+.63*t+2)+.06*np.sin(.53*z+.67*x-.97*t); o[:,2] += .07*np.sin(.25*x+.33*y-.83*t+4); return o
    def along(s, P): return s.way*s.drift*(np.clip((np.atleast_2d(np.asarray(P, float))[:,2]-FLOOR)/22, .02, 1.6)**(1/7))[:, None]
    def speed(s, P, t): return (s.shift(P, np.asarray(t, float)+.06)-s.shift(P, np.asarray(t, float)-.06))/.12+s.along(P)
    def carried(s, P, t, since):
        """How far the water has carried something let go at `since`."""
        return s.shift(P, t)-s.shift(P, since)+s.along(P)*np.reshape(np.asarray(t, float)-np.asarray(since, float), (-1, 1))
def mats(E):
    """Matrices from XYZ angles."""
    a, b, c = np.asarray(E, float).T; ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c)
    return np.stack([np.stack([cc*cb, cc*sb*sa-sc*ca, cc*sb*ca+sc*sa], 1), np.stack([sc*cb, sc*sb*sa+cc*ca, sc*sb*ca-cc*sa], 1), np.stack([-sb, cb*sa, cb*ca], 1)], 1)
def angles(M): return np.stack([np.arctan2(M[:,2,1], M[:,2,2]), np.arcsin(np.clip(-M[:,2,0], -1, 1)), np.arctan2(M[:,1,0], M[:,0,0])], 1)
def turn(V):
    """Matrices that turn about V, by its length."""
    a = np.linalg.norm(V, axis=1); u = V/np.maximum(a, 1e-9)[:, None]; K = np.zeros((len(V), 3, 3)); K[:,0,1], K[:,0,2], K[:,1,0], K[:,1,2], K[:,2,0], K[:,2,1] = -u[:,2], u[:,1], u[:,2], -u[:,0], -u[:,1], u[:,0]
    return np.eye(3)+np.sin(a)[:, None, None]*K+(1-np.cos(a))[:, None, None]*(K @ K)
def facing(M, P, h):
    """The same plants, turned about their own stems so that their bending side faces down the swell, give or take."""
    up = M[:,:,2]; ax = np.stack([-up[:,1], up[:,0], 0*up[:,0]], 1); n = np.linalg.norm(ax, axis=1); al = np.arctan2(n, up[:,2]); y = h+.5*np.sin(P[:,0]*12.9+P[:,1]*78.2); z = np.zeros((len(P), 3)); z[:,2] = y
    return turn(ax/np.maximum(n, 1e-9)[:, None]*al[:, None]) @ turn(z)
