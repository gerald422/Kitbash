"""Arms with no shoulder fit (the Power Arms, Dec 1) seated on the spacer by shape, then settled flush on it.

    BL kits/seat/shoulder_carry.py -- OUT.json --val [N_PER_MAKER]       predict Josh's written arms from the others
    BL kits/seat/shoulder_carry.py -- OUT.json --run REL [REL ...]        seat these arms (library paths, no .stl)
    BL kits/seat/shoulder_carry.py -- OUT.json --run @LIST.json           ... or a json list of them
  BL = blender --background --factory-startup --python

Josh (Dec 1): "can you use the settle again to seat them on the arm arm spacer on the torso? aside from that sounds
good" (the search: his written arms' shoulders, a Boolean slice, the turn swept every 10 deg; pass = the spacer lands
in the arm's shoulder within 0.5 mm and 5 deg of his seat, the turn reported apart, 15 deg = close).

Frames: the socket frame is the spacer's arm seat (batch.spacer_frame): the spacer runs x -2.085..0.609 about the x
axis (r 1.97), the torso on -x. A Shoulder R fit F maps the arm's own coordinates into it. Left-only sculpts are
seated as their mirror image (x -> -x), as stage 3 showed them; the write gives them Shoulder L = MX . F . MX.

How Josh's arms sit (survey, 98 written arms): the arm's shoulder flat looks back at the torso and sits past the arm
seat by a depth that is the same for a maker (Marta 0.32-0.37 mm = his 0.32 mm shift, Turtle Ninja 0.29-0.38,
BBoosty and CyberBrush ~0.2, Mar Fil 0.0-0.2, Springles ~0.52), tilted a few degrees at most.

1. Examples: his written arms of the same maker family (exact Shoulder R / L). Each gives a SLICE: Blender's Boolean
   INTERSECT (Exact) of the arm, in the socket frame, with a cylinder about the spacer axis (r 4.5 mm, x -0.6..2.0):
   the shoulder flat and the wall round it, which sets the turn. Only the arm's own faces count (not the cutter's caps),
   sampled evenly by area. Shape only: no triangle counts, no whole mesh.
2. Where the shoulder is on a new arm: its flat patches (faces binned by normal and plane, grouped where they touch)
   of 8-60 mm2. Each is put on the spacer as the examples' flats sit (normal back along -x, at the maker's depth).
3. The turn: every example slice swept round the spacer axis every 10 deg on every candidate flat, short ICP, best
   kept; the best few refined (one way: slice -> arm). Judged by the share of the slice within 0.10 mm.
4. The settle: the arm's flat in the socket frame (faces looking back along -x near the axis, refined to the patch
   within 12 deg) tilted about its centre until flush with the arm seat, then slid along x to the maker's depth (the
   median of the examples'); repeated until flat. The turn is kept.
Unsided arms (no R / L in the name) try both their own and their mirror image; the better slice share wins."""
import os, sys, json, re, time, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
import geom as G, batch as B
from shell_to_group import tri_bvh, dense

LIB = "D:/Kitbash Library"; TOL = 0.10
MX = np.diag([-1.0, 1, 1, 1])
SLICE = dict(r=4.5, x0=-0.6, x1=2.0)
if os.environ.get("KB_SLICE"): SLICE = dict(zip(("r", "x0", "x1"), map(float, os.environ["KB_SLICE"].split(","))))
FLAT = dict(r=4.0, xlo=-1.5, xhi=2.5, cone=25.0)


def family(rel): return rel.replace("\\", "/").split("/")[0].split(" - ")[0]


def mirror_tris(T): return T[:, ::-1] * np.array([-1.0, 1, 1])


def side_of(rel):
    s = os.path.basename(rel)
    if re.search(r"(?<![A-Za-z])L(?![A-Za-z])", s) and not re.search(r"(?<![A-Za-z])R(?![A-Za-z])", s): return "L"
    if re.search(r"(?<![A-Za-z])R(?![A-Za-z])", s): return "R"
    return None


def arm_tris(rel):
    sc = B.sidecar(LIB, rel); return B.stl_tris(LIB, rel, sc)


def tri_info(T):
    c = T.mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1) / 2
    return c, n / np.maximum(2 * a, 1e-12)[:, None], a


# ---- the flat in the socket frame, and the settle

