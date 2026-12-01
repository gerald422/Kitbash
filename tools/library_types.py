"""The Squad Builder's Library section: a list of every part, and retagging parts filed under the wrong type
(Nov 29, Josh: "an additional section in the squad builder that works as the filing cabinet but allows for retagging
parts ... we have had heads and bike bodies mixed up, accessories being treated as pauldrons"; notes 179).

    python tools/library_types.py catalog [--lib LIB]            write <lib>/_builder/catalog.json (every part)
    python tools/library_types.py apply [--lib LIB] [--yes]      apply <lib>/_retype.txt (without --yes: the report)

The folders stay as they are (a part's path is its id everywhere). A part's type is its sidecar's `category`.
- catalog: every part with a sidecar (not `_` folders): path, name, type, maker (top folder), kit, its folder, and
  whether the page has a preview for it. The page's Library section reads it; the builder's own index (cut-only) is
  untouched.
- _retype.txt: what the page's Library section writes, one line per part: `<library path>.stl | <new type>`.
  Nothing changes until apply.
- apply: backs up first (`_backups/retype-<date>/before`). For each line:
  - sets the sidecar's `category` (library, and the repo's mirror when in step);
  - drops the fits that only made sense for the old type, i.e. any fit not on the new type's socket (joints.json; a
    type with no joint keeps none). Their `exact` / `notes` / `check` entries go with them;
  - refreshes the page index entry if the part is in it, and the catalog.
  Applied lines leave _retype.txt. It says which parts now need seating in their new type's stage and which are hidden."""
import os, sys, json, time, shutil, hashlib
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, REPO)
from kb import sidecar as SC

LIB = "D:/Kitbash Library"
HEAD = ["# Parts filed under the wrong type: the Squad Builder's Library section writes these. One line each:",
        "# <library path>.stl | <its real type>. Nothing changes until tools/library_types.py apply is run; take a",
        "# line out to forget it."]


def opt(A, n, d=None): return A[A.index(n) + 1] if n in A else d


def joints():
    j = json.load(open(os.path.join(REPO, "joints.json"), encoding="utf-8"))
    return j["joints"], list(j.get("noJoint") or [])


def all_types():
    jt, nj = joints(); return sorted(set(jt) | set(nj))


def keeps(fit, typ, jt):
    """does a fit belong to a part of this type (its socket, either side, or a span)"""
    j = jt.get(typ)
    if not j: return False
    s0 = j.get("socket"); socks = (list(s0) if isinstance(s0, list) else [s0]) + list(j.get("spans") or [])   # Bike Parts, Legs, Accessories ... take several
    return any(s and (fit == s or fit.startswith(s + " ")) for s in socks)


def walk(lib):
    for d, dn, fs in os.walk(lib):
        dn[:] = sorted(x for x in dn if not x.startswith("_"))
        for f in sorted(fs):
            if f.endswith(SC.SUFFIX):
                rel = os.path.relpath(os.path.join(d, f), lib)[:-len(SC.SUFFIX)]
                if os.path.exists(os.path.join(lib, rel + ".stl")): yield rel


def entry(lib, rel, d):
    path = rel.replace("/", "\\") + ".stl"; p = path.split("\\")
    pid = hashlib.sha1(path.lower().encode("utf-8")).hexdigest()[:12]
    e = {"id": pid, "path": path, "name": os.path.basename(rel), "type": d.get("category") or (p[-2] if len(p) > 1 else ""),
         "maker": p[0], "kit": p[1] if len(p) > 2 else "", "folder": "\\".join(p[:-1])}
    if os.path.exists(os.path.join(lib, "_builder", "previews", pid + ".bin")): e["prev"] = "previews/" + pid + ".bin"
    return e


