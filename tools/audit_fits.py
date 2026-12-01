"""Fit audit, read-only (Dec 1, Josh: "double check the fits ... made more consistent"). Nothing in the library changes.

    python tools/audit_fits.py [--lib LIB] [--cache FILE] [--out DIR]

For every part in the library it says how its own fit (the joint it hangs on) was made, and for hosts how their
sockets were made, using the marks the new process writes (tools/signed_off.py, notes 180):
  - a fit in the sidecar's `exact` list: the new process (batch.write, pads_origin.py, the reference hand fits) or
    Josh's own Fix the Part in the app; an identity fit = origin on the connector (pauldrons, notes 174);
  - a socket with props.kb_josh: Josh's placement; props.kb_shape: carried by shape (notes 176-178);
  - anything else: an older method (the fit's `notes` / the socket's `tiow_from` say which).
Each part type is put in its plan stage (docs/PLAN.md), so an old fit in a stage not reached yet is expected, and an
old fit in a stage marked done is the inconsistency to fix. Hidden (`_hidden.txt`) and out-of-scope parts are
counted apart.

Writes <out>/fit-audit.md (summary) and <out>/fit-audit.csv (one row per part). Reading D: is slow, so the sidecars
are cached in --cache (re-read with --fresh)."""
import os, sys, json, csv, re, time, collections

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIB = "D:/Kitbash Library"
SUFFIX = ".sockets.json"

# plan stage that owns each part type's own fit (docs/PLAN.md, "Order of stages")
STAGE = {}
for st, types in {
    3: ["Arms", "Power Arms", "Two-Handed Guns", "Two-Handed Melee", "Heavy Weapons"],
    5: ["Shoulder Pads", "Shoulder Shields", "Hands", "Pistols", "Melee", "Shields", "Forearm Armour", "Weapon Heads",
        "Two-Handed Held"],
    6: ["Heads", "Backpacks", "Jump Packs", "Backpack Toppers", "Servo Arms", "Chest Inserts", "Neck Guards", "Cloaks"],
    7: ["Legs", "Adapters"],
    8: ["Knee Pads"],
    9: ["Wings", "Wing Mounts", "Heavy Weapon Cables", "Cables", "Pack Fins"],
    10: ["Accessories", "Grenades", "Seals", "Trophies", "Loincloths", "Hip Plates", "Plate Accessories", "Buckles",
         "Tabards", "Chest Equipment", "Mechadendrites"],
    11: ["Bases"],
}.items():
    for t in types: STAGE[t] = st
# host sockets and the stage that owns them
SOCK_STAGE = {"Shoulder R": 2, "Shoulder L": 2, "Neck": 2, "Back": 2, "Waist": 2, "Flat Waist": 2, "Cloak": 2,
              "Cloak Plain": 2, "Pad R": 4, "Pad L": 4, "Hand R": 4, "Hand L": 4, "Forearm R": 4, "Forearm L": 4}
# stage state as docs/PLAN.md "Status" has it on Dec 1
STAGE_STATE = {2: "done", 3: "done", 4: "in progress", 5: "pauldrons done, hands in progress", 6: "not started",
               7: "not started", 8: "not started", 9: "not started", 10: "not started", 11: "not started"}
OUT_MAKER = ("Gravis", "Phobos", "Terminator", "Old Style Space Knight")
I16 = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
# what is finished, per docs/PLAN.md "Status" on Dec 1: stages 2-3, the pauldrons (stage 5) and cloaks (done in
# stage 2); for hosts the torso sockets and the arms' Pad R / Pad L (stage 4). Hand / Forearm and the rest of
# stage 5 are in progress.
DONE_TYPES = {"Arms", "Power Arms", "Two-Handed Guns", "Two-Handed Melee", "Heavy Weapons", "Shoulder Pads", "Cloaks"}
DONE_SOCKS = {"Shoulder R", "Shoulder L", "Neck", "Back", "Waist", "Cloak", "Cloak Plain", "Pad R", "Pad L"}


def out_of_scope(rel, maker, typ, d):
    """docs/PLAN.md "Makers": the plan's scope, as far as the sidecar can tell it."""
    if any(m in maker for m in OUT_MAKER) or "RIGGING REQUIRED" in rel.upper() or typ == "Hand-less Weapons": return "maker / folder"
    if typ == "Chests":
        if maker.startswith(("Marta", "CyberBrush", "BBoosty")): return "torsos out for this maker"
        if maker.startswith("Turtle Ninja") and not any((s.get("props") or {}).get("kb_josh") for s in d.get("sockets") or []):
            return "Turtle Ninja posed torso (only the straight ones, all written in stage 2)"
    if maker.startswith("Marta") and typ in ("Heads", "Backpacks"): return "Marta heads / backpacks out"
    if maker.startswith("Turtle Ninja") and typ == "Two-Handed Guns" and "Merged Bolter" in rel: return "TN Mk4 two-armed bolters (notes 167)"
    return ""