def flat_in_socket(Ts):
    """the shoulder flat of an arm already in the socket frame: (centre, normal (unit, ~ -x), area) or None"""
    c, n, a = tri_info(Ts); r = np.linalg.norm(c[:, 1:], axis=1)
    sel = (n[:, 0] < -np.cos(np.radians(FLAT["cone"]))) & (r < FLAT["r"]) & (c[:, 0] > FLAT["xlo"]) & (c[:, 0] < FLAT["xhi"])
    if a[sel].sum() < 2.0: return None
    x0 = np.average(c[sel, 0], weights=a[sel]); sel = sel & (np.abs(c[:, 0] - x0) < 0.4)
    if a[sel].sum() < 2.0: return None
    nn = (n[sel] * a[sel, None]).sum(0); nn /= np.linalg.norm(nn)
    for _ in range(3):                                       # the flat patch itself (as end_face)
        keep = sel & (n @ nn > np.cos(np.radians(12)))
        if a[keep].sum() < 2.0: break
        sel = keep; nn = (n[sel] * a[sel, None]).sum(0); nn /= np.linalg.norm(nn)
    cen = (c[sel] * a[sel, None]).sum(0) / a[sel].sum()
    return cen, nn, float(a[sel].sum())


def settle(Ts, depth, rounds=4):
    """Josh's settle: the flat flush with the arm seat (normal -x) at the maker's depth. -> 4x4 in the socket frame"""
    S = np.eye(4); best = None
    for _ in range(rounds):
        f = flat_in_socket(Ts @ S[:3, :3].T + S[:3, 3])
        if f is None: break
        cen, nn, _a = f
        R = G.rot_to(nn, np.array([-1.0, 0, 0]))
        D = np.eye(4); D[:3, :3] = R; D[:3, 3] = cen - R @ cen
        tilt = float(np.degrees(np.arccos(np.clip(-nn[0], -1, 1))))
        if best is None or tilt < best[0]: best = (tilt, S.copy())         # the flattest seen (before this step)
        if tilt < 0.2 and abs(cen[0] - depth) < 0.005: break
        D2 = np.eye(4); D2[0, 3] = depth - cen[0]                           # rotated about its centre, then slid along x
        S = D2 @ D @ S
    f = flat_in_socket(Ts @ S[:3, :3].T + S[:3, 3])
    if f is not None:
        tilt = float(np.degrees(np.arccos(np.clip(-f[1][0], -1, 1))))
        if best is None or tilt <= best[0] + 1e-6: best = (tilt, S.copy())
    return np.eye(4) if best is None else best[1]


# ---- the Boolean slice

def cyl_slice(Ts):
    """Boolean INTERSECT (Exact) of an arm (in the socket frame) with the cylinder about x: -> the arm's own faces in it"""
    import bmesh
    r, x0, x1 = SLICE["r"], SLICE["x0"], SLICE["x1"]
    c = Ts.mean(1); near = (np.linalg.norm(c[:, 1:], axis=1) < r + 2) & (c[:, 0] > x0 - 2) & (c[:, 0] < x1 + 2)
    if near.sum() < 10: return np.zeros((0, 3, 3))
    bm = bmesh.new(); k = 48
    lo = [bm.verts.new((x0, r * np.cos(2 * np.pi * i / k), r * np.sin(2 * np.pi * i / k))) for i in range(k)]
    hi = [bm.verts.new((x1, r * np.cos(2 * np.pi * i / k), r * np.sin(2 * np.pi * i / k))) for i in range(k)]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(k): j = (i + 1) % k; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("kb cutter"); bm.to_mesh(me); bm.free()
    pr = bpy.data.objects.new("kb cutter", me); bpy.context.scene.collection.objects.link(pr)
    o = B.make_mesh("kb arm", Ts[near], np.eye(4)); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("b", "BOOLEAN"); m.operation = "INTERSECT"; m.solver = "EXACT"; m.object = pr; m.use_hole_tolerant = True
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); mm = ev.to_mesh(); mm.calc_loop_triangles()
    V = np.array([v.co for v in mm.vertices]).reshape(-1, 3)
    Tb = np.array([[V[i] for i in t.vertices] for t in mm.loop_triangles]).reshape(-1, 3, 3)
    ev.to_mesh_clear(); hm, pm = o.data, pr.data
    bpy.data.objects.remove(o); bpy.data.objects.remove(pr); bpy.data.meshes.remove(hm); bpy.data.meshes.remove(pm)
    if not len(Tb): return Tb
    hb = tri_bvh(Ts[near]); on = np.array([G.near_d(hb, q, 1.0, 1.0) < 0.005 for q in Tb.mean(1)])
    return Tb[on]


