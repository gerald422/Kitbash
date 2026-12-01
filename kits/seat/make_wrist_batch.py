"""Batch files of the wrist carry for Josh to check and move (Nov 30 night; notes 185).

    BL kits/seat/make_wrist_batch.py -- RESULTS.json OUT_DIR --kind arms|hands [--size 50] [--start 1]
  BL = blender --background --factory-startup --python

RESULTS.json: wrist_carry.py's results (parts joined). Parts are sorted by maker and kit and cut into files of --size.
Each part sits in its own cell of a grid (10 across):
- hands: on the adapter (blue, locked) by the carried Hand R fit, on a locked Arm 2B R (grey) by its written socket;
- arms (Nov 30 b files, Josh: the adapter is matched onto each arm, so the arm stays put): the arm locked as it sits
  on Torso 2 (grey), the adapter (blue) in its wrist by the carried Hand R socket with Chain Sword 1 R (purple) riding
  on it; Josh moves the adapter.
Left-only parts are shown as their mirror image (a right part), named "(L, shown mirrored)"; the write mirrors back.
Every part keeps kb_part, kb_side, kb_cell (the cell's offset), kb_seated (where it was put, so his moves read back),
kb_share / kb_type (the match). A collection per part: "NN name  73%" and "CHECK" when under 75% or when another turn
fits nearly as well. Renders one sheet per file (two views per part: front-right and side) beside it as PNG.
Never overwrites a file (a rebuilt batch is a new name)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
from mathutils import Vector, Matrix
import geom as G, batch as B, render as R
from wrist_carry import C, LIB, MX, sock, mirror_tris
import wrist_carry as W

SETUP = os.path.expanduser("~/Desktop/mar fil connectors/Hands on the wrist adapter - setup (2026-11-29).blend")
ARM2B = "Mar Fil - Tacticus/AssaultMarines-V2/Arms/MarFil Assault - Arm 2B R"
CS1 = "Mar Fil - Tacticus/AssaultMarines-V2/Melee/MarFil Assault - Chain Sword 1 R"
YEL, GREY, BLUE, PURPLE = (0.95, 0.82, 0.15, 1), (0.62, 0.62, 0.64, 1), (0.35, 0.6, 1, 1), (0.55, 0.3, 0.8, 1)   # Josh: red-green colourblind
COLS = 10


def label(r):
    s = r.get("share", 0.0)     # sweep results (Nov 30): turn_other is the best other turn's shape share
    guess = "guessed" in r.get("start", "") or "by shape" in r.get("start", "")    # no wrist socket: found by shape
    if r.get("check_under"):                     # Dec 2 hands: right ones fit 94-100%, wrong ones 56-78% (cross-check)
        return "%3.0f%%%s" % (100 * s, "  CHECK" if s < r["check_under"] else "")
    if r.get("sweep") == 60:                     # the turn sweep: a turn over 60 deg away fits as well = a plain round wrist
        rnd = r.get("turn_other", 0) > s - 0.03
        how = ("  (round wrist: turn by arm pose, bend %.2f)" % r["bend"]) if "pose_from" in r else "  (round wrist: turn not set by shape)"
        return "%3.0f%%%s%s%s" % (100 * s, "  CHECK" if (s < 0.75 or rnd or guess) else "", how if rnd or "pose_from" in r else "",
                                  "  (no wrist socket)" if guess else "")
    if r.get("sweep") == 1: amb = False          # first sweep run: other turn only 20 deg away, not a measure of doubt
    else: amb = r.get("turn_other", 0) > r.get("turn", 1) - 0.08
    return "%3.0f%%%s%s" % (100 * s, "  CHECK" if (s < 0.75 or amb or guess) else "", "  (no wrist socket)" if guess else "")


def arm_on_marine(sc, side):
    """the arm's own -> world on Torso 2 by its shoulder fit, the right shoulder at the origin; a left arm as its mirror image"""
    import make_torso_batch as MT
    S = MT.sockets(MT.T2); sh = np.eye(4); sh[:3, 3] = -S["Shoulder R"][:3, 3]
    if side == "R": return sh @ S["Shoulder R"] @ G.M4(sc["fits"]["Shoulder R"])
    return sh @ MX @ S["Shoulder L"] @ G.M4(sc["fits"]["Shoulder L"]) @ MX


WRIST_ORIGIN = False
SETTLE_FLAT = False


