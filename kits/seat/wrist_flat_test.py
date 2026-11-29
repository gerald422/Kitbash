"""Hand weapons onto the wrist adapter by their flat wrist face (Nov 29, Josh: "Can you do 1 run using 20 random weapons
with 1 hand. All I want you to try is fitting the flat wrist onto the center of the flat adaptor").

    BL kits/seat/wrist_flat_test.py -- "Wrist adapters (2026-11-22).blend" OUT_DIR N SEED
  BL = blender --background --factory-startup --python

The adapter (Josh's, framed Nov 22): origin on the centre of its top flat, +Z to the hand, the bottom wedge to +Y (the
back of the hand). A weapon's wrist: its flat patches (same normal and plane, by area), the one that is a round face of
wrist size and faces out of the part. Placed with that flat's centre on the adapter's centre, its outward normal along
-Z (into the adapter, towards the arm). The turn about Z (a round face can't say it): from the hand around the wrist
(the part's surface within HAND mm of the flat's centre, on the hand side), its offset across the axis, set to the
same angle the Turtle Ninja hands placed on the adapter on Nov 22 have. Checked on those four first."""
import os, sys, json, glob, random, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
from mathutils import Vector
import geom as G, batch as B, make_torso_batch as MT

HAND, AMIN, AMAX = 6.0, 2.0, 40.0


def flats(T):
    """flat patches of triangles T (n,3,3), each one connected piece: [(area, centre, normal, roundness, faces)]
    biggest first. Roundness = rms radius / disc radius of the same area (a disc: 0.71)"""
    C = T.mean(1); Nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(Nr, axis=1) / 2
    N = Nr / np.maximum(2 * A, 1e-12)[:, None]
    key = np.c_[np.round(N * 12).astype(int), np.round((C * N).sum(1) / 0.15).astype(int)]
    groups = {}
    for i, k in enumerate(map(tuple, key)):
        if A[i] > 1e-6: groups.setdefault(k, []).append(i)
    out = []
    for idx in groups.values():
        if A[idx].sum() < AMIN: continue
        par = {}                                       # connected pieces: faces sharing a corner
        def f(x):
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        owner = {}
        for i in idx:
            par[i] = i
            for v in T[i]:
                k = tuple(np.round(v, 4))
                if k in owner: ra, rb = f(owner[k]), f(i); par[ra] = rb
                else: owner[k] = i
        comp = {}
        for i in idx: comp.setdefault(f(i), []).append(i)
        for cidx in comp.values():
            cidx = np.array(cidx); a = A[cidx].sum()
            if a < AMIN or a > AMAX: continue
            c = (C[cidx] * A[cidx, None]).sum(0) / a; n = (N[cidx] * A[cidx, None]).sum(0); n /= np.linalg.norm(n)
            r = np.sqrt((A[cidx] * ((C[cidx] - c) ** 2).sum(1)).sum() / a)
            out.append((float(a), c, n, float(r / max(math.sqrt(a / math.pi), 1e-9)), cidx))
    return sorted(out, key=lambda f: -f[0])


