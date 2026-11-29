"""Wrist tag guesses for the Library section (Nov 29, Josh: "the three wrist types or if it's bionic. If I can batch tag
them I'm fine to do that"; notes 183).

    python tools/wrist_tags.py [--lib LIB] [--yes]        (without --yes: the counts only)

Writes guesses into <lib>/_wrist.txt ("<path>.stl | <adapter> | <fitting> | <Bionic or -> | guess"), for hands (Melee, Pistols, Hands,
Shields) and arms (Arms), as the page shows them. Lines Josh set ("| Josh") are never changed; old guesses are redone.
- bionic: when the name says so. fitting, by maker: Mar Fil, Marta, Turtle Ninja -> "Flat wrist" (Josh: "Marta,
  TN and marfil all use a flat surface"), Springles, BBoosty, Redwarden -> their own. Other makers: left blank.
- adapter (hands only): "Pistol" for Pistols; the melee angles are left for the shape match against his seated hands.
Hidden parts (_hidden.txt: paths, "word:" and "type:" rules) are skipped. Backs the old file up first."""
import os, sys, json, re, time, shutil

LIB = "D:/Kitbash Library"
HANDS, ARMS = {"Melee", "Pistols", "Hands", "Shields"}, {"Arms"}
HEAD = ["# Wrist tags: the Squad Builder's Library section writes these (tools/wrist_tags.py adds guesses). One line each:",
        "# <library path>.stl | <adapter: Flat, Pointing, Relaxed, Pistol or -> | <fitting> | <Bionic or -> | <guess or Josh>"]
FLAT = ("Mar Fil", "Marta PunkGirl", "Turtle Ninja")
OWN = {"Springles": "Springles", "BBoosty": "BBoosty", "Redwarden": "Redwarden"}


def opt(A, n, d=None): return A[A.index(n) + 1] if n in A else d


def hidden(lib):
    paths, words, types = set(), [], set()
    try: lines = open(os.path.join(lib, "_hidden.txt"), encoding="utf-8-sig").read().splitlines()
    except OSError: lines = []
    for l in lines:
        t = l.strip()
        if not t or t.startswith("#"): continue
        if t.lower().startswith("word:"): words.append(t[5:].strip().lower())
        elif t.lower().startswith("type:"): types.add(t[5:].strip())
        else: paths.add(t.lower())
    return lambda p: p["path"].lower() in paths or p["type"] in types or any(w in p["name"].lower() for w in words)


def read(lib):
    out = {}
    try: lines = open(os.path.join(lib, "_wrist.txt"), encoding="utf-8-sig").read().splitlines()
    except OSError: return out
    for l in lines:
        t = l.strip()
        if not t or t.startswith("#"): continue
        f = [x.strip() for x in t.split("|")]
        if len(f) >= 5: out[f[0].lower()] = f[:5]
    return out


def guess(p):
    mk = p["path"].split("\\")[0]
    fit = next((v for k, v in OWN.items() if mk.startswith(k)), None) or ("Flat wrist" if mk.startswith(FLAT) else "")
    grip = "Pistol" if p["type"] == "Pistols" else ""
    return grip if p["type"] in HANDS else "", fit, "Bionic" if re.search(r"bionic", p["name"], re.I) else "-"


def main(A):
    lib = opt(A, "--lib", LIB); go = "--yes" in A
    cat = json.load(open(os.path.join(lib, "_builder", "catalog.json"), encoding="utf-8"))["parts"]
    hid = hidden(lib); old = read(lib); new = {k: v for k, v in old.items() if v[4] == "Josh"}
    n, kinds = 0, {}
    for p in cat:
        if p["type"] not in HANDS | ARMS or hid(p): continue
        k = p["path"].lower()
        if k in new: continue
        grip, fit, bio = guess(p)
        if not (grip or fit or bio != "-"): continue
        new[k] = [p["path"], grip or "-", fit or "-", bio, "guess"]; n += 1
        kk = (p["type"], grip or "-", (fit or "-") + (" + Bionic" if bio != "-" else "")); kinds[kk] = kinds.get(kk, 0) + 1
    print("guesses: %d (Josh's kept: %d)" % (n, sum(1 for v in old.values() if v[4] == "Josh")))
    for (t, g, f), c in sorted(kinds.items(), key=lambda kv: (kv[0][0], -kv[1])): print("  %4d %-8s adapter %-7s fitting %s" % (c, t, g, f))
    if not go: print("(no --yes: nothing written)"); return
    p = os.path.join(lib, "_wrist.txt")
    if os.path.exists(p):
        B = os.path.join(lib, "_backups", "wrist-%s" % time.strftime("%Y-%m-%d %H%M")); os.makedirs(B, exist_ok=True); shutil.copyfile(p, os.path.join(B, "_wrist.txt"))
    body = HEAD + [" | ".join(new[k]) for k in sorted(new)]
    open(p, "w", encoding="utf-8", newline="").write("\r\n".join(body) + "\r\n"); print("written", p)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main(sys.argv[1:])
