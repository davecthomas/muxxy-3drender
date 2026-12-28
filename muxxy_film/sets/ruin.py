"""Age. Turns clean masses into drowned ruins: blocks that have shifted, broken edges, fallen tops, then barnacles, weed, coral and silt.
Masses are carved out of a distance field, so the damage is real geometry and light rakes across it."""
import bpy, math, random
import numpy as np
import openvdb
from mathutils import Vector, Matrix, Euler
from muxxy_film.core.common import *

RS = np.random.RandomState(11); LAT = RS.rand(48, 48, 48).astype(np.float32); HSH = RS.rand(64, 64, 64).astype(np.float32)
def _ax(v): i = np.floor(v).astype(int); f = v - i; return i, (f*f*(3-2*f)).astype(np.float32)
def noise_grid(xs, ys, zs, scale, off=0.0):
    """Value noise on an axis-aligned grid, 0 to 1."""
    (ix, fx), (iy, fy), (iz, fz) = (_ax(a*scale+off+k*7.3) for k, a in enumerate((xs, ys, zs))); n = 48; out = 0
    for dx in (0, 1):
        wx = (fx if dx else 1-fx)[:, None, None]
        for dy in (0, 1):
            wy = (fy if dy else 1-fy)[None, :, None]
            for dz in (0, 1): out = out + wx*wy*(fz if dz else 1-fz)[None, None, :]*LAT[np.ix_((ix+dx) % n, (iy+dy) % n, (iz+dz) % n)]
    return out
def noise_pts(P, scale, off=0.0):
    """The same noise at loose points, shape (n,3)."""
    q = P*scale+off+np.array([0, 7.3, 14.6]); i = np.floor(q).astype(int); f = q-i; f = f*f*(3-2*f); out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = np.where(dx, f[:, 0], 1-f[:, 0])*np.where(dy, f[:, 1], 1-f[:, 1])*np.where(dz, f[:, 2], 1-f[:, 2]); out = out+w*LAT[(i[:, 0]+dx) % 48, (i[:, 1]+dy) % 48, (i[:, 2]+dz) % 48]
    return out

# ---------- the warp: nothing in the city is quite straight ----------
def warp_pts(P, k=1.0):
    P = np.asarray(P, dtype=np.float64); s = 1/52; o = np.empty_like(P)
    for a, (amp, off) in enumerate(((3.4, 3.1), (3.4, 21.7), (1.1, 40.2))): o[:, a] = (noise_pts(P, s, off)-.5)*2*amp*k
    return P+o
def warp(p): return Vector(warp_pts(np.array([tuple(p)]))[0])
def warp_objects(objs):
    done = set()
    for o in objs:
        if o.type != "MESH": 
            if o.type == "LIGHT" or o.type == "EMPTY": o.location = warp(o.location)
            continue
        if o.data.users > 1:
            if o.data.name in done: pass
            M = o.matrix_world.copy(); c = M.translation; w = warp(c); e = .6; J = Matrix([tuple((warp(c+Vector(d)*e)-w)/e) for d in ((1,0,0),(0,1,0),(0,0,1))]).transposed()
            o.matrix_world = Matrix.Translation(w) @ J.to_quaternion().to_matrix().to_4x4() @ Matrix.Translation(-c) @ M; continue
        me = o.data; n = len(me.vertices); co = np.empty(n*3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        M = np.array(o.matrix_world); W = co @ M[:3, :3].T+M[:3, 3]; W = warp_pts(W); o.matrix_world = Matrix.Identity(4)
        me.vertices.foreach_set("co", W.astype(np.float32).ravel()); me.update()

# ---------- distance-field masses ----------
def grid_mesh(name, d, org, vox, c, mats, M=None):
    g = openvdb.FloatGrid(9.0); g.copyFromArray(d.astype(np.float32)); p, q = g.convertToQuads(0.0)
    if not len(p): return None
    p = p*vox+np.array(org); me = bpy.data.meshes.new(name); me.vertices.add(len(p)); me.vertices.foreach_set("co", p.astype(np.float32).ravel())
    q = q[:, ::-1]; me.loops.add(len(q)*4); me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, len(q)*4, 4, dtype=np.int32))
    me.update(calc_edges=True); me.validate(); me.shade_smooth()
    # quads come out facing in or out depending on the grid; make sure they face out
    a = np.empty(len(me.polygons)*3, np.float32); me.polygons.foreach_get("normal", a); b = np.empty_like(a); me.polygons.foreach_get("center", b); a, b = a.reshape(-1, 3), b.reshape(-1, 3)
    top = b[:, 2] > b[:, 2].max()-vox*1.5
    if a[top, 2].mean() < 0: me.flip_normals()
    o = obj(name, me, c, mats)
    if M is not None: o.matrix_world = M
    return o
