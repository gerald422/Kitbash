"""Hand R by the wrist adapter, carried by shape (Nov 30 night, Josh: "start the batches ... do all of the batches and
then show renders as you go but dont wait for confirmation before continuing. Im assuming you can also set up the
mirrors at the same time?"). Notes 185.

    BL kits/seat/wrist_carry.py -- OUT_DIR --val
    BL kits/seat/wrist_carry.py -- OUT_DIR --run arms|hands [--part K/N]
  BL = blender --background --factory-startup --python

The examples are Josh's 19 written seats (notes 184): 7 arms whose Hand R socket is the flat adapter in the wrist, and
12 hands whose Hand R fit is the hand on the adapter. The adapter frame A: the socket is A turned by C (write_adapter_
seats.py), so in a part's own coordinates the adapter is S . C^-1 (arm) or (C . F)^-1 (hand).
Shape only (CLAUDE.md, skill kitbash-seat-by-shape): each example gives two cuts of its own surface, resampled evenly
by area (never its vertices), taken in the adapter frame:
- arm: TURN cut = the wrist end and the cuff (4 mm down into the arm, 5 mm out); SHAPE cut = the end face and the
  top of the cuff (1.5 mm, 3.2 mm out);
- hand: TURN cut = the wrist stub and the bottom of the fist (4 mm up, 5 mm out); SHAPE cut = the stub (1.5 mm, 3 mm).
A part: the turn cut fitted one way (cut to part) from 48 turns at the part's wrist (its old Hand socket / fit says
where the wrist is; a hand with neither: its round wrist flat), then the shape cut settled from there; judged by the
share of the shape cut within 0.10 mm. Examples of the part's own wrist fitting first (`_wrist.txt`), every example
if none lands 75%. The seat is the example's carried through that fit.
Left-only parts (left sculpts: Shoulder L / Hand L only) are placed as their mirror image (x -> -x), as stage 3 showed
left arms; the write mirrors the seat back (Hand L).
--val: each example predicted from the others, against Josh's seat.
--run: every arm with a hand (not noHand, not_arms.txt) or every hand part (Melee, Pistols, Hands; shields wait for
an example), into OUT_DIR/wrist_<kind>[_partK].json."""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
import geom as G, batch as B
from shell_to_group import tri_bvh, dense
from cut_shape_place import fit

LIB = "D:/Kitbash Library"; TOL, LAND = 0.10, 0.75
C = np.array([[-1.0, 0, 0, 0], [0, 0, -1, 0], [0, -1, 0, 0], [0, 0, 0, 1]])    # the adapter frame -> Hand R axes
MX = np.diag([-1.0, 1, 1, 1])
HAND_CATS = ("Melee", "Pistols", "Hands")
CUTS = {"arm": dict(turn=(-4.0, 0.1, 5.0), shape=(-1.5, 0.1, 3.2)), "hand": dict(turn=(-0.1, 4.0, 5.0), shape=(-0.1, 1.5, 3.0))}
LOCATE_CUTS = None     # Dec 2: hands are found with the larger cut (wrist stub + fist bottom) and turned with the 2 mm one


def all_sidecars():
    for p in sorted(glob.glob(os.path.join(LIB, "*", "**", "*.sockets.json"), recursive=True)):
        rel = os.path.relpath(p, LIB).replace("\\", "/")[:-13]
        if not rel.startswith("_"): yield rel, json.load(open(p, encoding="utf-8-sig"))


def wrist_tags():
    out = {}
    for l in open(os.path.join(LIB, "_wrist.txt"), encoding="utf-8"):
        if l.startswith("#") or " | " not in l: continue
        f = [x.strip() for x in l.split(" | ")]; out[f[0].replace("\\", "/")[:-4]] = dict(adapter=f[1], fitting=f[2], bionic=f[3], by=f[4])
    return out


def sock(d, t): return next((G.M4(s["matrix"]) for s in d.get("sockets") or [] if s["type"] == t), None)


def mirror_tris(T): return T[:, ::-1] * np.array([-1.0, 1, 1])


def own_to_adapter(kind, d):
    """own -> adapter frame of an example (written by write_adapter_seats.py)"""
    if kind == "arm": return np.linalg.inv(sock(d, "Hand R") @ np.linalg.inv(C))
    return C @ G.M4(d["fits"]["Hand R"])


