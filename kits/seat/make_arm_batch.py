"""Stage 3 (arms on the spacer: depth and turn): one batch of right arms, each on the spacer on Torso 2 (notes 137).

    BL kits/seat/make_arm_batch.py -- SPEC_OUT.json BATCH_OUT.blend NAME ARM_REL [ARM_REL ...] [--left]
  --left: the arms are left-only sculpts (a Shoulder L fit, no right one; notes 147). Each is shown as its mirror image
  on the right spacer, so Josh fixes it like every right arm; the original sculpt shows live on the left. It starts at
  the mirror of its old left seat, and the write gives the arm its own Shoulder L fit (that left image). TIOW makes
  the right version itself by mirroring (mirror_for_side), so nothing more is written.
  --shift X,Y,Z: a repeated move of Josh's, in Torso 2's own axes (mm), put on every arm's start and shown in its note
  (Nov 25: his Marta arm change, 0.32 mm outward, notes 150-152)
  --two: two-armed weapons (docs/PLAN.md stage 3, Nov 25): both arms and the weapon in one piece, seated by its right
  shoulder on the spacer. No live mirror of the part (it would sit on the weapon's own left arm; the left spacer shows
  where that shoulder should land), and the head is faint. The write is the same: its Shoulder R fit; TIOW mirrors it
  for the left-handed version.
  --seats SEATS.json: arms with no old fit (Dec 1, the Power Arms), each starting where kits/seat/shoulder_carry.py --run
  seated it: its row's F (own -> the spacer's arm seat, as a right arm; side "L" = a left sculpt shown as its mirror
  image, written as Shoulder L). The ARM_REL list is then ignored and not_arms.txt doesn't apply.
  BL = blender --background --factory-startup --python

Each column is Torso 2 (locked, as written), the spacer on its Shoulder R socket (locked; the left side its mirror),
Helmet 1, Back Pack 1 and Legs 1A on their fits, and the arm on the spacer: the part Josh moves (depth and turn). Its
mirror shows live on the left. The write is the arm's Shoulder R fit (half "fit", Torso 2's socket is known-good) and
its mirrored fit in the L variant where the arm has one.

Where an arm starts: its old Shoulder R fit (from before the spacer) on Torso 2's old socket, carried by the change
Josh made to Arm 2B R in stage 1 (old pose -> his pose on the spacer, both in Torso 2's own coordinates). Arms of the
same kit and shoulder sculpt sat the same way before the spacer, so the same change is the best start; Josh fixes
the depth and the turn. The first column is Torso 2 with Arm 2B R, guide and pad as written, all locked: the target.

The pads are not shown on the arms being fixed: each arm's Pad R socket is still the old frame until stage 4."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (REPO, HERE, os.path.join(REPO, "kits", "connectors")): sys.path.insert(0, p)
import geom as G, batch as B, make_torso_batch as MT

STAGE1 = os.path.join(MT.LIB, "_backups", "batch write 2026-11-24 1723", "before", "lib")     # before the spacer (notes 122)


def old(rel, key, typ):
    d = json.load(open(os.path.join(STAGE1, rel + ".sockets.json"), encoding="utf-8-sig"))
    return G.M4(d["fits"][typ]) if key == "fit" else G.M4(next(s["matrix"] for s in d["sockets"] if s["type"] == typ))


def main(A):
    left = "--left" in A; two = "--two" in A; A = [a for a in A if a not in ("--left", "--two")]
    T = np.eye(4)
    if "--shift" in A:
        k = A.index("--shift"); T[:3, 3] = [float(x) for x in A[k + 1].split(",")]; A = A[:k] + A[k + 2:]
    seats = None
    if "--seats" in A:
        k = A.index("--seats"); seats = {r["rel"]: r for r in json.load(open(A[k + 1], encoding="utf-8")) if r.get("F")}; A = A[:k] + A[k + 2:]
    spec_out, blend_out, name, arms = A[0], A[1], A[2], A[3:]
    if seats is not None: arms = list(seats)
    S_old_L = old(MT.T2, "socket", "Shoulder L")
    S2 = MT.sockets(MT.T2); S_old = old(MT.T2, "socket", "Shoulder R")
    now_2b = S2["Shoulder R"] @ G.M4(B.sidecar(MT.LIB, MT.ARM)["fits"]["Shoulder R"])
    delta = now_2b @ np.linalg.inv(S_old @ old(MT.ARM, "fit", "Shoulder R"))          # Josh's stage 1 change to Arm 2B R
    log = ["Josh's Arm 2B R change in stage 1: %.2f mm %.1f deg (Torso 2 own coordinates)" % tuple(G.off(delta, np.eye(4)))]
    objs = [{"id": "ref", "role": "host", "name": "REFERENCE Torso 2 (locked)", "rel": MT.T2, "pose": {"place": True}, "at": [0, 0, 0]}]
    objs += MT.column("ref", "REF ", None, locked=True)
    checks = lambda tid, pre: [{"id": "%s_%s" % (tid, pid), "role": "check", "name": pre + ref_obj.split(" - ")[-1], "rel": prel,
                                "parent": tid, "on": sock, "pose": {"fit": sock}} for sock, pid, ref_obj, prel, c, joint in MT.PIECES]
    objs += checks("ref", "REF ")
    skip = {l.split(" | ")[0].strip() for l in open(os.path.join(HERE, "not_arms.txt"), encoding="utf-8")
            if l.strip() and not l.startswith("#")}       # Josh: not arms, for the weapons stage (notes 151)
    if two or seats is not None: skip = set()                            # two-armed: not_arms.txt holds exactly these (notes 167)
    for r in [r for r in arms if r in skip]: log.append("%-34s left out: not an arm (not_arms.txt), for the weapons stage" % os.path.basename(r))
    arms = [r for r in arms if r not in skip]
    for k, rel in enumerate(arms, 1):
        tid = "a%d" % k; short = os.path.basename(rel).replace("MarFil ", ""); sc = B.sidecar(MT.LIB, rel)
        if seats is not None: left = seats[rel]["side"] == "L"
        at = np.eye(4); at[:3, 3] = [MT.GAP * (k % MT.PER_ROW), 0, -MT.ROW_GAP * (k // MT.PER_ROW)]
        F_old = (sc.get("fits") or {}).get("Shoulder L" if left else "Shoulder R") if seats is None else seats[rel]["F"]
        wrong = left and F_old is None and "Shoulder R" in (sc.get("fits") or {})   # a left sculpt filed with a right fit
        if wrong: F_old = sc["fits"]["Shoulder R"]                                     # (Josh, Nov 25: TN Mk10 fists; notes 154)
        if F_old is None: log.append("%-34s left out: no old %s fit to start from" % (short, "Shoulder L" if left else "Shoulder R")); continue
        if seats is not None: was = None
        elif wrong: was = S_old @ G.M4(F_old)      # its mirror image at the seat its wrong right fit gave the sculpt
        else: was = (B.MX @ S_old_L @ G.M4(F_old) @ B.MX) if left else S_old @ G.M4(F_old)   # left: the mirror of its old left seat
        if seats is not None:                      # found by shape and settled on the spacer (shoulder_carry.py)
            start = T @ S2["Shoulder R"] @ G.M4(F_old); r_ = seats[rel]
            log.append("%-34s by shape (%s), slice share %.2f, settled %.1f deg%s" % (short, os.path.basename(r_.get("example", "")), r_["share"], r_.get("settle_deg") or 0, ", as its mirror image" if left else ""))
        else:
            start = T @ delta @ was                    # T: Josh's repeated move (--shift), in Torso 2's own axes
            log.append("%-34s starts %.2f mm %.1f deg from its old seat%s" % (short, *G.off(start, was),
                       "; mirrored in %s" % B._mirror_variant(sc)["name"] if B._mirror_variant(sc) else ""))
        objs += [{"id": tid, "role": "host", "name": "Torso 2 for " + short, "rel": MT.T2, "pose": {"place": True}, "at": list(at[:3, 3])},
                 {"id": tid + "_spacer", "role": "check", "name": short + " Spacer", "connector": {"kind": "spacer", "from": "arms", "obj": "Springles Spacer"},
                  "parent": tid, "on": "Shoulder R", "mirror": True, "pose": {"at_pivot": True, "shift_from": [MT.T2, "Shoulder R"]}},
                 {"id": tid + "_arm", "role": "part", "name": short + (" (mirrored, as a right arm)" if left else ""), "rel": rel, "parent": tid + "_spacer", "on": "arm seat", "mirror": True,
                  "joint": "Arm on the spacer", "pose": {"matrix": G.flat16(at @ start)},
                  "note": "starts at its old seat moved the way you moved Arm 2B R onto the spacer; set its depth on the spacer and its turn",
                  "write": {"host": tid, "socket": "Shoulder R", "mirror": "Shoulder L", "half": "fit"}}]
        if left:
            objs[-1]["mirror_mesh"] = True; objs[-1]["write"] = {"host": tid, "socket": "Shoulder R", "left": "Shoulder L", "half": "fit"}
            if wrong: objs[-1]["write"]["drop"] = "Shoulder R"; log.append("%-34s a left sculpt with a right fit: starts at that seat, mirrored; the right fit is dropped on the write" % short)
            objs[-1]["note"] = "the left sculpt's mirror image, at the mirror of its old left seat; set its depth on the spacer and its turn (the sculpt itself shows on the left)"
        if left and wrong: objs[-1]["note"] = "a left sculpt that was filed with a right fit: its mirror image, at that old seat; set its depth and turn"
        if seats is not None:
            objs[-1]["note"] = ("found by the shape of its shoulder and settled flat on the spacer at the maker's depth; set its turn (and depth if needed)"
                                + (" - a left sculpt shown as its mirror image (the sculpt shows on the left)" if left else ""))
        if T[:3, 3].any(): objs[-1]["note"] += "; your repeated move (%.2f, %.2f, %.2f mm) is already on it" % tuple(T[:3, 3])
        if two:
            objs[-1]["mirror"] = False
            objs[-1]["note"] = objs[-1]["note"].replace("set its depth on the spacer and its turn", "set its depth on the spacer and its turn so both arms meet the shoulders (the left spacer shows where the left one lands)")
        objs += checks(tid, short + " ")
        if two:
            for o in objs[-len(MT.PIECES):]:
                if o["id"].endswith("_head"): o["role"] = "neighbour"
    spec = {"name": name, "stage": "3 (arms on the spacer)", "out": blend_out, "sources": MT.SRC,
            "about": "Each column: move the arm on the spacer (its depth into the spacer and its turn) so it sits right on Torso 2. Its mirror shows on the left. Each placement is that arm's fit. The left column is Torso 2 with Arm 2B R as written, locked.",
            "objects": objs}
    json.dump(spec, open(spec_out, "w", encoding="utf-8"), indent=1)
    print("\n".join(log)); print("SPEC", spec_out, flush=True)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    try: main(A)
    except BaseException: import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
    finally: sys.stdout.flush(); os._exit(0)