def axes(bs, vox, pad):
    lo = [min(b[2*k] for b in bs)-pad for k in range(3)]; hi = [max(b[2*k+1] for b in bs)+pad for k in range(3)]
    return lo, [np.arange(lo[k], hi[k]+vox, vox, dtype=np.float32) for k in range(3)]
def box_sdf(ax, b):
    q = [np.abs(ax[k]-(b[2*k]+b[2*k+1])/2)-(b[2*k+1]-b[2*k])/2 for k in range(3)]; sh = ((-1,1,1),(1,-1,1),(1,1,-1)); m = [np.maximum(v, 0).reshape(s)**2 for v, s in zip(q, sh)]
    return np.sqrt(m[0]+m[1]+m[2])+np.minimum(np.maximum(np.maximum(q[0].reshape(sh[0]), q[1].reshape(sh[1])), q[2].reshape(sh[2])), 0)
def age(d, ax, erode=.22, block=(2.6, 1.25), jut=.2, bite=.8, crumble=0.0, top=None, seed=0):
    """Wear a distance field: soften it, shift its blocks, drop some, break the edges and let the top fall in."""
    X, Y, Z = ax; s = seed*3.17
    d = d+(noise_grid(X, Y, Z, .55, s)-.5)*2*erode+(noise_grid(X, Y, Z, 1.5, s+9)-.5)*erode*.8
    if jut:
        bw, bh = block; k = np.floor((Z+.3*seed)/bh).astype(int); off = HSH[k % 64, seed % 64, 5]*bw
        ix = np.floor((X[:, None]+off[None])/bw).astype(int) % 64; iy = np.floor((Y[:, None]+off[None])/bw).astype(int) % 64; h = HSH[ix[:, None, :], iy[None, :, :], (k % 64)[None, None, :]]
        d = d+jut*(h*h-.25)+np.where(h > .955, jut*2.6, 0)
    if bite: n = noise_grid(X, Y, Z, .21, s+31); t = np.clip((n-.60)/.16, 0, 1); d = d+t*t*(3-2*t)*bite*1.6
    if crumble:
        H = top if top is not None else Z.max(); one = np.zeros(1, np.float32)
        r = noise_grid(X, Y, one, .13, s+17)[:, :, 0]; f = noise_grid(X, Y, one, .7, s+5)[:, :, 0]; line = H*(1-crumble*np.clip((r-.42)*2.6, 0, 1))-f*1.4*np.clip((r-.42)*5, 0, 1)+(1-np.clip((r-.42)*8, 0, 1))*3
        d = np.maximum(d, Z[None, None, :]-line[:, :, None])
    return d
def ruin(name, bs, c, mats, vox=.36, M=None, **k):
    """A union of boxes, aged. k: erode, block, jut, bite, crumble, top, seed."""
    lo, ax = axes(bs, vox, .9); d = None
    for b in bs: v = box_sdf(ax, b); d = v if d is None else np.minimum(d, v)
    return grid_mesh(name, age(d, ax, **k), lo, vox, c, mats, M)
def field(name, fn, bounds, c, mats, vox=.36, M=None, **k):
    """Any shape: fn takes X, Y, Z grids and returns a distance."""
    lo, ax = axes([bounds], vox, .6); X, Y, Z = np.meshgrid(*ax, indexing="ij"); return grid_mesh(name, age(fn(X, Y, Z).astype(np.float32), ax, **k), lo, vox, c, mats, M)
