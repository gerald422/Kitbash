"""The hands setup file (Nov 29, Josh: "Yes go ahead" to the wrist adapter plan agreed Nov 22: about 9 hand fits on the
adapter and 4-5 adapter seats on the wrists).

    blender --background --factory-startup --python kits/seat/make_hand_setup.py -- "Wrist adapters (2026-11-22).blend" OUT.blend RENDER_DIR

A copy of Josh's adapter file (his four adapters and Turtle Ninja hands/arm stay as he placed them), plus one library
part per wrist kind, each in its own collection, put on the adapter by a best guess for him to check and move (Nov 29,
Josh: "They should go fully on... Try to find the wrist but mostly this is setting the file up so I can move them onto
the correct position if needed"):
- hands: the wrist flat's centre on the adapter's origin, its normal down (-Z), turned so the hand sits the way his
  Turtle Ninja hands do (wrist_flat_test.py, notes 182). No flat found: left upright above the adapter, named so.
- arms: the wrist (the round flat furthest from the shoulder; else the far end) on his Turtle Ninja arm's wrist, the arm
  turned the same way round.
Each part's mesh is the STL in its own coordinates (sidecar scale), the object holds the placement, so his correction
reads straight back as own -> adapter. Renders one tile per part on the adapter to RENDER_DIR. The adapter file is not changed."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE): sys.path.insert(0, p)
import bpy
from mathutils import Vector, Matrix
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


def coll(name, parent=None):
    c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c


def world_tris(o):
    import geom as G
    T = G.tris(o); M = np.array(o.matrix_world); return T @ M[:3, :3].T + M[:3, 3]


def arm_wrist(T, shoulder):
    """an arm's wrist: (centre, outward normal, found?). The round flat facing out of the part furthest from the shoulder;
    without one, the far end (the surface beyond 85% of the furthest reach) and its direction from the shoulder."""
    import wrist_flat_test as W
    cen = T.reshape(-1, 3).mean(0); best = None
    for a, c, n, rnd, idx in W.flats(T):
        if (c - cen) @ n <= 0 or not (0.55 < rnd < 0.95): continue
        d = float(np.linalg.norm(c - shoulder))
        if best is None or d > best[0]: best = (d, c, n)
    V = T.reshape(-1, 3); r = np.linalg.norm(V - shoulder, axis=1); far = V[r > 0.85 * r.max()].mean(0)
    if best is not None and best[0] > 0.6 * r.max(): return best[1], best[2], True
    d = far - shoulder; return far, d / np.linalg.norm(d), False


def turn_about(n, ang):
    import geom as G
    return G.rot(tuple(n), ang)


def main(A):
    import geom as G, wrist_flat_test as W, math
    src, out, rdir = A[0], A[1], A[2]; os.makedirs(rdir, exist_ok=True)
    if os.path.exists(out) and "--replace" not in A: raise SystemExit("%s exists: not overwriting" % out)
    cat = {p["name"]: p for p in json.load(open(os.path.join(LIB, "_builder", "catalog.json"), encoding="utf-8"))["parts"]}
    bpy.ops.wm.open_mainfile(filepath=src, load_ui=False); bpy.context.view_layer.update(); ob = bpy.data.objects
    # his Turtle Ninja hands on the adapters: the turn a hand sits at round the wrist
    angs = []
    for nm in ("TN Chainsword Neutral", "TN Chainsword Pointed", "TN Chainsword Relaxed", "TN Mk10 Assault Pistol 1"):
        ha = W.hand_angle(world_tris(ob[nm]), np.eye(4))
        if ha: angs.append(ha[0])
    ref_ang = math.degrees(math.atan2(np.mean(np.sin(np.radians(angs))), np.mean(np.cos(np.radians(angs)))))
    # his Turtle Ninja arm on the flat adapter: where an arm's wrist sits, and which way round the arm goes
    fV = world_tris(ob["Wrist adapter - flat"]).reshape(-1, 3)
    rc, rn = np.array([0.0, 0.0, float(fV[:, 2].min())]), np.array([0.0, 0.0, 1.0])     # the adapter's underside, facing the hand
    rd = world_tris(ob["TN Mk10 2.0 Arm Right A 1"]).reshape(-1, 3).mean(0) - rc; rd -= (rd @ rn) * rn; rd /= np.linalg.norm(rd)
    print("reference hand turn %.0f deg; TN arm wrist at %s normal %s" % (ref_ang, rc.round(2), rn.round(2)))
    vl = bpy.context.view_layer.layer_collection; made = []
    for title, items, col, kind in (("Hands on the adapter (check and move)", HANDS, (0.85, 0.55, 0.25, 1), "hand"),
                                    ("Arms on the adapter (check and move)", ARMS, (0.72, 0.72, 0.74, 1), "arm")):
        top = coll(title)
        for k, (nm, why) in enumerate(items):
            p = cat.get(nm)
            if p is None: print("MISSING", nm); continue
            rel = p["path"][:-4].replace(chr(92), "/")
            T = B.stl_tris(LIB, rel, B.sidecar(LIB, rel))
            if kind == "hand":
                w = W.wrist(T); found = w is not None
                if found:
                    M = W.frame(T, w); ha = W.hand_angle(T, M)
                    if ha: Rz = np.eye(4); Rz[:3, :3] = G.rot((0, 0, 1), ref_ang - ha[0]); M = Rz @ M
                else:
                    V = T.reshape(-1, 3); M = np.eye(4); M[:3, 3] = -(V.max(0) + V.min(0)) / 2 + np.array([0, 0, (V.max(0) - V.min(0))[2] / 2 + 3])
            else:
                pad = next((s for s in B.sidecar(LIB, rel).get("sockets") or [] if s.get("type") == "Pad R"), None)
                sh = np.array(pad["matrix"], float).reshape(4, 4)[:3, 3] if pad else np.zeros(3)   # the shoulder: its Pad R
                hs = next((s for s in B.sidecar(LIB, rel).get("sockets") or [] if s.get("type") == "Hand R"), None)
                if hs:                                 # its old Hand R socket marks the wrist: centre, Y into the arm
                    H = np.array(hs["matrix"], float).reshape(4, 4); c, n, found = H[:3, 3], -H[:3, 1] / np.linalg.norm(H[:3, 1]), True
                else: c, n, found = arm_wrist(T, sh)
                R1 = G.rot_to(n, rn); d = R1 @ (T.reshape(-1, 3).mean(0) - c); d -= (d @ rn) * rn
                ang = math.degrees(math.atan2(np.cross(d, rd) @ rn, d @ rd)) if np.linalg.norm(d) > 1e-6 else 0.0
                Rm = turn_about(rn, ang) @ R1; M = np.eye(4); M[:3, :3] = Rm; M[:3, 3] = rc - Rm @ c
            label = nm if found else nm + " (wrist not found)"
            c = coll(label, top)
            o = B.make_mesh(nm, T, np.eye(4)); c.objects.link(o); o.matrix_world = Matrix(M.tolist()); o.color = col
            o["kb_part"] = rel; o["kb_kind"] = why; o["kb_guess"] = "wrist found" if found else "wrist not found: placed roughly"
            made.append((o, kind, found, why))
            print("PLACED %-5s %-52s %s" % (kind, nm[:52], "wrist found" if found else "WRIST NOT FOUND"))
    # one part showing at a time: the first hand and the first arm; the rest switched off in the viewport (eye icons)
    for lc in vl.children:
        if lc.name.startswith(("Hands on the adapter", "Arms on the adapter")):
            for n, ch in enumerate(lc.children): ch.hide_viewport = n > 0
        elif not lc.name.startswith(("flat", "Wrist adapter - flat")): lc.hide_viewport = True
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
    print("SAVED", out)
    # renders: each part alone with the flat adapter
    cam = R.setup(420); sc = bpy.context.scene; bpy.context.view_layer.update()
    flat = ob["Wrist adapter - flat"]
    for o in sc.objects:
        if o.type == 'MESH': o.hide_render = True
    flat.hide_render = False; flat.color = (0.35, 0.6, 1, 1)
    def shot(f, cen, w, d):
        d = Vector(d); d.normalize(); cam.data.ortho_scale = w
        cam.location = cen + d * 400; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f; bpy.ops.render.render(write_still=True); return f
    for kind in ("hand", "arm"):
        tiles = []
        for k, (o, kd, found, why) in enumerate([m for m in made if m[1] == kind]):
            o.hide_render = False; bpy.context.view_layer.update()
            V = np.array([o.matrix_world @ v.co for v in o.data.vertices]); size = float((V.max(0) - V.min(0)).max())
            V = np.vstack([V, fV])                    # the part and the adapter together in frame
            cen = Vector(((V.max(0) + V.min(0)) / 2).tolist()); size = float((V.max(0) - V.min(0)).max())
            for dv in ((1, -1, 0.35), (-1, -0.2, 0.35)):
                tiles.append(shot(os.path.join(rdir, "t_%s_%02d_%d.png" % (kind, k, len(tiles))), cen, size * 1.2 + 2, dv))
            o.hide_render = True
            print("TILE %s %d %s | %s%s" % (kind, k + 1, o.name, why, "" if found else " | WRIST NOT FOUND"))
        px = [np.array(bpy.data.images.load(f).pixels[:]).reshape(420, 420, 4) for f in tiles]
        COLS = 6
        while len(px) % COLS: px.append(np.full((420, 420, 4), 0.8))
        img = np.concatenate([np.concatenate(px[i:i + COLS], 1) for i in range(0, len(px), COLS)][::-1], 0)
        im = bpy.data.images.new(kind, img.shape[1], img.shape[0]); im.pixels = img.ravel()
        im.filepath_raw = os.path.join(rdir, "on_adapter_%ss.png" % kind); im.file_format = "PNG"; im.save()
        for f in tiles: os.remove(f)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except SystemExit as e: print("STOPPED:", e, flush=True)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