def build(rows, out, kind, title):
    bpy.ops.wm.read_factory_settings(use_empty=True); scn = bpy.context.scene
    with bpy.data.libraries.load(SETUP, link=False) as (fr, to): to.objects = ["Wrist adapter - flat"]
    ad_src = to.objects[0]; Mad = np.array(ad_src.matrix_world); ad_me = ad_src.data
    top = bpy.data.collections.new(title); scn.collection.children.link(top)
    if kind == "hands": fixed = bpy.data.collections.new("Locked: adapters, Arm 2B R, Chain Sword 1 R outline"); scn.collection.children.link(fixed)
    if kind == "hands":
        d2 = B.sidecar(LIB, ARM2B); arm_me = B.make_mesh("Arm 2B R", B.stl_tris(LIB, ARM2B, d2), np.eye(4)).data
        W2b = C @ np.linalg.inv(sock(d2, "Hand R"))
        # Dec 1, Josh: "put an outline of the marfil chainsaw on the adaptor so I can see the rotation from that": Chain
        # Sword 1 R (his written seat) as a light wireframe, drawn in front, so each hand's turn can be set against it
        dc = B.sidecar(LIB, CS1); Fcs = G.M4(dc["fits"]["Hand R"])
        tmp = B.make_mesh("cs tmp", B.stl_tris(LIB, CS1, dc), np.eye(4)); scn.collection.objects.link(tmp)
        dm = tmp.modifiers.new("d", "DECIMATE"); dm.ratio = 0.06
        ev = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()); guide_me = bpy.data.meshes.new_from_object(ev)
        guide_me.name = "Chain Sword 1 R outline"; bpy.data.objects.remove(tmp)
    else:
        dc = B.sidecar(LIB, CS1); cs_me = B.make_mesh("Chain Sword 1 R", B.stl_tris(LIB, CS1, dc), np.eye(4)).data
        Fcs = G.M4(dc["fits"]["Hand R"])
    dx, dy = (60.0, -80.0) if kind == "hands" else (55.0, -60.0)
    cells = []
    for i, r in enumerate(rows):
        off = np.eye(4); off[:3, 3] = [(i % COLS) * dx, (i // COLS) * dy, 0]
        sc = B.sidecar(LIB, r["rel"]); T = B.stl_tris(LIB, r["rel"], sc)
        if r["side"] == "L": T = mirror_tris(T)
        S = G.M4(r["seat"]); M = off @ C @ (S if kind == "hands" else np.linalg.inv(S))
        nm = os.path.basename(r["rel"]) + (" (L, shown mirrored)" if r["side"] == "L" else "")
        c = bpy.data.collections.new("%02d %s  %s" % (i + 1, nm[:44], label(r))); top.children.link(c)
        K = np.eye(4)
        if kind == "hands" and WRIST_ORIGIN:  # Dec 1, Josh: "if you have found the wrist change the origin before changing the
            K = C @ S; M = off               # rotation": origin on the found wrist, Z up its axis, so a turn is one Z rotation
            if SETTLE_FLAT:                  # and settled flat (Josh, Dec 1: "I want them to be settled flat")
                K = W.settle_flat(T @ K[:3, :3].T + K[:3, 3]) @ K
        o = B.make_mesh(nm, T, K)
        for cc in o.users_collection: cc.objects.unlink(o)
        if kind == "arms":                    # b files (Nov 30, Josh: the adapter is matched onto each arm, so the arm
            Aw = off @ arm_on_marine(sc, r["side"])          # stays put, as on the marine, and the adapter moves)
            c.objects.link(o); o.matrix_world = Matrix(Aw.tolist()); o.color = GREY; o.hide_select = True
            Af = Aw @ S @ np.linalg.inv(C)                    # the adapter frame on the arm
            a = bpy.data.objects.new("adapter %02d (move me)" % (i + 1), ad_me); c.objects.link(a)
            a.matrix_world = Matrix((Af @ Mad).tolist()); a.color = BLUE
            a["kb_part"] = r["rel"]; a["kb_side"] = r["side"]; a["kb_kind"] = "arm_adapter"; a["kb_arm_world"] = G.flat16(Aw)
            a["kb_mad"] = G.flat16(Mad); a["kb_seated"] = G.flat16(Af @ Mad); a["kb_share"] = r.get("share", 0.0); a["kb_type"] = r.get("type", "")
            h = bpy.data.objects.new("Chain Sword 1 R %02d" % (i + 1), cs_me); c.objects.link(h)
            h.matrix_world = Matrix((Af @ C @ Fcs).tolist()); h.parent = a; h.matrix_parent_inverse = a.matrix_world.inverted()
            h.color = PURPLE; h.hide_select = True
            cells.append(([a, o, h], Af)); continue
        c.objects.link(o); o.matrix_world = Matrix(M.tolist()); o.color = YEL
        o["kb_part"] = r["rel"]; o["kb_side"] = r["side"]; o["kb_cell"] = list(off[:3, 3]); o["kb_seated"] = G.flat16(M)
        o["kb_share"] = r.get("share", 0.0); o["kb_type"] = r.get("type", ""); o["kb_kind"] = kind; o["kb_K"] = G.flat16(K)
        a = bpy.data.objects.new("adapter %02d" % (i + 1), ad_me); fixed.objects.link(a); a.matrix_world = Matrix((off @ Mad).tolist())
        a.color = BLUE; a.hide_select = True; show = [o, a]
        if kind == "hands":
            h = bpy.data.objects.new("Arm 2B R %02d" % (i + 1), arm_me); fixed.objects.link(h); h.matrix_world = Matrix((off @ W2b).tolist())
            h.color = GREY; h.hide_select = True; show.append(h)
            g = bpy.data.objects.new("Mar Fil Chain Sword 1 R outline %02d" % (i + 1), guide_me); fixed.objects.link(g)
            g.matrix_world = Matrix((off @ C @ Fcs).tolist()); g.display_type = "WIRE"; g.show_in_front = True
            g.color = PURPLE; g.hide_select = True; g.hide_render = False; show.append(g)
        else:                                 # a reference hand on the adapter (purple), so the arm's turn shows
            h = bpy.data.objects.new("Chain Sword 1 R %02d" % (i + 1), cs_me); fixed.objects.link(h); h.matrix_world = Matrix((off @ C @ Fcs).tolist())
            h.color = PURPLE; h.hide_select = True; show.append(h)
        cells.append((show, off))
    for s in bpy.data.screens:
        for ar in s.areas:
            for sp in ar.spaces:
                if sp.type == 'VIEW_3D': sp.shading.color_type = 'OBJECT'
    bpy.ops.wm.save_as_mainfile(filepath=out); print("SAVED", out, flush=True)
    # the sheet: per part, front-right and side, close on the wrist
    cam = R.setup(300); sc_ = bpy.context.scene; tiles = []
    for o in sc_.objects:
        if o.type == 'MESH': o.hide_render = True
        if o.display_type == 'WIRE': o.show_in_front = False   # the guide: in the file a wire in front; on the sheet behind
    for show, off in cells:
        for o in show: o.hide_render = False
        bpy.context.view_layer.update()
        part = show[0]; V = np.array([part.matrix_world @ v.co for v in part.data.vertices])
        if kind == "arms":                    # arms: the wrist with 14 mm of forearm and the sword
            z = off[:3, 2]; V = np.vstack([V, off[:3, 3] - 18 * z, off[:3, 3] + 22 * z])
        else: V = np.vstack([V, off[:3, 3] + (0, 0, -14.0)])    # some of the host beyond the wrist
        cen = Vector(((V.max(0) + V.min(0)) / 2).tolist()); w = min(max(float(np.ptp(V, 0).max()) * 1.1, 26), 75)
        for d in ((1, -1, 0.35), (1, 0.1, 0.1)):
            d = Vector(d); d.normalize(); cam.data.ortho_scale = w; cam.location = cen + d * 400
            cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            f = out[:-6] + "_t%03d.png" % len(tiles); sc_.render.filepath = f; bpy.ops.render.render(write_still=True); tiles.append(f)
        for o in show: o.hide_render = True
    px = [np.array(bpy.data.images.load(f).pixels[:]).reshape(300, 300, 4) for f in tiles]
    while len(px) % COLS: px.append(np.full((300, 300, 4), 0.8))
    img = np.concatenate([np.concatenate(px[i:i + COLS], 1) for i in range(0, len(px), COLS)][::-1], 0)
    im = bpy.data.images.new("sheet", img.shape[1], img.shape[0]); im.pixels = img.ravel()
    im.filepath_raw = out[:-6] + ".png"; im.file_format = "PNG"; im.save()
    for f in tiles: os.remove(f)
    print("SHEET", out[:-6] + ".png", flush=True)


def main(A):
    res, outdir, kind = A[0], A[1], B.opt(A, "--kind"); size = int(B.opt(A, "--size", "50")); start = int(B.opt(A, "--start", "1"))
    only = B.opt(A, "--only")                         # build just this batch number (parallel builds)
    global WRIST_ORIGIN, SETTLE_FLAT; WRIST_ORIGIN = "--wrist-origin" in A; SETTLE_FLAT = "--settle-flat" in A
    rows = [r for r in json.load(open(res, encoding="utf-8")) if "seat" in r]
    rows.sort(key=lambda r: (r["rel"].split("/")[0], os.path.dirname(r["rel"]), r["side"], os.path.basename(r["rel"])))
    os.makedirs(outdir, exist_ok=True)
    for k in range(0, len(rows), size):
        n = start + k // size
        if only and int(only) != n: continue
        chunk = rows[k:k + size]; makers = sorted({r["rel"].split("/")[0].split(" - ")[0] for r in chunk})
        title = "%s %02d - %s (%d)" % ("Hands" if kind == "hands" else "Arms", n, ", ".join(makers), len(chunk))
        out = os.path.join(outdir, "Wrist %s %02d%s - %s (2026-11-30).blend" % (kind, n, B.opt(A, "--suffix", ""), " ".join(makers)[:40]))
        if os.path.exists(out): print("EXISTS, not rebuilt:", out); continue
        build(chunk, out, kind, title)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