def cyl(X, Y, r, x=0, y=0): return np.hypot(X-x, Y-y)-r
def hexp(X, Y, r, x=0, y=0, a=0):
    u, v = X-x, Y-y; return np.max([np.abs(u*math.cos(a+k*math.pi/3)+v*math.sin(a+k*math.pi/3)) for k in range(3)], axis=0)-r
def between(Z, a, b): return np.maximum(a-Z, Z-b)
def both(*d): return np.max(d, axis=0) if len({x.shape for x in d}) == 1 else np.maximum.reduce(np.broadcast_arrays(*d))
def any_(*d): return np.minimum.reduce(np.broadcast_arrays(*d))

# ---------- materials that have been under water ----------
def growth(n, g, base, rough, weed=.5, pale=.3, low=22.0):
    """Lay algae, lichen-pale patches and grime over a stone color. weed 0 to 1."""
    p = g.outputs["Position"]; nz = n("ShaderNodeSeparateXYZ", Vector=g.outputs["Normal"]).outputs[2]; pz = n("ShaderNodeSeparateXYZ", Vector=p).outputs[2]
    a = n("ShaderNodeTexNoise", Vector=p, Scale=.23, Detail=9.0, Roughness=.68).outputs[0]; b = n("ShaderNodeTexNoise", Vector=p, Scale=3.1, Detail=6.0, Roughness=.7).outputs[0]
    up = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=nz, i1=.17, i2=a).outputs[0]; up = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=b, i1=.16, i2=up).outputs[0]
    hi = n("ShaderNodeMapRange", Value=pz, From_Min=0.0, From_Max=low, To_Min=.07, To_Max=-.03).outputs[0]; up = n("ShaderNodeMath", {"operation":"ADD"}, i0=up, i1=hi).outputs[0]
    t0 = .82-.26*weed; m1 = n("ShaderNodeMapRange", {"interpolation_type":"SMOOTHSTEP"}, Value=up, From_Min=t0, From_Max=t0+.13, To_Min=0.0, To_Max=.94).outputs[0]
    gr = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=b, i6=srgb("#16261a"), i7=srgb("#66713a")).outputs[2]
    c = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=m1, i6=base, i7=gr).outputs[2]
    v = n("ShaderNodeTexNoise", Vector=p, Scale=.9, Detail=8.0, Roughness=.75).outputs[0]; m2 = n("ShaderNodeMapRange", Value=v, From_Min=.60, From_Max=.70, To_Min=0.0, To_Max=pale).outputs[0]
    c = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=m2, i6=c, i7=srgb("#b9b39a")).outputs[2]
    pt = n("ShaderNodeMapRange", Value=g.outputs["Pointiness"], From_Min=.42, From_Max=.56, To_Min=.28, To_Max=1.25).outputs[0]
    c = n("ShaderNodeMix", {"data_type":"RGBA","blend_type":"MULTIPLY"}, Factor=1.0, i6=c, i7=n("ShaderNodeCombineColor", i0=pt, i1=pt, i2=pt).outputs[0]).outputs[2]
    return c, m1, b
