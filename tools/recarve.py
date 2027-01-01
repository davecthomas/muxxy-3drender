"""Change the words on one carved sign in a finished city file, without building the city again. A new build scatters the plants and rubble afresh, so shots made before it would no longer match.
blender -b CITY.blend -P tools/recarve.py -- OUT.blend "OLD NAME" "NEW NAME"      Change the sign's line in muxxy_film/sets/build.py or wonders.py first: the new sign is carved from it. To change a smaller line on a sign that keeps its name, give the same name twice."""
import os, re, sys; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.abspath(f"{__file__}/../..")); import bpy
from muxxy_film.sets import city; from muxxy_film.sets.ruin import warp_objects
out, old, new = sys.argv[sys.argv.index("--")+1:]; sets = os.path.abspath(f"{__file__}/../../muxxy_film/sets"); line = re.search(r'(?:panel|carve)\(("'+re.escape(new)+r'",.*?depth=[.\d]+)\)', open(f"{sets}/build.py").read()+open(f"{sets}/wonders.py").read()).group(1).replace(", C, depth=", ", depth=")
gone = [bpy.data.objects[old], bpy.data.objects[f"{old} border"]]; C = gone[0].users_collection[0]; want = [[m.name for m in o.data.materials] for o in gone]
for o in gone: bpy.data.objects.remove(o)
had = set(bpy.data.objects); eval("city.carve("+line.replace(", depth=", ", C, depth=")+")", dict(city=city, C=C))
made = [o for o in C.objects if o not in had]; bpy.context.view_layer.update(); warp_objects(made); bpy.context.view_layer.update()
for o in made: print("CARVED", o.name, len(o.data.polygons), "faces", [m.name for m in o.data.materials], [round(min(v.co[i] for v in o.data.vertices), 1) for i in range(3)], [round(max(v.co[i] for v in o.data.vertices), 1) for i in range(3)])
assert len(made) == 2 and [[m.name for m in o.data.materials] for o in made] == want, "the new sign does not match the old one"
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out)); print("SAVED", out)