# ---- examples

def written_arms(fams):
    out = []
    for d0, dn, fs in os.walk(LIB):
        dn[:] = sorted(x for x in dn if not x.startswith("_"))
        for f in sorted(fs):
            if not f.endswith(".sockets.json"): continue
            rel = os.path.relpath(os.path.join(d0, f), LIB).replace("\\", "/")[:-13]
            if family(rel) not in fams: continue
            try: d = json.load(open(B.lp(os.path.join(d0, f)), encoding="utf-8-sig"))
            except Exception: continue
            if d.get("category") not in ("Arms", "Power Arms"): continue
            for t in ("Shoulder R", "Shoulder L"):
                if t in (d.get("fits") or {}) and t in (d.get("exact") or []):
                    out.append((rel, t[-1], G.M4(d["fits"][t]))); break
    return out


def example(rel, side, F, rng):
    T = arm_tris(rel)
    if side == "L": T = mirror_tris(T); F = MX @ F @ MX                # its right image on Shoulder R
    Ts = T @ F[:3, :3].T + F[:3, 3]
    sl = cyl_slice(Ts); f = flat_in_socket(Ts)
    if len(sl) < 20 or f is None: return None
    return dict(rel=rel, side=side, F=F, P=dense(sl, 1500, rng), depth=float(f[0][0]), slice_tris=sl)


def pick_examples(rows, n, rng, skip=()):
    """up to n of his written arms, spread across kits (folders)"""
    by = {}
    for r in rows:
        if r[0] in skip: continue
        by.setdefault(os.path.dirname(r[0]), []).append(r)
    kits = list(by.values()); rng.shuffle(kits); out = []
    while len(out) < n and any(kits):
        for k in kits:
            if k and len(out) < n: out.append(k.pop(rng.integers(len(k))))
        kits = [k for k in kits if k]
    return out


# ---- candidate flats on a new arm

def candidate_flats(T, lo=8.0, hi=60.0):
    """flat patches of the arm (own coords): faces binned by normal and plane, split where they don't touch:
    [(centre, outward normal, area)]"""
    c, n, a = tri_info(T); ok = a > 1e-9
    key = np.c_[np.round(n * 6).astype(int), np.round((c * n).sum(1) / 0.4).astype(int)]
    groups = {}
    for i in np.nonzero(ok)[0]: groups.setdefault(tuple(key[i]), []).append(i)
    out = []
    for idx in groups.values():
        idx = np.array(idx)
        if a[idx].sum() < lo: continue
        # split into touching clusters (centres within 1.2 mm, greedy)
        left = set(range(len(idx))); P = c[idx]
        while left:
            s = left.pop(); comp = [s]; frontier = [s]
            while frontier:
                q = frontier.pop(); L = np.array(sorted(left))
                if not len(L): break
                near = L[np.linalg.norm(P[L] - P[q], axis=1) < 1.2]
                for j in near: left.discard(int(j)); comp.append(int(j)); frontier.append(int(j))
            ci = idx[comp]; A = a[ci].sum()
            if lo <= A <= hi:
                ext = np.ptp(c[ci], axis=0).max()
                if ext < 11.0:
                    nn = (n[ci] * a[ci, None]).sum(0); nn /= np.linalg.norm(nn)
                    out.append(((c[ci] * a[ci, None]).sum(0) / A, nn, float(A)))
    return out


def frame_on_flat(cen, nn, depth):
    """own -> socket putting this flat on the spacer: normal to -x, centre to (depth, 0, 0)"""
    R = G.rot_to(nn, np.array([-1.0, 0, 0])); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.array([depth, 0, 0]) - R @ cen
    return M


def share(bvh, P, M):
    Q = P @ M[:3, :3].T + M[:3, 3]; return float(np.mean([G.near_d(bvh, q, 1.0, 1.0) < TOL for q in Q]))


def Rx(a): R = np.eye(4); R[:3, :3] = G.rot((1, 0, 0), a); return R


