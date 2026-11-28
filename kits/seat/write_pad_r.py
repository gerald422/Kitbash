"""Write every right arm's Pad R (Nov 28, Josh: "Go ahead and write it please"; notes 177).

    python kits/seat/write_pad_r.py PLACEMENTS.json [--left] [--yes]        (without --yes: the report only)

PLACEMENTS.json is kits/seat/batches/pad_r_all-2026-11-28.json (pad_r_all.py): per arm, Pad R in its own (scaled)
coordinates, the shell's crown = every pauldron's origin (notes 174), so a pauldron's fit is none.
- Arm 2B R is left alone (its Pad R is Josh's, stage 1).
- Josh's arm types (his shell in the arm-types file) are written as his: props.kb_josh, so later automatic runs keep
  them (kb.sidecar.protected).
- The rest: written as the shape method's (notes 176), unprotected, so a fix of his can replace one.
- New fits only (Josh, Nov 24): every older Pad R socket on the arm goes, protected anchors included ("copied" by
  TIOW, "dome"); in an arm's mirrored left copy (variant) Pad L is written the mirror way (as batch.write) and its
  older Pad L goes too.
Backs up every sidecar to _backups/pad-r-<date>/before, writes the library and the repo's mirror (when in step), then
reads every socket back."""
import os, sys, json, time, shutil
import numpy as np
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); sys.path.insert(0, REPO)
from kb import sidecar as SC

LIB = "D:/Kitbash Library"
ARM = "Mar Fil - Tacticus/AssaultMarines-V2/Arms/MarFil Assault - Arm 2B R"
MX = np.diag([-1.0, 1, 1, 1])
I16 = [float(x) for x in np.eye(4).ravel()]


def flat(M): return [round(float(x), 9) for x in np.asarray(M).ravel()]


def main(A):
    rows = json.load(open(A[0], encoding="utf-8")); go = "--yes" in A
    SOCK = "Pad L" if "--left" in A else "Pad R"       # --left: left-only arms (pad_l_all.json), Pad L mirrored from a right
    day = time.strftime("%Y-%m-%d")
    tag_m = "the shell by shape (kits/seat/pad_r_all.py, notes 176), %s" % day
    tag_j = "Josh's shell in '04 Stage 4 - Arm types, shell placed by shape (2026-11-28)' (notes 175, 176), %s" % day
    out, W = {}, []
    for r in rows:
        rel = r["rel"]
        if rel == ARM: continue
        p = os.path.join(LIB, rel + SC.SUFFIX); old, style = SC.load(p)
        base = json.loads(json.dumps(old))
        gone = [s for s in base.get("sockets") or [] if s.get("type") == SOCK]
        base["sockets"] = [s for s in base.get("sockets") or [] if s.get("type") != SOCK]
        S = np.array(r["pad"], float).reshape(4, 4)
        props = {"tiow_from": tag_j if r.get("josh") else tag_m, "kb_connectors": [{"kind": "guide", "name": "shell", "own_in_socket": I16}]}
        if r.get("josh"): props["kb_josh"] = "04 Stage 4 - Arm types, shell placed by shape (2026-11-28).blend"
        elif r.get("how") == "twin": props["kb_twin"] = r["twin"]; props["tiow_from"] = "mirrored from its right twin's Pad R (notes 178), %s" % day
        else: props["kb_shape"] = {"type": r["type"], "lands": r["share"]}
        if SOCK == "Pad L" and r.get("how") != "twin": props["tiow_from"] = "mirrored into a right arm, the shell by shape, mirrored back (notes 178), %s" % day
        stem = base.get("part") or os.path.basename(rel)
        new = {"sockets": [{"type": SOCK, "name": "%s_socket_%s" % (stem, SOCK), "matrix": flat(S), "props": props}]}
        mv = next((v for v in base.get("variants") or [] if v.get("side") == "L" and v.get("mirror")), None) if SOCK == "Pad R" else None
        if mv is not None:                            # its mirrored left copy: Pad L the mirror way (batch.write)
            vs = (mv.get("sidecar") or {}).get("sockets") or []
            mv.setdefault("sidecar", {})["sockets"] = [s for s in vs if s.get("type") != "Pad L"]
            pl = dict(props, kb_connectors=[{"kind": "guide", "name": "shell", "own_in_socket": flat(MX @ np.eye(4) @ MX)}])
            new["variants"] = [{"name": mv["name"], "side": "L", "sidecar": {"sockets": [
                {"type": "Pad L", "name": "%s_socket_Pad L" % mv["name"], "matrix": flat(MX @ S @ MX), "props": pl}]}}]
        merged, kept = SC.merge(new, base)
        if kept: raise SystemExit("%s: still protected after taking the old %s off: %s" % (rel, SOCK, kept))
        out[rel] = (merged, style, old)
        W.append("%-60s %s %s%s; old one taken off: %s" % (os.path.basename(rel)[:60], SOCK, "Josh's" if r.get("josh") else "twin" if r.get("how") == "twin" else "shape %.0f%%" % (100 * r["share"]),
                 " + Pad L in its mirror copy" if mv is not None else "", ", ".join((s.get("props") or {}).get("tiow_anchor") or "plain" for s in gone) or "none"))
    print("\n".join(W[:8])); print("... %d arms: %d Josh's types, %d by shape; %d with a mirrored left copy" % (len(out), sum(1 for r in rows if r.get("josh") and r["rel"] != ARM),
          sum(1 for r in rows if not r.get("josh")), sum(1 for w in W if "mirror copy" in w)))
    if not go: print("(no --yes: nothing written)"); return
    Bk = os.path.join(LIB, "_backups", "%s-%s" % (SOCK.lower().replace(" ", "-"), time.strftime("%Y-%m-%d %H%M")), "before")
    n_repo = 0
    for rel, (merged, style, old) in out.items():
        src = os.path.join(LIB, rel + SC.SUFFIX); dst = os.path.join(Bk, rel + SC.SUFFIX)
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
    for rel, (merged, style, old) in out.items():
        src = os.path.join(LIB, rel + SC.SUFFIX); repo_p = os.path.join(REPO, "library", rel + SC.SUFFIX)
        in_step = os.path.exists(repo_p) and open(repo_p, "rb").read() == open(src, "rb").read()
        data = SC.save(src, merged, style)
        if in_step: open(repo_p, "wb").write(data); n_repo += 1
    bad = []
    for r in rows:                                    # read back
        if r["rel"] == ARM: continue
        d = SC.load(os.path.join(LIB, r["rel"] + SC.SUFFIX))[0]
        s = [x for x in d.get("sockets") or [] if x.get("type") == SOCK]
        if len(s) != 1 or np.abs(np.array(s[0]["matrix"]) - np.array(r["pad"])).max() > 1e-6: bad.append(r["rel"])
    print("written %d sidecars (%d also in the repo's mirror); backup %s; read back: %s" % (len(out), n_repo, Bk, "all exact" if not bad else "%d WRONG: %s" % (len(bad), bad[:3])))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main(sys.argv[1:])
