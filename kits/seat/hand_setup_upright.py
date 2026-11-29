"""Hands stood up, plus a torso, in Josh's hands setup file (Nov 29, Josh: "can i get a torso as it helps to judge it
relatively. ive also adjusted one of the chainswords to give you an example of what i meant with the z+. essentially the
longest part should be pointing up"; "mine isnt perfectly straight but it should be"; "dont worry about the wrist for now").

    blender -b --factory-startup --python kits/seat/hand_setup_upright.py -- SETUP.blend TORSO_SRC.blend RENDER_DIR

Edits SETUP.blend in place (a copy goes to SETUP's folder as "... (before upright <time>).blend" first; Josh's own objects,
his adapters and Turtle Ninja parts, are not touched):
- every hand placed by make_hand_setup.py (objects with kb_part, in "Hands on the adapter") is turned so its longest
  axis points exactly +Z (the area-weighted principal axis), the bulkier end (the hand) down, but the head up for axes,
  hammers, maces and mauls, the next-longest axis along X, its lowest point at z = 0 and the middle of its bottom on the
  origin. The wrist is not used. Pistols (an L shape) come out leaning: their long axis is the diagonal.
- a torso for scale: Mar Fil Torso 2 from TORSO_SRC (the Mar Fil reference, "Kitbash reference NEW"), carried by Arm 2A R,
  which this file already has on the adapter: the two arm meshes are matched by shape (same mesh, other vertex order and
  coordinates; ICP, must land within 0.05 mm), torso here = arm here x match^-1 x (arm there)^-1 x torso there.
  (The Turtle Ninja lean file's Mk10 torso was tried first: its arm is not seated on it.)
Rerunning replaces the torso and redoes the hands.
Renders the hands (front and side) to RENDER_DIR/upright_hands.png and the torso check to RENDER_DIR/torso_check.png."""
import os, sys, time, shutil
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE): sys.path.insert(0, p)
import bpy
from mathutils import Vector, Matrix
import render as R

ARM, TORSO = "MarFil Assault - Arm 2A R", "MarFil Assault - Torso 2"
TORSO_COLL = "Torso for scale (on Arm 2A R)"
HEAVY_HEAD = ("axe", "hammer", "mace", "maul")    # the head outweighs the hand: head up
HANDS_TOP = "Hands on the adapter (check and move)"


def upright(V, F, heavy_head=False):
    """own -> world: long axis +Z exactly, bulkier end down (up for axes / hammers), second axis along X, bottom on the origin."""
    T = V[F]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    C = T.mean(1); w = a / a.sum(); c = (C * w[:, None]).sum(0)
    cov = ((C - c) * w[:, None]).T @ (C - c); ev, E = np.linalg.eigh(cov); z, x = E[:, 2], E[:, 1]
    t = (V - c) @ z
    if ((t.max() + t.min()) / 2 < 0) != heavy_head: z = -z     # the area centroid sits nearer the bulky end: down, unless a heavy head
    x = x - (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x)
    Rm = np.array([x, y, z])                       # rows: own -> world
    W = V @ Rm.T; zmin = W[:, 2].min(); bot = W[W[:, 2] < zmin + 0.15 * (W[:, 2].max() - zmin)]
    off = -np.array([(bot[:, 0].max() + bot[:, 0].min()) / 2, (bot[:, 1].max() + bot[:, 1].min()) / 2, zmin])
    M = np.eye(4); M[:3, :3] = Rm; M[:3, 3] = off; return M


