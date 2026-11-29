"""Hand R on arms by the shape of the wrist, the pad method's way (Nov 28, Josh: Hand R next, "Can that be worked on
now?"). A test on N random arms first.

    BL kits/seat/hand_shape_test.py -- WRIST_CUTS.blend OUT_DIR N SEED
  BL = blender --background --factory-startup --python

The reference: Arm 2A R's Hand R (Josh's; the four reference hand weapons fit there, notes 169).
- SHAPE cut: Josh's wrist cut on Assault Arm 1 R-A (`wrist a.blend`, `76-Arm-1-R-A.001`, notes 104-105), resampled
  evenly by area (shape only), the cutter's faces left out.
- TURN cut: Arm 2A R's own surface within REACH mm of its Hand R (the forearm end and cuff: not round, so it says
  which way round).
Each arm: the turn cut fitted from 48 turns (pose), the shape cut settled from there; Hand R carried from 2A R through
the fit. Compared with the arm's old Hand R (Josh, Nov 26: "the wrists are mostly fine"), and rendered with Chain
Sword 1 R in the hand (its reference fit)."""
import os, sys, json, glob, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
from mathutils import Vector
import geom as G, batch as B, make_torso_batch as MT
from shell_to_group import tri_bvh, dense
from cut_shape_place import fit
from kb import origin as OG

SRC = "Mar Fil - Tacticus/AssaultMarines-V2/Arms/MarFil Assault - Arm 1A R"
REF = "Mar Fil - Tacticus/AssaultMarines-V2/Arms/MarFil Assault - Arm 2A R"
SWORD = "Mar Fil - Tacticus/AssaultMarines-V2/Melee/MarFil Assault - Chain Sword 1 R"
NP, TOL, REACH = 3000, 0.10, 7.0


