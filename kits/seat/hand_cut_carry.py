"""Hands carried by Josh's own wrist cut (Nov 30 evening; notes 185).

    BL CUT.blend --python kits/seat/hand_cut_carry.py -- OUT_DIR [--maker BBoosty] [--part K/N]
  BL = blender --background --factory-startup

Josh: "i do not believe you are correct. I have put in a bboosty wrist cut. Can you try to match that against the
hands please". CUT.blend holds his cut: a copy of a hand part's faces around its wrist stub (an object with kb_part;
its mesh is in that part's own coordinates). Where the part sits in the file is not used (it may be one of the
unchecked batch seats).
1. Anchor: the cut is fitted (wrist_carry.place: the hole, then the turn sweep) onto each of his written example hands
   of the same maker; the best gives where the stub sits on the adapter (cut own -> example own -> adapter).
2. Every hand of that maker (wrist_carry results) gets the cut fitted the same way, from its old wrist point;
   share = his cut within 0.10 mm. The seat is the anchor's adapter carried through.
-> OUT_DIR/wrist_hands_cut[_partK].json (the same rows as wrist_carry --run, for make_wrist_batch.py)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
import wrist_carry as W
from shell_to_group import tri_bvh, dense
G, B = W.G, W.B


def cut_tris(o):
    me = o.data; me.calc_loop_triangles(); V = np.array([v.co for v in me.vertices])
    return np.array([[V[i] for i in t.vertices] for t in me.loop_triangles])


def main(A):
    outdir = A[0]; os.makedirs(outdir, exist_ok=True); mk = B.opt(A, "--maker", "BBoosty")
    part = [int(x) for x in B.opt(A, "--part", "0/1").split("/")]
    o = next(o for o in bpy.data.objects if "kb_part" in o and o.type == 'MESH')
    rel = o["kb_part"]; rng = np.random.default_rng(11); Tc = cut_tris(o)
    P = dense(Tc, 3000, rng); Ps = dense(Tc, 2000, rng)
    # his cut is a closed piece (Boolean): its cap faces are not the part's surface, so keep only the points on it
    sb = tri_bvh(B.stl_tris(W.LIB, rel, B.sidecar(W.LIB, rel)))
    P = P[[G.near_d(sb, q, 1.0, 1.0) < 0.01 for q in P]]; Ps = Ps[[G.near_d(sb, q, 1.0, 1.0) < 0.01 for q in Ps]]
    print("cut of %s: %d tris, %d / %d points on the part's surface" % (os.path.basename(rel), len(Tc), len(P), len(Ps)), flush=True)
    pool = [e for e in W.examples(rng) if e["kind"] == "hand"]
    anchors = [e for e in pool if W.maker(e["rel"]) == mk]
    best = None
    mw = np.array(o.matrix_world); off = np.eye(4); off[:3, 3] = list(o.get("kb_cell", (0, 0, 0)))
    own = next((e for e in pool if e["rel"] == rel), None)
    if own is not None:                                 # cut from one of his placed hands: that seat is the anchor
        anchors = []; best = (1.0, np.eye(4), own)
    elif "kb_seated" in o and (lambda m: m[0] > 0.05 or m[1] > 0.5)(G.off(mw, G.M4(o["kb_seated"]))):
        # he moved the hand in its batch cell before cutting: where he left it on the adapter is the anchor
        anchors = []; best = (1.0, np.eye(4), dict(rel=rel + " (as Josh placed it)", Mo=np.linalg.inv(off) @ mw))
    for e in anchors:                                   # the cut onto his own placed hands: where the stub sits
        bvh = tri_bvh(e["T"])
        cen = P.mean(0); M0g = np.eye(4); M0g[:3, 3] = e["wrist"] - cen   # start: the cut's centre on his wrist point
        # Mo (cut own -> adapter, first guess: the part's own axes as the example's) only sets the sweep axis here
        cut_e = dict(rel=rel, kind="hand", Mo=e["Mo"] @ M0g, turn=P, shape=Ps, wrist=cen)
        share, st, oth, M, _ = W.place(cut_e, bvh, e["wrist"], starts=W.start_grid(e["T"], e["wrist"], r=8.0))
        print("anchor %-60s cut lands %3.0f%% (other turn %3.0f%%)" % (os.path.basename(e["rel"]), 100 * share, 100 * oth), flush=True)
        if best is None or share > best[0]: best = (share, M, e)
    share, M1, ea = best                                  # M1: cut own -> anchor own
    Mo = ea["Mo"] @ M1
    ex = dict(rel=rel, kind="hand", Mo=Mo, turn=P, shape=Ps, wrist=np.linalg.inv(Mo)[:3, 3])
    print("anchored on %s at %3.0f%%" % (os.path.basename(ea["rel"]), 100 * share), flush=True)
    res_all = {r["rel"]: r for r in json.load(open(os.path.join(HERE, "batches", "wrist_hands-2026-11-30-sweep.json"), encoding="utf-8")) if "seat" in r}
    todo = sorted(r for r in res_all if W.maker(r) == mk)
    if "--only" in A: todo = [r for r in todo if r.endswith(B.opt(A, "--only"))]
    todo = todo[part[0]::part[1]]
    out = []; f = os.path.join(outdir, "wrist_hands_cut%s.json" % ("" if part[1] == 1 else "_part%d" % part[0]))
    for n, r_ in enumerate(todo):
        r0 = res_all[r_]; side = r0["side"]
        try:
            d = B.sidecar(W.LIB, r_); T = B.stl_tris(W.LIB, r_, d); Tp = T if side == "R" else W.mirror_tris(T)
            w, how = W.wrist_point("hands", d, T, side)
            s, st, oth, M, _ = W.place(ex, tri_bvh(Tp), w, starts=W.start_grid(Tp, w))
            out.append(dict(rel=r_, side=side, start=how, type="Josh's cut: " + os.path.basename(rel), share=round(s, 3), turn=round(st, 3),
                            turn_other=round(oth, 3), second=0.0, seat=G.flat16(W.seat_of(ex, M)), sweep=60, before=r0["share"],
                            anchor=os.path.basename(ea["rel"]), anchor_share=round(share, 3)))
            print("  %-60s %3.0f%% (was %3.0f%%)" % (os.path.basename(r_)[:60], 100 * s, 100 * r0["share"]), flush=True)
        except Exception as x:
            out.append(dict(rel=r_, side=side, skip="error: %s" % x))
        json.dump(out, open(f, "w", encoding="utf-8"), indent=1)
    print("DONE %s %d" % (f, len(out)), flush=True)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