def opt(A, n, d=None): return A[A.index(n) + 1] if n in A else d


def load(lib, cache, fresh):
    if cache and os.path.exists(cache) and not fresh:
        return json.load(open(cache, encoding="utf-8"))
    side = {}
    t0 = time.time()
    for d0, dn, fs in os.walk(lib):
        dn[:] = sorted(x for x in dn if not x.startswith("_"))
        names = set(fs)
        for f in sorted(fs):
            if not f.endswith(SUFFIX): continue
            rel = os.path.relpath(os.path.join(d0, f), lib)[:-len(SUFFIX)].replace("/", "\\")
            try: d = json.load(open(os.path.join(d0, f), encoding="utf-8-sig"))
            except (OSError, ValueError) as e: d = {"_error": str(e)}
            d["_stl"] = (f[:-len(SUFFIX)] + ".stl") in names
            side[rel] = d
    print("read %d sidecars in %.0f s" % (len(side), time.time() - t0))
    if cache: json.dump(side, open(cache, "w", encoding="utf-8"))
    return side


def hidden_test(lib):
    paths, words, types = set(), [], set()
    try: lines = open(os.path.join(lib, "_hidden.txt"), encoding="utf-8-sig").read().splitlines()
    except OSError: lines = []
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("#"): continue
        if s.lower().startswith("word:"): words.append(s[5:].strip().lower())
        elif s.lower().startswith("type:"): types.add(s[5:].strip())
        else: paths.add(s.replace("/", "\\").lower())
    def hid(rel, typ):
        if (rel + ".stl").lower() in paths: return "path"
        if typ in types: return "type"
        name = os.path.basename(rel).lower()
        for w in words:
            if w in name: return "word: " + w
        return ""
    return hid


def is_identity(m, tol=1e-6):
    return isinstance(m, list) and len(m) == 16 and all(abs(a - b) <= tol for a, b in zip(m, I16))


def fit_status(d, socks):
    """How the part's own fit on its joint was made: new-origin / new / old / none."""
    fits = d.get("fits") or {}
    exact = set(x for x in (d.get("exact") or []) if isinstance(x, str))
    keys = [k for k in fits if fits.get(k) is not None and any(k == s or k.startswith(s + " ") for s in socks)]
    if not keys: return "none", "", ""
    new = [k for k in keys if k in exact]
    if new:
        k = new[0]
        return ("new-origin" if is_identity(fits[k]) else "new"), k, (d.get("notes") or {}).get(k, "")
    k = keys[0]
    return "old", k, (d.get("notes") or {}).get(k, "")


def sock_status(s):
    p = s.get("props") or {}
    if p.get("kb_josh"): return "josh"
    if p.get("kb_shape"): return "shape"
    if p.get("tiow_corrected"): return "app-fix"
    return "old"


def method_tag(text):
    """Short group name for an old method's note: the first clause, numbers and dates taken out."""
    t = re.sub(r"\(.*?\)", "", text or "").strip()
    t = re.split(r"[;:.]", t)[0]
    t = re.sub(r"[-\d.]+( ?(mm|deg|°))?", "#", t)
    return t.strip()[:70] or "(no note)"


def main(A):
    lib = opt(A, "--lib", LIB)
    out = opt(A, "--out", os.path.join(REPO, "docs", "audit"))
    cache = opt(A, "--cache")
    side = load(lib, cache, "--fresh" in A)
    joints = json.load(open(os.path.join(REPO, "joints.json"), encoding="utf-8"))
    J, nojoint = joints["joints"], set(joints.get("noJoint") or [])
    hid = hidden_test(lib)
    rows = []
    sock_rows = collections.Counter()           # (stage, socket type, status) -> n, in-scope visible hosts only
    sock_old_methods = collections.Counter()
    for rel, d in sorted(side.items()):
        if not d.get("_stl") or d.get("_error"): continue
        maker = rel.split("\\")[0]
        typ = d.get("category") or ""
        out_scope = out_of_scope(rel, maker, typ, d)
        h = hid(rel, typ)
        j = J.get(typ) or {}
        s = j.get("socket")
        socks = [x for x in (s if isinstance(s, list) else [s]) if isinstance(x, str)]
        if typ == "Cloaks": socks = ["Cloak", "Cloak Plain"]
        st, how, note = ("nojoint", "", "") if not socks else fit_status(d, socks)
        lefts = [v for v in d.get("variants") or [] if isinstance(v, dict) and isinstance(v.get("sidecar"), dict)]
        left_new = sum(1 for v in lefts if socks and fit_status(v["sidecar"], socks)[0].startswith("new"))
        ss = collections.Counter()
        for x in d.get("sockets") or []:
            t = x.get("type") or ""
            if t not in SOCK_STAGE: continue
            k = sock_status(x); ss["%s=%s" % (t, k)] += 1
            if not out_scope and not h:
                sock_rows[(SOCK_STAGE[t], t, k)] += 1
                if k == "old": sock_old_methods[(t, method_tag((x.get("props") or {}).get("tiow_from", "")))] += 1
        rows.append({"part": rel, "maker": maker, "type": typ, "stage": STAGE.get(typ, ""), "scope": ("out: " + out_scope) if out_scope else "in",
                     "done": "yes" if typ in DONE_TYPES else "",
                     "hidden": h, "fit": st, "fit key": how, "method": method_tag(note) if st == "old" else "",
                     "left copies": len(lefts), "left copies new": left_new,
                     "sockets": " ".join(sorted("%s%s" % (k, "" if n == 1 else "x%d" % n) for k, n in ss.items()))})
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "fit-audit.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    report(rows, sock_rows, sock_old_methods, out)