def examples(rng, extra=None):
    """Josh's written adapter seats; extra: {rel: Hand R fit} more placed hands (Dec 2: his old file's 50, notes 187)"""
    tags = wrist_tags(); ex = []
    extra = extra or {}
    for rel, d in all_sidecars():
        kind = "arm" if d.get("category") == "Arms" else "hand"
        if kind == "arm":
            s = next((s for s in d.get("sockets") or [] if s["type"] == "Hand R"), None)
            if not s or not (s.get("props") or {}).get("kb_adapter"): continue
        elif "wrist adapter seat" in str((d.get("notes") or {}).get("Hand R", "")): pass      # his written seat first
        elif rel in extra:
            d = dict(d, fits=dict(d.get("fits") or {}, **{"Hand R": extra[rel]}))
        else: continue
        T = B.stl_tris(LIB, rel, B.sidecar(LIB, rel)); Mo = own_to_adapter(kind, d)
        Ta = T @ Mo[:3, :3].T + Mo[:3, 3]; cen = Ta.mean(1); r = np.linalg.norm(cen[:, :2], axis=1)
        e = dict(rel=rel, kind=kind, Mo=Mo, fitting=(tags.get(rel) or {}).get("fitting", "?"), T=T)
        cuts = dict(CUTS[kind])
        if kind == "hand" and LOCATE_CUTS: cuts.update({k + "L": v for k, v in LOCATE_CUTS.items()})
        for cut, (z0, z1, rr) in cuts.items():
            if kind == "hand" and BOOL_CUT and cut in ("turn", "shape"):
                if "cut_tris" not in e: e["cut_closed"], e["cut_tris"] = bool_cut(Ta, *BOOL_CUT)
                Tc = e["cut_tris"]
                P = dense(Tc, 3000 if cut.startswith("turn") else 2000, rng)
                Mi = np.linalg.inv(Mo); e[cut] = P @ Mi[:3, :3].T + Mi[:3, 3]; continue
            sel = (cen[:, 2] >= z0) & (cen[:, 2] <= z1) & (r <= rr)
            P = dense(Ta[sel], 3000 if cut.startswith("turn") else 2000, rng)     # in the adapter frame
            Mi = np.linalg.inv(Mo); e[cut] = P @ Mi[:3, :3].T + Mi[:3, 3]            # back in its own coordinates
        e["wrist"] = np.linalg.inv(Mo)[:3, 3]                                     # the adapter centre in its own coords
        F = (d.get("fits") or {}).get("Shoulder R")
        if kind == "arm" and F is not None:                                        # the arm-pose rule (round wrists)
            e["sh"] = np.linalg.inv(G.M4(F))[:3, 3]; e["elbow"] = elbow_angle(np.linalg.inv(Mo), e["sh"])
        ex.append(e); print("example %-5s %-60s cuts %d / %d tris" % (kind, rel[-60:], len(e["turn"]), len(e["shape"])), flush=True)
    return ex


BOOL_CUT = None         # (z0, z1): hand cuts as a Boolean intersect with the adapter's own outline (Dec 1)
ADAPTER_SETUP = os.path.expanduser("~/Desktop/mar fil connectors/Hands on the wrist adapter - setup (2026-11-29).blend")
_HULL = None


