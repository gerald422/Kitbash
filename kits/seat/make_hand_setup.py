"""The hands setup file (Nov 29, Josh: "Yes go ahead" to the wrist adapter plan agreed Nov 22: about 9 hand fits on the
adapter and 4-5 adapter seats on the wrists).

    blender --background --factory-startup --python kits/seat/make_hand_setup.py -- "Wrist adapters (2026-11-22).blend" OUT.blend RENDER_DIR

A copy of Josh's adapter file (his four adapters and Turtle Ninja hands/arm stay as he placed them), plus raw library
parts in two rows for him to seat by eye:
- "Hands to seat on the adapter": one example of each hand kind per maker (melee, pistol, bionic), at y = -60.
- "Arms to take the adapter": one right arm per wrist kind, each with a copy of the flat adapter beside it, at y = +60.
Each part's mesh is the STL in its own coordinates (sidecar scale), the object only moved along x, so a seat he makes
reads straight back as own -> adapter. Renders an overview and each row to RENDER_DIR. The adapter file is not changed."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE): sys.path.insert(0, p)
import bpy
from mathutils import Vector
import batch as B, render as R

LIB = "D:/Kitbash Library"
HANDS = [   # (part name, why)
    ("MarFil Assault - Chain Sword 1 R", "Mar Fil melee (his reference fits on Arm 2A R, notes 169)"),
    ("MarFil Assault - Chain Sword 2 R", "Mar Fil melee, second angle"),
    ("MarFil Assault - Chain Sword 3 R", "Mar Fil melee, third angle"),
    ("MarFil Assault - Bolt Pistol R", "Mar Fil pistol grip"),
    ("MarFil Bladeguard - Sword 1A Bionic", "Mar Fil bionic"),
    ("Marta Jan 2026 - Chain Sword 1", "Marta melee"),
    ("Marta Jun 2026 - Pistol 1", "Marta pistol"),
    ("Marta Jul 2026 - Bionic Hand Sword", "Marta bionic"),
    ("Springles Carsoran Axes - Carsoran Power Axe A V1", "Springles melee"),
    ("Springles Equipment - Combat Knife V1", "Springles melee (knife)"),
    ("BBoosty Consul - Power Axe", "BBoosty melee"),
    ("BBoosty Iron Father - Bolt Pistol", "BBoosty pistol"),
    ("BBoosty Medusas Mortals - Chain Sword Bionic Hand", "BBoosty bionic"),
]
ARMS = [
    ("MarFil Assault - Arm 2A R", "Mar Fil flat wrist"),
    ("Marta Jul 2025 - Arm 2 R", "Marta flat wrist"),
    ("Marta Jul 2025 - Arm 6 Bionic R", "Marta bionic wrist"),
    ("Springles Pattern C - Duel Melee Arm 1 R", "Springles wrist"),
    ("BBoosty Medusas Mortals - Arm 1 R", "BBoosty wrist"),
    ("BBoosty Medusas Mortals - Arm 1 Bionic R", "BBoosty bionic wrist"),
]
STEP = 45.0


def coll(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c


def main(A):
    src, out, rdir = A[0], A[1], A[2]; os.makedirs(rdir, exist_ok=True)
    if os.path.exists(out): raise SystemExit("%s exists: not overwriting" % out)
    cat = {p["name"]: p for p in json.load(open(os.path.join(LIB, "_builder", "catalog.json"), encoding="utf-8"))["parts"]}
    bpy.ops.wm.open_mainfile(filepath=src, load_ui=False)
    flat = bpy.data.objects["Wrist adapter - flat"]
    rows = []
    for title, items, y, col in (("Hands to seat on the adapter", HANDS, -60.0, (0.85, 0.55, 0.25, 1)),
                                 ("Arms to take the adapter", ARMS, 60.0, (0.72, 0.72, 0.74, 1))):
        c = coll(title); objs = []
        for k, (nm, why) in enumerate(items):
            p = cat.get(nm)
            if p is None: print("MISSING", nm); continue
            rel = p["path"][:-4].replace(chr(92), "/")
            T = B.stl_tris(LIB, rel, B.sidecar(LIB, rel)); V = T.reshape(-1, 3); mid = (V.max(0) + V.min(0)) / 2
            o = B.make_mesh(nm, T, np.eye(4))         # own coordinates in the mesh; the object only moved (its middle on the spot)
            c.objects.link(o); o.location = Vector(((k - (len(items) - 1) / 2) * STEP, y, 0)) - Vector(mid.tolist()); o.color = col
            o["kb_part"] = rel; o["kb_kind"] = why
            if "Arms" in title:                       # a flat adapter beside each arm, for him to put on its wrist
                a = flat.copy(); a.name = "Adapter for " + nm; c.objects.link(a)
                a.location = Vector(((k - (len(items) - 1) / 2) * STEP, y - 22, 0)); a.color = (0.35, 0.6, 1, 1)
            objs.append((o, float((V.max(0) - V.min(0)).max()), Vector(((k - (len(items) - 1) / 2) * STEP, y, 0)), why))
        rows.append((title, objs))
        print("ROW", title, len(objs))
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
    print("SAVED", out)
    # renders: one close tile per part (an arm with its adapter), then a sheet per row, and the adapters in the middle
    cam = R.setup(420); sc = bpy.context.scene
    def shot(f, cen, w):
        d = Vector((0.45, -1, 0.5)); d.normalize(); cam.data.ortho_scale = w
        cam.location = cen + d * 400; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f; bpy.ops.render.render(write_still=True); return f
    for title, objs in rows:
        tag = "hands" if "Hands" in title else "arms"; tiles = []
        for k, (o, size, spot, why) in enumerate(objs):
            cen = spot + Vector((0, -11, 0)) if tag == "arms" else spot
            tiles.append(shot(os.path.join(rdir, "t_%s_%02d.png" % (tag, k)), cen, size * 1.25 + (22 if tag == "arms" else 2)))
            print("TILE %s %d %s | %s" % (tag, k + 1, o.name, why))
        px = [np.array(bpy.data.images.load(f).pixels[:]).reshape(420, 420, 4) for f in tiles]
        while len(px) % 5: px.append(np.full((420, 420, 4), 0.8))
        img = np.concatenate([np.concatenate(px[i:i + 5], 1) for i in range(0, len(px), 5)][::-1], 0)
        im = bpy.data.images.new(tag, img.shape[1], img.shape[0]); im.pixels = img.ravel()
        im.filepath_raw = os.path.join(rdir, "hand_setup_%s.png" % tag); im.file_format = "PNG"; im.save()
        for f in tiles: os.remove(f)
    sc.render.resolution_x = 900; sc.render.resolution_y = 700
    shot(os.path.join(rdir, "hand_setup_adapters.png"), Vector((0, 0, 4)), 45)

if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except SystemExit as e: print("STOPPED:", e, flush=True)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
