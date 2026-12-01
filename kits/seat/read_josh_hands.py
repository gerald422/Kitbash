"""Read hands Josh already placed by hand in one of his own files (Dec 1; notes 187).

    BL HIS.blend --python kits/seat/read_josh_hands.py -- OUT.json [--collection "Right Arm Meele"]
  BL = blender --background --factory-startup

Josh: "I have already set by hand a ton of these with the origin where it should be. Is there anyway to reuse this
work rather then me going 1 by 1?" His objects sit in one shared frame (his file's world). For each object:
1. which library part it is: the sidecar's `original.name` against the object's name (".001", " (repaired)" off);
   several candidates: the one whose triangles match;
2. own -> his world: the library STL's triangles and his mesh's triangles are the same list in the same order (an STL
   import keeps the facet order), so a best fit of their centres (with scale, in case his copy is unscaled) gives it
   exactly; the residual says if it is the same mesh;
3. his world -> the adapter frame: from his written example hands that are also in the collection (Mar Fil Chain
   Sword 1-3 R): adapter <- own (C . Hand R fit) . (own -> his world)^-1. They must agree; their mean is used.
Then each part's Hand R fit = C^-1 . (his world -> adapter) . (own -> his world). Nothing is written here."""
import os, sys, json, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import bpy
from mathutils import Vector
import geom as G, batch as B
from wrist_carry import C, LIB


def umeyama(P, Q):
    """Q ~ s R P + t (rows): -> (s, R, t, rms)"""
    mp, mq = P.mean(0), Q.mean(0); X, Y = P - mp, Q - mq
    U, S, Vt = np.linalg.svd(Y.T @ X / len(P)); D = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0: D[2, 2] = -1
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / (X ** 2).sum(1).mean(); t = mq - s * R @ mp
    return s, R, t, float(np.sqrt((((s * (R @ P.T)).T + t - Q) ** 2).sum(1).mean()))


def faces_world(o):
    me = o.data; me.calc_loop_triangles(); mw = np.array(o.matrix_world)
    V = np.array([v.co for v in me.vertices]); V = V @ mw[:3, :3].T + mw[:3, 3]
    return np.array([V[list(t.vertices)].mean(0) for t in me.loop_triangles]), len(me.polygons), len(me.loop_triangles)


def by_shape(o, cands):
    """the library part onto his mesh by shape: principal axes (4 turns) then ICP, at the size that matches the spread;
    -> (rel, s, R, t, rms of the 0.05 mm misses as a fraction) or None"""
    from shell_to_group import tri_bvh, dense
    me = o.data; me.calc_loop_triangles(); mw = np.array(o.matrix_world)
    V = np.array([v.co for v in me.vertices]) @ mw[:3, :3].T + mw[:3, 3]
    Th = np.array([V[list(t.vertices)] for t in me.loop_triangles]); bvh = tri_bvh(Th)
    rng = np.random.default_rng(3); Q = dense(Th, 3000, rng); best = None
    def axes(X):
        c = X.mean(0); ev, E = np.linalg.eigh(np.cov((X - c).T)); return c, E[:, ::-1], np.sqrt(ev[::-1])
    cq, Eq, sq = axes(Q)
    for rel in cands:
        T = B.stl_tris(LIB, rel, B.sidecar(LIB, rel)); P = dense(T, 3000, rng); cp, Ep, sp = axes(P)
        for s0 in (1.0, float(np.mean(sq / sp))):
          for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            Ep2 = Ep * np.array([sx, sy, 1.0]); Ep2[:, 2] = np.cross(Ep2[:, 0], Ep2[:, 1])
            Eq2 = Eq.copy(); Eq2[:, 2] = np.cross(Eq2[:, 0], Eq2[:, 1])
            R0 = Eq2 @ Ep2.T; Ps = P * s0
            R, t, rms = G.icp(bvh, Ps[::3], R0, cq - R0 @ (cp * s0), iters=40, keep=0.95, lim=5.0)
            s, Pq = s0, P[::3]
            for _ in range(8):                  # the size too: nearest points, then the best similarity
                X = (s * Pq) @ R.T + t; Y = np.array([tuple(bvh.find_nearest(Vector(x))[0]) for x in X])
                s, R, t, _r = umeyama(Pq, Y)
            d = np.array([G.near_d(bvh, q, 1.0, 1.0) for q in (s * P[::2]) @ R.T + t]); miss = float((d > 0.05).mean())
            if best is None or miss < best[4]: best = (rel, s, R, t, miss)
    return best


