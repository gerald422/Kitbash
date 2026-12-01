"""Write the wrist batches (make_wrist_batch.py) as Josh left them: Hand R / Hand L by the wrist adapter (notes 185).

    BL kits/seat/write_wrist_batches.py -- BATCH.blend [BATCH.blend ...] [--check] [--drop-old-left]
  BL = blender --background --factory-startup --python

Reads every part (kb_part) where it now sits in its cell, so his moves are what is written (kb_seated says where it
was built; moved parts are listed):
- a hand: Hand R fit = C^-1 . cell^-1 . its own -> world; an arm: Hand R socket = (cell^-1 . own -> world)^-1 . C;
- a left-only part (shown as its mirror image): its Hand L (fit or socket) = MX . that . MX;
- a right part's left side: Hand L = MX . Hand R . MX, in its mirror variant if it has one, else (arms only) top level;
- --drop-old-left: a right hand's own top-level Hand L fit (the old hand rule, notes 185) is removed, so TIOW mirrors
  the part for the left hand (Josh to decide; off by default).
Exact, notes, kb_josh (his file) like write_adapter_seats.py. Backs up first; the repo mirror kept in step.
--check: nothing written; prints the moves and the old -> new differences.
--settle-flat (Dec 1): each hand's wrist end face made flush with the adapter top after his turn (listed)."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
import geom as G, batch as B
from kb import sidecar as SC
from wrist_carry import C, LIB, MX, settle_flat, mirror_tris


def main(A):
    files = [a for a in A if a.endswith(".blend")]; check = "--check" in A; drop_left = "--drop-old-left" in A
    settle = "--settle-flat" in A; settled = []
    olds, new, W_, moved = {}, {}, [], []
    def get(rel):
        if rel not in olds: olds[rel] = SC.load(B.lp(os.path.join(LIB, rel + SC.SUFFIX))); new[rel] = {}
        return olds[rel][0], new[rel]
    na = {l.split(" | ")[0].strip() for l in open(os.path.join(HERE, "not_arms.txt"), encoding="utf-8") if " | " in l and not l.startswith("#")}
    na |= {l.split(" | ")[0].strip() for l in open(os.path.join(HERE, "not_hands.txt"), encoding="utf-8") if " | " in l and not l.startswith("#")}
    for f in files:
        bpy.ops.wm.open_mainfile(filepath=f, load_ui=False); bpy.context.view_layer.update()
        tag = "wrist adapter seat, carried by shape and checked by Josh in %s (kits/seat/write_wrist_batches.py, %s)" % (os.path.basename(f), time.strftime("%Y-%m-%d"))
        for o in bpy.data.objects:
            if "kb_part" not in o or o.type != 'MESH': continue
            rel, side, kind = o["kb_part"], o["kb_side"], o["kb_kind"]
            if rel in na: W_.append("%-50s on not_arms / not_hands.txt (a weapon, not an arm or hand): NOT written" % os.path.basename(rel)[:50]); continue
            cat = B.sidecar(LIB, rel).get("category")       # Dec 1: retagged since the file was built (two-handed etc.)
            if kind == "hands" and cat not in ("Melee", "Pistols", "Hands"): W_.append("%-50s now %s, not a hand: NOT written" % (os.path.basename(rel)[:50], cat)); continue
            off = np.eye(4); off[:3, 3] = list(o.get("kb_cell", (0, 0, 0))); mw = np.array(o.matrix_world)
            if abs(np.linalg.det(mw[:3, :3]) - 1) > 1e-3: W_.append("%-50s scaled or mirrored in the file: NOT written" % o.name); continue
            mv = G.off(mw, G.M4(o["kb_seated"]))
            if mv[0] > 0.005 or mv[1] > 0.05: moved.append("%-50s moved %.2f mm %.1f deg" % (o.name[:50], *mv))
            if kind == "arm_adapter":                 # b files: the arm is locked, he moves the adapter on its wrist
                A_ = mw @ np.linalg.inv(G.M4(o["kb_mad"])); X = np.linalg.inv(G.M4(o["kb_arm_world"])) @ A_ @ C; kind = "arms"
            else:
                L = np.linalg.inv(off) @ mw @ (G.M4(o["kb_K"]) if "kb_K" in o else np.eye(4))   # mesh stored as K . own (wrist origin)
                if kind == "hands" and settle:         # Dec 1, Josh: "I want them to be settled flat": his turn kept,
                    Tp = B.stl_tris(LIB, rel, B.sidecar(LIB, rel))              # the end face made flush with the adapter top
                    if side == "L": Tp = mirror_tris(Tp)
                    Fs = settle_flat(Tp @ L[:3, :3].T + L[:3, 3]); L = Fs @ L
                    if G.ang(Fs, np.eye(4)) > 0.5: settled.append("%-50s settled flat: %.1f deg" % (o.name[:50], G.ang(Fs, np.eye(4))))
                X = np.linalg.inv(C) @ L if kind == "hands" else np.linalg.inv(L) @ C        # fit (hand) / socket (arm)
            d, nw = get(rel); stem = d.get("part") or os.path.basename(rel)
            props = {"tiow_from": tag, "kb_josh": os.path.basename(f), "kb_adapter": "flat wrist adapter frame"}
            if kind == "hands":
                if side == "L":
                    t, M = "Hand L", MX @ X @ MX
                else:
                    t, M = "Hand R", X
                    v = B._mirror_variant(d)
                    if v: nw.setdefault("variants", []).append({"name": v["name"], "side": "L", "sidecar": {"fits": {"Hand L": G.flat16(MX @ X @ MX)}, "exact": ["Hand L"], "notes": {"Hand L": tag}}})
                    elif drop_left and "Hand L" in (d.get("fits") or {}): nw["_drop"] = ["Hand L"]
                W_.append("%-50s fit    %s  %s" % (os.path.basename(rel)[:50], t, B._diff((d.get("fits") or {}).get(t), G.flat16(M))))
                nw.setdefault("fits", {})[t] = G.flat16(M); nw.setdefault("exact", []).append(t); nw.setdefault("notes", {})[t] = tag
            else:
                t, M = ("Hand L", MX @ X @ MX) if side == "L" else ("Hand R", X)
                old = next((s["matrix"] for s in d.get("sockets") or [] if s["type"] == t), None)
                nw.setdefault("sockets", []).append(B._socket(d.get("sockets"), t, M, dict(props), stem))
                W_.append("%-50s socket %s  %s" % (os.path.basename(rel)[:50], t, B._diff(old, G.flat16(M))))
                if side == "R":
                    SL = MX @ X @ MX; v = B._mirror_variant(d)
                    if v:
                        vs = (v.get("sidecar") or {}).get("sockets") or []
                        nw.setdefault("variants", []).append({"name": v["name"], "side": "L", "sidecar": {"sockets": [B._socket(vs, "Hand L", SL, dict(props), v["name"])]}})
                    else: nw["sockets"].append(B._socket(d.get("sockets"), "Hand L", SL, dict(props), stem))
    types = set(json.load(open(os.path.join(REPO, "joints.json"), encoding="utf-8"))["partTypes"]); out = {}
    for rel, nw in new.items():
        base = json.loads(json.dumps(olds[rel][0])); drop = nw.pop("_drop", [])
        for s in base.get("sockets") or []:                     # his earlier seats of these types are replaced
            if s.get("type") in ("Hand R", "Hand L"): (s.get("props") or {}).pop("kb_josh", None)
        base["exact"] = [t for t in base.get("exact") or [] if t not in ("Hand R", "Hand L")]
        for v in base.get("variants") or []:
            sc = v.get("sidecar") or {}
            if "exact" in sc: sc["exact"] = [t for t in sc["exact"] if t != "Hand L"]
            for s in sc.get("sockets") or []:
                if s.get("type") == "Hand L": (s.get("props") or {}).pop("kb_josh", None)
        merged, kept = SC.merge(nw, base)
        for t in drop:
            merged.get("fits", {}).pop(t, None); merged["exact"] = [x for x in merged.get("exact") or [] if x != t]
            if isinstance(merged.get("notes"), dict): merged["notes"].pop(t, None)
            W_.append("%-50s fit    %s  dropped (old hand rule; TIOW mirrors the part)" % (os.path.basename(rel)[:50], t))
        if kept: raise SystemExit("%s: protected, not written: %s" % (rel, kept))
        p = [x for x in SC.problems(merged, types) if x not in SC.problems(olds[rel][0], types)]
        if p: raise SystemExit("%s: %s" % (rel, p))
        out[rel] = merged
    print("\n".join(W_)); print("\nMOVED by Josh: %d\n%s" % (len(moved), "\n".join(moved)), flush=True)
    if settle: print("\nSETTLED FLAT: %d\n%s" % (len(settled), "\n".join(settled)), flush=True)
    if check: print("\n--check: nothing written (%d sidecars)" % len(out)); return
    bk = os.path.join(LIB, "_backups", "wrist batches %s" % time.strftime("%Y-%m-%d %H%M"), "before", "lib")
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


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except SystemExit as e: print("STOPPED:", e, flush=True)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