def report(rows, sock_rows, sock_old_methods, out):
    live = [r for r in rows if r["scope"] == "in" and not r["hidden"]]
    outs = collections.Counter(r["scope"][5:] for r in rows if r["scope"] != "in")
    L = ["# Fit audit (read-only)", "",
         "Made by `tools/audit_fits.py` on %s. Nothing in the library was changed. One row per part: `fit-audit.csv`." % time.strftime("%Y-%m-%d %H:%M"),
         "", "How each part's own fit was made: **new-origin** = origin on the connector (fit is identity), **new** = the "
         "new process or your own fix (`exact`), **old** = an older method, **none** = no fit yet.", "",
         "Parts: %d in the library; %d out of scope; %d hidden; **%d in scope and shown**." % (
             len(rows), sum(outs.values()), sum(r["scope"] == "in" and bool(r["hidden"]) for r in rows), len(live)), "",
         "Out of scope: " + "; ".join("%s %d" % kv for kv in outs.most_common()) + ".", ""]
    # by stage
    L += ["## Parts' own fits, by plan stage (in scope, shown)", "",
          "| Stage | Type | Done | Parts | new-origin | new | old | none |", "|---|---|---|---:|---:|---:|---:|---:|"]
    by = collections.defaultdict(collections.Counter)
    for r in live:
        if r["fit"] == "nojoint": continue
        by[(r["stage"] or 99, r["type"])][r["fit"]] += 1
    for (st, t), c in sorted(by.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        dn = t in DONE_TYPES
        L.append("| %s | %s | %s | %d | %d | %d | %s | %s |" % (st if st != 99 else "-", t, "done" if dn else STAGE_STATE.get(st, "outside the plan"), sum(c.values()),
                 c["new-origin"], c["new"], ("**%d**" % c["old"]) if c["old"] and dn else c["old"], ("**%d**" % c["none"]) if c["none"] and dn else c["none"]))
    L += ["", "Bold counts are in a finished type: those are the gaps. Old fits in types not reached yet are expected "
          "until their stage.", ""]
    # host sockets
    L += ["## Host sockets (torsos stage 2, arms stage 4), in scope, shown", "",
          "| Stage | Socket | Done | josh | shape | app-fix | old |", "|---|---|---|---:|---:|---:|---:|"]
    ss = collections.defaultdict(collections.Counter)
    for (st, t, k), n in sock_rows.items(): ss[(st, t)][k] += n
    for (st, t), c in sorted(ss.items()):
        dn = t in DONE_SOCKS
        L.append("| %d | %s | %s | %d | %d | %d | %s |" % (st, t, "done" if dn else "in progress", c["josh"], c["shape"], c["app-fix"],
                 ("**%d**" % c["old"]) if c["old"] and dn else c["old"]))
    L += ["", "Old sockets on finished socket types:", ""]
    for (t, m), n in sock_old_methods.most_common():
        if t in DONE_SOCKS: L.append("- %s: %s (%d)" % (t, m, n))
    # old / missing fits in finished types
    L += ["", "## Old fits in finished types", ""]
    bad = [r for r in live if r["fit"] == "old" and r["type"] in DONE_TYPES]
    for r in bad: L.append("- %s (%s): %s" % (r["part"], r["type"], r["method"]))
    L += ["", "## No fit in finished types, by maker and type", ""]
    c = collections.Counter((r["maker"], r["type"]) for r in live if r["fit"] == "none" and r["type"] in DONE_TYPES)
    for (m, t), n in sorted(c.items(), key=lambda kv: -kv[1]): L.append("- %s, %s: %d" % (m, t, n))
    L += ["", "## Methods behind old fits in types not finished (what each stage will replace)", ""]
    c = collections.Counter((r["stage"], r["method"]) for r in live if r["fit"] == "old" and r["type"] not in DONE_TYPES)
    for (st, m), n in sorted(c.items(), key=lambda kv: (str(kv[0][0]), -kv[1]))[:60]: L.append("- stage %s: %s (%d)" % (st, m, n))
    open(os.path.join(out, "fit-audit.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:12])); print("written", os.path.join(out, "fit-audit.md"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main(sys.argv[1:])
