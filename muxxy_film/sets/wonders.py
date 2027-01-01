"""The parts of the city that show what Muxxy does for people: what you can hand it, the document hall, the label watch and the statue that mends itself."""
from muxxy_film.sets.ruin import *; from muxxy_film.sets.city import *; from muxxy_film.characters import octopus
UP = Vector((0,0,1))
def turned(at, n_, lean=0):
    """A frame at a point, facing n_, leaning back by some degrees."""
    n_ = Vector((n_[0], n_[1], 0)).normalized(); rt = UP.cross(n_); up = (UP*math.cos(math.radians(lean))-n_*math.sin(math.radians(lean))).normalized(); return (rt, up), frame(at, (rt, up))
def offerings(H, C, gW, depth):
    """The kinds of goal New goal offers a person, one standing stone each (planner/goal_types.py)."""
    glyph = {
     "AN IDEA": [[(1.0*math.cos(a), 1.0*math.sin(a)), ((1.75 if i % 2 else 2.15)*math.cos(a), (1.75 if i % 2 else 2.15)*math.sin(a))] for i, a in enumerate(k*math.pi/5+.31 for k in range(10))]+[arc(0,0,.55,0,360,20)],
     "A DOCUMENT": [[(-1.4,-1.9),(-1.4,1.9),(.7,1.9),(1.4,1.2),(1.4,-1.9),(-1.4,-1.9)],[(-.8,.8),(.7,.8)],[(-.8,0),(.8,0)],[(-.8,-.8),(.4,-.8)]],
     "ISSUES": [arc(0,0,1.75,0,360,36), arc(0,0,.5,0,360,18)]+[arc(0,0,2.35,20+120*i,80+120*i,10) for i in range(3)],
     "A PULL REQUEST": [arc(-1.1,-1.4,.5,0,360,16), arc(-1.1,1.4,.5,0,360,16), arc(1.2,-1.4,.5,0,360,16), [(-1.1,-.9),(-1.1,.9)], [(1.2,-.9),(1.2,.6),(.6,1.4),(-.1,1.4)], [(.45,1.95),(-.1,1.4),(.45,.85)]],
     "A LABEL": [[(-1.9,1.2),(.7,1.2),(2.1,0),(.7,-1.2),(-1.9,-1.2),(-1.9,1.2)], arc(.75,0,.32,0,360,14)]}
    spots = [("AN IDEA",-17.5,-44.5,giant()),("A DOCUMENT",-10,-40.5,pale()),("ISSUES",8.2,-39.5,sand_stone()),("A PULL REQUEST",14.8,-42,pale()),("A LABEL",21,-46,lime())]
    for i, (t, x, y, m) in enumerate(spots):
        z = float(depth(np.array([float(x)]), np.array([float(y)]))[0]); (rt, up), M = turned((x,y,z), (-x*.028, -1), (2.5,-1.5,3.5,1,4)[i]); tall = (9.6,10.6,9.2,10.2,8.8)[i]
        aged(f"Offering {i}", [(-2.9,2.9,-3,tall,-2.1,-.1),(-3.5,3.5,-3,.9,-2.8,.6)], H, m, M=M, crumble=.3, top=tall, vox=.24)
        carve(t, [(t, 1.3 if len(t) < 9 else .95, 0, 0)], 5.6, 1.9, tuple(M @ Vector((0,2.2,.12))), (rt, up), C, depth=.22)
        relief(f"Glyph {t}", glyph[t], M @ Matrix.Translation((0,5.7,.05)), C, r=.17, glow=gW)