def seat(T, exs, depth, step=10, top=6):
    """-> (share, F own->socket settled, info)"""
    bvh = tri_bvh(T); cands = candidate_flats(T)
    if not cands: return 0.0, None, {"why": "no flat patch 8-60 mm2"}
    trial = []
    for ci, (cen, nn, A) in enumerate(cands):
        M0 = frame_on_flat(cen, nn, depth)
        for ei, e in enumerate(exs):
            Pc = e["P"][::12]
            for a in range(0, 360, step):
                Ma = Rx(a) @ M0; Mi = np.linalg.inv(Ma)                            # socket -> own
                R, t, _ = G.icp(bvh, Pc, Mi[:3, :3], Mi[:3, 3], iters=5, keep=0.9, lim=1.0)
                Mx = np.eye(4); Mx[:3, :3], Mx[:3, 3] = R, t
                trial.append((share(bvh, Pc, Mx), ci, ei, a, Mx))
    trial.sort(key=lambda x: -x[0]); res = []
    for s0, ci, ei, a, Mx in trial[:top]:
        e = exs[ei]; Pm = e["P"][::2]
        R, t, _ = G.icp(bvh, Pm, Mx[:3, :3], Mx[:3, 3], iters=25, keep=0.9, lim=1.0)
        M = np.eye(4); M[:3, :3], M[:3, 3] = R, t; res.append((share(bvh, e["P"][::3], M), ci, ei, a, M))
    res.sort(key=lambda x: -x[0]); s, ci, ei, a, M = res[0]
    oth = max([x[0] for x in res[1:] if G.ang(x[4], M) > 30] or [0.0])
    F = np.linalg.inv(M)                                                           # own -> socket
    Ts = T @ F[:3, :3].T + F[:3, 3]; S = settle(Ts, depth); Fs = S @ F
    f = flat_in_socket(T @ Fs[:3, :3].T + Fs[:3, 3])
    info = dict(example=exs[ei]["rel"], flat_area=round(cands[ci][2], 1), n_flats=len(cands), other=round(oth, 3),
                settle_deg=round(G.ang(S, np.eye(4)), 2), settle_mm=round(float(np.linalg.norm(S[:3, 3])), 3),
                flat_after=None if f is None else [round(float(f[0][0]), 3), round(float(np.degrees(np.arccos(np.clip(-f[1][0], -1, 1)))), 2)])
    return s, Fs, info


# ---- same sculpt (Dec 1, Josh: "to be frank id expect the shoulders here to be identical to the rest of the arms from
# the creators"): every written arm of the maker is an example; a same-sculpt shoulder lands near-exactly (share ~1,
# median ~0.03 mm), so the seat is carried from it.

def pool(fam, cache, rng):
    """every written arm of the family (Marta: Tacticus only) with its slice, cached as npz per arm"""
    os.makedirs(cache, exist_ok=True); out = []
    for rel, side, F in written_arms([fam]):
        if fam == "Marta PunkGirl" and "Tacticus" not in rel: continue
        key = os.path.join(cache, re.sub(r"[^A-Za-z0-9]+", "_", rel)[-120:] + "_%.1f_%.1f_%.1f.npz" % (SLICE["r"], SLICE["x0"], SLICE["x1"]))
        if os.path.exists(key):
            z = np.load(key); out.append(dict(rel=rel, side=side, F=z["F"], P=z["P"], depth=float(z["depth"]))); continue
        e = example(rel, side, F, rng)
        if e is None: continue
        np.savez(key, F=e["F"], P=e["P"], depth=e["depth"]); e.pop("slice_tris", None); out.append(e)
    return out


def med(bvh, P, M):
    Q = P @ M[:3, :3].T + M[:3, 3]; d = np.array([G.near_d(bvh, q, 1.0, 1.0) for q in Q]); return float(np.median(d)), float((d < TOL).mean())


