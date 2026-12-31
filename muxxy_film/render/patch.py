"""Put the new guide into frames that are already rendered. PATCH=folder of the old frames. Only the part of the picture that either guide touches is drawn again, and its edges are blended into the old frame.
This works because the city, the water and the light are worked out from the frame number, so they come out the same every time. Each frame reports SEAM: how much the new part and the old frame differ along the blended edge, on a scale of 0 to 255."""
import bpy, os, numpy as np
FROM = os.environ.get("PATCH"); EDGE, ROOM, SHADE = 52, 22, 60          # in pixels of a 1920 picture: the width of the blended edge, the room between it and him, and extra room below him for his shadow
# Frames that have to be drawn whole, because the narration, a sign or the scenery has changed since the old ones were made: section, first frame, last frame.
WHOLE = {2:(418, 9999), 5:(230, 9999), 19:(186, 9999), 20:(0, 9999)}
def whole(n, frame): a, b = WHOLE.get(n, (1, 0)); return not FROM or a <= frame <= b
MEND = bool(os.environ.get("MEND")) and bool(FROM)          # go over finished patched frames again, and draw only the places where some of the first guide is left
def spread(objs, cam, S, but=None):
    """The box in the picture that these objects fill: left, right, bottom, top, each 0 to 1. None when they are out of view. With but=(left, right, bottom, top), only the points outside that box and inside the picture count."""
    dg = bpy.context.evaluated_depsgraph_get(); P = []; m = cam.matrix_world.inverted(); f = cam.data.lens/cam.data.sensor_width; r = S.render.resolution_x/S.render.resolution_y
    for o in objs:
        if o.type not in ("MESH","CURVE","SURFACE","META"): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        if me and len(me.vertices): q = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", q); M = np.array(m @ ev.matrix_world); P.append(q.reshape(-1, 3) @ M[:3, :3].T+M[:3, 3])
        ev.to_mesh_clear()
    if not P: return None
    P = np.concatenate(P); P = P[P[:, 2] < -.15]
    if not len(P): return None
    x, y = .5+f*P[:, 0]/-P[:, 2], .5+f*r*P[:, 1]/-P[:, 2]; 
    if but is not None:
        k = (x > 0) & (x < 1) & (y > 0) & (y < 1) & ((x < but[0]) | (x > but[1]) | (y < but[2]) | (y > but[3])); x, y = x[k], y[k]
        if not len(x): return None
    b = x.min(), x.max(), y.min(), y.max(); return None if b[1] < 0 or b[0] > 1 or b[3] < 0 or b[2] > 1 else b
def area(S, *boxes):
    u = S.render.resolution_x/1920; w, h = S.render.resolution_x/u, S.render.resolution_y/u; SIDE, UP, DOWN = (EDGE+ROOM)/w, (EDGE+ROOM)/h, (EDGE+ROOM+SHADE)/h
    B = [b for b in boxes if b]
    if not B: return None
    return max(0, min(b[0] for b in B)-SIDE), min(1, max(b[1] for b in B)+SIDE), max(0, min(b[2] for b in B)-DOWN), min(1, max(b[3] for b in B)+UP)
def clean(S, box):
    """The part of a patched area where nothing of the old frame shows."""
    u = S.render.resolution_x/1920; w, h = S.render.resolution_x/u, S.render.resolution_y/u; e = EDGE-3; return (box[0]+e/w if box[0] > 0 else -9, box[1]-e/w if box[1] < 1 else 9, box[2]+e/h if box[2] > 0 else -9, box[3]-e/h if box[3] < 1 else 9)
def pixels(path):
    i = bpy.data.images.load(path, check_existing=False); w, h = i.size; a = np.empty(w*h*4, np.float32); i.pixels.foreach_get(a); return i, a.reshape(h, w, 4)
def blend(new, old, box, to, quality):
    i, a = pixels(new); j, b = pixels(old); h, w = a.shape[:2]; x0, x1, y0, y1 = round(box[0]*w), round(box[1]*w), round(box[2]*h), round(box[3]*h); X, Y = np.arange(w)[None, :], np.arange(h)[:, None]; far = np.full((h, w), 1e6, np.float32)
    for at_edge, d in ((x0 > 0, X-x0-2), (x1 < w, x1-3-X), (y0 > 0, Y-y0-2), (y1 < h, y1-3-Y)):          # no blending where the area reaches the side of the picture
        if at_edge: far = np.minimum(far, d)
    k = np.clip(far/(EDGE*w/1920), 0, 1); k[(X < x0)[0][None, :].repeat(h, 0) | (X >= x1)[0][None, :].repeat(h, 0) | (Y < y0).repeat(w, 1) | (Y >= y1).repeat(w, 1)] = 0; k = k*k*(3-2*k); band = (k > .02) & (k < .98); d = np.abs(a[..., :3]-b[..., :3]).max(2)*255
    b[..., :3] += (a[..., :3]-b[..., :3])*k[..., None]; seam = (float(d[band].mean()), float(np.percentile(d[band], 95))) if band.any() else (0.0, 0.0); j.pixels.foreach_set(b.ravel()); j.filepath_raw = to; j.file_format = "JPEG"; j.save(quality=quality); [bpy.data.images.remove(q) for q in (i, j)]; return seam