def sea_stone(name, a, b, kind="ashlar", block=(2.6, 1.25), weed=.5, pale=.3, wander=.55, bump=.8):
    """kind: ashlar, cyclopean (fitted irregular blocks), strata, plain."""
    m, n = material(name)
    if not n: return m
    g = n("ShaderNodeNewGeometry"); p = g.outputs["Position"]
    wob = n("ShaderNodeTexNoise", Vector=p, Scale=.45, Detail=3.0).outputs["Color"]; wb = n("ShaderNodeVectorMath", {"operation":"MULTIPLY_ADD"}, i0=wob, i1=(wander*2,)*3, i2=(-wander,)*3).outputs[0]; q = n("ShaderNodeVectorMath", {"operation":"ADD"}, i0=p, i1=wb).outputs[0]
    fine = n("ShaderNodeTexNoise", Vector=p, Scale=4.5, Detail=9.0, Roughness=.74).outputs[0]; big = n("ShaderNodeTexNoise", Vector=p, Scale=.3, Detail=6.0, Roughness=.62).outputs[0]
    if kind == "ashlar":
        s = n("ShaderNodeSeparateXYZ", Vector=q); t = n("ShaderNodeSeparateXYZ", Vector=g.outputs["Normal"]); ab = lambda k: n("ShaderNodeMath", {"operation":"ABSOLUTE"}, i0=t.outputs[k]).outputs[0]
        fx = n("ShaderNodeMath", {"operation":"GREATER_THAN"}, i0=ab(0), i1=.62).outputs[0]; fz = n("ShaderNodeMath", {"operation":"GREATER_THAN"}, i0=ab(2), i1=.72).outputs[0]
        u = n("ShaderNodeMix", Factor=fx, i2=s.outputs[0], i3=s.outputs[1]).outputs[0]; v = n("ShaderNodeMix", Factor=fz, i2=s.outputs[2], i3=s.outputs[1]).outputs[0]
        br = n("ShaderNodeTexBrick", {"offset":.43,"squash":1.35,"squash_frequency":3}, Vector=n("ShaderNodeCombineXYZ", X=u, Y=v).outputs[0], Color1=(1,1,1,1), Color2=(.25,.25,.25,1), Mortar=(0,0,0,1), Scale=1.0, Mortar_Size=.05, Mortar_Smooth=.5, Bias=0.0, Brick_Width=block[0], Row_Height=block[1])
        tone, gap = br.outputs["Color"], br.outputs["Fac"]
    elif kind == "cyclopean":
        vp = n("ShaderNodeVectorMath", {"operation":"MULTIPLY"}, i0=q, i1=(1/block[0], 1/block[0], 1/block[1])).outputs[0]
        ed = n("ShaderNodeTexVoronoi", {"feature":"DISTANCE_TO_EDGE"}, Vector=vp, Scale=1.0).outputs[0]; cc = n("ShaderNodeTexVoronoi", Vector=vp, Scale=1.0).outputs["Color"]
        gap = n("ShaderNodeMapRange", Value=ed, From_Min=.0, From_Max=.055, To_Min=1.0, To_Max=0.0).outputs[0]; tone = n("ShaderNodeSeparateColor", Color=cc).outputs[0]
    elif kind == "strata":
        sc = n("ShaderNodeVectorMath", {"operation":"MULTIPLY"}, i0=q, i1=(.06,.06,1/block[1])).outputs[0]; tone = n("ShaderNodeTexNoise", Vector=sc, Scale=1.6, Detail=5.0, Roughness=.8).outputs[0]
        gap = n("ShaderNodeMapRange", Value=tone, From_Min=.30, From_Max=.44, To_Min=1.0, To_Max=0.0).outputs[0]
    else: tone = big; gap = n("ShaderNodeMapRange", Value=fine, From_Min=.28, From_Max=.36, To_Min=.6, To_Max=0.0).outputs[0]
    t = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=tone, i1=.45, i2=n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=big, i1=.8, i2=-.18).outputs[0]).outputs[0]
    col = n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=t, i6=a, i7=b).outputs[2]; dk = n("ShaderNodeMapRange", Value=gap, From_Min=0.0, From_Max=1.0, To_Min=1.0, To_Max=.16).outputs[0]
    col = n("ShaderNodeMix", {"data_type":"RGBA","blend_type":"MULTIPLY"}, Factor=1.0, i6=col, i7=n("ShaderNodeCombineColor", i0=dk, i1=dk, i2=dk).outputs[0]).outputs[2]
    col, alg, b2 = growth(n, g, col, .8, weed, pale)
    h = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=gap, i1=-1.0, i2=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=fine, i1=.7).outputs[0]).outputs[0]
    h = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=alg, i1=b2).outputs[0], i1=1.3, i2=h).outputs[0]
    n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=col, Roughness=.86, IOR=1.15, Normal=n("ShaderNodeBump", Strength=bump, Distance=.12, Height=h).outputs[0]).outputs[0]); return m