def seat_pool(T, exs, depth, skip=(), keepA=12):
    """-> (share, median mm, F own->socket settled, info, ranking)"""
    bvh = tri_bvh(T); cands = candidate_flats(T)
    if not cands: return 0.0, 9.0, None, {"why": "no flat patch 8-60 mm2"}, []
    A = []
    for ei, e in enumerate(exs):
        if e["rel"] in skip: continue
        Pc = e["P"][::25]
        for ci, (cen, nn, _a) in enumerate(cands):
            M0 = frame_on_flat(cen, nn, depth)
            for a in range(0, 360, 30):
                Mi = np.linalg.inv(Rx(a) @ M0)
                R, t, _ = G.icp(bvh, Pc, Mi[:3, :3], Mi[:3, 3], iters=4, keep=0.9, lim=1.5)
                Mx = np.eye(4); Mx[:3, :3], Mx[:3, 3] = R, t
                A.append((share(bvh, Pc, Mx), ei, ci, a, Mx))
    A.sort(key=lambda x: -x[0]); seen = set(); res = []
    for s0, ei, ci, a, Mx in A:
        if (ei, ci) in seen: continue
        seen.add((ei, ci)); e = exs[ei]; best = None
        for da in (-20, -10, 0, 10, 20):                 # the turn, every 10 deg round the start
            R0 = G.rot((1, 0, 0), da); Mi = Mx.copy(); Mi[:3, :3] = Mx[:3, :3] @ R0; Mi[:3, 3] = Mx[:3, 3]
            R, t, _ = G.icp(bvh, e["P"][::4], Mi[:3, :3], Mi[:3, 3], iters=20, keep=0.9, lim=1.0)
            M = np.eye(4); M[:3, :3], M[:3, 3] = R, t; sc = share(bvh, e["P"][::6], M)
            if best is None or sc > best[0]: best = (sc, M)
        m_, s_ = med(bvh, e["P"][::3], best[1]); res.append((s_, m_, ei, ci, best[1]))
        if len(res) >= keepA: break
    res.sort(key=lambda x: (-x[0], x[1])); s, m, ei, ci, M = res[0]
    F = np.linalg.inv(M); Ts = T @ F[:3, :3].T + F[:3, 3]; S = settle(Ts, depth); Fs = S @ F
    f = flat_in_socket(T @ Fs[:3, :3].T + Fs[:3, 3])
    info = dict(example=exs[ei]["rel"], example_side=exs[ei]["side"], median_mm=round(m, 3), flat_area=round(cands[ci][2], 1),
                settle_deg=round(G.ang(S, np.eye(4)), 2), settle_mm=round(float(np.linalg.norm(S[:3, 3])), 3),
                flat_after=None if f is None else [round(float(f[0][0]), 3), round(float(np.degrees(np.arccos(np.clip(-f[1][0], -1, 1)))), 2)],
                runner_up=[(os.path.basename(exs[x[2]]["rel"]), round(x[0], 3), round(x[1], 3)) for x in res[1:4]])
    return s, m, Fs, info, res


def compare(Fp, Fj):
    """predicted vs Josh's fit (own -> socket): the spacer in the arm's own coordinates: centre mm, axis deg, turn deg"""
    Sp, Sj = np.linalg.inv(Fp), np.linalg.inv(Fj)
    d = float(np.linalg.norm(Sp[:3, 3] - Sj[:3, 3]))
    ax = float(np.degrees(np.arccos(np.clip(Sp[:3, 0] @ Sj[:3, 0] / np.linalg.norm(Sp[:3, 0]) / np.linalg.norm(Sj[:3, 0]), -1, 1))))
    Rr = Sj[:3, :3].T @ Sp[:3, :3]; turn = float(np.degrees(np.arctan2(Rr[2, 1] - Rr[1, 2], Rr[1, 1] + Rr[2, 2])))
    return round(d, 3), round(ax, 2), round(turn, 1)


