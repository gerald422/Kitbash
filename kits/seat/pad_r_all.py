"""Pad R on every right arm by the combined shape method (Nov 28, Josh: "I'm happy enough with this for now ... Can you
make similar cuts on the other arms using this same methodology?"). Notes 176.

    BL kits/seat/pad_r_all.py -- CUTS.blend ARM_TYPES.blend OUT_DIR [--val] [--all] [--part K/N]
  BL = blender --background --factory-startup --python

Two cuts per arm type (an arm Josh set the shell on, or Arm 2B R with its written Pad R), both the arm's own surface
resampled evenly by area (shape only, never the mesh's vertices):
- the TURN cut: everything the shell covers (rim and all): a wrong turn lands far worse, so it says which way round;
- the SHAPE cut: the dome under the crown (the inner 60% of that, out from the shell's axis), like Josh's hand cuts
  on Assault Arm 1 R-A; on 2B R his own two cuts are used (fitted onto 2B R first).
An arm: the turn cut fitted from 48 turns (posed arms turn the shoulder), then the shape cut settled from there, one
way (cut to arm), 10% may miss, judged by the share of the shape cut within 0.10 mm. Types of the arm's kit first,
its maker's if none lands 75%. Pad R = the shell carried through that fit.
--val: each of Josh's shells predicted from the other types of its maker, against his.
--all: every right arm (not not_arms.txt), into OUT_DIR/pad_r_all.json."""
import os, sys, json, glob, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
from mathutils import Vector
import geom as G, batch as B, make_torso_batch as MT
from shell_to_group import tri_bvh, dense, covered, own_tris, kit_of
from cut_shape_place import fit, SRC
from kb import origin as OG

NP, TOL, DOME, KITLAND = 3000, 0.10, 0.6, 0.75


def josh_cuts(path, lib, rng):
    """Josh's two Assault cuts, the cutter's faces left out, in Arm 1A R's own frame"""
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False); bpy.context.view_layer.update()
    F = np.array(OG.from_file(B.sidecar(lib, SRC)) or np.eye(4).ravel(), float).reshape(4, 4)
    sb = tri_bvh(B.stl_tris(lib, SRC, B.sidecar(lib, SRC))); out = []
    for nm in ("76-Arm-1-R-A.002", "76-Arm-1-R-A_AppliedMods"):
        o = bpy.data.objects[nm]; T = G.tris(o); M = F @ np.array(o.matrix_world); T = T @ M[:3, :3].T + M[:3, 3]
        on = np.array([max(G.near_d(sb, p, 1.0, 1.0) for p in (t.mean(0), (t[0] + t[1]) / 2, (t[1] + t[2]) / 2, (t[2] + t[0]) / 2)) < 0.01 for t in T])
        out.append(dense(T[on], NP, rng))
    return np.concatenate(out)


