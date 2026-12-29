"""Skin that changes, for the soft Muxxy. An octopus wears its color in small cells that open and close, and it can change what it looks like in a second or two.
Three things run through this skin, each set once a frame by Living.set():
  arc    a bright front that runs from the top of the head to the arm tips, with threads of light behind it, like a charge going through him
  cloud  bands of open and shut cells that roll down the arms
  camo   a surge. As it reaches a cell the cell snaps shut, the pale skin under it flashes, and it opens again in the color of the place he is matching: stone, sand, weed or coral, each with its own pattern and relief. Behind it the whole skin comes up in fine grains, like coarse sand
How it works was taken from close footage of living animals by NOAA Ocean Exploration (public domain).
All of them are laid out on the body at rest, so they stay on the skin however the arms bend. FLOW is how far a point is from the top of the head, measured along the arms."""
import bpy, numpy as np
from muxxy_film.core.common import *
TOP, TIP = -1.7, 8.8          # FLOW at the top of the head and at the arm tips
flow_of = lambda X: np.linalg.norm(X[:, :2], axis=1)*.82-X[:, 2]*.57
ss = lambda x: (lambda c: c*c*(3-2*c))(np.clip(x, 0, 1))

JOIN = {}          # which socket feeds each place he can match
def skin(name, deep, mid, light, rough=.66, cups=False):
    """Pale skin under two layers of pigment cells. Each cell is a dark dot that a ring of muscle pulls open until it meets the next one. What the animal shows is only which cells are open, and how far."""
    m, n = material(name)
    if not n: return m
    M = lambda op, a, b=0.0, c=None: n("ShaderNodeMath", {"operation":op}, **({"i0":a, "i1":b} | ({"i2":c} if c is not None else {}))).outputs[0]
    R = lambda v, a, b, c=0.0, d=1.0, soft=True: n("ShaderNodeMapRange", {"interpolation_type":"SMOOTHSTEP" if soft else "LINEAR"}, Value=v, From_Min=a, From_Max=b, To_Min=c, To_Max=d).outputs[0]
    X = lambda f, a, b, kind="MIX": n("ShaderNodeMix", {"data_type":"RGBA","blend_type":kind}, Factor=f, i6=a, i7=b).outputs[2]
    D = {}
    def dial(k, v=0.0):
        if k not in D: d = n("ShaderNodeValue"); d.name = k; d.outputs[0].default_value = v; D[k] = d.outputs[0]
        return D[k]
    noise = lambda v, sc, t=0.0, d=2.0, r=.5: n("ShaderNodeTexNoise", {"noise_dimensions":"4D"}, Vector=v, W=t, Scale=sc, Detail=d, Roughness=r).outputs[0]
    def flow(v): x = n("ShaderNodeSeparateXYZ", Vector=v).outputs; return M("MULTIPLY_ADD", M("SQRT", M("MULTIPLY_ADD", x[0], x[0], M("MULTIPLY", x[1], x[1]))), .82, M("MULTIPLY", x[2], -.57))
    # ---- the places he can match. These are the city's own recipes (sets/ruin.py, sets/build.py), with the same colors, laid out on his skin in place of on the ground
    nz = n("ShaderNodeSeparateXYZ", Vector=n("ShaderNodeNewGeometry").outputs["Normal"]).outputs[2]
    def grown(v, base, weed, pale):
        """Algae on whatever faces up, and pale crust, over a color."""
        b = noise(v, 3.1, 11.0, 5.0, .7); up = M("ADD", M("MULTIPLY_ADD", nz, .17, noise(v, .42, 12.0, 6.0, .68)), M("MULTIPLY_ADD", b, .16, .03)); t0 = .82-.26*weed; m1 = R(up, t0, t0+.13, 0.0, .94)
        return X(R(noise(v, 1.1, 13.0, 6.0, .75), .60, .70, 0.0, pale), X(m1, base, X(b, srgb("#16261a"), srgb("#66713a"))), srgb("#b9b39a")), M("MULTIPLY", m1, b)
    def stone_(v):
        fine = noise(v, 4.5, 14.0, 7.0, .74); big = noise(v, .5, 15.0, 5.0, .62); bent = n("ShaderNodeVectorMath", {"operation":"MULTIPLY_ADD"}, i0=n("ShaderNodeTexNoise", Vector=v, Scale=1.1, Detail=3.0).outputs["Color"], i1=(1.1,)*3, i2=v).outputs[0]; seam = R(n("ShaderNodeTexVoronoi", {"feature":"DISTANCE_TO_EDGE"}, Vector=bent, Scale=.62).outputs[0], 0.0, .035, 1.0, 0.0); seam = M("MULTIPLY", seam, R(noise(v, .9, 26.0, 3.0), .50, .66, 0.0, .55))
        gap = M("MAXIMUM", seam, R(fine, .28, .36, .6, 0.0, False)); c = X(M("MULTIPLY_ADD", big, 1.25, -.18), srgb("#3a3b33"), srgb("#8f8a76")); c = X(M("MULTIPLY", gap, .7), c, srgb("#15160f")); c, a = grown(v, c, .45, .3); return c, M("MULTIPLY_ADD", gap, -.35, M("MULTIPLY_ADD", fine, .7, M("MULTIPLY", a, 1.3)))
    def sand_(v):
        w = n("ShaderNodeVectorMath", {"operation":"MULTIPLY_ADD"}, i0=n("ShaderNodeTexNoise", Vector=v, Scale=.5, Detail=2.0).outputs["Color"], i1=(1, 1, 1), i2=v).outputs[0]; ed = n("ShaderNodeTexVoronoi", {"feature":"DISTANCE_TO_EDGE"}, Vector=w, Scale=.95).outputs[0]; gap = R(ed, 0.0, .05, 1.0, 0.0, False); fine = noise(v, 7.0, 16.0, 6.0, .5)
        st = grown(v, X(gap, X(noise(v, .8, 17.0), srgb("#23251f"), srgb("#5d5a4b")), srgb("#12130f")), .42, .15)[0]; k = R(M("MULTIPLY_ADD", fine, .10, noise(v, .45, 18.0, 6.0, .6)), .47, .58); return X(k, st, X(fine, srgb("#5e563f"), srgb("#a39672"))), M("MULTIPLY_ADD", M("MULTIPLY", gap, M("SUBTRACT", 1.0, k)), -1.2, fine)
    def weed_(v):
        """Leaves in front of leaves: dappled, dark between, with thin veins."""
        b = noise(v, 2.4, 19.0, 4.0, .6); lit = R(noise(v, 1.15, 24.0, 6.0, .72), .44, .60); leaf = X(R(noise(v, .7, 20.0, 3.0), .48, .60), X(b, srgb("#16260f"), srgb("#4d6625")), X(b, srgb("#2a2c0c"), srgb("#665a20"))); vein = R(M("ABSOLUTE", M("SUBTRACT", noise(v, 1.7, 25.0, 2.0), .5)), 0.0, .022, .7, 0.0)
        return X(M("MULTIPLY", M("SUBTRACT", 1.0, lit), .86), X(vein, leaf, srgb("#0a1006")), srgb("#0a1108")), M("SUBTRACT", M("MULTIPLY_ADD", b, .6, M("MULTIPLY", lit, .7)), vein)
    def coral_(v):
        f = noise(v, 5.0, 21.0, 4.0, .6); k = n("ShaderNodeTexVoronoi", Vector=v, Scale=7.5).outputs["Distance"]; polyp = R(k, .10, .30, 1.0, 0.0); c = X(f, srgb("#5a1f16"), srgb("#b4553a")); c = X(R(noise(v, .62, 22.0, 3.0), .53, .57), c, X(f, srgb("#33163f"), srgb("#8a4d86"))); c = X(R(noise(v, .8, 23.0, 4.0), .60, .66), c, X(f, srgb("#8b8470"), srgb("#cfc6a8"))); return X(M("MULTIPLY", R(k, .34, .60), .72), X(M("MULTIPLY", polyp, .30), c, srgb("#cfc6a8")), srgb("#0d0807")), M("ADD", polyp, M("MULTIPLY", f, .4))
    def place(v, at, high=False):
        """All of them at a place. Living.set() joins up the one he is matching, so the others cost nothing."""
        o = []
        for q, name_ in enumerate(("Place", "Place height")[:1+high]): r = n("NodeReroute"); r.name = f"{name_} {at}"; o.append(r)
        for kind, f in (("stone", stone_), ("sand", sand_), ("weed", weed_), ("coral", coral_)):
            for r, sock in zip(o, f(v)): JOIN[(kind, r.name)] = (sock.node.name, next(i for i, x in enumerate(sock.node.outputs) if x == sock))
        return [r.outputs[0] for r in o]
    co = n("ShaderNodeAttribute", {"attribute_name":"rest"}).outputs["Vector"]; t = dial("Clock"); fl = flow(co); wob = M("SUBTRACT", noise(co, 1.3, M("MULTIPLY", t, .7)), .5)
    # ---- the charge: a sharp front, a tail behind it, and threads of light in the tail
    def charge(f, w):
        o = None
        for k in ("", " 2"): p = M("SUBTRACT", M("MULTIPLY_ADD", w, 1.5, f), dial("Arc"+k, -99.0)); b = M("MULTIPLY", M("MULTIPLY", M("POWER", R(p, -2.7, .05, soft=False), 2.2), R(p, 0.0, .14, 1.0, 0.0)), dial("Arc power"+k)); o = b if o is None else M("ADD", o, b)
        return o
    def layer(scale, lo, hi, seed, under):
        """One layer of cells. Everything is worked out at the middle of a cell, so a whole cell acts as one."""
        v = n("ShaderNodeTexVoronoi", Vector=n("ShaderNodeVectorMath", {"operation":"ADD"}, i0=co, i1=(seed,)*3).outputs[0], Scale=scale); c = n("ShaderNodeVectorMath", {"operation":"SUBTRACT"}, i0=v.outputs["Position"], i1=(seed,)*3).outputs[0]; pick = n("ShaderNodeSeparateColor", Color=v.outputs["Color"]).outputs; f = flow(c); w = M("SUBTRACT", noise(c, 1.3, M("MULTIPLY", t, .7)), .5)
        op = R(M("ADD", noise(c, .85, M("MULTIPLY", t, .16), 3.0, .55), M("MULTIPLY", M("SUBTRACT", pick[1], .5), .22)), .30, .62, lo, hi, False)          # at rest: open in slow clouds, never all alike
        wave = M("SINE", M("ADD", M("MULTIPLY_ADD", f, 2.3, M("MULTIPLY", t, -6.0)), M("MULTIPLY", w, 5.0))); op = n("ShaderNodeMix", Factor=dial("Cloud"), i2=op, i3=M("MULTIPLY_ADD", wave, .42, .46)).outputs[0]
        g = M("ADD", f, M("MULTIPLY_ADD", M("SUBTRACT", pick[0], .5), .95, M("MULTIPLY", w, 2.6))); a, b = M("SUBTRACT", dial("Camo from", -99.0), g), M("SUBTRACT", dial("Camo until", -99.0), g)          # how long ago each front passed this cell
        shut = lambda x: M("MULTIPLY", R(x, -.55, 0.0), R(x, .25, 1.35, 1.0, 0.0)); over = R(a, .3, 1.5, 0.0, 1.0); on = M("MULTIPLY", M("GREATER_THAN", a, .08), M("LESS_THAN", b, .08)); op = n("ShaderNodeMix", Factor=on, i2=op, i3=M("MULTIPLY_ADD", over, under, .20)).outputs[0]
        op = M("MULTIPLY", op, M("MULTIPLY", M("SUBTRACT", 1.0, shut(a)), M("SUBTRACT", 1.0, shut(b)))); op = M("MULTIPLY", op, M("SUBTRACT", 1.0, M("MINIMUM", 1.0, M("MULTIPLY", charge(f, w), .85))))
        r = M("MULTIPLY_ADD", op, .64, .10); d = v.outputs["Distance"]; return c, pick, on, R(M("SUBTRACT", d, r), -.05, .05, 1.0, 0.0), R(d, .07, .15, 1.0, 0.0), op
    # ---- what shows between the cells: pale, and shot with color where the skin turns away
    face = n("ShaderNodeLayerWeight", Blend=.45).outputs["Facing"]; sheen = n("ShaderNodeValToRGB", Fac=M("ADD", face, M("MULTIPLY", wob, .5))); q = sheen.color_ramp; q.elements[0].position = .05; q.elements[0].color = srgb("#e0a4ee"); q.elements[1].position = .85; q.elements[1].color = srgb("#a9b4f4"); e = q.elements.new(.45); e.color = srgb("#f0ccf4")
    c2, p2, on2, open2, dot2, _ = layer(27.0, .72 if not cups else .1, 1.0 if not cups else .35, 7.0, .80); c1, p1, on1, open1, dot1, op1 = layer(15.0, .50 if not cups else .0, 1.0 if not cups else .25, 0.0, .72)
    here, relief = place(co, "here", True); col = X(on2, sheen.outputs[0], X(.12, here, srgb("#c8c2a8")))
    own2 = X(R(p2[2], .2, .8), mid, light); own1 = X(R(p1[2], .25, .75), deep, X(.5, deep, mid)); col = X(open2, col, X(on2, own2, place(c2, "small")[0])); col = X(M("MULTIPLY", open1, .94), col, X(on1, own1, X(.12, place(c1, "large")[0], (0, 0, 0, 1)))); col = X(M("MULTIPLY", dot1, .75 if not cups else .3), col, X(on1, srgb("#1f0430"), srgb("#0c0e09")))
    lit = charge(fl, wob); rag = n("ShaderNodeVectorMath", {"operation":"MULTIPLY_ADD"}, i0=n("ShaderNodeTexNoise", {"noise_dimensions":"4D"}, Vector=co, W=M("MULTIPLY", t, 2.3), Scale=3.4, Detail=3.0).outputs["Color"], i1=(.55,)*3, i2=co).outputs[0]
    thread = lambda sc, w, sp: R(M("ABSOLUTE", M("SUBTRACT", noise(rag, sc, M("MULTIPLY", t, sp), 1.0), .5)), 0.0, w, 1.0, 0.0); a1, a2 = thread(1.15, .020, .9), thread(2.7, .026, 1.7)
    hot = M("MULTIPLY", lit, M("ADD", M("MULTIPLY_ADD", a1, 1.0, M("MULTIPLY", a2, .55)), .045)); hot = M("ADD", hot, M("MULTIPLY", M("POWER", lit, 6.0), .06)); tint = n("ShaderNodeValToRGB", Fac=M("MULTIPLY_ADD", fl, .085, M("MULTIPLY", wob, .8))); q = tint.color_ramp; q.elements[0].position = .0; q.elements[0].color = (0, .62, 1, 1); q.elements[1].position = 1.0; q.elements[1].color = (0, .70, 1, 1); e = q.elements.new(.45); e.color = (.42, .06, 1, 1)
    # ---- the skin standing up in grains, two sizes of them, each its own height and its own shade
    def grains(sc, seed):
        v = n("ShaderNodeTexVoronoi", Vector=co, Scale=sc, Randomness=.92); k = n("ShaderNodeSeparateColor", Color=v.outputs["Color"]).outputs; d = M("DIVIDE", v.outputs["Distance"], .62); return M("MULTIPLY", M("SQRT", M("MAXIMUM", M("SUBTRACT", 1.0, M("MULTIPLY", d, d)), 0.0)), M("MULTIPLY_ADD", k[seed], .60, .40)), k[(seed+1) % 3]
    (g1, s1), (g2, s2) = grains(28.0, 0), grains(55.0, 1); sand = M("MULTIPLY_ADD", g1, .62, M("MULTIPLY", g2, .34)); shade = M("MULTIPLY", M("MULTIPLY_ADD", s1, .34, M("MULTIPLY_ADD", s2, .22, .74)), R(sand, .22, .62, .62, 1.06))
    on = R(M("ADD", on1, on2), 0.0, 2.0); col = X(M("MULTIPLY", on, .78), col, here); col = X(M("MULTIPLY_ADD", on, .55, .45), col, X(1.0, col, n("ShaderNodeCombineColor", Red=shade, Green=shade, Blue=shade).outputs[0], "MULTIPLY")); wet = M("SUBTRACT", 1.0, M("MULTIPLY", on, .88)); h = M("ADD", M("MULTIPLY_ADD", noise(co, 4.2, 0.0, 5.0, .62), 1.1 if not cups else .3, M("MULTIPLY", open1, .10)), M("MULTIPLY", sand, .34 if not cups else .10));          # at rest he is matte and finely grained, with soft creases. Skin under water has no wet shine
    h = n("ShaderNodeMix", Factor=on, i2=h, i3=M("MULTIPLY_ADD", relief, .55, M("MULTIPLY", sand, .42))).outputs[0]
    s = n("ShaderNodeBsdfPrincipled", Base_Color=col, Roughness=M("MULTIPLY_ADD", on, .20, rough), IOR=1.33, Coat_Weight=M("MULTIPLY", wet, .06), Coat_Roughness=.45, Subsurface_Weight=M("MULTIPLY", wet, .45), Subsurface_Scale=.05, Emission_Color=tint.outputs[0], Emission_Strength=M("MULTIPLY", hot, 4.2), Normal=n("ShaderNodeBump", Strength=n("ShaderNodeMix", Factor=on, i2=.85, i3=1.0).outputs[0], Distance=.055, Height=h).outputs[0]); s.inputs["Subsurface Radius"].default_value = (.55, .16, .70); s.inputs["Specular IOR Level"].default_value = .28
    n("ShaderNodeOutputMaterial", Surface=s.outputs[0]); return m