def main(A):
    out = A[0]; rng = np.random.default_rng(7); NEX = 8
    cache = os.environ.get("KB_SLICES", os.path.join(os.path.dirname(os.path.abspath(out)), "slices"))
    if "--pool-val" in A or "--pool-run" in A:
        val = "--pool-val" in A; k = A.index("--pool-val" if val else "--pool-run"); rels = A[k + 1:]
        if len(rels) == 1 and rels[0].startswith("@"): rels = json.load(open(rels[0][1:], encoding="utf-8"))
        pools, res = {}, []
        for rel in rels:
            t0 = time.time(); fam = family(rel)
            if fam not in pools: pools[fam] = pool(fam, cache, rng); print("pool", fam, len(pools[fam]), "arms, %ds" % (time.time() - t0), flush=True)
            exs = pools[fam]; depth = float(np.median([e["depth"] for e in exs]))
            T0 = arm_tris(rel); Fj = None
            if val:
                j = next(e for e in exs if e["rel"] == rel); sd = j["side"]; Fj = j["F"]
                tries = [(sd, mirror_tris(T0) if sd == "L" else T0)]
            else:
                sd = side_of(rel); tries = [("L", mirror_tris(T0))] if sd == "L" else [("R", T0)] if sd == "R" else [("R", T0), ("L", mirror_tris(T0))]
            best = None
            for s_, T in tries:
                r_ = seat_pool(T, exs, depth, skip={rel})
                if best is None or (r_[0], -r_[1]) > (best[0][0], -best[0][1]): best = (r_, s_)
            (s, m, Fp, info, _rk), s_ = best
            row = dict(rel=rel, side=s_, named_side=side_of(rel), share=round(s, 3), depth=round(depth, 3), F=None if Fp is None else G.flat16(Fp), secs=round(time.time() - t0), **info)
            if val and Fp is not None:
                cv = compare(Fp, Fj); row.update(vs_josh=cv, passed=cv[0] <= 0.5 and cv[1] <= 5.0, close_turn=abs(cv[2]) <= 15)
            res.append(row); print(json.dumps({k: row.get(k) for k in ("rel", "side", "share", "median_mm", "vs_josh", "example", "runner_up", "secs")}), flush=True)
            json.dump(res, open(out, "w"), indent=1)
        if val: print("PASS %d of %d; turn within 15 deg %d" % (sum(r.get("passed", False) for r in res), len(res), sum(r.get("close_turn", False) for r in res)))
        return
    if "--val" in A:
        k = A.index("--val"); n = int(A[k + 1]) if len(A) > k + 1 and A[k + 1].isdigit() else 6
        fams = ["Marta PunkGirl", "Turtle Ninja", "BBoosty"]
        rows = written_arms(fams); res = []
        for fam in fams:
            fr = [r for r in rows if family(r[0]) == fam and "Tacticus" in r[0] or family(r[0]) == fam and fam != "Marta PunkGirl"]
            tests = pick_examples(fr, n, np.random.default_rng(11))
            for rel, side, F in tests:
                t0 = time.time()
                exs = [x for x in (example(*r, rng) for r in pick_examples(fr, NEX, rng, skip={rel})) if x]
                depth = float(np.median([e["depth"] for e in exs]))
                T = arm_tris(rel); Fj = F
                if side == "L": T = mirror_tris(T); Fj = MX @ F @ MX
                s, Fp, info = seat(T, exs, depth)
                cmpv = compare(Fp, Fj) if Fp is not None else None
                ok = cmpv is not None and cmpv[0] <= 0.5 and cmpv[1] <= 5.0
                row = dict(rel=rel, side=side, share=round(s, 3), vs_josh=cmpv, passed=ok, close_turn=cmpv is not None and abs(cmpv[2]) <= 15,
                           depth=round(depth, 3), F=None if Fp is None else G.flat16(Fp), Fj=G.flat16(Fj), secs=round(time.time() - t0), **info)
                res.append(row); print(json.dumps({k: row[k] for k in ("rel", "share", "vs_josh", "passed", "secs", "settle_deg")}), flush=True)
                json.dump(res, open(out, "w"), indent=1)
        print("PASS %d of %d; turn within 15 deg %d" % (sum(r["passed"] for r in res), len(res), sum(r["close_turn"] for r in res)))
        return
    k = A.index("--run"); rels = A[k + 1:]
    if len(rels) == 1 and rels[0].startswith("@"): rels = json.load(open(rels[0][1:], encoding="utf-8"))
    rows = written_arms(sorted({family(r) for r in rels})); res = []; exc = {}
    for rel in rels:
        t0 = time.time(); fam = family(rel)
        if fam not in exc:
            fr = [r for r in rows if family(r[0]) == fam and ("Tacticus" in r[0] or fam != "Marta PunkGirl")]
            exc[fam] = [x for x in (example(*r, rng) for r in pick_examples(fr, NEX, np.random.default_rng(5))) if x]
        exs = exc[fam]; depth = float(np.median([e["depth"] for e in exs]))
        T0 = arm_tris(rel); sd = side_of(rel)
        tries = [("L", mirror_tris(T0))] if sd == "L" else [("R", T0)] if sd == "R" else [("R", T0), ("L", mirror_tris(T0))]
        best = None
        for s_, T in tries:
            s, Fp, info = seat(T, exs, depth)
            if best is None or s > best[0]: best = (s, Fp, info, s_)
        s, Fp, info, s_ = best
        row = dict(rel=rel, side=s_, named_side=sd, share=round(s, 3), depth=round(depth, 3), F=None if Fp is None else G.flat16(Fp),
                   secs=round(time.time() - t0), **info)
        res.append(row); print(json.dumps({k: row[k] for k in ("rel", "side", "share", "secs", "settle_deg")}), flush=True)
        json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