def flat_mat(name, a, b, rough=.7, scale=3.0, trans=0.0):
    m, n = material(name)
    if n:
        r = n("ShaderNodeObjectInfo").outputs["Random"]; f = n("ShaderNodeTexNoise", Vector=n("ShaderNodeNewGeometry").outputs["Position"], Scale=scale, Detail=4.0).outputs[0]
        t = n("ShaderNodeMath", {"operation":"MULTIPLY_ADD"}, i0=r, i1=.5, i2=n("ShaderNodeMath", {"operation":"MULTIPLY"}, i0=f, i1=.55).outputs[0]).outputs[0]
        s = n("ShaderNodeBsdfPrincipled", Base_Color=n("ShaderNodeMix", {"data_type":"RGBA"}, Factor=t, i6=a, i7=b).outputs[2], Roughness=rough, IOR=1.15)
        if trans: s.inputs["Subsurface Weight"].default_value = trans; s.inputs["Subsurface Radius"].default_value = (.1,.16,.05); s.inputs["Subsurface Scale"].default_value = .5
        n("ShaderNodeOutputMaterial", Surface=s.outputs[0])
    return m

# ---------- things that grow ----------
def _tube(pts, rad, seg=6):
    from muxxy_film.sets.city import tube_xy
    return tube_xy([Vector(p) for p in pts], rad, seg)