def document_hall(H, C, gW, gM):
    """A document is reviewed first, then improved in a pull request (planner/document_review.py, document_improve.py)."""
    sp = Vector((-37.5,51.5,1.2)); n0 = Vector((.79,-.61,0)); rt0 = UP.cross(n0); c, s = math.cos(math.radians(20)), math.sin(math.radians(20)); r1 = random.Random(3)
    aged("Document plinth", [(-10.4,10.4,-2,1.9,-3.4,4.6),(-11,11,-2,.8,-4,5.2)], H, basalt(), M=frame((sp.x,sp.y,0), (rt0, UP)), vox=.3)
    for side, word in ((-1,"REVIEW"),(1,"IMPROVE")):
        d = rt0*side*c+n0*s; nn = n0*c-rt0*side*s; (rt, up), M = turned(tuple(sp+d*4.7+UP*.5), nn, 7)
        aged(f"Page {word}", [(-4.5,4.5,0,16.4,-1.5,-.12)], H, pale(), M=M, crumble=.22, top=16.4, vox=.2, jut=0, bite=.6, erode=.12); aged(f"Page edge {word}", [(-4.6+.22*i,4.6-.1*i,-.2,15.6-.5*i,-1.5-.34*(i+1),-1.5-.34*i) for i in range(4)], H, sand_stone(), M=M, vox=.16, jut=0, bite=.4, erode=.05)
        carve(word, [(word,1.5,0,0)], 7.6, 2.1, tuple(M @ Vector((0,13.6,.1))), (rt, up), C, depth=.22)
        lines = [[(-3.5,11.4-i*1.02),(3.5-r1.random()*(2.4 if i % 4 == 3 else .7),11.4-i*1.02)] for i in range(9)]; hot = (1,4,5,7)
        relief(f"Lines {word}", [l for i, l in enumerate(lines) if i not in hot], M, C, r=.13)
        relief(f"Marked lines {word}", [lines[i] for i in hot], M, C, r=.16, glow=gM if side < 0 else gW)
        if side < 0: relief("Margin marks", [arc(-4.0,11.4-i*1.02,.26,0,360,12) for i in hot], M, C, r=.07, glow=gM)
        else: relief("Margin checks", [[(-4.3,11.42-i*1.02),(-4.05,11.12-i*1.02),(-3.7,11.75-i*1.02)] for i in hot], M, C, r=.07, glow=gW)
    (rt, up), M = turned((sp.x+n0.x*5.35, sp.y+n0.y*5.35, 1.35), n0); carve("DOCUMENTS", [("DOCUMENTS",1.35,0,0)], 11.5, 1.9, tuple(M.translation), (rt, up), C, depth=.24)
def label_watch(H, C, gW):
    """An eye on the wall of the private network, turned to the trackers. The ticks in the ring round it light as it looks. How often it looks is a setting (planner/label_watch.py), so no number is carved here."""
    x, y, z = -34, 32.6, 23.6
    aged("Watch pedestal", [(-44,-24,29.4,36.6,-3,11.5),(-42,-26,29.9,36,11.5,13.4)], H, giant(), crumble=.15, top=13.4)
    M = frame((x,29.9,z), "S"); w, h = 8.8, 4.7; R = (w*w+h*h)/(2*h); q = R-h
    lens = lambda X, Y, k: both(np.hypot(X, Y+q)-R*k-(k-1)*q*0, np.hypot(X, Y-q)-R*k)
    field("Watch ring", lambda X, Y, Z: both(np.hypot(X, Y)-11.4, -(np.hypot(X, Y)-9.5), between(Z, -2.6, -.4)), (-11.5,11.5,-11.5,11.5,-2.7,0), H, [sand_stone()], vox=.24, M=M, jut=.08, bite=.7, erode=.14)
    field("Watch lids", lambda X, Y, Z: any_(both(lens(X, Y, 1.0), -lens(X, Y, .88), between(Z, -2.8, .9)), both(lens(X, Y, .97), between(Z, -2.6, -1.3))), (-9.2,9.2,-5,5,-2.9,1), H, [giant()], vox=.18, M=M, jut=0, bite=.45, erode=.1)
    field("Watch eyeball", lambda X, Y, Z: any_(both(np.sqrt(X*X+Y*Y+(Z+2.6)**2)-4.1, lens(X, Y, .93)), both(np.abs(np.hypot(X, Y)-2.75)-.2, np.sqrt(X*X+Y*Y+(Z+2.6)**2)-4.32)), (-4.4,4.4,-4.4,4.4,-2.7,1.9), H, [pale()], vox=.13, M=M, jut=0, bite=.2, erode=.05)
    boxes("Watch pupil", [(x-1.75,x+1.75,28.0,28.9,z-.5,z+.5)], C, [emission_mat("Watching", CYAN, 9)], bevel=.3)
    relief("Iris", [[(1.95*math.cos(a),1.35*math.sin(a)),(2.5*math.cos(a),2.5*math.sin(a))] for a in [i*math.pi/12 for i in range(24)]], M @ Matrix.Translation((0,0,1.22)), C, r=.06, glow=gW)
    for i in range(12):
        a = math.radians(90-i*30); p = Vector((x+10.45*math.cos(a), 29.62, z+10.45*math.sin(a))); on = i in (0,1,2,3)
        o = boxes("Watch tick", [(-.26,.26,-.35,.35,-.75,.75)], C, [emission_mat("Tick, looked", CYAN, 6) if on else brass()], bevel=.08); o.location = p; o.rotation_euler = (0, math.radians(i*30), 0)
    carve("LABEL WATCH", [("LABEL WATCH",2.0,0,.75),("AS OFTEN AS YOU CHOOSE",.82,0,-1.25)], 15.5, 4.6, (-34,29.1,7.2), "S", C, depth=.3)
    glow = emission_mat("Agent at work", CYAN, 5); r1 = random.Random(9)
    for i in range(10):      # issues on their way in from the tracker
        t = (i+.5)/10; k = 1.0-.045*i; p = Vector((x+2.2*math.sin(t*7)+r1.uniform(-.8,.8), -7+34*t, 30.5+5.5*math.sin(t*math.pi)-7*t)); Mr = Matrix.Translation(p) @ Matrix.Rotation(r1.uniform(-.5,.5), 4, "Z") @ Matrix.Rotation(r1.uniform(-.25,.25), 4, "X")
        for o in (boxes("Issue stone", [(-1.25*k,1.25*k,-.5*k,.5*k,-.85*k,.85*k)], C, [slab_mat()], bevel=.1), boxes("Issue seam", [(-1.3*k,1.3*k,-.55*k,.55*k,-.72*k,-.62*k)], C, [glow])): o.matrix_world = Mr
        for f, s in (("S",-1),("N",1)): carve("ISSUE", [("ISSUE",.62*k,0,.08*k)], 2.0*k, .95*k, (0,s*(.5*k+.03),.08*k), f, C, depth=.09, thick=.2, res=2, border=False, M=Mr)
