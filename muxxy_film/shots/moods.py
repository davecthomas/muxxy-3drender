"""What the soft guide's skin does in each section, on the words of the narration. He is purple. A pulse of light runs through him at a point that matters. A turn is camouflage: his whole skin takes on what is beside him in that shot, stone, sand, weed or coral, and a pulse brings the purple back.
What he matches was chosen by looking at the picture at each of these moments (living_skin.py has the recipes, which are the city's own)."""
import math
pulse = lambda words, dt=-.15, secs=1.7, power=1.0: ("pulse", words, dt, secs, power)
turn = lambda place, words, until, dt=-.10, back=-.10: ("turn", place, words, until, dt, back)
SPREAD, BACK = 1.15, 1.45          # seconds for a color to cross him, and for his own to follow
MOODS = {
 22: [pulse("Press Talk", dt=.4, power=.8), pulse("Muxxy talks back", power=1.2), pulse("fills in"), pulse("it asks", power=1.1), pulse("it stops")],
 2: [pulse("An idea", power=.7), turn("sand","A design document","Or a label"), turn("stone","The Edge checks","The work then"), pulse("auto-scaling adds")],
 3: [pulse("reviews the document"), turn("stone","make the work","Then it fixes"), turn("stone","with a better","Or keep going", dt=-1.0), pulse("and builds it")],
 4: [pulse("breaks the goal", power=.8), turn("weed","second model hunts","before any code"), pulse("You approve one"), pulse("all the way", power=1.2)],
 20: [pulse("one task"), turn("weed","gets its model","own tests run", dt=-.3), pulse("CI passes", power=1.2)],
 5: [turn("stone","The kill switch","the goal"), pulse("an available task"), pulse("many fronts")],
 6: [turn("stone","a bad night","Temporal saves", dt=1.2), pulse("the last one", power=1.1)],
 7: [pulse("The router judges"), turn("stone","Hard work gets","If a run"), pulse("next tier up"), turn("weed","goes down","the judging and", dt=-.6), pulse("work keeps moving")],
 8: [pulse("they work in"), pulse("add servers"), turn("weed","No agent in","push code", back=.7)],
 9: [pulse("the egress proxy"), turn("stone","It holds the","It prices every"), pulse("before the next")],
 10: [pulse("AI API Unified", power=1.1), turn("weed","behind one interface","So your work"), turn("weed","When a better","Your plans your"), pulse("bring your own"), pulse("the next one", dt=-.5, power=1.2)],
 11: [turn("weed","If one fails","the failed job's", back=.3)],
 12: [pulse("a different model"), turn("weed","make main worse","reviews it again", back=-.4), turn("stone","Smaller findings never","for a later"), turn("sand","It can review","and merge it"), pulse("where it stops")],
 13: [pulse("can merge"), turn("stone","passes on the","one pull request")],
 15: [turn("stone","Some tasks stop","checks every open", dt=.15), pulse("a stronger model"), pulse("Talk with Muxxy", power=1.1)],
 16: [turn("weed","never have to","Give Muxxy a", dt=-.5), pulse("the same review"), pulse("keeps getting better", power=1.2)],
 17: [turn("stone","Nothing is lost","Postgres holds"), pulse("The Event service", power=1.1), pulse("You can always")],
 18: [turn("stone","reads the problems","works out which"), pulse("standing goal plans"), turn("stone","that it worked","the issue opens"), pulse("repairs them", power=1.2)],
 19: [pulse("built with Muxxy", power=1.1), turn("sand","five hundred of","Give it a"), pulse("Ask for an"), pulse("faster with Muxxy", dt=.5, power=1.3)]}
ease = lambda x: (lambda c: c*c*(3-2*c))(min(1.0, max(0.0, x)))
def plan(n, w):
    """Work out the times once: pulses, and turns as (place, on, back)."""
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
    for place, a, b in U:
        if a <= t <= b+BACK: o |= dict(stone=(ease((t-a)/SPREAD)*.999+.001, min(1.0, max(0.0, (t-b)/BACK))), place=place)
    return o
