"""The Squad Builder shows only signed-off parts, any maker (Nov 29, Josh: "it should now only have parts that are
signed off and we have agreed on regardless of maker"; "Signed off parts only for the rebuild"). Notes 180.

    python tools/signed_off.py [--lib LIB] [--yes]       (without --yes: the counts only)

Writes <lib>/_builder/cut_only.json, the list build_index.py keeps to (it was the Nov 19 Mar Fil cut-only list; the
old one is backed up to _backups/signed-off-<date>/before). A part is signed off when its own joint's fit is one the
new process wrote (in its sidecar's `exact`: batch.write, pads_origin.py, the reference hand fits), or it carries
sockets the new process wrote (props.kb_josh: Josh's placements; props.kb_shape: carried by shape, notes 176-178).
Only those fits and sockets go on the page; a maker's copy (variant) the same way. Then run Prepare Squad Builder.bat
(or prepare_builder.py) to rebuild the page."""
import os, sys, json, time, shutil
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, REPO)
from kb import sidecar as SC

LIB = "D:/Kitbash Library"


def opt(A, n, d=None): return A[A.index(n) + 1] if n in A else d


def signed(d, sock):
    ss = [x for x in (sock if isinstance(sock, list) else [sock]) if isinstance(x, str)]
    fits = [f for f in (d.get("exact") or []) if isinstance(f, str) and (d.get("fits") or {}).get(f) is not None and any(f == s or f.startswith(s + " ") for s in ss)]
    socks = sorted({s.get("type") for s in d.get("sockets") or [] if (s.get("props") or {}).get("kb_josh") or (s.get("props") or {}).get("kb_shape")})
    return fits, socks


def main(A):
    lib = opt(A, "--lib", LIB); go = "--yes" in A
    joints = json.load(open(os.path.join(REPO, "joints.json"), encoding="utf-8"))["joints"]
    parts, count = {}, {}
    import csv                                   # the page keys parts by _sources.csv's spelling (folder case can differ on disk)
    spell = {r["library path"].lower(): r["library path"] for r in csv.DictReader(open(os.path.join(lib, "_sources.csv"), encoding="utf-8-sig"))}
    for d0, dn, fs in os.walk(lib):
        dn[:] = sorted(x for x in dn if not x.startswith("_"))
        for f in sorted(fs):
            if not f.endswith(SC.SUFFIX): continue
            rel = os.path.relpath(os.path.join(d0, f), lib)[:-len(SC.SUFFIX)]
            if not os.path.exists(os.path.join(lib, rel + ".stl")): continue
            try: d = json.load(open(os.path.join(lib, rel + SC.SUFFIX), encoding="utf-8-sig"))
            except (OSError, ValueError): continue
            t = d.get("category") or ""; sock = (joints.get(t) or {}).get("socket")
            fits, socks = signed(d, sock)
            vs = {}
            for v in d.get("variants") or []:
                if isinstance(v, dict) and isinstance(v.get("sidecar"), dict):
                    vf, vso = signed(v["sidecar"], sock)
                    if vf or vso: vs["%s|%s" % (v.get("name"), v.get("side"))] = {"fits": vf, "sockets": vso}
            if not (fits or socks or vs): continue
            e = {"fits": fits, "sockets": socks}
            if vs: e["variants"] = vs
            k = rel.replace("/", "\\") + ".stl"; parts[spell.get(k.lower(), k)] = e; count[t] = count.get(t, 0) + 1
    print("signed off: %d parts" % len(parts)); [print("  %4d %s" % (v, k)) for k, v in sorted(count.items(), key=lambda kv: -kv[1])]
    if not go: print("(no --yes: nothing written)"); return
    p = os.path.join(lib, "_builder", "cut_only.json")
    if os.path.exists(p):
        B = os.path.join(lib, "_backups", "signed-off-%s" % time.strftime("%Y-%m-%d %H%M"), "before", "_builder"); os.makedirs(B, exist_ok=True)
        shutil.copyfile(p, os.path.join(B, "cut_only.json"))
    json.dump({"about": "the signed-off parts and the joints the new process wrote (tools/signed_off.py, notes 180); 'on': true shows only these on the Squad Builder",
               "on": True, "made": time.strftime("%Y-%m-%d %H:%M"), "parts": parts}, open(p, "w", encoding="utf-8"), indent=1)
    print("written", p, "- now run Prepare Squad Builder.bat")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main(sys.argv[1:])
