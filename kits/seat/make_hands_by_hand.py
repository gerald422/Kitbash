"""Hands for Josh to seat by hand on one adapter (Nov 30, late).

    BL kits/seat/make_hands_by_hand.py -- OUT_DIR --maker NAME [--budget 8000000] [--left]
  BL = blender --background --factory-startup --python

Josh: "As this is now getting on my nerves I'm just going to do this by hand. Put one adaptor and every right hand that
needs a fit into one blend file please. Ideally these would be pointed with the longest part up and all pointing in one
direction but as long as they are all broadly in a similar place that's fine. If one blend file is too big chunk it
into a few".
- The hands: every hand part of the wrist carry (wrist_hands-2026-11-30-sweep.json: Melee, Pistols, Hands; not his 12
  examples, not Gravis / Terminator) of one maker. Right parts by default; --left: the left-only parts, shown as their
  mirror image (a right hand), named "(L, shown mirrored)"; the write mirrors back.
- Each stands up (hand_setup_upright.upright: long axis +Z, the bulky end down, the head up for axes / hammers / maces
  / mauls, the bottom on the world origin), all facing the same way. Each in its own collection; only the first shown.
- One flat adapter at the world origin (blue, locked), from his setup file. Hands yellow.
- Every hand keeps kb_part, kb_side, kb_kind = hands, kb_cell = origin, kb_seated, so write_wrist_batches.py reads his
  moves as Hand R fits (Hand L for left-only).
- Files are cut at --budget triangles. Never overwrites a file."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
from mathutils import Matrix
import geom as G, batch as B
from wrist_carry import LIB, maker, mirror_tris
from hand_setup_upright import upright

SETUP = os.path.expanduser("~/Desktop/mar fil connectors/Hands on the wrist adapter - setup (2026-11-29).blend")
YEL, BLUE = (0.95, 0.82, 0.15, 1), (0.35, 0.6, 1, 1)
HEAVY = ("axe", "hammer", "mace", "maul", "crozius", "glave", "glaive", "halberd")


def new_file(out_title):
    bpy.ops.wm.read_factory_settings(use_empty=True); scn = bpy.context.scene
    with bpy.data.libraries.load(SETUP, link=False) as (fr, to): to.objects = ["Wrist adapter - flat"]
    a = to.objects[0]; scn.collection.objects.link(a); a.color = BLUE; a.hide_select = True; a.name = "Wrist adapter (locked)"
    top = bpy.data.collections.new(out_title); scn.collection.children.link(top); return top


def save(path):
    for s in bpy.data.screens:
        for ar in s.areas:
            for sp in ar.spaces:
                if sp.type == 'VIEW_3D': sp.shading.color_type = 'OBJECT'
    bpy.ops.wm.save_as_mainfile(filepath=path); print("SAVED", path, flush=True)


def main(A):
    outdir = A[0]; mk = B.opt(A, "--maker"); budget = int(B.opt(A, "--budget", "8000000")); left = "--left" in A
    os.makedirs(outdir, exist_ok=True)
    rows = [r for r in json.load(open(os.path.join(HERE, "batches", "wrist_hands-2026-11-30-sweep.json"), encoding="utf-8"))
            if "seat" in r and maker(r["rel"]) == mk and (r["side"] == "L") == left]
    rows.sort(key=lambda r: (os.path.dirname(r["rel"]), os.path.basename(r["rel"])))
    n_file, tris, top, made, first = 0, 0, None, [], True
    def path(n): return os.path.join(outdir, "Hands to fit - %s%s %02d (2026-11-30).blend" % (mk, " left-only" if left else "", n))
    for i, r in enumerate(rows):
        sc = B.sidecar(LIB, r["rel"]); T = B.stl_tris(LIB, r["rel"], sc)
        if r["side"] == "L": T = mirror_tris(T)
        if top is None or tris + len(T) > budget and tris:
            if top is not None: save(path(n_file)); made.append(path(n_file))
            n_file += 1; tris = 0; first = True
            if os.path.exists(path(n_file)): print("EXISTS, not rebuilt:", path(n_file)); return
            top = new_file("Hands to fit - %s %02d" % (mk, n_file))
        V = T.reshape(-1, 3); F = np.arange(len(V)).reshape(-1, 3)
        nm = os.path.basename(r["rel"]) + (" (L, shown mirrored)" if r["side"] == "L" else "")
        M = upright(V, F, heavy_head=any(h in nm.lower() for h in HEAVY))
        c = bpy.data.collections.new(nm[:60]); top.children.link(c)
        o = B.make_mesh(nm, T, np.eye(4))
        for cc in o.users_collection: cc.objects.unlink(o)
        c.objects.link(o); o.matrix_world = Matrix(M.tolist()); o.color = YEL
        o["kb_part"] = r["rel"]; o["kb_side"] = r["side"]; o["kb_kind"] = "hands"; o["kb_cell"] = [0.0, 0.0, 0.0]; o["kb_seated"] = G.flat16(M)
        lc = bpy.context.view_layer.layer_collection.children[top.name].children[c.name]
        lc.hide_viewport = not first; first = False; tris += len(T)
        print("  %3d %s" % (i + 1, nm), flush=True)
    if top is not None: save(path(n_file)); made.append(path(n_file))
    print("DONE %s %d hands in %d files" % (mk, len(rows), len(made)), flush=True)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