def main(A):
    out = A[0]; coll = B.opt(A, "--collection", "Right Arm Meele")
    idx = {}
    for p in __import__("glob").glob(os.path.join(LIB, "*", "**", "*.sockets.json"), recursive=True):
        rel = os.path.relpath(p, LIB).replace("\\", "/")[:-13]
        if rel.startswith("_"): continue
        try: d = json.load(open(p, encoding="utf-8-sig"))
        except Exception: continue
        n = (d.get("original") or {}).get("name")
        if n: idx.setdefault(n.lower(), []).append(rel)
    rows = []
    for o in bpy.data.collections[coll].all_objects:
        if o.type != 'MESH': continue
        nm = re.sub(r"\.\d{3}$", "", o.name); nm = nm.replace(" (repaired)", "").strip()
        cands = idx.get(nm.lower()) or [r for k, v in idx.items() if k.startswith(nm.lower()) for r in v]
        Fw, npoly, ntri = faces_world(o); best = None
        for rel in cands[:12]:
            T = B.stl_tris(LIB, rel, B.sidecar(LIB, rel))
            if len(T) != len(Fw): continue
            s, R, t, rms = umeyama(T.mean(1), Fw)
            if best is None or rms < best[4]: best = (rel, s, R, t, rms)
        if (best is None or best[4] > 0.01) and cands:   # different triangles (repaired / re-exported copy): by shape
            best = by_shape(o, cands[:6])
        r = dict(object=o.name, name=nm, candidates=len(cands), tris=len(Fw))
        if best:
            rel, s, R, t, rms = best; M = np.eye(4); M[:3, :3], M[:3, 3] = s * R, t
            P_ = np.eye(4); P_[:3, :3], P_[:3, 3] = R, t / s     # the library part at its own size, his origin kept
            r.update(rel=rel, scale=round(float(s), 5), rms=round(rms, 5), own_to_his=G.flat16(M), place=G.flat16(P_),
                     category=B.sidecar(LIB, rel).get("category"))
        rows.append(r); print("%-45s %-70s %s" % (o.name[:45], r.get("rel", "NOT FOUND (%d candidates)" % len(cands))[-70:],
                                                  "scale %.4f err %.4f" % (r["scale"], r["rms"]) if "rel" in r else ""), flush=True)
    # his world -> adapter, from his written examples in the collection
    links = []
    for r in rows:
        if "rel" not in r: continue
        d = B.sidecar(LIB, r["rel"]); note = str((d.get("notes") or {}).get("Hand R", ""))
        if "wrist adapter seat" in note and "Hand R" in (d.get("exact") or []):
            M = G.M4(r["own_to_his"]); Mo = C @ G.M4(d["fits"]["Hand R"])
            Mh = M.copy(); Mh[:3, :3] /= r["scale"]                 # (scale ~1: his copy is the library's size)
            links.append((r["rel"], Mo @ np.linalg.inv(Mh)))
    for i, (a, La) in enumerate(links):
        for b, Lb in links[i + 1:]: print("LINK agree %-40s vs %-40s %s mm deg" % (os.path.basename(a)[-40:], os.path.basename(b)[-40:], G.off(La, Lb)), flush=True)
    json.dump(dict(collection=coll, rows=rows, links=[(a, G.flat16(L)) for a, L in links]), open(out, "w", encoding="utf-8"), indent=1)
    print("DONE %d objects, %d matched, %d links" % (len(rows), sum("rel" in r for r in rows), len(links)), flush=True)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