def catalog(lib):
    out = []
    for rel in walk(lib):
        try: d = json.load(open(os.path.join(lib, rel + SC.SUFFIX), encoding="utf-8-sig"))
        except (OSError, ValueError): d = {}
        out.append(entry(lib, rel, d))
    data = {"about": "every part in the library for the Squad Builder's Library section (tools/library_types.py catalog)",
            "built": time.strftime("%Y-%m-%d %H:%M"), "types": all_types(), "parts": out}
    p = os.path.join(lib, "_builder", "catalog.json")
    open(p, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print("catalog: %d parts, %d types -> %s" % (len(out), len(set(e["type"] for e in out)), p))
    return data


def read_retype(lib):
    p = os.path.join(lib, "_retype.txt")
    if not os.path.exists(p): return [], []
    lines = open(p, encoding="utf-8-sig").read().splitlines(); todo = []
    for l in lines:
        t = l.strip()
        if not t or t.startswith("#") or "|" not in t: continue
        path, typ = [x.strip() for x in t.split("|", 1)]; todo.append((path, typ, l))
    return lines, todo


def apply(lib, go):
    from kb.index import Index
    jt, nj = joints(); types = set(jt) | set(nj)
    lines, todo = read_retype(lib)
    hidden = {l.strip().lower() for l in open(os.path.join(lib, "_hidden.txt"), encoding="utf-8-sig") if l.strip()} if os.path.exists(os.path.join(lib, "_hidden.txt")) else set()
    plan, bad = [], []
    for path, typ, raw in todo:
        rel = path[:-4].replace("\\", "/") if path.lower().endswith(".stl") else path.replace("\\", "/")
        scp = os.path.join(lib, rel + SC.SUFFIX)
        if typ not in types: bad.append("%s: %r is not a part type" % (path, typ)); continue
        if not os.path.exists(scp): bad.append("%s: no such part" % path); continue
        d, style = SC.load(scp); old = d.get("category")
        drop = [f for f in (d.get("fits") or {}) if not keeps(f, typ, jt)]
        plan.append((rel, path, typ, old, drop, d, style, raw))
    for rel, path, typ, old, drop, d, style, raw in plan:
        print("%-70s %s -> %s%s%s" % (os.path.basename(rel)[:70], old, typ, ("; fits dropped: " + ", ".join(drop)) if drop else "",
              "  (hidden in _hidden.txt)" if path.lower() in hidden else ""))
    for b in bad: print("LEFT:", b)
    if not go: print("(no --yes: nothing changed)"); return
    if not plan: print("nothing to apply"); return
    T = os.path.join(lib, "_backups", "retype-%s" % time.strftime("%Y-%m-%d %H%M"), "before")
    def backup(rel_file):
        src = os.path.join(lib, rel_file); dst = os.path.join(T, rel_file)
        if os.path.exists(src) and not os.path.exists(dst): os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
    for f in ("_retype.txt", "_builder/index.json", "_builder/catalog.json"): backup(f)
    ip = os.path.join(lib, "_builder", "index.json"); idx, note = None, ""
    try: idx = Index.load(ip)
    except (ValueError, OSError) as ex: note = "page index NOT refreshed (%s): run Prepare" % ex
    done = set()
    for rel, path, typ, old, drop, d, style, raw in plan:
        backup(rel + SC.SUFFIX)
        scp = os.path.join(lib, rel + SC.SUFFIX); repo_p = os.path.join(REPO, "library", rel + SC.SUFFIX)
        in_step = os.path.exists(repo_p) and open(repo_p, "rb").read() == open(scp, "rb").read()
        d["category"] = typ
        for f in drop:
            d["fits"].pop(f, None)
            for k in ("exact", "check"):
                if isinstance(d.get(k), list): d[k] = [x for x in d[k] if x != f]
            if isinstance(d.get("notes"), dict): d["notes"].pop(f, None)
        notes = d.setdefault("notes", {})
        if isinstance(notes, dict): notes["Retyped"] = "%s -> %s on %s (Squad Builder Library section)%s" % (old, typ, time.strftime("%Y-%m-%d"), ("; dropped " + ", ".join(drop)) if drop else "")
        data = SC.save(scp, d, style)
        if in_step: open(repo_p, "wb").write(data)
        e = idx.by_path.get(path) if idx else None
        if e is not None: idx.update_part(path, d); e["type"] = typ; e.pop("category", None)
        done.add(raw)
    if idx: open(ip, "wb").write(idx.dumps())
    keep = [l for l in lines if l not in done]
    open(os.path.join(lib, "_retype.txt"), "w", encoding="utf-8", newline="\r\n").write("\n".join(keep).rstrip("\n") + "\n")
    catalog(lib)
    print("retyped %d parts (backup %s). They need seating in their new type's stage before they snap." % (len(plan), T))
    if note: print(note)


if __name__ == "__main__":
    A = sys.argv[1:]; sys.stdout.reconfigure(encoding="utf-8"); lib = opt(A, "--lib", LIB)
    if not A or A[0] not in ("catalog", "apply"): print(__doc__); sys.exit(1)
    catalog(lib) if A[0] == "catalog" else apply(lib, "--yes" in A)