def adapter_outline():
    """the wrist adapter's outline seen down its axis (convex: a disc with one flat), in the adapter frame, as inward
    half-planes (n, d): n . xy + d >= 0 inside"""
    global _HULL
    if _HULL is None:
        with bpy.data.libraries.load(ADAPTER_SETUP, link=False) as (_fr, to): to.objects = ["Wrist adapter - flat"]
        o = to.objects[0]; Mw = np.array(o.matrix_world)
        V = np.array([v.co for v in o.data.vertices]) @ Mw[:3, :3].T + Mw[:3, 3]
        P = sorted(map(tuple, np.round(V[:, :2], 5)))
        def cr(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        lo, up = [], []
        for p in P:
            while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 1e-9: lo.pop()
            lo.append(p)
        for p in reversed(P):
            while len(up) >= 2 and cr(up[-2], up[-1], p) <= 1e-9: up.pop()
            up.append(p)
        H = np.array(lo[:-1] + up[:-1])                        # counter-clockwise
        E = np.roll(H, -1, 0) - H; n = np.stack([-E[:, 1], E[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]
        _HULL = (n, -(n * H).sum(1), H)
    return _HULL


def bool_cut(Ta, z0, z1):
    """Blender's Boolean INTERSECT (Exact) of the hand (triangles in the adapter frame) with the adapter's outline made
    a prism from z0 to z1 (Josh, Dec 1: "do it as a boolean please so that its a clean shape"; his BBoosty cut ran
    -0.95..0.75: a small slice, just the mating face and what sets the turn). -> (the closed cut, its faces that are
    the hand's own surface: the cap faces are the cutter's, so they are left out of the match)"""
    import bmesh
    n, d, H = adapter_outline()
    bm = bmesh.new(); lo = [bm.verts.new((x, y, z0)) for x, y in H]; hi = [bm.verts.new((x, y, z1)) for x, y in H]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(len(H)): j = (i + 1) % len(H); bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    me = bpy.data.meshes.new("kb cutter"); bm.to_mesh(me); bm.free()
    pr = bpy.data.objects.new("kb cutter", me); bpy.context.scene.collection.objects.link(pr)
    rmax = np.linalg.norm(H, axis=1).max() + 1.0; lo_, hi_ = Ta.min(1), Ta.max(1)        # only the hand near the cutter
    near = (hi_[:, 2] >= z0 - 1) & (lo_[:, 2] <= z1 + 1) & (np.abs(Ta.mean(1)[:, :2]).max(1) <= rmax + 2)
    o = B.make_mesh("kb hand", Ta[near], np.eye(4)); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("b", "BOOLEAN"); m.operation = "INTERSECT"; m.solver = "EXACT"; m.object = pr
    m.use_hole_tolerant = True                                                               # the crop leaves it open
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); mm = ev.to_mesh(); mm.calc_loop_triangles()
    V = np.array([v.co for v in mm.vertices]).reshape(-1, 3)
    Tb = np.array([[V[i] for i in t.vertices] for t in mm.loop_triangles]).reshape(-1, 3, 3)
    ev.to_mesh_clear(); hm, pm = o.data, pr.data
    bpy.data.objects.remove(o); bpy.data.objects.remove(pr); bpy.data.meshes.remove(hm); bpy.data.meshes.remove(pm)
    if not len(Tb): return Tb, Tb
    hb = tri_bvh(Ta[near]); on = np.array([G.near_d(hb, c, 1.0, 1.0) < 0.005 for c in Tb.mean(1)])
    return Tb, Tb[on]


STARTS = None


def fit_light(P, bvh, M0, centres=None):
    """cut_shape_place.fit made lighter (Nov 30: 3.5 min a hand): 48 turns at the wrist, the best 3 refined on 1500
    points (25 steps); -> (share within TOL, M, best share of a solution turned over 20 deg from it)"""
    global STARTS
    if STARTS is None: STARTS = [G.rot_to(np.array([0, 0, 1.0]), d) @ G.rot((0, 0, 1), a) for d in G.fib(16) for a in (0, 120, 240)]
    c = P.mean(0); Pc = P[::max(1, len(P) // 150)]; Pm = P[::2]
    cs = [M0[:3, :3] @ c + M0[:3, 3]] + [np.asarray(x, float) for x in (centres or [])]
    co = []
    for c1 in cs:                                       # centres: more places to start the cut's centre (Nov 30: a
        for R0 in STARTS:                               # hand's old wrist point was 8 mm off its stub)
            R = R0 @ M0[:3, :3]; co.append(G.icp(bvh, Pc, R, c1 - R @ c, iters=10, keep=0.9, lim=8.0))
    sols = []
    for R, t, _r in sorted(co, key=lambda f: f[2])[:3 if len(cs) == 1 else 8]:
        R, t, rms = G.icp(bvh, Pm, R, t, iters=25, keep=0.9, lim=2.0)
        d = np.array([G.near_d(bvh, q, 1.0, 1.0) for q in Pm[::2] @ R.T + t])
        M = np.eye(4); M[:3, :3], M[:3, 3] = R, t; sols.append((float((d < TOL).mean()), M))
    sols.sort(key=lambda x: -x[0]); best_ = sols[0]
    other = max([x[0] for x in sols[1:] if G.ang(x[1], best_[1]) > 20] or [0.0])
    return best_[0], best_[1], other


def _share(bvh, P, M): return float(np.mean([G.near_d(bvh, q, 1.0, 1.0) < TOL for q in P @ M[:3, :3].T + M[:3, 3]]))


def turn_sweep(e, bvh, M, step=10):
    """Nov 30 (Josh: the wrists look the same, so why are some off?): a round wrist never pulls the fit round to its
    turn, and fit_light only starts 3 turns 120 deg apart, so the turn was often missed (Arm 2 Sh R: 55% where 150 deg
    round it fits 100%). So turn the example about its own adapter axis, through the adapter centre, every `step` deg,
    settle each turn (turn cut, then shape cut) and keep the best by the shape share.
    -> [(shape share, turn share, M)] best first"""
    out = []
    for a in range(0, 360, step):
        Rz = np.eye(4); Rz[:3, :3] = G.rot((0, 0, 1), a)
        Ma = M @ np.linalg.inv(e["Mo"]) @ Rz @ e["Mo"]
        R, t, _ = G.icp(bvh, e["turn"][::3], Ma[:3, :3], Ma[:3, 3], iters=20, keep=0.9, lim=1.0)
        R, t, _ = G.icp(bvh, e["shape"][::2], R, t, iters=15, keep=0.9, lim=1.0)
        Mf = np.eye(4); Mf[:3, :3], Mf[:3, 3] = R, t
        out.append((_share(bvh, e["shape"][::2], Mf), _share(bvh, e["turn"][::3], Mf), Mf))
    return sorted(out, key=lambda x: -x[0])


def elbow_angle(A, sh):
    """the arm-pose rule (Nov 30, Josh chose it for plain round wrists): the turn of the adapter (A, in the arm's own
    coordinates) about its own axis, measured from the line to the shoulder (sh) seen down that axis, i.e. from the
    elbow bend. -> (deg, bend: sin of the angle between the wrist axis and the line to the shoulder; small = a straight
    arm, where the rule says little)"""
    z = A[:3, 2] / np.linalg.norm(A[:3, 2]); v = np.asarray(sh, float) - A[:3, 3]; u = v - (v @ z) * z; n = np.linalg.norm(u)
    if n < 1e-6: return None, 0.0
    u = u / n; x = A[:3, 0]
    return float(np.degrees(np.arctan2(np.cross(u, x) @ z, x @ u))), float(n / np.linalg.norm(v))


def _wrap(a): return (a + 180.0) % 360.0 - 180.0


POSE_TIE = 0.03          # turns within 3 points of the best fit as well: the shape can't choose, the arm's pose does


def hand_starts(T, w):
    """start points for a hand: around its old wrist point and around its round wrist flat (Dec 2: some old points
    were at the wrong end of the weapon)"""
    pts = start_grid(T, w)
    try:
        import wrist_flat_test as W
        f = W.wrist(T)
        if f is not None:
            p = np.linalg.inv(np.asarray(W.frame(T, f), float))[:3, 3]
            if np.linalg.norm(p - w) > 6: pts += start_grid(T, p, r=8.0)
    except Exception: pass
    return pts


def start_grid(T, around, r=12.0, step=3.0):
    """start points for the cut's centre: the part's surface within r mm of `around`, one per step-mm cell (Nov 30)"""
    cen = T.mean(1); cen = cen[np.linalg.norm(cen - around, axis=1) < r]
    if not len(cen): return []
    k = np.floor(cen / step).astype(int); _, i = np.unique(k, axis=0, return_index=True); return list(cen[i])


def place(e, bvh, wrist_t, sh=None, starts=None):
    """the example's cuts onto a part (its bvh): -> (shape share, turn share, other turn's share, M: example own -> part own)
    fit_light finds the wrist (where and which way the hole points); turn_sweep then finds the turn"""
    M0 = np.eye(4); M0[:3, 3] = wrist_t - e["wrist"]
    _st, Mm, _oth = fit_light(e["turn"], bvh, M0, starts)
    sw = turn_sweep(e, bvh, Mm)
    share, st, Mb = sw[0]
    R, t, _ = G.icp(bvh, e["shape"][::2], Mb[:3, :3], Mb[:3, 3], iters=25, keep=0.9, lim=1.0)
    M = np.eye(4); M[:3, :3], M[:3, 3] = R, t
    s2 = _share(bvh, e["shape"][::2], M)
    if s2 >= share: share = s2
    else: M = Mb
    oth = max([x[0] for x in sw[1:] if G.ang(x[2], M) > 60] or [0.0])     # the best other turn, well away (shape share;
    # 20 deg was too near: a sharp peak still scores 80% 20-30 deg off)
    info = {}
    if sh is not None and e.get("elbow") and e["elbow"][0] is not None and oth > share - POSE_TIE:
        # a plain round wrist: of the turns that fit as well, the one at the example's angle to the elbow bend
        Mi = np.linalg.inv(e["Mo"]); cand = [x for x in sw if x[0] > share - POSE_TIE] + [(share, st, M)]
        def diff(Mx): a, _b = elbow_angle(Mx @ Mi, sh); return None if a is None else _wrap(a - e["elbow"][0])
        cand = [(abs(diff(x[2])), x) for x in cand if diff(x[2]) is not None]
        if cand:
            _d, (s_, st_, Mc) = min(cand, key=lambda c: c[0])
            dd = diff(Mc); Rz = np.eye(4); Rz[:3, :3] = G.rot((0, 0, 1), -dd)            # turn exactly onto it
            Ma = Mc @ Mi @ Rz @ e["Mo"]
            R, t, _ = G.icp(bvh, e["shape"][::2], Ma[:3, :3], Ma[:3, 3], iters=10, keep=0.9, lim=0.5)
            Mx = np.eye(4); Mx[:3, :3], Mx[:3, 3] = R, t; sx = _share(bvh, e["shape"][::2], Mx)
            if sx < share - POSE_TIE: Mx, sx = Mc, s_
            info = dict(pose_from=round(float(G.ang(Mx, M)), 1), pose_off=round(abs(diff(Mx)), 1),
                        bend=round(elbow_angle(Mx @ Mi, sh)[1], 2), shape_best=round(share, 3))
            M, share, st = Mx, sx, _share(bvh, e["turn"][::3], Mx)
    return share, st, oth, M, info


def place_from(e, bvh, Mi):
    """as place, from a start where the target's adapter is already known (Mi: example own -> target own): the turn
    sweep and the settle only"""
    sw = turn_sweep(e, bvh, Mi); share, st, Mb = sw[0]
    R, t, _ = G.icp(bvh, e["shape"][::2], Mb[:3, :3], Mb[:3, 3], iters=25, keep=0.9, lim=1.0)
    M = np.eye(4); M[:3, :3], M[:3, 3] = R, t; s2 = _share(bvh, e["shape"][::2], M)
    if s2 >= share: share = s2
    else: M = Mb
    oth = max([x[0] for x in sw[1:] if G.ang(x[2], M) > 60] or [0.0])
    return share, st, oth, M, {}


def quick_score(e, bvh, Mi, step=30):
    """a cheap look: 12 turns about the adapter axis, short settle, best shape share"""
    best_ = 0.0; P = e["shape"][::4]
    for a in range(0, 360, step):
        Rz = np.eye(4); Rz[:3, :3] = G.rot((0, 0, 1), a); Ma = Mi @ np.linalg.inv(e["Mo"]) @ Rz @ e["Mo"]
        R, t, _ = G.icp(bvh, P, Ma[:3, :3], Ma[:3, 3], iters=10, keep=0.9, lim=1.0)
        Mx = np.eye(4); Mx[:3, :3], Mx[:3, 3] = R, t; best_ = max(best_, _share(bvh, P, Mx))
    return best_


def _closed_pts(Tc, n=1500, seed=5):
    return dense(Tc, n, np.random.default_rng(seed)) if len(Tc) else np.zeros((0, 3))


def slice_match(e, T, Mt):
    """the clean-shape check (Josh, Dec 1): the target cut with the same Boolean cutter where Mt (target own -> adapter)
    puts it, against the example's closed slice; share of each within TOL of the other, the smaller. A wrong place or
    turn gives a slice of another shape (a blade, a pommel), so it scores low both ways, not just one."""
    if "cc_pts" not in e:
        e["cc_pts"] = _closed_pts(e["cut_closed"]); e["cc_bvh"] = tri_bvh(e["cut_closed"])
    Ta = T @ Mt[:3, :3].T + Mt[:3, 3]
    Tc, _on = bool_cut(Ta, *BOOL_CUT)
    if not len(Tc) or not len(e["cc_pts"]): return 0.0
    a = np.mean([G.near_d(e["cc_bvh"], q, 1.0, 1.0) < TOL for q in _closed_pts(Tc, 800)])
    if a < 0.3: return float(a)
    b = np.mean([G.near_d(tri_bvh(Tc), q, 1.0, 1.0) < TOL for q in e["cc_pts"][::2]])
    return float(min(a, b))


def slice_sweep(e, T, Mt0):
    """turn the target about the adapter axis every 10 deg, then 2 deg about the best: -> (best two-way share, Mt)"""
    def rz(a): R = np.eye(4); R[:3, :3] = G.rot((0, 0, 1), a); return R
    res = [(slice_match(e, T, rz(a) @ Mt0), a) for a in range(0, 360, 10)]
    s0, a0 = max(res)
    res = [(s0, a0)] + [(slice_match(e, T, rz(a0 + d) @ Mt0), a0 + d) for d in (-6, -4, -2, 2, 4, 6)]
    s1, a1 = max(res)
    return s1, rz(a1) @ Mt0


def best_hand(pool, bvh, wrist_t, starts, rel, skip=None, top=3, T=None):
    """hands with many examples (Dec 2): find the stub once (full place, over the start grid, with the maker's first
    example and with Chain Sword 1 R), then every example gets a cheap look from there; the best `top` (and the best two
    of the maker) get the full turn sweep. A nearer example (same maker) wins unless another is 0.10 better."""
    pool = [e for e in pool if e is not skip]
    mk = [e for e in pool if maker(e["rel"]) == maker(rel)]
    seeds = ([mk[0]] if mk else []) + [e for e in pool if e["rel"].endswith("Chain Sword 1 R")][:1]
    got = []
    for e in seeds:
        got.append((place(e, bvh, wrist_t, None, starts), e))                          # the small cut alone
        if "turnL" in e:                                                                # or found with the larger cut
            el = dict(e, turn=e["turnL"], shape=e["shapeL"])                            # (wrist stub + fist bottom), then
            got.append((place_from(e, bvh, place(el, bvh, wrist_t, None, starts)[3]), e))   # turned with the small one
    # Dec 2 cross-check: each way gets some right that the other misses; the better fit (shape share) is the right one
    seeds_got = list(got)
    (r0, e0) = max(got, key=lambda g: g[0][0]); At = r0[3] @ np.linalg.inv(e0["Mo"])     # the target's adapter (own)
    got = [max((g for g in got if g[1] is e), key=lambda g: g[0][0]) for e in seeds]
    q = sorted(((quick_score(e, bvh, At @ e["Mo"]), e) for e in pool if e not in [g[1] for g in got]), key=lambda x: -x[0])
    pick = [e for _s, e in q[:top]] + [e for _s, e in q if maker(e["rel"]) == maker(rel)][:2]
    for e in pick:
        if e in [g[1] for g in got]: continue
        got.append((place_from(e, bvh, At @ e["Mo"]), e))
    got.sort(key=lambda g: -g[0][0])
    if BOOL_CUT and T is not None:          # Dec 1: judge each candidate by the clean closed slices, both ways
        # (--two-way: ~400 Booleans a hand; Josh: "I don't think it scales", so off by default)
        cand = []
        for (sh_, st_, oth_, M_, _i), e_ in got[:6] + seeds_got:
            sc, Mt = slice_sweep(e_, T, e_["Mo"] @ np.linalg.inv(M_)); cand.append((sc, Mt, e_, sh_))
        cand.sort(key=lambda c: -c[0]); sc, Mt, e_, sh_ = cand[0]
        return dict(type=e_["rel"], share=sc, one_way=sh_, turn=sc, turn_other=0.0, second=cand[1][0] if len(cand) > 1 else 0.0,
                    seat=np.linalg.inv(C) @ Mt)
    kin = [g for g in got if maker(g[1]["rel"]) == maker(rel)]
    if kin and kin[0] is not got[0] and got[0][0][0] < kin[0][0][0] + 0.10: got.remove(kin[0]); got.insert(0, kin[0])
    (share, st, oth, M, info), e = got[0]
    return dict(type=e["rel"], share=share, turn=st, turn_other=oth, second=got[1][0][0] if len(got) > 1 else 0.0, seat=seat_of(e, M))


def end_face(Ta, zlo=-1.2, zhi=1.2, r=2.6):
    """the wrist's flat end in the adapter frame: the downward faces near the axis, about the adapter top ->
    (area-weighted normal, centre, area mm2) or None"""
    c = Ta.mean(1); N = np.cross(Ta[:, 1] - Ta[:, 0], Ta[:, 2] - Ta[:, 0]); A = np.linalg.norm(N, axis=1) / 2
    n = N / np.maximum(2 * A, 1e-12)[:, None]
    sel = (c[:, 2] > zlo) & (c[:, 2] < zhi) & (np.linalg.norm(c[:, :2], axis=1) < r) & (n[:, 2] < -0.7)
    if A[sel].sum() < 0.5: return None
    w = A[sel]; nn = (n[sel] * w[:, None]).sum(0); nn /= np.linalg.norm(nn)
    for _ in range(3):                             # the flat patch only: faces within 12 deg of the main direction (a
        keep = sel & (n @ nn > np.cos(np.radians(12)))    # held helmet's curved underside no longer pulls it about)
        if A[keep].sum() < 0.3: break
        sel = keep; w = A[sel]; nn = (n[sel] * w[:, None]).sum(0); nn /= np.linalg.norm(nn)
    return nn, (c[sel] * w[:, None]).sum(0) / w.sum(), float(w.sum())


def settle_flat(Ta, rounds=5):
    """settle_flat_once repeated: after a tilt a few other triangles count as the end face, so settle again until it
    stops moving (under 0.05 deg)"""
    M = np.eye(4); best = (9e9, M)
    for _ in range(rounds + 3):                    # a few hands flip between two sets of end triangles: keep the pose
        Tm = Ta @ M[:3, :3].T + M[:3, 3]; f = end_face(Tm)                   # whose own end face is flattest
        if f is None: break
        t = float(np.degrees(np.arccos(np.clip(-f[0][2], -1, 1))))
        if t < best[0]: best = (t, M)
        if t < 0.05: break
        M = settle_flat_once(Tm) @ M
    return best[1]


def settle_flat_once(Ta):
    """Josh (Dec 1): after the turn, the hand is settled flat onto the wrist: its end face flush with the adapter top.
    The hand is tilted about the face's own centre (so it keeps its height, ~0.15 mm over the top as he had them) until
    the face points straight down. A turn about the adapter's Z afterwards keeps it flat. -> 4x4 in the adapter frame
    (identity if no end face is found)."""
    f = end_face(Ta)
    if f is None: return np.eye(4)
    a, b = f[0], np.array([0, 0, -1.0]); v = np.cross(a, b); s_ = np.linalg.norm(v); c_ = a @ b
    R = np.eye(3)
    if s_ > 1e-9:
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K + K @ K * ((1 - c_) / s_ ** 2)
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = f[1] - R @ f[1]; return M


def wrist_err(F, Ft):
    """a hand fit against the true one, at the wrist (Dec 1: "off" at the part's origin made a right wrist turned on a
    long sword read 100 mm out): -> (mm between the two adapter centres on the part, tilt of the axis, turn about it)"""
    A1, A2 = np.linalg.inv(C @ F), np.linalg.inv(C @ Ft)
    R = A2[:3, :3].T @ A1[:3, :3]
    return (float(np.linalg.norm(A1[:3, 3] - A2[:3, 3])), float(np.degrees(np.arccos(np.clip(A1[:3, 2] @ A2[:3, 2], -1, 1)))),
            float(np.degrees(np.arctan2(R[1, 0], R[0, 0]))))


def seat_of(e, M):
    """the carried seat in the part's own coordinates: arm -> its Hand R socket; hand -> its Hand R fit"""
    if e["kind"] == "arm": return M @ np.linalg.inv(e["Mo"]) @ C          # socket = own <- adapter, turned by C
    return np.linalg.inv(C) @ e["Mo"] @ np.linalg.inv(M)                  # fit = C^-1 . (own -> adapter)


def maker(rel): return rel.split("/")[0].split(" - ")[0].split(" ")[0]


def best(pool, fitting, bvh, wrist_t, skip=None, rel=None, sh=None, starts=None):
    """hands: examples of the same wrist fitting first; arms (Nov 30 --val: a round wrist only says the turn within a
    maker's own sculpts, Mar Fil from Marta came out 125 deg off): the same maker's examples first, then the fitting's"""
    fit_ = [e for e in pool if e is not skip and e["fitting"] == fitting]
    mk = [e for e in pool if e is not skip and rel and maker(e["rel"]) == maker(rel)]
    # arms: the maker's own examples only (another maker's came out 85-173 deg off); none: the fitting's, then all
    if pool and pool[0]["kind"] == "arm": tiers = [mk] if mk else [fit_, [e for e in pool if e is not skip]]
    else: tiers = [[e for e in fit_ if e in mk], fit_, [e for e in pool if e is not skip]]   # hands: maker+fitting, fitting, all
    got, tried, first = [], set(), None
    for tier in tiers:                                  # stop at the first tier where one lands
        for e in tier:
            if e["rel"] in tried: continue
            tried.add(e["rel"]); got.append((place(e, bvh, wrist_t, sh, starts), e))
        if got and first is None: first = max(got, key=lambda g: g[0][0])
        if got and max(g[0][0] for g in got) >= LAND: break
    if not got: return None
    got.sort(key=lambda g: -g[0][0])
    if first is not None and got[0][0][0] < first[0][0] + 0.10: got.remove(first); got.insert(0, first)   # nearer kin wins unless clearly worse
    (share, st, oth, M, info), e = got[0]
    second = got[1][0][0] if len(got) > 1 else 0.0
    return dict(type=e["rel"], share=share, turn=st, turn_other=oth, second=second, seat=seat_of(e, M), **info)


def targets(kind):
    na = {l.split(" | ")[0].strip() for l in open(os.path.join(HERE, "not_arms.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")}
    nh = {l.split(" | ")[0].strip() for l in open(os.path.join(HERE, "not_hands.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")}
    out = []
    for rel, d in all_sidecars():
        cat = d.get("category"); ex = d.get("exact") or []; fits = d.get("fits") or {}
        if kind == "arms" and cat == "Arms" and not d.get("noHand") and rel not in na:
            if "Shoulder R" in ex: out.append((rel, "R"))
            elif "Shoulder L" in ex: out.append((rel, "L"))
        elif kind == "hands" and cat in HAND_CATS and rel not in nh:
            out.append((rel, "L" if ("Hand L" in fits and "Hand R" not in fits) else "R"))
    return out


def wrist_point(kind, d, T, side):
    """where the part's wrist is, in its own coordinates (mirrored for a left part): its old Hand socket / fit"""
    t = "Hand " + side
    if kind == "arms":
        S = sock(d, t)
        if S is None:                                   # no wrist socket: the round flat furthest from the shoulder
            import make_hand_setup as H                 # (make_hand_setup.arm_wrist), on the part as fitted (mirror for L)
            F = (d.get("fits") or {}).get("Shoulder " + side)
            if F is None: return None, "no wrist socket, no shoulder fit"
            sh = np.linalg.inv(G.M4(F))[:3, 3]; sh = sh * np.array([-1.0, 1, 1]) if side == "L" else sh
            c, _n, found = H.arm_wrist(T if side == "R" else mirror_tris(T), sh)
            return c, "wrist found by shape" if found else "wrist guessed (far end)"
        p = S[:3, 3]
    else:
        F = (d.get("fits") or {}).get(t)
        if F is None:                                    # no old fit: its round wrist flat (already the mirror for L)
            import wrist_flat_test as W
            Tp = T if side == "R" else mirror_tris(T); w = W.wrist(Tp)
            if w is None: return None, "no fit, no wrist flat"
            return np.linalg.inv(np.asarray(W.frame(Tp, w), float))[:3, 3], "wrist flat"   # frame: own -> wrist frame
        p = np.linalg.inv(G.M4(F))[:3, 3]
    return (p * np.array([-1.0, 1, 1]) if side == "L" else p), "old " + t


def main(A):
    outdir = A[0]; os.makedirs(outdir, exist_ok=True); rng = np.random.default_rng(11)
    if "--slab" in A:     # Josh (Nov 30): "move that up by 2 mm and do an intersect bool to get the cut": the hand's
        # surface in the 2 mm over the adapter's footprint (its top face is z 0, radius 1.72 mm); no cap faces
        global LOCATE_CUTS
        LOCATE_CUTS = dict(CUTS["hand"])            # the larger cuts stay to find the wrist (Dec 2)
        # Dec 2: his own BBoosty cut, measured on the adapter, runs from 0.9 mm below its top face (the stub inside the
        # adapter: the real mating surface) to 0.7 mm above, within 1.8 mm of its axis; the 2 mm slab above missed it
        CUTS["hand"] = dict(turn=(-0.1, 2.0, 1.8), shape=(-0.1, 2.0, 1.8))
        if "--his-region" in A: CUTS["hand"] = dict(turn=(-0.95, 0.75, 1.8), shape=(-0.95, 0.75, 1.8))
        # (cross-check, 58 placed hands: the slab 44 right, his region 40; Mar Fil 44 of 46 with the slab)
    if B.opt(A, "--bool-cut"):     # Dec 1: the cut as an intersect with the adapter's outline, z0,z1 (adapter frame)
        global BOOL_CUT
        BOOL_CUT = tuple(float(x) for x in B.opt(A, "--bool-cut").split(","))
    extra = {}
    if B.opt(A, "--extra"):
        extra = {r["rel"]: r["seat"] for r in json.load(open(B.opt(A, "--extra"), encoding="utf-8")) if r.get("side", "R") == "R"}
    pool = examples(rng, extra); tags = wrist_tags()
    if "--val-hands" in A:          # each hand example predicted from the others, as a real run finds it (old wrist
        part = [int(x) for x in B.opt(A, "--part", "0/1").split("/")]    # point + start grid)
        hp = [e for e in pool if e["kind"] == "hand"]
        only = [x.strip().lower() for x in (B.opt(A, "--val-only") or "").split(",") if x.strip()]
        todo = [e for e in hp if not only or any(o in e["rel"].lower() for o in only)]; saved = []
        for e in todo[part[0]::part[1]]:
            d = B.sidecar(LIB, e["rel"]); w, how = wrist_point("hands", d, e["T"], "R")
            if w is None: w = e["wrist"]
            r = best_hand(hp, tri_bvh(e["T"]), w, hand_starts(e["T"], w), e["rel"], skip=e, T=e["T"] if "--two-way" in A else None)
            saved.append(dict(rel=e["rel"], type=r["type"], share=r["share"], seat=G.flat16(r["seat"]), truth=G.flat16(seat_of(e, np.eye(4)))))
            json.dump(saved, open(os.path.join(outdir, "valh_part%d.json" % part[0]), "w"), indent=1)
            ww = wrist_err(r["seat"], seat_of(e, np.eye(4)))     # Dec 1: judged at the wrist, not at the part's origin
            print("VALH %-50s from %-46s shape %3.0f%% (other %3.0f%%, one way %3.0f%%)  wrist %5.2f mm, tilt %4.1f, turn %6.1f deg"
                  % (os.path.basename(e["rel"])[:50], os.path.basename(r["type"])[:46], 100 * r["share"], 100 * r.get("second", 0), 100 * r.get("one_way", r["share"]), *ww), flush=True)
        print("DONE val", flush=True)
    global POSE_TIE
    pose = "--pose" in A or "--pose-all" in A          # the arm-pose rule on round wrists (Josh, Nov 30)
    if "--pose-all" in A: POSE_TIE = 1.01               # test the rule alone: every turn counts as a tie
    if "--val" in A or "--val-arms" in A:
        for e in [x for x in pool if not ("--val-arms" in A and x["kind"] != "arm")]:
            bvh = tri_bvh(e["T"]); r = best([x for x in pool if x["kind"] == e["kind"]], e["fitting"], bvh, e["wrist"], skip=e, rel=e["rel"],
                                            sh=e.get("sh") if pose else None)
            truth = seat_of(e, np.eye(4)); o = G.off(r["seat"], truth)
            print("VAL %-4s %-48s from %-44s shape %3.0f%% turn %3.0f%% (other %3.0f%%)  off %5.2f mm %5.1f deg"
                  % (e["kind"], os.path.basename(e["rel"])[:48], os.path.basename(r["type"])[:44], 100 * r["share"], 100 * r["turn"], 100 * r["turn_other"], *o)
                  + ("  pose: turned %s deg from the best shape, bend %s" % (r["pose_from"], r["bend"]) if "pose_from" in r else ""), flush=True)
    if "--run" in A:
        kind = A[A.index("--run") + 1]; part = [int(x) for x in B.opt(A, "--part", "0/1").split("/")]
        ek = "arm" if kind == "arms" else "hand"; ex_rels = {e["rel"] for e in pool}
        todo = [t for t in targets(kind) if t[0] not in ex_rels]
        if B.opt(A, "--rels"): keep = set(json.load(open(B.opt(A, "--rels"), encoding="utf-8"))); todo = [t for t in todo if t[0] in keep]
        todo = todo[part[0]::part[1]]; res = []
        f = os.path.join(outdir, "wrist_%s%s%s.json" % (kind, B.opt(A, "--tag", ""), "" if part[1] == 1 else "_part%d" % part[0]))
        for n, (rel, side) in enumerate(todo):
            try:
                d = B.sidecar(LIB, rel); T = B.stl_tris(LIB, rel, d); Tp = T if side == "R" else mirror_tris(T)
                w, how = wrist_point(kind, d, T, side)
                whole = None
                if w is None and kind == "hands" and "--whole-part" in A:     # Dec 1: no old fit, no round wrist flat
                    w = Tp.reshape(-1, 3).mean(0); how = "whole part (no fit, no wrist flat)"  # (held helmets): start the
                    whole = start_grid(Tp, w, r=1e4, step=4.0)                  # slice everywhere on the part, 4 mm apart
                if w is None: res.append(dict(rel=rel, side=side, skip=how)); continue
                sh = None
                if pose and kind == "arms":
                    F = (d.get("fits") or {}).get("Shoulder " + side)
                    if F is not None: sh = np.linalg.inv(G.M4(F))[:3, 3] * (np.array([-1.0, 1, 1]) if side == "L" else 1)
                st_ = (whole if whole is not None else hand_starts(Tp, w)) if kind == "hands" else None   # a hand's old wrist point can be 8 mm off its stub
                if kind == "hands" and extra:
                    r = best_hand([e for e in pool if e["kind"] == ek], tri_bvh(Tp), w, st_, rel, T=Tp if "--two-way" in A else None)
                else:
                    r = best([e for e in pool if e["kind"] == ek], (tags.get(rel) or {}).get("fitting", "?"), tri_bvh(Tp), w, rel=rel, sh=sh, starts=st_)
                res.append(dict(rel=rel, side=side, start=how, type=r["type"], share=round(r["share"], 3), turn=round(r["turn"], 3),
                                turn_other=round(r["turn_other"], 3), second=round(r["second"], 3), seat=G.flat16(r["seat"]), sweep=60,
                                **{k: r[k] for k in ("pose_from", "pose_off", "bend", "shape_best") if k in r}))
            except Exception as ex:
                res.append(dict(rel=rel, side=side, skip="error: %s" % ex))
            if n % 5 == 0: print("  %d of %d" % (n, len(todo)), flush=True); json.dump(res, open(f, "w", encoding="utf-8"), indent=1)
        json.dump(res, open(f, "w", encoding="utf-8"), indent=1); print("DONE %s %d" % (f, len(res)), flush=True)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except SystemExit as e: print("STOPPED:", e, flush=True)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
