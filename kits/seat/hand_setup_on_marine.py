"""The hands setup file on the marine, by the written fits (Nov 29, Josh: "please redo the file using the torso and arm fits
as they are ideally with the wrists landing at the world origin. Everything else with the hands can be as it was as long
as they are now correct and not left or right mixed up"; earlier: the arm on the torso "was done and should be correct
everytime").

    blender -b --factory-startup --python kits/seat/hand_setup_on_marine.py -- SETUP.blend RENDER_DIR

Edits SETUP.blend in place (his file as it is backed up first to "... (before on marine <time>).blend"). His own objects
(the adapters, the Turtle Ninja parts) are not touched. It replaces the collections make_hand_setup.py /
hand_setup_upright.py made (hands, arms, torso) with:
- "Arms on Torso 2 (by fit, wrist on the origin)": per arm, Mar Fil Torso 2 (library frame) with the arm on its
  Shoulder R socket by the arm's written Shoulder R fit, the pair moved (no turn) so the arm's wrist (its Hand R socket
  centre) is on the world origin. Each arm has its own torso (one shared mesh).
- "Hands on Arm 2A R (by fit)": per hand, on Arm 2A R's Hand R socket (wrist on the origin) by the hand's written Hand R
  fit, so a right hand sits as a right hand. A hand with no Hand R fit: its wrist face (wrist_flat_test.py) on the
  socket, facing into the arm, turned by guess, named "(no fit: wrist guess)".
One arm and one hand showing at a time (eye icons). Renders both sheets to RENDER_DIR."""
import os, sys, time, shutil, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE): sys.path.insert(0, p)
import bpy
from mathutils import Vector, Matrix
import batch as B, geom as G, render as R
import make_hand_setup as H

LIB = "D:/Kitbash Library"
TORSO_REL = "Mar Fil - Tacticus/AssaultMarines-V2/Chests/MarFil Assault - Torso 2"
REF_ARM = "MarFil Assault - Arm 2A R"
OLD = ("Hands on the adapter (check and move)", "Arms on the adapter (check and move)", "Torso for scale (on Arm 2A R)",
       "Torso for scale (on Arm 2A R by its fit)")
ARMS_TOP, HANDS_TOP = "Arms on Torso 2 (by fit, wrist on the origin)", "Hands on Arm 2A R (by fit)"
OLD = OLD + (ARMS_TOP, HANDS_TOP)                    # a rerun replaces its own collections
Q = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])   # wrist frame (+Z into the hand) -> socket (+Z along -Y, out of the arm)


def sock(sc, t): return next((G.M4(s["matrix"]) for s in sc.get("sockets") or [] if s["type"] == t), None)


def coll(name, parent):
    c = bpy.data.collections.new(name); parent.children.link(c); return c


def drop(c):
    for ch in list(c.children): drop(ch)
    for o in list(c.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)


