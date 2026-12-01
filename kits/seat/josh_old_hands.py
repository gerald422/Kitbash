"""Hands from Josh's old hand-placed file onto the wrist adapter (Dec 2 overnight; notes 187).

    BL kits/seat/josh_old_hands.py -- MATCHES.json [MATCHES.json ...] OUT.json
  BL = blender --background --factory-startup --python

MATCHES: read_josh_hands.py results for a collection of hands he placed in one shared frame (his snap socket's frame:
every hand sits at the world origin, its mesh where it goes). His written example hands that are also in it (the Mar
Fil Chain Swords 1-3 R in "Right Arm Meele", the Bolt Pistol R in "Piistols") link that frame to the adapter: adapter
<- his frame = (C . their Hand R fit) . (own -> his frame)^-1, averaged (rotation by the nearest rotation to the
sum). Every other matched hand: Hand R fit = C^-1 . link . (own -> his frame), his placement kept. Only matches that
are the same mesh (error < 0.05) are used. -> rows in wrist_carry's format, for make_wrist_batch.py."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import geom as G, batch as B
from wrist_carry import LIB, C

HAND_CATS = ("Melee", "Pistols", "Hands")


def mean_tf(Ms):
    U, _s, Vt = np.linalg.svd(sum(M[:3, :3] for M in Ms)); R = U @ Vt
    if np.linalg.det(R) < 0: U[:, 2] *= -1; R = U @ Vt
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.mean([M_[:3, 3] for M_ in Ms], 0); return M


def main(A):
    out = A[-1]; rows_out = []
    for f in A[:-1]:
        d = json.load(open(f, encoding="utf-8")); rows = [r for r in d["rows"] if "rel" in r and r["rms"] < 0.05]
        links = []
        for r in rows:
            sc = B.sidecar(LIB, r["rel"])
            if "wrist adapter seat" in str((sc.get("notes") or {}).get("Hand R", "")) and "Hand R" in (sc.get("exact") or []):
                links.append((r["rel"], C @ G.M4(sc["fits"]["Hand R"]) @ np.linalg.inv(G.M4(r["place"]))))
        if not links: print("%s: no written example in it, skipped" % d["collection"]); continue
        L = mean_tf([l for _r, l in links])
        for rel, l in links: print("%s link %-45s off the mean %s mm deg" % (d["collection"], os.path.basename(rel)[:45], G.off(l, L)))
        seen = set()
        for r in rows:
            sc = B.sidecar(LIB, r["rel"])
            if sc.get("category") not in HAND_CATS or r["rel"] in seen: continue
            seen.add(r["rel"]); F = np.linalg.inv(C) @ L @ G.M4(r["place"])
            old = (sc.get("fits") or {}).get("Hand R")
            rows_out.append(dict(rel=r["rel"], side="R", start="Josh's old file: %s / %s" % (d["collection"], r["object"]), type="Josh's old file",
                                 share=1.0, turn=1.0, turn_other=0.0, second=0.0, seat=G.flat16(F), sweep=60, err=r["rms"],
                                 vs_now=G.off(F, G.M4(old)) if old else None))
            print("  %-60s vs the fit now %s" % (os.path.basename(r["rel"])[:60], rows_out[-1]["vs_now"]), flush=True)
    json.dump(rows_out, open(out, "w", encoding="utf-8"), indent=1); print("DONE %d hands" % len(rows_out))


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
