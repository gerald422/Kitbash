"""Stage 4, Hand R by the wrist adapter (Nov 30): Josh's seats in the hands setup file written to the library.

    BL kits/seat/write_adapter_seats.py -- SETUP.blend ARM2A.blend [--check]
  BL = blender --background --factory-startup --python

Josh seated 12 example hands on the flat wrist adapter (on Arm 2B R) and checked 6 example arms with the adapter flush in
their wrists (notes 182; Nov 30: "I belive everything is now placed correctly"). His flat adapter's centre is the world
origin ("I belive how i have placed it sets the world origin to the center of the adaptor"), so the adapter frame is
the world frame, turned to the Hand R socket convention (C below: the nearest axis-aligned frame to Arm 2B R's old Hand
R socket, so the axes keep their meaning). Then, for TIOW's part = socket . fit:
- each arm's Hand R socket = arm own -> world, inverted, . C (where the adapter sits in its wrist);
- each hand's Hand R fit = C inverted . hand own -> world (the hand on the adapter);
so any hand goes on any arm through the adapter. Arm 2A R (not in his file; he swapped it for 2B, which has the same
wrist) gets its seat from ARM2A.blend, the copy where it sat flush on the adapter: his Nov 25 Chain Sword 1-3 fits on
2A were checked against these seats there and he chose the new ones (Nov 30: "The new (orange) is right"), so 2A's
old Josh socket and the three old exact fits are replaced on purpose.
The left side follows the batch writer's rule (batch.py write): an arm's Hand L = the X-mirror of its Hand R (top level,
or in its mirror variant); a hand's Hand L fit in its mirror variant. A hand's own top-level Hand L fit is left as it was.
Backs up first (library _backups and the repo mirror stays in step); checks socket . fit against his file after."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
import geom as G, batch as B
from kb import sidecar as SC

LIB = "D:/Kitbash Library"
HANDS_TOP, ARMS_TOP = "Hands on the adapter (check and move)", "Arms on the adapter (check and move)"
ARM2A = "MarFil Assault - Arm 2A R"
MX = B.MX


def objs_of(path, tops):
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False); bpy.context.view_layer.update()
    out = {}
    for t in tops:
        for ch in bpy.data.collections[t].children:
            for o in ch.objects:
                if o.type == 'MESH' and "kb_part" in o:
                    rel = o["kb_part"]; sc = B.sidecar(LIB, rel); W = B.own_world(o, rel, LIB, sc)
                    d = np.linalg.det(W[:3, :3])
                    if abs(d - 1) > 1e-3: raise SystemExit("%s: own -> world isn't a plain turn (det %.4f): not written" % (o.name, d))
                    out[o.name] = (rel, W)
    return out


def main(A):
    setup, a2file, check = A[0], A[1], "--check" in A
    tag = "wrist adapter seat, Josh's setup file %s (kits/seat/write_adapter_seats.py, %s)" % (os.path.basename(setup), time.strftime("%Y-%m-%d"))
    seats = objs_of(setup, (HANDS_TOP, ARMS_TOP))
    flat = bpy.data.objects["Wrist adapter - flat"]; V = np.array([flat.matrix_world @ v.co for v in flat.data.vertices])
    cen = (V.max(0) + V.min(0)) / 2; print("flat adapter: centre %s, top z %.3f" % (cen.round(3), V[:, 2].max()))
    if np.linalg.norm(cen[:2]) > 0.1 or abs(V[:, 2].max()) > 0.05: raise SystemExit("the adapter isn't on the origin: stopped")
    a2 = objs_of(a2file, (ARMS_TOP,))[ARM2A]; seats[ARM2A] = a2
    arms = {n: v for n, v in seats.items() if "Arm" in n}; hands = {n: v for n, v in seats.items() if n not in arms}
    # the socket convention: the axis-aligned frame nearest Arm 2B R's old Hand R socket, seen in the setup file
    rel2b, W2b = arms["MarFil Assault - Arm 2B R"]
    old2b = W2b @ G.M4(next(s["matrix"] for s in SC.load(os.path.join(LIB, rel2b + SC.SUFFIX))[0]["sockets"] if s["type"] == "Hand R"))
    C = np.eye(4); C[:3, :3] = np.round(old2b[:3, :3])
    assert abs(np.linalg.det(C[:3, :3]) - 1) < 1e-9, old2b[:3, :3].round(2)
    print("socket axes in the setup file: X %s Y %s Z %s (2B's old Hand R %.1f deg from them)" % (C[:3, 0], C[:3, 1], C[:3, 2], G.ang(old2b, C)))
    olds, new, W_, checks = {}, {}, [], []
    def get(rel):
        if rel not in olds: olds[rel] = SC.load(B.lp(os.path.join(LIB, rel + SC.SUFFIX))); new[rel] = {}
        return olds[rel][0], new[rel]
    for n, (rel, Wa) in arms.items():
        d, nw = get(rel); stem = d.get("part") or os.path.basename(rel)
        S = np.linalg.inv(Wa) @ C; SL = MX @ S @ MX
        props = lambda: {"tiow_from": tag, "kb_josh": os.path.basename(setup), "kb_adapter": "flat wrist adapter frame"}
        old = next((s["matrix"] for s in d.get("sockets") or [] if s["type"] == "Hand R"), None)
        nw.setdefault("sockets", []).append(B._socket(d.get("sockets"), "Hand R", S, props(), stem))
        W_.append("%-45s socket Hand R  %s" % (n[:45], B._diff(old, G.flat16(S))))
        if any(s["type"] == "Hand L" for s in d.get("sockets") or []) or not B._mirror_variant(d):
            old = next((s["matrix"] for s in d.get("sockets") or [] if s["type"] == "Hand L"), None)
            nw["sockets"].append(B._socket(d.get("sockets"), "Hand L", SL, props(), stem))
            W_.append("%-45s socket Hand L  %s (mirror)" % (n[:45], B._diff(old, G.flat16(SL))))
        else:
            v = B._mirror_variant(d); vs = (v.get("sidecar") or {}).get("sockets") or []
            old = next((s["matrix"] for s in vs if s["type"] == "Hand L"), None)
            nw.setdefault("variants", []).append({"name": v["name"], "side": "L", "sidecar": {"sockets": [B._socket(vs, "Hand L", SL, props(), v["name"])]}})
            W_.append("%-45s socket Hand L  %s (mirror, in variant %s)" % (n[:45], B._diff(old, G.flat16(SL)), v["name"]))
    for n, (rel, Wh) in hands.items():
        d, nw = get(rel); F = np.linalg.inv(C) @ Wh; FL = MX @ F @ MX
        oldf = (d.get("fits") or {}).get("Hand R")
        nw.setdefault("fits", {})["Hand R"] = G.flat16(F); nw["exact"] = ["Hand R"]; nw["notes"] = {"Hand R": tag}
        W_.append("%-45s fit    Hand R  %s%s" % (n[:45], B._diff(oldf, G.flat16(F)), " (was exact: replaced, Josh Nov 30)" if "Hand R" in (d.get("exact") or []) else ""))
        if "Hand L" in (d.get("fits") or {}): W_.append("%-45s        (its own Hand L fit stays as it was)" % "")
        v = B._mirror_variant(d)
        if v:
            oldf = ((v.get("sidecar") or {}).get("fits") or {}).get("Hand L")
            nw.setdefault("variants", []).append({"name": v["name"], "side": "L", "sidecar": {"fits": {"Hand L": G.flat16(FL)}, "exact": ["Hand L"], "notes": {"Hand L": tag}}})
            W_.append("%-45s fit    Hand L  %s (mirror, in variant %s)" % (n[:45], B._diff(oldf, G.flat16(FL)), v["name"]))
    types = set(json.load(open(os.path.join(REPO, "joints.json"), encoding="utf-8"))["partTypes"])
    out = {}
    for rel, nw in new.items():
        base = json.loads(json.dumps(olds[rel][0]))      # Josh's earlier Hand R / Hand L (2A's socket, the chain swords'
        for s in base.get("sockets") or []:              # exact fits) are replaced on purpose: he chose these seats
            if s.get("type") in ("Hand R", "Hand L"): (s.get("props") or {}).pop("kb_josh", None)
        base["exact"] = [t for t in base.get("exact") or [] if t != "Hand R"]
        for v in base.get("variants") or []:
            sc = v.get("sidecar") or {}
            if "exact" in sc: sc["exact"] = [t for t in sc["exact"] if t != "Hand L"]
            for s in sc.get("sockets") or []:
                if s.get("type") == "Hand L": (s.get("props") or {}).pop("kb_josh", None)
        merged, kept = SC.merge(nw, base)
        if kept: raise SystemExit("%s: protected, not written: %s" % (rel, kept))
        p = [x for x in SC.problems(merged, types) if x not in SC.problems(olds[rel][0], types)]
        if p: raise SystemExit("%s: %s" % (rel, p))
        out[rel] = merged
    print("\n".join(W_), flush=True)
    if check: print("\n--check: nothing written"); return
    bk = os.path.join(LIB, "_backups", "adapter seats %s" % time.strftime("%Y-%m-%d %H%M"), "before", "lib")
    for rel in out:
        dst = B.lp(os.path.join(bk, rel + SC.SUFFIX)); os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(open(B.lp(os.path.join(LIB, rel + SC.SUFFIX)), "rb").read())
    for rel, d in out.items():
        src = B.lp(os.path.join(LIB, rel + SC.SUFFIX)); repo = B.lp(os.path.join(REPO, "library", rel + SC.SUFFIX))
        same = os.path.exists(repo) and open(repo, "rb").read() == open(src, "rb").read()
        data = SC.save(src, d, olds[rel][1])
        if same: open(repo, "wb").write(data)
        else: print("NOTE: repo copy of %s differed; left alone" % rel)
    print("\nwritten %d sidecars; backup %s" % (len(out), bk))
    # check: from what is on disk now, every hand on Arm 2B R against his file, and every arm's seat against the adapter
    rd = lambda rel: SC.load(os.path.join(LIB, rel + SC.SUFFIX))[0]
    sock = lambda rel, t: G.M4(next(s["matrix"] for s in rd(rel)["sockets"] if s["type"] == t))
    for n, (rel, Wh) in hands.items():
        got = W2b @ sock(rel2b, "Hand R") @ G.M4(rd(rel)["fits"]["Hand R"])
        print("check hand %-45s on 2B %.4f mm %.3f deg" % (n[:45], *G.off(got, Wh)))
    for n, (rel, Wa) in arms.items():
        print("check arm  %-45s seat vs adapter %.4f mm %.3f deg" % (n[:45], *G.off(Wa @ sock(rel, "Hand R"), C)))


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
