"""Josh's old hand-placed file (Operation Marine "3rd attempt finalising actual.blend"): its snap sockets against ours
(Dec 1-2 overnight; notes 187).

    BL kits/seat/josh_old_frames.py -- SOCKETS.json MATCHES_DIR OUT.json
  BL = blender --background --factory-startup --python

SOCKETS.json: every empty of his file (name, parent, matrix_world) from the scratch dump; MATCHES_DIR: read_josh_hands.py
results per collection (each object -> its library part, own -> his world). His snap tool (ws_snap) puts a socket
empty on a host ("77-Arm-1-R-B_socket_Right Arm Melee") and snaps a part's origin onto it, so:
- a socket in the host's own coordinates = (host own -> his world)^-1 . socket's matrix_world;
- a part made for that socket (its mesh in the socket's frame: identity at the origin, as his Right Arm Meele hands)
  sits on any host at host . socket . part.
Against our written sockets on the same host (Hand R on Arm 2A / 2B R; Neck / Back on Torso 2) this gives the fixed
step from his socket to ours, checked across hosts. Nothing is written."""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import geom as G, batch as B
from wrist_carry import LIB, sock


def main(A):
    socks, mdir, out = A[0], A[1], A[2]
    E = {e["name"]: e for e in json.load(open(socks))["empties"]}
    obj = {}
    for f in glob.glob(os.path.join(mdir, "*.json")):
        d = json.load(open(f, encoding="utf-8"))
        for r in d.get("rows", []):
            if "rel" in r and r["rms"] < 0.05: obj[r["object"]] = r
    res = {}
    for name, e in E.items():
        if "_socket_" not in name: continue
        host, sname = name.split("_socket_", 1)
        if host not in obj: continue
        r = obj[host]; H = G.M4(r["own_to_his"]); H[:3, :3] /= r["scale"]
        Sh = np.linalg.inv(H) @ np.array(e["mw"])            # his socket in the host's own coordinates
        res.setdefault(r["rel"], {})[sname] = G.flat16(Sh)
    # against ours on the same hosts
    rep = []
    for rel, ss in sorted(res.items()):
        d = B.sidecar(LIB, rel)
        for t in ("Hand R", "Neck", "Back", "Pad R", "Shoulder R"):
            ours = sock(d, t)
            if ours is None: continue
            for sname, Sh in ss.items():
                L = np.linalg.inv(G.M4(Sh)) @ ours            # ours seen from his socket
                rep.append(dict(host=rel, ours=t, his=sname, step=G.flat16(L), off=G.off(np.eye(4), L)))
                print("%-45s ours %-8s his %-26s  ours-from-his %s mm deg" % (os.path.basename(rel)[:45], t, sname[:26], G.off(np.eye(4), L)), flush=True)
    json.dump(dict(sockets=res, compare=rep), open(out, "w"), indent=1)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