def mending(level=14.6):
    """Bleached stone with cracks through it. Below the level a crack burns red, at it the seam is being filled, and above it the seam has closed in gold and light."""
    m = bpy.data.materials.get("Mending stone")
    if m: return m
    m = pale().copy(); m.name = "Mending stone"; n = N(m.node_tree); out = next(x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL"); base = out.inputs["Surface"].links[0].from_socket
    p = n("ShaderNodeNewGeometry").outputs["Position"]; z = n("ShaderNodeSeparateXYZ", Vector=p).outputs[2]; w = n("ShaderNodeVectorMath", {"operation":"MULTIPLY_ADD"}, i0=n("ShaderNodeTexNoise", Vector=p, Scale=.55, Detail=5.0, Roughness=.6).outputs["Color"], i1=(2.2,2.2,2.2), i2=p).outputs[0]
    ed = n("ShaderNodeTexVoronoi", {"feature":"DISTANCE_TO_EDGE"}, Vector=w, Scale=.30).outputs[0]; crack = n("ShaderNodeMapRange", {"interpolation_type":"SMOOTHSTEP"}, Value=ed, From_Min=.010, From_Max=.030, To_Min=1.0, To_Max=0.0).outputs[0]
    lv = n("ShaderNodeValue"); lv.name = lv.label = "Healed to"; lv.outputs[0].default_value = level; h = n("ShaderNodeMath", {"operation":"SUBTRACT"}, i0=z, i1=lv.outputs[0]).outputs[0]
    k = n("ShaderNodeMapRange", Value=h, From_Min=-3.2, From_Max=3.2).outputs[0]; rc = n("ShaderNodeValToRGB", Fac=k); e = rc.color_ramp; e.elements[0].position = .12; e.elements[0].color = (1,.035,.008,1); e.elements[1].position = .88; e.elements[1].color = (.05,.75,1,1); a = e.elements.new(.5); a.color = (1,.42,.06,1)
    st = n("ShaderNodeMapRange", Value=k, To_Min=7.0, To_Max=4.0).outputs[0]
    gold = n("ShaderNodeBsdfPrincipled", Base_Color=(.93,.55,.17,1), Metallic=1.0, Roughness=.3).outputs[0]; seam = n("ShaderNodeMixShader", i0=.72, i1=gold, i2=n("ShaderNodeEmission", Color=rc.outputs[0], Strength=st).outputs[0]).outputs[0]
    m.node_tree.links.new(n("ShaderNodeMixShader", i0=crack, i1=base, i2=seam).outputs[0], out.inputs["Surface"]); return m
def health(H, C, gW):
    """A statue of Muxxy that closes its own cracks: found in the logs, filed as an issue, fixed, then checked a day after the deploy (planner/self_healing.py, health/)."""
    x, y = -5.5, 126.5; n_ = Vector((.24,-.97,0)); (rt, up), M = turned((x,y,0), n_)
    field("Health plinth", lambda X, Y, Z: any_(both(hexp(X, Y, 6.3), between(Z, -2, 1.3)), both(hexp(X, Y, 5.5), between(Z, 1.2, 5.6)), both(hexp(X, Y, 6.0), between(Z, 5.4, 6.4))), (-7.4,7.4,-7.4,7.4,-2,6.6), H, [basalt()], vox=.24, M=Matrix.Translation((x,y,0)) @ Matrix.Rotation(math.atan2(n_.y,n_.x),4,"Z"), jut=.08)
    carve("MUXXY HEALTH", [("MUXXY HEALTH",1.35,0,.55),("FOUND · FILED · FIXED · CHECKED",.6,0,-.95)], 9.6, 3.3, tuple(Vector((x,y,3.4))+n_*6.0), (rt, up), C, depth=.24)
    rig = octopus.make("Statue"); octopus.pose(rig, .35, "hover", spread=.9); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); k = 4.5; bm = bmesh.new(); eyes = []
    kids = [o for o in rig.children_recursive if o.type == "MESH"]; lo = 1e9
    for o in kids:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
        if "ye" in o.name.lower() and "arm" not in o.name.lower(): eyes.append(me)
        else: bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new("Statue of Muxxy"); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(mending()); me.shade_smooth()
    for p in me.polygons: p.material_index = 0
    lo = min(v.co.z for v in me.vertices); T = Matrix.Translation((x,y,6.0-lo*k*.80)) @ Matrix.Rotation(math.atan2(n_.y,n_.x)+math.pi/2, 4, "Z") @ Matrix.Diagonal((k,k,k,1))
    me.transform(T); obj("Statue of Muxxy", me, H); print("STATUE", len(me.polygons), "height", round(max(v.co.z for v in me.vertices), 1), [o.name for o in kids][:6])
    for e in eyes: e.materials.clear(); e.materials.append(emission_mat("Statue eyes", CYAN, 3)); e.transform(T); obj("Statue eye", e, C); [setattr(p, "material_index", 0) for p in e.polygons]
    for o in kids+[rig]: bpy.data.objects.remove(o)