def wrist(T):
    """the wrist flat: a round face (one connected piece), facing out of the part, with nothing of the part beyond it,
    and of those the furthest out from the part's middle (the wrist is an end of the part)"""
    from mathutils.bvhtree import BVHTree
    cen = T.reshape(-1, 3).mean(0); best = None
    bvh = BVHTree.FromPolygons([tuple(v) for v in T.reshape(-1, 3)], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(T))])
    for a, c, n, rnd, idx in flats(T):
        out = (c - cen) @ n
        if out <= 0 or not (0.55 < rnd < 0.95): continue
        u = np.cross(n, [1, 0, 0] if abs(n[0]) < .9 else [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(n, u)
        rr = 0.6 * math.sqrt(a / math.pi)
        hits = sum(bvh.ray_cast(Vector(c + n * 0.05 + u * x + v * y), Vector(n), 15.0)[0] is not None for x, y in ((0, 0), (rr, 0), (-rr, 0), (0, rr), (0, -rr)))
        if hits > 1: continue
        score = out - 2.0 * hits
        if best is None or score > best[4]: best = (a, c, n, rnd, score)
    return best[:4] if best else None


def frame(T, w):
    """part own -> adapter frame, before the turn: flat centre on the origin, its normal along -Z"""
    a, c, n, _ = w
    R = G.rot_to(n, np.array([0, 0, -1.0])); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = -R @ c; return M


def hand_angle(T, M):
    """the hand's offset across the axis, in the adapter frame: the angle (deg) of the centroid of the surface within
    HAND mm of the origin on the +Z (hand) side"""
    V = T.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    m = (np.linalg.norm(V, axis=1) < HAND) & (V[:, 2] > 0.2)
    if m.sum() < 20: return None
    d = V[m, :2].mean(0); return math.degrees(math.atan2(d[1], d[0])), float(np.linalg.norm(d))


def main(A):
    blend, outdir, N, seed = A[0], A[1], int(A[2]), int(A[3]); lib = MT.LIB; rnd = random.Random(seed)
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False); bpy.context.view_layer.update(); ob = bpy.data.objects
    # the Nov 22 references: TN hands placed on the adapter (adapter at the origin, identity)
    refs = []
    for nm in ("TN Chainsword Neutral", "TN Chainsword Pointed", "TN Chainsword Relaxed", "TN Mk10 Assault Pistol 1"):
        T = G.tris(ob[nm]); M = np.array(ob[nm].matrix_world); T = T @ M[:3, :3].T + M[:3, 3]   # as placed (adapter frame)
        w = wrist(T); ha = hand_angle(T, np.eye(4))
        refs.append((nm, w, ha))
        print("REF %-26s wrist flat %s | hand angle %s" % (nm, "area %.1f at %s normal %s round %.2f" % (w[0], w[1].round(2), w[2].round(2), w[3]) if w else "NONE",
              "%.0f deg (off by %.2f mm)" % ha if ha else "none"), flush=True)
    angs = [r[2][0] for r in refs if r[2]]
    ref_ang = math.degrees(math.atan2(np.mean(np.sin(np.radians(angs))), np.mean(np.cos(np.radians(angs)))))
    print("reference hand angle %.0f deg (spread %.0f)" % (ref_ang, max(abs(((a - ref_ang + 180) % 360) - 180) for a in angs)), flush=True)
    # 20 random one-handed weapons
    pool = []
    for p in sorted(glob.glob(os.path.join(lib, "*", "**", "*.sockets.json"), recursive=True)):
        rel = os.path.relpath(p, lib).replace(chr(92), "/")[:-13]
        if rel.startswith("_"): continue
        d = json.load(open(p, encoding="utf-8-sig"))
        if d.get("category") in ("Melee", "Pistols"): pool.append(rel)
    pick = rnd.sample(pool, N); res = []
    for rel in pick:
        T = B.stl_tris(lib, rel, B.sidecar(lib, rel)); w = wrist(T)
        if w is None: res.append((rel, None, None, "no round flat wrist face found")); print("%-60s NO FLAT" % os.path.basename(rel)[:60], flush=True); continue
        M = frame(T, w); ha = hand_angle(T, M)
        if ha: Rz = np.eye(4); Rz[:3, :3] = G.rot((0, 0, 1), ref_ang - ha[0]); M = Rz @ M
        res.append((rel, M, w, "" if ha else "turn not set (no hand found round the wrist)"))
        print("%-60s flat %.1f mm2 (round %.2f), hand %s" % (os.path.basename(rel)[:60], w[0], w[3], "%.0f deg, %.2f mm off axis" % ha if ha else "?"), flush=True)
    # render: the TN arm and the adapter, each weapon on it
    import render as R
    keep = {"TN Mk10 2.0 Arm Right A 1", "Wrist adapter - flat"}
    for o in list(ob):
        if o.type == 'MESH' and o.name not in keep: o.hide_render = True
        elif o.type == 'MESH': o.color = (0.72, 0.72, 0.74, 1) if "Arm" in o.name else (0.35, 0.6, 1, 1)
    cam = R.setup(300); sc = bpy.context.scene; cam = sc.camera; outs = []
    for k, (rel, M, w, why) in enumerate(res):
        o = None
        if M is not None:
            o = B.make_mesh("W", B.stl_tris(lib, rel, B.sidecar(lib, rel)), M); sc.collection.objects.link(o); o.color = (0.85, 0.55, 0.25, 1)
        bpy.context.view_layer.update()
        d = Vector((0.6, -1, 0.35)); d.normalize(); cam.data.ortho_scale = 34
        cam.location = Vector((0, 0, 4.0)) + d * 200; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        f = os.path.join(outdir, "wf_%d.png" % k); sc.render.filepath = f; bpy.ops.render.render(write_still=True); outs.append(f)
        if o: bpy.data.objects.remove(o, do_unlink=True)
    ims = [bpy.data.images.load(p) for p in outs]
    px = [np.array(i.pixels[:]).reshape(i.size[1], i.size[0], 4) for i in ims]
    rows = [np.concatenate(px[k:k + 5], 1) for k in range(0, len(px), 5)]
    Aimg = np.concatenate(rows[::-1], 0)
    im = bpy.data.images.new("s", Aimg.shape[1], Aimg.shape[0]); im.pixels = Aimg.ravel(); im.filepath_raw = os.path.join(outdir, "wrist_flat_showcase.png"); im.file_format = "PNG"; im.save()
    for k, (rel, M, w, why) in enumerate(res): print("SHOW %d %s %s" % (k + 1, os.path.basename(rel), why), flush=True)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except SystemExit as e: print("STOPPED:", e, flush=True)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