def main(A):
    import wrist_flat_test as W
    setup, rdir = A[0], A[1]; os.makedirs(rdir, exist_ok=True)
    bak = setup[:-6] + " (before on marine %s).blend" % time.strftime("%H%M"); shutil.copyfile(setup, bak); print("BACKUP", bak)
    cat = {p["name"]: p for p in json.load(open(os.path.join(LIB, "_builder", "catalog.json"), encoding="utf-8"))["parts"]}
    bpy.ops.wm.open_mainfile(filepath=setup, load_ui=False); bpy.context.view_layer.update()
    for n in OLD:
        if n in bpy.data.collections: drop(bpy.data.collections[n]); print("REMOVED", n)
    scn = bpy.context.scene.collection
    tsc = B.sidecar(LIB, TORSO_REL); S_sh = sock(tsc, "Shoulder R")
    tme = B.make_mesh("MarFil Assault - Torso 2", B.stl_tris(LIB, TORSO_REL, tsc), np.eye(4)).data
    rel = lambda nm: cat[nm]["path"][:-4].replace(chr(92), "/")
    # arms on the torso by fit, each pair moved so the arm's wrist is on the origin
    top = coll(ARMS_TOP, scn); made = []; ref_hand_sock = None
    for nm, why in H.ARMS:
        r = rel(nm); sc = B.sidecar(LIB, r)
        A0 = S_sh @ G.M4(sc["fits"]["Shoulder R"])                       # arm in the torso's frame
        wr = A0 @ sock(sc, "Hand R"); sh = np.eye(4); sh[:3, 3] = -wr[:3, 3]
        c = coll(nm, top)
        a = B.make_mesh(nm, B.stl_tris(LIB, r, sc), np.eye(4)); c.objects.link(a); a.matrix_world = Matrix((sh @ A0).tolist())
        a.color = (0.72, 0.72, 0.74, 1); a["kb_part"] = r; a["kb_kind"] = why; a["kb_guess"] = "on Torso 2 by its Shoulder R fit"
        t = bpy.data.objects.new("Torso 2 (for %s)" % nm, tme); c.objects.link(t); t.matrix_world = Matrix(sh.tolist())
        t.color = (0.6, 0.8, 0.4, 1); t["kb_part"] = TORSO_REL
        made.append(("arm", c, [a, t]))
        if nm == REF_ARM: ref_hand_sock = sh @ wr
        print("ARM  %-48s wrist moved by %s" % (nm[:48], (-wr[:3, 3]).round(2)))
    # hands on Arm 2A R's wrist by their Hand R fits
    top2 = coll(HANDS_TOP, scn)
    for nm, why in H.HANDS:
        r = rel(nm); sc = B.sidecar(LIB, r); T = B.stl_tris(LIB, r, sc); F = (sc.get("fits") or {}).get("Hand R")
        if F is not None: M = ref_hand_sock @ G.M4(F); how = "by its Hand R fit" + (" (exact)" if "Hand R" in (sc.get("exact") or []) else " (old fit)")
        else:
            w = W.wrist(T)
            if w is not None: M = ref_hand_sock @ Q @ W.frame(T, w); how = "no fit: wrist guess"
            else:      # no fit, no wrist face: kept, standing beside the wrist (+X 25 mm) for him to place
                import hand_setup_upright as HU
                V = T.reshape(-1, 3); key = np.round(V, 6); uq, inv = np.unique(key, axis=0, return_inverse=True)
                M = HU.upright(uq, inv.reshape(-1, 3)); M[0, 3] += 25.0; how = "no fit, no wrist: standing beside the wrist"
        c = coll(nm if F is not None else "%s (%s)" % (nm, how.split(":")[0]), top2)
        o = B.make_mesh(nm, T, np.eye(4)); c.objects.link(o); o.matrix_world = Matrix(M.tolist())
        o.color = (0.85, 0.55, 0.25, 1); o["kb_part"] = r; o["kb_kind"] = why; o["kb_guess"] = how
        made.append(("hand", c, [o])); print("HAND %-48s %s" % (nm[:48], how))
    # one arm and one hand showing
    vl = bpy.context.view_layer.layer_collection
    for lc in vl.children:
        if lc.name in (ARMS_TOP, HANDS_TOP):
            lc.hide_viewport = False
            for n, ch in enumerate(lc.children): ch.hide_viewport = n > 0
    bpy.ops.wm.save_mainfile(filepath=setup); print("SAVED", setup)
    # renders: the hands each on Arm 2A R with its torso; the arms each with their torso
    sc_ = bpy.context.scene; cam = R.setup(420)
    for o in sc_.objects:
        if o.type == 'MESH': o.hide_render = True
    ref = next(m for m in made if m[0] == "arm" and m[1].name == REF_ARM)[2]
    def shot(f, cen, w, d):
        d = Vector(d); d.normalize(); cam.data.ortho_scale = w
        cam.location = cen + d * 400; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc_.render.filepath = f; bpy.ops.render.render(write_still=True); return f
    for kind, out in (("hand", "on_marine_hands.png"), ("arm", "on_marine_arms.png")):
        tiles = []
        for k, c, objs in [m for m in made if m[0] == kind]:
            show = objs + (ref if kind == "hand" else [])
            for o in show: o.hide_render = False
            bpy.context.view_layer.update()
            V = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in show])
            cen = Vector(((V.max(0) + V.min(0)) / 2).tolist()); size = float((V.max(0) - V.min(0)).max())
            for dv in ((0, -1, 0.15), (1, -0.6, 0.3)): tiles.append(shot(os.path.join(rdir, "m_%d.png" % len(tiles)), cen, size * 1.1, dv))
            for o in show: o.hide_render = True
        px = [np.array(bpy.data.images.load(f).pixels[:]).reshape(420, 420, 4) for f in tiles]
        while len(px) % 6: px.append(np.full((420, 420, 4), 0.8))
        img = np.concatenate([np.concatenate(px[i:i + 6], 1) for i in range(0, len(px), 6)][::-1], 0)
        im = bpy.data.images.new(kind, img.shape[1], img.shape[0]); im.pixels = img.ravel()
        im.filepath_raw = os.path.join(rdir, out); im.file_format = "PNG"; im.save()
        for f in tiles: os.remove(f)
    print("RENDERED", rdir)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