class Living:
    """Holds the two materials and the bumps. Give it to Soft(living=...), then call .set() before each step and .bumps() from it."""
    def __init__(s, name="Living"): s.mats = (skin(name+" skin", srgb("#5a0a94"), srgb("#9a1cd4"), srgb("#c455ee")), skin(name+" cups", srgb("#8a3aa8"), srgb("#c078c4"), srgb("#e8b8e4"), cups=True)); s.a, s.b, s.h = 99.0, -99.0, None; s.a = -99.0; s.place = None
    def set(s, arc=(None, 0), arc2=(None, 0), cloud=0.0, camo=(0.0, 0.0), place="stone"):
        """arc and arc2: (how far the front has run, 0 to 1, and how strong). camo: how far the stone colors have spread from the head, and how far his own have come back after them, each 0 to 1. place: what he matches, stone, sand, weed or coral."""
        run = lambda k, a=TOP-.9, b=TIP+2.8: a+(b-a)*k; s.a = run(camo[0], TOP-2.6, TIP+2.6) if camo[0] > 0 else -99.0; s.b = run(camo[1], TOP-2.6, TIP+2.6) if camo[1] > 0 else -99.0
        v = {"Arc":run(arc[0]) if arc[0] is not None else -99.0, "Arc power":arc[1] if arc[0] is not None else 0.0, "Arc 2":run(arc2[0]) if arc2[0] is not None else -99.0, "Arc power 2":arc2[1] if arc2[0] is not None else 0.0, "Cloud":cloud, "Camo from":s.a, "Camo until":s.b}
        if place != s.place:
            s.place = place
            for m in s.mats:
                N = m.node_tree.nodes
                for (kind, r), (node, i) in JOIN.items():
                    if kind == place: m.node_tree.links.new(N[node].outputs[i], N[r].inputs[0])
        for m in s.mats:
            for k, x in v.items(): m.node_tree.nodes[k].outputs[0].default_value = float(x)
    def bumps(s, rest, edges=None):
        """How far each point of the skin stands up. The grains themselves are in the material. This roughens the outline to go with them, by less where the body is thin."""
        if s.h is None:
            r = np.random.default_rng(5); s.f = flow_of(rest); fine = np.full(len(rest), .05)
            if edges is not None: d = np.linalg.norm(rest[edges[:, 0]]-rest[edges[:, 1]], axis=1); fine = np.full(len(rest), 9.0); [np.minimum.at(fine, edges[:, q], d) for q in (0, 1)]
            s.h = r.random(len(rest))**1.5*np.minimum(.020, fine*.34)
        return s.h*ss((s.a-s.f)/1.6+.3)*ss((s.f-s.b)/1.6+.3)