def kit(c):
    """Small models for scattering, a few of each, kept out of the render."""
    r = random.Random(3); K = {}; shell = flat_mat("Barnacle", srgb("#8f8874"), srgb("#d9d2bd"), .75, 9.0); weed = flat_mat("Weed", srgb("#1c2c12"), srgb("#6b7a2e"), .6, 2.0, .3); kelp = flat_mat("Kelp", srgb("#2a2c0c"), srgb("#7a6a22"), .5, 1.2, .3)
    rust = flat_mat("Coral, rust", srgb("#5a1f16"), srgb("#b4553a"), .7, 5.0, .2); bone = flat_mat("Coral, bone", srgb("#8b8470"), srgb("#cfc6a8"), .7, 5.0, .2); plum = flat_mat("Coral, plum", srgb("#33163f"), srgb("#8a4d86"), .7, 5.0, .2)
    def add(kind, V, F, m): o = mesh(f"kit {kind} {len(K.get(kind, []))}", V, F, c, [m], smooth=kind not in ("barnacle",)); K.setdefault(kind, []).append(o)
    for v in range(4):                                       # barnacles: ribbed cones with a mouth, in tight clusters
        V, F = [], []
        for q in range((1, 4, 7, 11)[v]):
            s = r.uniform(.45, 1); x, y = (0, 0) if q == 0 else (r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5)); seg = 11; b = len(V); lean = r.uniform(-.2, .2)
            for i, (rr, z) in enumerate(((.62, -.1), (.5, .3), (.3, .74), (.2, .72), (.14, .3))):
                for j in range(seg): k = 1+.13*(-1)**j*(i < 3); a = 2*math.pi*j/seg; V.append((x+s*(rr*k*math.cos(a)+lean*z), y+s*rr*k*math.sin(a), s*z))
            F += [(b+i*seg+j, b+i*seg+(j+1) % seg, b+(i+1)*seg+(j+1) % seg, b+(i+1)*seg+j) for i in range(4) for j in range(seg)]+[tuple(b+4*seg+j for j in range(seg))]
        add("barnacle", V, F, shell)
    def ribbon(V, F, x, y, h, w, a, curl, seg=7, wav=0):
        b = len(V)
        for i in range(seg+1):
            t = i/seg; ox = math.cos(a)*curl*t*t*h; oy = math.sin(a)*curl*t*t*h; ww = w*(1-t*.75)*(1+.25*math.sin(t*17)*wav); side = Vector((-math.sin(a+t*wav*2), math.cos(a+t*wav*2), 0))*ww
            for s in (-1, 1): V.append((x+ox+side.x*s, y+oy+side.y*s, h*t*(1-.25*curl*t)))
        F += [(b+2*i, b+2*i+1, b+2*i+3, b+2*i+2) for i in range(seg)]
    for v in range(3):
        V, F = [], []
        for q in range(16): ribbon(V, F, r.uniform(-.35, .35), r.uniform(-.35, .35), r.uniform(.4, 1.1), r.uniform(.02, .05), r.uniform(0, 6.3), r.uniform(.3, 1.2), 5)
        add("tuft", V, F, weed)
    for v in range(3):                                       # kelp: tall stalks with blades
        V, F = [], []
        for q in range(5):
            x, y, h, a = r.uniform(-1.1, 1.1), r.uniform(-1.1, 1.1), r.uniform(6, 11), r.uniform(0, 6.3); ribbon(V, F, x, y, h, .07, a, .22, 14)
            for k in range(int(h*2.2)):
                t = (k+1)/(h*2.2+1); b0 = len(V); W, G = [], []; ribbon(W, G, 0, 0, r.uniform(.9, 1.9), .13, r.uniform(0, 6.3), .5, 5, 1); L = Euler((r.uniform(.9, 1.5), 0, r.uniform(0, 6.3))).to_matrix(); base = Vector((x+math.cos(a)*.22*t*t*h, y+math.sin(a)*.22*t*t*h, h*t*(1-.055*t)))
                V += [tuple(base+L @ Vector(p)) for p in W]; F += [tuple(i+b0 for i in f) for f in G]
        add("kelp", V, F, kelp)
    alga = flat_mat("Algae", srgb("#16260f"), srgb("#5f7d2b"), .55, 1.6, .35)
    r2 = random.Random(12)
    for v in range(4):                                       # algae curtains: long ribbons that hang from an edge
        V, F = [], []
        for q in range((9, 14, 18, 7)[v]):
            x, y, h, w, a = r2.uniform(-1.3, 1.3), r2.uniform(-.22, .22), r2.uniform(1.2, 4.6)*r2.uniform(.6, 1), r2.uniform(.05, .16), r2.uniform(0, 6.3); b = len(V); n_ = 9
            for i in range(n_+1): t = i/n_; k = .22*math.sin(t*5+a)*t; ww = w*(1-.7*t)*(1+.35*math.sin(t*23+a)); V += [(x+k-ww, y+.1*math.cos(t*4+a)*t, -h*t+.1), (x+k+ww, y+.1*math.sin(t*4+a)*t, -h*t+.1)]
            F += [(b+2*i, b+2*i+1, b+2*i+3, b+2*i+2) for i in range(n_)]
        add("curtain", V, F, alga)
    def branch(V, F, p, d, l, rad, depth, flat):
        q = p+d*l; v, f = _tube([p, p.lerp(q, .5)+Vector((r.uniform(-.05, .05),)*3)*l, q], [rad, rad*.85, rad*.72], 6); b = len(V); V += v; F += [tuple(i+b for i in t) for t in f]
        if depth: 
            for s in range(2 if depth > 1 else 3): e = Vector((d.x+r.uniform(-.75, .75), (d.y+r.uniform(-.75, .75))*(.12 if flat else 1), d.z+r.uniform(-.15, .5))).normalized(); branch(V, F, q, e, l*r.uniform(.62, .86), rad*.7, depth-1, flat)
    for flat, m in ((1, rust), (1, plum), (0, bone), (0, rust)):
        V, F = [], []
        for q in range(3): branch(V, F, Vector((r.uniform(-.2, .2), 0 if flat else r.uniform(-.2, .2), -.1)), Vector((r.uniform(-.5, .5), 0, 1)).normalized(), .55, .075, 4, flat)
        add("coral", V, F, m)
    for v in range(2):                                       # tube sponges
        V, F = [], []
        for q in range(6):
            x, y, h, w = r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(.3, 1.0), r.uniform(.06, .12); prof = ((w*.8, -.1), (w, h*.6), (w*1.12, h), (w*.8, h), (w*.7, h*.5)); b = len(V); lx, ly = x*.5, y*.5; V += [(x+lx*z+rr*math.cos(j*.698), y+ly*z+rr*math.sin(j*.698), z) for rr, z in prof for j in range(9)]
            F += [(b+i*9+j, b+i*9+(j+1) % 9, b+(i+1)*9+(j+1) % 9, b+(i+1)*9+j) for i in range(4) for j in range(9)]
        add("sponge", V, F, plum if v else bone)
    for v in range(5):
        s = (r.uniform(.5, 1.2), r.uniform(.4, .9), r.uniform(.3, .7)); o = ruin(f"kit rubble {v}", [(-s[0], s[0], -s[1], s[1], -s[2], s[2])], c, [sea_stone("Rubble", srgb("#2d302c"), srgb("#837d6b"), "plain", weed=.5)], vox=.11, erode=.12, jut=0, bite=.35, seed=v); K.setdefault("rubble", []).append(o)
    return K
