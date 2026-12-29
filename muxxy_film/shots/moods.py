"""What the soft guide's skin does in each section, on the words of the narration. He is purple. A pulse of light runs through him at a point that matters. A turn takes his whole skin to another color for a moment, and a pulse brings the purple back.
Each color has a meaning: moss when he hides or waits, rust at a fault, jade when something passes, gold for models and keys."""
import math
COLORS = dict(moss=None, rust=("#4a0f08","#d8552b"), jade=("#06382f","#3fc79a"), gold=("#4a2c05","#e0a33a"))          # dark and light. Moss is the color of the stone, worked out in living_skin.py
pulse = lambda words, dt=-.15, secs=1.7, power=1.0: ("pulse", words, dt, secs, power)
turn = lambda color, words, until, dt=-.10, back=-.10: ("turn", color, words, until, dt, back)
SPREAD, BACK = 1.15, 1.45          # seconds for a color to cross him, and for his own to follow
MOODS = {
 2: [pulse("An idea", power=.7), turn("moss","A design document","Or a label"), turn("jade","The Edge checks","The work then"), pulse("auto-scaling adds")],
 3: [pulse("reviews the document"), turn("rust","make the work","Then it fixes"), turn("jade","with a better","Or keep going", dt=-1.0), pulse("and builds it")],
 4: [pulse("breaks the goal", power=.8), turn("rust","second model hunts","before any code"), turn("jade","You approve one","From there", dt=-.6), pulse("all the way", power=1.2)],
 20: [pulse("one task"), turn("gold","gets its model","own tests run", dt=-.3), turn("jade","Then it merges","it deploys", dt=-.5)],
 5: [turn("rust","The kill switch","the goal"), pulse("an available task"), pulse("many fronts")],
 6: [turn("moss","a bad night","Temporal saves", dt=1.2), pulse("the last one", power=1.1)],
 7: [pulse("The router judges"), turn("gold","Hard work gets","If a run"), pulse("next tier up"), turn("rust","goes down","the judging and", dt=-.6), pulse("work keeps moving")],
 8: [pulse("they work in"), pulse("add servers"), turn("rust","No agent in","push code", back=.7)],
 9: [pulse("the egress proxy"), turn("gold","It holds the","It prices every"), pulse("before the next")],
 10: [pulse("AI API Unified", power=1.1), turn("gold","behind one interface","So your work"), turn("jade","When a better","Your plans your"), pulse("bring your own"), pulse("the next one", dt=-.5, power=1.2)],
 11: [turn("rust","If one fails","the failed job's", back=.3)],
 12: [pulse("a different model"), turn("rust","make main worse","reviews it again", back=-.4), turn("moss","Smaller findings never","for a later"), turn("jade","It can review","and merge it"), pulse("where it stops")],
 13: [pulse("can merge"), turn("jade","reports it live","one pull request")],
 15: [turn("rust","Some tasks stop","checks every open", dt=.15), pulse("a stronger model"), pulse("Talk with Muxxy", power=1.1)],
 16: [turn("moss","never have to","Give Muxxy a", dt=-.5), pulse("the same review"), pulse("keeps getting better", power=1.2)],
 17: [turn("moss","Nothing is lost","Postgres holds"), pulse("The Event service", power=1.1), pulse("You can always")],
 18: [turn("rust","reads the problems","works out which"), pulse("standing goal plans"), turn("jade","that it worked","the issue opens"), pulse("repairs them", power=1.2)],
 19: [pulse("built with Muxxy", power=1.1), turn("gold","five hundred of","Give it a"), pulse("Ask for an"), pulse("faster with Muxxy", dt=.5, power=1.3)]}
ease = lambda x: (lambda c: c*c*(3-2*c))(min(1.0, max(0.0, x)))
def plan(n, w):
    """Work out the times once: pulses, and turns as (color, on, back)."""
    P, U = [], []; last = 0.0
    for m in MOODS.get(n, ()):
        if m[0] == "pulse": P.append((w(n, m[1])+m[2], m[3], m[4]))
        else: a, b = w(n, m[2])+m[4], w(n, m[3])+m[5]; b = max(b, a+SPREAD+.7); U.append((m[1], a, b)); P.append((b, BACK+.25, .9))
    U.sort(key=lambda u: u[1])
    for u, v in zip(U, U[1:]): assert v[1] > u[2]+BACK+.1, f"section {n}: {v[0]} starts before he is purple again after {u[0]}"
    return sorted(P), U
def at(p, t):
    """What the skin shows at time t, in the form the guide's paint() reads."""
    P, U = p; o = dict(charge=[c for c in P if c[0] <= t <= c[0]+c[1]], flash=sum(.9*c[2]*math.exp(-((t-c[0]-.30)/.30)**2) for c in P))
    for color, a, b in U:
        if a <= t <= b+BACK: o |= dict(stone=(ease((t-a)/SPREAD)*.999+.001, min(1.0, max(0.0, (t-b)/BACK))), mood=color)
    return o