def main(A):
    cuts_blend, types_blend, outdir = A[0], A[1], A[2]; lib = MT.LIB; rng = np.random.default_rng(7)
    S_sh = MT.sockets(MT.T2); Aof = lambda rel: S_sh["Shoulder R"] @ G.M4(B.sidecar(lib, rel)["fits"]["Shoulder R"])
    Tsh = np.load(os.path.join(outdir, "shell_crown_tris.npy"))                  # the shell, its crown frame
    JC = josh_cuts(cuts_blend, lib, rng)
    bpy.ops.wm.open_mainfile(filepath=types_blend, load_ui=False); bpy.context.view_layer.update()
    by = {o["kb_id"]: o for o in bpy.data.objects if "kb_id" in o}
    types = []
    def add(col, rel, T, PA, shape=None):
        Tc = covered(T, Tsh @ PA[:3, :3].T + PA[:3, 3], PA)
        if len(Tc) < 20: print("type %s: the shell covers %d faces: left out" % (rel, len(Tc))); return
        C = Tc.mean(1) - PA[:3, 3]; rad = np.linalg.norm(C - np.outer(C @ PA[:3, 2], PA[:3, 2]), axis=1)
        Td = Tc[rad <= DOME * rad.max()]
        types.append(dict(col=col, rel=rel, PA=PA, turn=dense(Tc, NP, rng), shape=shape if shape is not None else dense(Td, NP, rng),
                          A=Aof(rel), T=T))
    # Arm 2B R: its written Pad R; its shape cut = Josh's own cuts, fitted onto it
    T2b = B.stl_tris(lib, MT.ARM, B.sidecar(lib, MT.ARM)); b2 = tri_bvh(T2b)
    add("ref", MT.ARM, T2b, MT.sockets(MT.ARM)["Pad R"])
    s2, M2, _r, _o = fit(types[0]["turn"], tri_bvh(B.stl_tris(lib, SRC, B.sidecar(lib, SRC))), np.linalg.inv(Aof(SRC)) @ Aof(MT.ARM))
    Ms = np.linalg.inv(M2)                                                       # Arm 1A R -> 2B R, as the turn cut puts it
    R, t, _ = G.icp(b2, JC, Ms[:3, :3], Ms[:3, 3], iters=40, keep=0.9, lim=1.5)
    types[0]["shape"] = JC @ R.T + t
    print("Josh's cuts on 2B R: %.0f%% within 0.10 mm" % (100 * np.mean([G.near_d(b2, q, 1, 1) < TOL for q in types[0]["shape"]])), flush=True)
    for i in sorted((i for i in by if i.endswith("_shell")), key=lambda i: int(i[1:-6])):
        t = i[:-6]
        if t + "_arm" not in by: continue
        sh, arm = by[i], by[t + "_arm"]; rel = arm["kb_rel"]; rider = by.get(t + "_pad")
        PA = np.linalg.inv(B.own(arm)) @ B.own(sh) @ (G.M4(rider["kb_on_frame"]) if rider else np.eye(4))
        add(t, rel, B.stl_tris(lib, rel, B.sidecar(lib, rel)), PA)
    print("%d arm types, each with a turn cut and a shape cut" % len(types), flush=True)

    def place(ty, bvh, A_x):
        sm, Mm, _r, oth = fit(ty["turn"], bvh, np.linalg.inv(A_x) @ ty["A"])       # which way round
        R, t, _ = G.icp(bvh, ty["shape"], Mm[:3, :3], Mm[:3, 3], iters=40, keep=0.9, lim=1.5)   # settled by the shape
        Mh = np.eye(4); Mh[:3, :3], Mh[:3, 3] = R, t
        share = float(np.mean([G.near_d(bvh, q, 1.0, 1.0) < TOL for q in ty["shape"][::2] @ R.T + t]))
        return share, Mh @ ty["PA"], sm, oth

    def best(rel, pool_all, skip=None, bvh=None, A_x=None):
        if bvh is None: sc = B.sidecar(lib, rel); bvh = tri_bvh(B.stl_tris(lib, rel, sc)); A_x = Aof(rel)
        mk = rel.split("/")[0].split(" - ")[0]          # the maker, any mark folder (Marta PunkGirl - Weapons too)
        kitp = [ty for ty in pool_all if ty is not skip and kit_of(ty["rel"]) == kit_of(rel)]
        if mk.startswith("Mar Fil") and kit_of(rel) == kit_of(MT.ARM): kitp = kitp or [types[0]]
        got = [(place(ty, bvh, A_x), ty) for ty in kitp]
        if not got or max(g[0][0] for g in got) < KITLAND:
            got += [(place(ty, bvh, A_x), ty) for ty in pool_all if ty is not skip and ty not in kitp and ty["rel"].split("/")[0].split(" - ")[0] == mk]
        if not got: return None
        (share, pad, sm, oth), ty = max(got, key=lambda g: g[0][0]); return dict(rel=rel, type=ty["rel"], share=share, pad=pad, A=A_x, turn=sm, turn_other=oth)

    part = [int(x) for x in B.opt(A, "--part", "0/1").split("/")]   # Nov 28: K/N, one of N Blenders side by side
    if "--val" in A:
        errs = []
        for ty in types[1:][part[0]::part[1]]:
            r = best(ty["rel"], types, skip=ty)
            if r is None: continue
            e = (float(np.linalg.norm(r["pad"][:3, 3] - ty["PA"][:3, 3])), G.ang(r["pad"], ty["PA"])); errs.append(e)
            print("VAL %-46s from %-40s shape %3.0f%%  off %5.2f mm %5.1f deg" % (os.path.basename(ty["rel"])[:46], os.path.basename(r["type"])[:40], 100 * r["share"], *e), flush=True)
        e = np.array(errs or [(0.0, 0.0)])
        if part[1] == 1: print("VAL: %d of your shells from the other types: median %.2f mm %.1f deg; within 2 mm and 10 deg %d, within 2 mm and 20 deg %d, flipped (over 90 deg) %d"
              % (len(e), np.median(e[:, 0]), np.median(e[:, 1]), ((e[:, 0] < 2) & (e[:, 1] < 10)).sum(), ((e[:, 0] < 2) & (e[:, 1] < 20)).sum(), (e[:, 1] > 90).sum()), flush=True)
    if "--all" in A:
        notarms = {l.split(" | ")[0].strip() for l in open(os.path.join(HERE, "not_arms.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")}
        trel = {ty["rel"] for ty in types}; arms = []
        for p in sorted(glob.glob(os.path.join(lib, "*", "**", "*.sockets.json"), recursive=True)):
            rel = os.path.relpath(p, lib).replace("\\", "/")[:-13]
            if rel.startswith("_") or rel in notarms or rel in trel: continue
            d = json.load(open(p, encoding="utf-8-sig"))
            if d.get("category") == "Arms" and not d.get("noPad") and "Shoulder R" in (d.get("exact") or []): arms.append(rel)
        res = [dict(rel=ty["rel"], type=ty["rel"], share=1.0, pad=G.flat16(ty["PA"]), A=G.flat16(ty["A"]), josh=True) for ty in types] if part[0] == 0 else []
        arms = arms[part[0]::part[1]]
        for n, rel in enumerate(arms):
            r = best(rel, types)
            if r is None: print("NONE", rel); continue
            res.append(dict(rel=rel, type=r["type"], share=round(r["share"], 3), pad=G.flat16(r["pad"]), A=G.flat16(r["A"]), turn=round(r["turn"], 3), turn_other=round(r["turn_other"], 3)))
            if n % 25 == 0: print("  %d of %d" % (n, len(arms)), flush=True)
        json.dump(res, open(os.path.join(outdir, "pad_r_all.json" if part[1] == 1 else "pad_r_all_part%d.json" % part[0]), "w", encoding="utf-8"), indent=1)
        sh = np.array([r["share"] for r in res if not r.get("josh")] or [0.0])
        print("ALL: %d arms placed (+%d types); shape cut lands: median %.0f%%; 75%%+ %d, 50-75%% %d, under 50%% %d"
              % (len(sh), len(types), 100 * np.median(sh), (sh >= .75).sum(), ((sh >= .5) & (sh < .75)).sum(), (sh < .5).sum()), flush=True)

    if "--left" in A:                                 # Nov 28, Josh: "Shouldn't anything for l be mirrored to the r anyway?"
        import re                                     # a left-only arm is mirrored into a right one (as stage 3 showed
        MXl = np.diag([-1.0, 1, 1, 1])                # it), placed as a right arm, and its Pad R mirrored back: Pad L
        notarms = {l.split(" | ")[0].strip() for l in open(os.path.join(HERE, "not_arms.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")}
        written = {}
        for r in json.load(open(os.path.join(REPO, "kits", "seat", "batches", "pad_r_all-2026-11-28.json"), encoding="utf-8")): written[r["rel"]] = G.M4(r["pad"])
        lefts = []
        for p in sorted(glob.glob(os.path.join(lib, "*", "**", "*.sockets.json"), recursive=True)):
            rel = os.path.relpath(p, lib).replace("\\", "/")[:-13]
            if rel.startswith("_") or rel in notarms: continue
            d = json.load(open(p, encoding="utf-8-sig"))
            if d.get("category") == "Arms" and not d.get("noPad") and "Shoulder R" not in (d.get("exact") or []) and "Shoulder L" in (d.get("exact") or []): lefts.append(rel)
        lefts = lefts[part[0]::part[1]]; res = []
        for n, rel in enumerate(lefts):
            sc = B.sidecar(lib, rel); T = B.stl_tris(lib, rel, sc); Tm = T[:, ::-1] * np.array([-1.0, 1, 1])   # the mirror image
            A_m = MXl @ S_sh["Shoulder L"] @ G.M4(sc["fits"]["Shoulder L"]) @ MXl; bvh = tri_bvh(Tm)
            got = None
            # its right twin (the same arm, mirrored by the maker)? by shape: the whole mirrored arm onto the right one
            stem = os.path.basename(rel)
            for cand in {re.sub(r"\bL\b", "R", stem), re.sub(r"\bLeft\b", "Right", stem), re.sub(r"\bL(\d)", r"R\1", stem), re.sub(r"(\d)L\b", r"\1R", stem)} - {stem}:
                tw = os.path.dirname(rel) + "/" + cand
                if tw not in written: continue
                Tt = B.stl_tris(lib, tw, B.sidecar(lib, tw)); bt = tri_bvh(Tt)
                P = Tm.reshape(-1, 3); P = P[np.linspace(0, len(P) - 1, min(len(P), 3000)).astype(int)]
                M0 = np.linalg.inv(Aof(tw)) @ A_m
                Rr, tt, rms = G.icp(bt, P, M0[:3, :3], M0[:3, 3], iters=30, keep=0.95, lim=2.0)
                if rms < 0.02:
                    Mt = np.eye(4); Mt[:3, :3], Mt[:3, 3] = Rr, tt
                    got = dict(how="twin", twin=tw, share=1.0, padm=np.linalg.inv(Mt) @ written[tw], rms=rms)
                    break
            if got is None:
                r = best(rel, types, bvh=bvh, A_x=A_m)
                if r is None: print("NONE", rel); continue
                got = dict(how="shape", type=r["type"], share=r["share"], padm=r["pad"])
            PL = MXl @ got["padm"] @ MXl                                                   # mirrored back: Pad L
            res.append(dict(rel=rel, how=got["how"], twin=got.get("twin"), type=got.get("type"), share=round(got["share"], 3), pad=G.flat16(PL)))
            if n % 10 == 0: print("  %d of %d (%s)" % (n, len(lefts), got["how"]), flush=True)
        json.dump(res, open(os.path.join(outdir, "pad_l_all.json" if part[1] == 1 else "pad_l_all_part%d.json" % part[0]), "w", encoding="utf-8"), indent=1)
        print("LEFT: %d arms: %d by their right twin, %d mirrored and placed by shape" % (len(res), sum(r["how"] == "twin" for r in res), sum(r["how"] == "shape" for r in res)), flush=True)

    if "--two" in A:                                  # Nov 28: two-armed weapons (both arms in one part, on the spacer by
        MXt = np.diag([-1.0, 1, 1, 1])                # its right shoulder): Pad R on its right shoulder as a right arm;
        two = []                                      # Pad L: the whole piece mirrored, its left shoulder placed as a
        for p in sorted(glob.glob(os.path.join(lib, "*", "**", "*.sockets.json"), recursive=True)):   # right arm, mirrored back
            rel = os.path.relpath(p, lib).replace(chr(92), "/")[:-13]
            if rel.startswith("_"): continue
            d = json.load(open(p, encoding="utf-8-sig"))
            if d.get("category") in ("Two-Handed Guns", "Two-Handed Melee") and "Shoulder R" in (d.get("exact") or []): two.append(rel)
        only = [x for x in (B.opt(A, "--only", "") or "").split(",") if x]
        if only: two = [t for t in two if any(o in t for o in only)]
        two = two[part[0]::part[1]]; res = []
        for n, rel in enumerate(two):
            sc = B.sidecar(lib, rel); T = B.stl_tris(lib, rel, sc); A_x = Aof(rel)
            rr = best(rel, types, bvh=tri_bvh(T), A_x=A_x)
            Tm = T[:, ::-1] * np.array([-1.0, 1, 1]); A_m = MXt @ A_x @ MXt
            rl = best(rel, types, bvh=tri_bvh(Tm), A_x=A_m)
            if rr is None or rl is None: print("NONE", rel); continue
            res.append(dict(rel=rel, R=dict(type=rr["type"], share=round(rr["share"], 3), pad=G.flat16(rr["pad"])),
                            L=dict(type=rl["type"], share=round(rl["share"], 3), pad=G.flat16(MXt @ rl["pad"] @ MXt))))
            if n % 5 == 0: print("  %d of %d" % (n, len(two)), flush=True)
        json.dump(res, open(os.path.join(outdir, "pad_two_all.json" if part[1] == 1 else "pad_two_part%d.json" % part[0]), "w", encoding="utf-8"), indent=1)
        print("TWO: %d two-armed weapons, both shoulders placed" % len(res), flush=True)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except SystemExit as e: print("STOPPED:", e, flush=True)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