def wordmark(C):
    """The name, after the brand wordmark: thick letters with worn, rounded edges, lit by the same daylight as the stone."""
    import addon_utils; addon_utils.enable("io_curve_svg"); root = os.path.abspath(f"{__file__}/../../..")
    before = set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=f"{root}/assets/logo/muxxy-wordmark.svg"); new = [o for o in bpy.data.objects if o not in before]
    for o in new: o.data.dimensions = "2D"; o.data.fill_mode = "BOTH"; o.data.extrude = 0
    def pull():
        V, F = [], []; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for o in new:
            e = o.evaluated_get(dg); me = e.to_mesh(); b = len(V); V += [o.matrix_world @ v.co for v in me.vertices]; F += [tuple(i+b for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
        return V, F
    V, _ = pull(); xs, ys = [v.x for v in V], [v.y for v in V]; wd = max(xs)-min(xs); cx, cy = (max(xs)+min(xs))/2, (max(ys)+min(ys))/2; k = new[0].matrix_world.to_scale().x; out = []
    def solid(name, depth, mat):
        """Each letter is cut out square and solid, and only then are its edges worn round. Rounding the outline first leaves letters with thin curls without a front."""
        for o in new: d = o.data; d.extrude = depth*wd/k; d.bevel_depth = d.offset = 0
        V, F = pull(); o = mesh(name, [((v.x-cx)/wd, (v.y-cy)/wd, v.z/wd) for v in V], F, C, [mat]); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); left = sum(len(e.link_faces) == 1 for e in bm.edges); bm.to_mesh(o.data); bm.free(); assert left == 0, f"{left} open edges in the {name}"
        r = o.modifiers.new("Solid", "REMESH"); r.mode = "VOXEL"; r.voxel_size = .0016; r.use_smooth_shade = True; w = o.modifiers.new("Worn", "SMOOTH"); w.factor = .5; w.iterations = 14
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; me.shade_smooth(); o.hide_render = True; out.append(o); return o
    m, n = material("Wordmark")
    if n:
        g = n("ShaderNodeTexCoord").outputs["Object"]; a = n("ShaderNodeTexNoise", Vector=g, Scale=9.0, Detail=9.0, Roughness=.68).outputs[0]; b = n("ShaderNodeTexNoise", Vector=g, Scale=70.0, Detail=5.0, Roughness=.7).outputs[0]
        ramp = n("ShaderNodeMapRange", {"interpolation_type":"SMOOTHSTEP"}, Value=a, From_Min=.40, From_Max=.66, To_Min=0, To_Max=.62).outputs[0]
        col = n("ShaderNodeMix", {"data_type":"RGBA"}, i0=ramp, i6=PURPLE, i7=srgb("#2a2440")).outputs[2]; bump = n("ShaderNodeBump", Strength=.5, Distance=.02, Height=b).outputs[0]
        n("ShaderNodeOutputMaterial", Surface=n("ShaderNodeBsdfPrincipled", Base_Color=col, Roughness=.46, Normal=bump, Emission_Color=PURPLE, Emission_Strength=.05).outputs[0])
    solid("Wordmark", .050, m)
    for o in new: bpy.data.objects.remove(o)
    return out[0]