def match(va, vb):
    """the rigid move taking point set va onto vb (the same mesh, vertex order differing): principal axes, then ICP."""
    from mathutils.kdtree import KDTree
    kd = KDTree(len(vb))
    for i, v in enumerate(vb): kd.insert(v, i)
    kd.balance()
    def frame(V):
        c = V.mean(0); ev, E = np.linalg.eigh(np.cov((V - c).T)); return c, E
    ca, Ea = frame(va); cb, Eb = frame(vb); S = va[:: max(1, len(va) // 6000)]
    print("ARM SCALE ratio (there/here) %s" % (np.sqrt(np.linalg.eigvalsh(np.cov((vb - cb).T)) / np.linalg.eigvalsh(np.cov((va - ca).T)))).round(4))
    best = None
    for sx, sy in ((0, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        if sx == 0: Rk = np.eye(3)                     # as kept: the two files' axes may already agree
        else:
            Fa = Ea * np.array([sx, sy, 1.0]); Fa[:, 2] = np.cross(Fa[:, 0], Fa[:, 1]); Rk = Eb @ Fa.T
        t = cb - Rk @ ca
        for it in range(60):
            P = S @ Rk.T + t; Q = np.array([kd.find(p)[0] for p in P])
            cp, cq = P.mean(0), Q.mean(0); U, _, Vt = np.linalg.svd((P - cp).T @ (Q - cq))
            D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]); dR = Vt.T @ D @ U.T
            Rk = dR @ Rk; t = dR @ (t - cp) + cq
        P = va @ Rk.T + t; ds = np.array([kd.find(p)[2] for p in P[:: max(1, len(P) // 5000)]]); err = float(np.percentile(ds, 99))
        print("  ICP start %d,%d: mean %.4f  99%% %.4f  max %.4f mm" % (sx, sy, ds.mean(), err, ds.max()))
        if best is None or err < best[2]: best = (Rk, t, err)
    K = np.eye(4); K[:3, :3] = best[0]; K[:3, 3] = best[1]; return K, best[2]


def mesh_arrays(o):
    V = np.array([v.co for v in o.data.vertices]); F = np.array([p.vertices[:] for p in o.data.polygons if len(p.vertices) == 3]); return V, F


def main(A):
    setup, src, rdir = A[0], A[1], A[2]; os.makedirs(rdir, exist_ok=True)
    bak = setup[:-6] + " (before upright %s).blend" % time.strftime("%H%M"); shutil.copyfile(setup, bak); print("BACKUP", bak)
    bpy.ops.wm.open_mainfile(filepath=setup, load_ui=False); bpy.context.view_layer.update(); ob = bpy.data.objects
    arm = ob[ARM]
    old = bpy.data.collections.get(TORSO_COLL)           # a rerun replaces the torso
    if old:
        for o in list(old.objects): bpy.data.objects.remove(o)
        bpy.data.collections.remove(old)
    with bpy.data.libraries.load(src, link=False) as (fr, to): to.objects = [TORSO, ARM]
    tor, arm_src = to.objects
    # the same arm mesh in both files, kept in different coordinates: the rigid move between them (vertex for vertex)
    va = np.array([v.co for v in arm.data.vertices]); vb = np.array([v.co for v in arm_src.data.vertices])
    assert va.shape == vb.shape, "the arm meshes differ: can't carry the torso"
    K, res = match(va, vb); print("ARM MATCH max %.4f mm" % res)       # arm here (own) -> arm there (mesh)
    assert res < 0.05, "the arm meshes don't line up: can't carry the torso"
    X = np.array(arm.matrix_world) @ np.linalg.inv(K) @ np.linalg.inv(np.array(arm_src.matrix_world))   # there (world) -> here (world)
    Mt = X @ np.array(tor.matrix_world)
    tor.name = TORSO + " (for scale)"
    for c in list(tor.users_collection): c.objects.unlink(tor)
    tc = bpy.data.collections.new(TORSO_COLL); bpy.context.scene.collection.children.link(tc); tc.objects.link(tor)
    tor.matrix_world = Matrix(Mt.tolist()); tor.parent = None; tor.color = (0.6, 0.8, 0.4, 1)
    bpy.data.objects.remove(arm_src)
    # the hands, stood up
    top = bpy.data.collections[HANDS_TOP]; hands = []
    for ch in top.children:
        if ch.name.endswith(" (wrist not found)"): ch.name = ch.name[:-len(" (wrist not found)")]
        for o in ch.objects:
            if o.type != 'MESH' or "kb_part" not in o: continue
            V, F = mesh_arrays(o); M = upright(V, F, any(w in o.name.lower() for w in HEAVY_HEAD)); o.matrix_world = Matrix(M.tolist())
            o["kb_guess"] = "stood up: long axis +Z, hand end down (wrist not used)"; hands.append(o)
            print("UPRIGHT", o.name, "height %.1f" % np.ptp((V @ M[:3, :3].T)[:, 2]))
    bpy.ops.wm.save_mainfile(filepath=setup); print("SAVED", setup)
    # renders
    sc = bpy.context.scene; cam = R.setup(420); bpy.context.view_layer.update()
    for o in sc.objects:
        if o.type == 'MESH': o.hide_render = True
    def shot(f, cen, w, d):
        d = Vector(d); d.normalize(); cam.data.ortho_scale = w
        cam.location = cen + d * 400; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f; bpy.ops.render.render(write_still=True); return f
    def sheet(groups, views, out, cols):
        tiles = []
        for objs in groups:
            for o in objs: o.hide_render = False
            bpy.context.view_layer.update()
            V = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in objs])
            cen = Vector(((V.max(0) + V.min(0)) / 2).tolist()); size = float((V.max(0) - V.min(0)).max())
            for dv in views: tiles.append(shot(os.path.join(rdir, "u_%d.png" % len(tiles)), cen, size * 1.15 + 2, dv))
            for o in objs: o.hide_render = True
        px = [np.array(bpy.data.images.load(f).pixels[:]).reshape(420, 420, 4) for f in tiles]
        while len(px) % cols: px.append(np.full((420, 420, 4), 0.8))
        img = np.concatenate([np.concatenate(px[i:i + cols], 1) for i in range(0, len(px), cols)][::-1], 0)
        im = bpy.data.images.new("s", img.shape[1], img.shape[0]); im.pixels = img.ravel()
        im.filepath_raw = os.path.join(rdir, out); im.file_format = "PNG"; im.save()
        for f in tiles: os.remove(f)
    flat = ob["Wrist adapter - flat"]
    for o in hands: o.color = (0.85, 0.55, 0.25, 1)
    sheet([[o, flat] for o in hands], ((0, -1, 0), (1, 0, 0)), "upright_hands.png", 6)
    sheet([[tor, arm, flat, ob["MarFil Assault - Chain Sword 1 R"]]],((0, -1, 0.2), (1, -0.4, 0.3), (1, 0, 0.1)), "torso_check.png", 3)
    print("RENDERED", rdir)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