def main(A):
    blend, outdir, N, seed = A[0], A[1], int(A[2]), int(A[3]); lib = MT.LIB; rng = np.random.default_rng(7); rnd = random.Random(seed)
    S_sh = MT.sockets(MT.T2); Aof = lambda rel: S_sh["Shoulder R"] @ G.M4(B.sidecar(lib, rel)["fits"]["Shoulder R"])
    hand = lambda rel: next((G.M4(s["matrix"]) for s in B.sidecar(lib, rel).get("sockets") or [] if s["type"] == "Hand R"), None)
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False); bpy.context.view_layer.update()
    F = np.array(OG.from_file(B.sidecar(lib, SRC)) or np.eye(4).ravel(), float).reshape(4, 4)
    sb = tri_bvh(B.stl_tris(lib, SRC, B.sidecar(lib, SRC)))
    o = bpy.data.objects["76-Arm-1-R-A.001"]; T = G.tris(o); M = F @ np.array(o.matrix_world); T = T @ M[:3, :3].T + M[:3, 3]
    on = np.array([max(G.near_d(sb, p, 1.0, 1.0) for p in (t.mean(0), (t[0] + t[1]) / 2, (t[1] + t[2]) / 2, (t[2] + t[0]) / 2)) < 0.01 for t in T])
    JC = dense(T[on], NP, rng); print("Josh's wrist cut: %d of %d faces are arm surface" % (on.sum(), len(T)), flush=True)
    H2 = hand(REF); T2 = B.stl_tris(lib, REF, B.sidecar(lib, REF)); b2 = tri_bvh(T2)
    C = T2.mean(1); turn = dense(T2[np.linalg.norm(C - H2[:3, 3], axis=1) <= REACH], NP, rng)      # 2A R's wrist end
    s, M1, _r, oth = fit(turn, sb, np.linalg.inv(Aof(SRC)) @ Aof(REF))                            # 2A R -> 1A R
    Ms = np.linalg.inv(M1); R, t, _ = G.icp(b2, JC, Ms[:3, :3], Ms[:3, 3], iters=40, keep=0.9, lim=1.5)
    shape = JC @ R.T + t                                                                            # Josh's cut on 2A R
    print("turn cut on 1A R: %.0f%% (other turn %.0f%%); Josh's cut on 2A R: %.0f%%" % (100 * s, 100 * oth,
          100 * np.mean([G.near_d(b2, q, 1, 1) < TOL for q in shape])), flush=True)
    arms = []
    for p in sorted(glob.glob(os.path.join(lib, "*", "**", "*.sockets.json"), recursive=True)):
        rel = os.path.relpath(p, lib).replace(chr(92), "/")[:-13]
        if rel.startswith("_"): continue
        d = json.load(open(p, encoding="utf-8-sig"))
        if d.get("category") == "Arms" and not d.get("noHand") and "Shoulder R" in (d.get("exact") or []) and rel != REF: arms.append(rel)
    pick = rnd.sample(arms, N); res = []
    for rel in pick:
        T = B.stl_tris(lib, rel, B.sidecar(lib, rel)); bvh = tri_bvh(T); A_x = Aof(rel)
        st, Mt, _r, ot = fit(turn, bvh, np.linalg.inv(A_x) @ Aof(REF))
        R, t, _ = G.icp(bvh, shape, Mt[:3, :3], Mt[:3, 3], iters=40, keep=0.9, lim=1.5); Mh = np.eye(4); Mh[:3, :3], Mh[:3, 3] = R, t
        sh = float(np.mean([G.near_d(bvh, q, 1, 1) < TOL for q in shape[::2] @ R.T + t]))
        Hx = Mh @ H2; old = hand(rel)
        cmp = (float(np.linalg.norm(Hx[:3, 3] - old[:3, 3])), G.ang(Hx, old)) if old is not None else (None, None)
        res.append(dict(rel=rel, H=Hx, A=A_x, share=sh, turn=st, other=ot, old=cmp))
        print("%-46s turn cut %3.0f%% (other turn %3.0f%%), wrist shape %3.0f%% | vs its old Hand R: %s" % (os.path.basename(rel)[:46], 100 * st, 100 * ot, 100 * sh,
              "%.2f mm %.1f deg" % cmp if cmp[0] is not None else "none"), flush=True)
    import render as Rr
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    Rr.setup(420); sc = bpy.context.scene; cam = sc.camera; outs = []
    tor = B.make_mesh("TORSO", B.stl_tris(lib, MT.T2, B.sidecar(lib, MT.T2)), np.eye(4)); sc.collection.objects.link(tor); tor.color = (0.72, 0.72, 0.74, 1)
    ssc = B.sidecar(lib, SWORD); Fs = G.M4(ssc["fits"]["Hand R"])
    for k, r in enumerate(res):
        a = B.make_mesh("A", B.stl_tris(lib, r["rel"], B.sidecar(lib, r["rel"])), np.eye(4)); sc.collection.objects.link(a); a.matrix_world = G.mat(r["A"]); a.color = (0.72, 0.72, 0.74, 1)
        w = B.make_mesh("S", B.stl_tris(lib, SWORD, ssc), np.eye(4)); sc.collection.objects.link(w); w.matrix_world = G.mat(r["A"] @ r["H"] @ Fs); w.color = (0.85, 0.55, 0.25, 1)
        bpy.context.view_layer.update(); c = Vector((r["A"] @ r["H"])[:3, 3])
        for view, d in (("front", Vector((0.35, -1, 0.15))), ("side", Vector((1, -0.25, 0.15)))):
            d.normalize(); cam.data.ortho_scale = 40; cam.location = c + d * 200; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            f = os.path.join(outdir, "hs_%d_%s.png" % (k, view)); sc.render.filepath = f; bpy.ops.render.render(write_still=True); outs.append(f)
        for ob in (a, w): bpy.data.objects.remove(ob, do_unlink=True)
    ims = [bpy.data.images.load(p) for p in outs]
    px = [np.array(i.pixels[:]).reshape(i.size[1], i.size[0], 4) for i in ims]
    pairs = [np.concatenate(px[k:k + 2], 1) for k in range(0, len(px), 2)]
    rows = [np.concatenate(pairs[k:k + 2], 1) for k in range(0, len(pairs), 2)]
    Aimg = np.concatenate(rows[::-1], 0)
    im = bpy.data.images.new("s", Aimg.shape[1], Aimg.shape[0]); im.pixels = Aimg.ravel(); im.filepath_raw = os.path.join(outdir, "hand_showcase.png"); im.file_format = "PNG"; im.save()
    for k, r in enumerate(res): print("SHOW", k + 1, os.path.basename(r["rel"]), flush=True)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except SystemExit as e: print("STOPPED:", e, flush=True)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
