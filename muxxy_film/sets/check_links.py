"""Does every connection touch what it is meant to join? blender -b FILE.blend -P muxxy_film/sets/check_links.py
Each end is measured to the nearest stone that is not part of any connection, and that stone must be the one links.py names."""
import sys, os; sys.path.insert(0, os.path.abspath(f"{__file__}/../../.."))
from muxxy_film.core.common import *; from muxxy_film.sets.ruin import warp; from muxxy_film.sets import links
from mathutils.bvhtree import BVHTree
OWN = ("aq ","cable ","port ","cable sign","boss ","gland ","row ","stub ","Import cables"); T = {}
def tree(pred):
    V, F, N_ = [], [], []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or not len(o.data.polygons) or not pred(o.name) or o.name.startswith(("Octopus","mod ","name ","Sea floor","kit ")): continue
        M = o.matrix_world; b = len(V); V += [M @ v.co for v in o.data.vertices]; F += [tuple(i+b for i in p.vertices) for p in o.data.polygons]; N_ += [o.name]*len(o.data.polygons)
    return BVHTree.FromPolygons(V, F), N_
B, NB = tree(lambda n: not n.startswith(OWN)); A, NA = tree(lambda n: n.startswith("aq ") and "light" not in n and "channel" not in n and "fall" not in n)
bad = 0
for l in links.LINKS:
    pts = [(l["pts"][0], l["ends"][0], l["z"][0] if l["form"] == "cable" else l["z"]), (l["pts"][-1], l["ends"][1], l["z"][1] if l["form"] == "cable" else (l.get("drop") or l["z"]-(2 if l.get("roof") else 0)))]
    if l.get("split"): pts = pts[:1]+[(q, "Provider", z) for q, z in zip(l["split"], l["split_z"])]
    for (x, y), want, z in pts:
        if want == 'free': continue            # the row main: the rows join it along its length
        p = warp((x, y, 1.6 if z is None else z)); aq = want.startswith("aq "); own = f"aq {l['id']} "; t, N_ = (A, NA) if aq else (B, NB); near = {}
        for q, _, i, d in t.find_nearest_range(p, 9):
            if N_[i].startswith(own): continue
            near[N_[i]] = min(d, near.get(N_[i], 99))
        d = min((v for k, v in near.items() if k.startswith(want)), default=None); ok = d is not None and d < 2.6; bad += not ok
        if not ok: print("LINK MISS", l["id"], want, None if d is None else round(d, 1), "nearest:", sorted(((round(v, 1), k) for k, v in near.items()))[:3])
print("LINKS", len(links.LINKS), "misses", bad)
