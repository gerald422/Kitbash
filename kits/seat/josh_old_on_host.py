"""Parts Josh placed on a host in his old hand-placed file -> fits on our sockets of that host (Dec 2; notes 187).

    BL kits/seat/josh_old_on_host.py -- HOSTS.json OUT.json JOINT MATCHES.json [MATCHES.json ...]
  BL = blender --background --factory-startup --python

HOSTS.json: read_josh_hands.py results holding the host object (e.g. his "Torso" collection: 23-Torso-2.001 = Mar Fil
Assault Torso 2). Every matched part in MATCHES (same mesh, error < 0.05) is read where it sits in his file, against
his Torso 2: part -> torso own = (torso own -> his world)^-1 . (part own -> his world). Its fit on JOINT (Neck, Back,
...) = (our JOINT socket on Torso 2)^-1 . that, i.e. exactly where he put it on that torso. Compared with the fit the
part has now. Nothing is written."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import geom as G, batch as B
from wrist_carry import LIB, sock

HOST = "Mar Fil - Tacticus/AssaultMarines-V2/Torso/MarFil Assault - Torso 2"


def own_to_his(r):
    M = G.M4(r["own_to_his"]); M[:3, :3] /= r["scale"]; return M


def main(A):
    hosts, out, joint = A[0], A[1], A[2]
    H = [r for r in json.load(open(hosts, encoding="utf-8"))["rows"] if r.get("rel", "").endswith("Torso 2") and r["rms"] < 0.05]
    host_obj = B.opt(A, "--host-object", "23-Torso-2.001")
    h = next((r for r in H if r["object"] == host_obj), H[0]); Th = own_to_his(h)
    S = sock(B.sidecar(LIB, h["rel"]), joint)
    print("host %s (%s), our %s socket %s" % (h["object"], os.path.basename(h["rel"]), joint, "found" if S is not None else "MISSING"))
    rows = []
    for f in [a for a in A[3:] if a.endswith(".json")]:
        for r in json.load(open(f, encoding="utf-8"))["rows"]:
            if "rel" not in r or r["rms"] >= 0.05: continue
            P = np.linalg.inv(Th) @ own_to_his(r)                    # part own -> torso own, as he placed it
            F = np.linalg.inv(S) @ P
            sc = B.sidecar(LIB, r["rel"]); old = (sc.get("fits") or {}).get(joint)
            rows.append(dict(rel=r["rel"], object=r["object"], joint=joint, fit=G.flat16(F), in_host=G.flat16(P),
                             vs_now=G.off(F, G.M4(old)) if old else None, exact_now=joint in (sc.get("exact") or [])))
            print("  %-34s %-55s vs now %s%s" % (r["object"][:34], os.path.basename(r["rel"])[:55], rows[-1]["vs_now"], "  (exact now)" if rows[-1]["exact_now"] else ""), flush=True)
    json.dump(rows, open(out, "w", encoding="utf-8"), indent=1); print("DONE %d" % len(rows))


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