def surface(objs):
    """World-space face centers, normals and areas."""
    C, N_, A = [], [], []
    for o in objs:
        me = o.data; n = len(me.polygons); c, m, a = np.empty(n*3, np.float32), np.empty(n*3, np.float32), np.empty(n, np.float32); me.polygons.foreach_get("center", c); me.polygons.foreach_get("normal", m); me.polygons.foreach_get("area", a)
        M = np.array(o.matrix_world); C.append(c.reshape(-1, 3) @ M[:3, :3].T+M[:3, 3]); N_.append(m.reshape(-1, 3) @ M[:3, :3].T); A.append(a)
    return np.concatenate(C), np.concatenate(N_), np.concatenate(A)
def instances(name, models, P, N_, S, c, spin=1.0, upright=0.0, seed=0):
    """Place models on points, each standing on its surface normal, with its own size and turn."""
    rs = np.random.RandomState(seed); pick = rs.randint(0, len(models), len(P)); up = np.array([0, 0, 1.0])
    for k, m in enumerate(models):
        w = pick == k; p, nn, s = P[w], N_[w]*(1-upright)+up*upright, S[w]
        if not len(p): continue
        nn = nn/np.linalg.norm(nn, axis=1)[:, None]; rx = np.arccos(np.clip(nn[:, 2], -1, 1)); rz = np.arctan2(nn[:, 0], -nn[:, 1]); a = rs.rand(len(p))*2*math.pi*spin
        e = np.array([tuple((Euler((x, 0, z)).to_matrix() @ Euler((0, 0, t)).to_matrix()).to_euler()) for x, z, t in zip(rx, rz, a)], dtype=np.float32)
        me = bpy.data.meshes.new(f"{name} {k}"); me.vertices.add(len(p)); me.vertices.foreach_set("co", p.astype(np.float32).ravel()); me.update()
        me.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", e.ravel()); me.attributes.new("scl", "FLOAT", "POINT").data.foreach_set("value", s.astype(np.float32))
        o = obj(f"{name} {k}", me, c); md = o.modifiers.new("Grow", "NODES"); md.node_group = grower(m)
def grower(model):
    k = f"Grow {model.name}"; t = bpy.data.node_groups.get(k)
    if t: return t
    t = bpy.data.node_groups.new(k, "GeometryNodeTree"); t.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); n = N(t)
    i, o = n("NodeGroupInput"), n("NodeGroupOutput"); oi = n("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = model; r = n("GeometryNodeInputNamedAttribute", {"data_type":"FLOAT_VECTOR"}); r.inputs[0].default_value = "rot"; s = n("GeometryNodeInputNamedAttribute", {"data_type":"FLOAT"}); s.inputs[0].default_value = "scl"
    er = n("FunctionNodeEulerToRotation"); t.links.new(r.outputs[0], er.inputs[0]); ip = n("GeometryNodeInstanceOnPoints"); t.links.new(i.outputs[0], ip.inputs["Points"]); t.links.new(oi.outputs["Geometry"], ip.inputs["Instance"]); t.links.new(er.outputs[0], ip.inputs["Rotation"]); t.links.new(s.outputs[0], ip.inputs["Scale"]); t.links.new(ip.outputs[0], o.inputs[0]); return t
def pick(C, N_, A, count, dens, seed=0, jit=.15):
    rs = np.random.RandomState(seed); w = A*dens; w = np.maximum(w, 0); w = w/w.sum(); i = rs.choice(len(C), count, p=w); return C[i]+(rs.rand(count, 3)-.5)*jit, N_[i], rs
