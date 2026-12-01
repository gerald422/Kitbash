---
name: kitbash-seat-by-shape
description: Use when seating a Kitbash part onto its host or connector in Blender (pads on arms, legs on waist adapter 3, arms on the shoulder spacer, hands and arms on the wrist adapter, shin pads, forearm armour), when carrying one of Josh's placements across parts of the same shape, when moving a part's origin onto its connector, or when settling a part flat / flush on a connector. Holds the stage 4 pattern (Boolean slice, find by shape, origin on the connector, settle, check at the joint), the shape-only rule (never geometry, bounding box or delta), the turn sweep, the buckle turn and cuts from seats, with what worked and what failed.
---

# Seat a part on its host by shape

Developed Nov 23 2026 on the pauldron guide seats and the Marta / Turtle Ninja legs. It places a part the way Josh does
by hand, then checks it by eye. It is the "Claude seats as well as possible" step of the plan
(`docs/PLAN.md`): Josh fixes what it gets wrong.

## Josh's own method (what this copies)

1. Line the part's mating inside up with where it should sit on the host. Look at the host.
2. Bring the surfaces together, moving and turning until they sit right.
3. Check by eye, and turn it if it doesn't look right.

Pads don't sit flush. The inside top **rests** on the shoulder (0-0.6 mm), and the rim **stands clear** by about 1-2 mm.

## The first approach for any carry (Josh, Nov 30: "make sure this gets logged as the way to do it")

**Find the joint, then sweep the turn.** Whenever one of Josh's placements is carried onto other parts by a cut:
1. Fit the cut by ICP from many starts to find **where** the joint is and **which way its axis points**.
2. Then **turn the cut about the joint axis** (through the joint centre, in Josh's frame: for the wrist, the adapter's
   own z) **every 10°, all the way round**. Settle each turn with a short ICP (turn cut, then shape cut, 1 mm reach)
   and score it by the share of the shape cut within 0.10 mm.
3. Keep the best. Measure doubt against the best turn **more than 60° away**: a sharp peak still scores about 80%
   20-30° off.

Never trust ICP to find the turn from a few starts. A round joint (wrist, waist, socket) barely pulls the fit round,
so a start 120° from the answer stays there. On the wrist adapter (notes 185), the 3-start fit missed the turn on half
of the arms whose wrists are the same sculpt: Arm 2 Sh R scored 55% where 150° round it fits 100%. With the sweep,
25 → 42 of 50 arms fit 75% or more, and same-sculpt wrists fit 94-100%. Code: `kits/seat/wrist_carry.py`
(`turn_sweep`, `place`). What still scores low after the sweep really is a different sculpt: Josh places one of that
family and it carries to the rest.
4. **A plain round joint (the shape can't choose): the arm-pose rule.** When another turn more than 60° away fits
   within 3 points of the best, the shape can't set the turn (Marta, Springles and Turtle Ninja wrists: plain round
   holes). Of the turns that fit as well, keep the one at the example's angle to the elbow bend: the line from the
   joint to the shoulder, seen down the joint axis (`wrist_carry.elbow_angle`, `--pose`). Josh checked 30 by eye on
   Nov 30: "They do look right". It says little on a near-straight forearm (bend under about 0.2), so label those.
   Never use it where the shape does choose.
5. **Josh's own cut, and where to start it** (Nov 30, hands: he was right that the BBoosty wrists are the same).
   A cut he makes with a Boolean is a closed piece: keep only its points that lie on the part's own surface (the caps
   are on no part and capped every score near 75%). Don't trust an old fit's point as the only start (a hand's was
   8 mm off its stub): start the cut's centre all over the part's surface within 12 mm (`wrist_carry.start_grid`,
   `fit_light(..., centres)`). Anchor his cut on one of his placed parts first (`kits/seat/hand_cut_carry.py`).
   BBoosty hands: median 48% -> 95%. Before blaming the sculpt, test the cut on the part it was cut from: it must
   land near 100%.

## The stage 4 pattern: slice, find by shape, origin on the connector, settle (Josh, Nov 28 - Dec 1)

This is how every hung part is placed now: pauldrons (notes 174), hands on the wrist adapter (notes 189), Power Arms
on the shoulder spacer (notes 193). Shin pads, forearm armour, torsos and other hung parts follow it. Do the steps
in this order.

1. **Slice the mating surface with a Boolean.** Blender Boolean INTERSECT (Exact) of the part with a small cutter
   shaped like the connector: the adapter's own outline as a prism for wrists (z -0.95..0.75), a cylinder about the
   spacer axis for shoulders (r 6.5, x -0.6..3.0), the inner surface for pauldrons (faces looking at the dome's
   centre and seeing it). Keep only the part's own faces (drop the cutter's caps). A **small** slice: it only has
   to find the mating face and the turn. Never pick whole triangles by where their centre sits (ragged: it catches
   hafts, pommels and sculpt). Josh: "do it as a boolean please so that its a clean shape".
2. **Find it by shape** against Josh's placed examples: the same-sculpt pool first (every written part of that maker
   is an example; slices cached), then the sweep below (find the joint, turn every 10°, the arm-pose rule only where
   the shape can't choose). Near-round insides can't give their own spin: take the spin from Josh's seats.
3. **Origin on the connector, before any turn.** Once the joint is found, put the part's origin on the connector
   frame (wrist: on the found wrist, Z up its axis; pauldron: the shell's crown = Arm 2B R's Pad R frame), so a turn
   is one Z rotation and every part of a kind shares one point and roll. Josh: "if you have found the wrist change
   the origin before changing the rotation". Store the mesh as K · own (`kb_K`) so the writer reads it back
   exactly; in the library, move the STL origin with `kb.origin` (`scaled=True` for parts with a `scale`).
4. **Settle on the connector, keeping the turn.** Josh's ask: "I want them to be settled flat".
   - Wrist: the end face (downward faces near the axis, the flat patch only, within 12°) tilted flat about its own
     centre, repeated until it holds (`settle_flat`).
   - Shoulder: the shoulder flat made flush with the spacer's arm seat (tilt about its centre) and slid to the
     maker's depth (median of his written arms: Marta 0.32-0.37 mm, TN 0.29-0.38, BBoosty / CyberBrush ~0.2,
     Mar Fil 0.0-0.2, Springles ~0.52).
   - The settle only tilts and slides. It **never chooses the turn**: as a cost for finding the turn, "flush" was
     13-50° off (What failed, below).
   - When writing Josh's fixes, keep his turn and settle on write (`write_wrist_batches.py --settle-flat`).
5. **Check at the joint,** not at the part's origin: centre (mm), tilt (°) and turn (°) separately (`wrist_err`).
   Say the pass / fail numbers before the run and get Josh's OK (shoulders: centre <= 0.5 mm, axis <= 5°).
   Final phase: everything may drop 1 mm together; don't chase it per part.

## Shape only, never geometry (has slipped back several times)

Parts of the same kind differ in their geometry (sculpt, chains, trim, triangle counts, file origin and turn), so
**only the mating surface's shape is matched**. Never:
- triangle counts, whole-mesh comparison, "what touches", sculpt detail;
- the bounding box or its centre (it moves with chains and trim);
- a delta: Josh's move added on top of another part's start pose (each maker's STL has its own origin and turn,
  so the same move lands differently on every file; Nov 26);
- the file's own turn for a round joint (Marta and Turtle Ninja arms were all turned wrong this way).

## What works

1. **Same-shape transfer (best, use first).**
   - Fit the host surface under one of Josh's placed parts onto another host with ICP on the outline: what the part
     sees from inside.
   - Same sculpt means median 0.03 mm or less, p90 0.2 mm or less. Then carry his pose across exactly.
   - Similar but not the same (about 0.1 mm) carries 6-23° off, so don't. The method's job is to find **which** of
     Josh's placements shares the shape. A new shape needs Josh once per shape family.
2. **Pads, carried by the shoulder joint.**
   - Keep Josh's pad at its angle to the joint axis. Sweep only the turn about the joint, then rest-fit a small move.
   - Reproduced his Intercessor pad to 2-7° (every other try was 13-50° off).
   - Josh's pads sit the same on the **torso** whatever the arm (68-73° from the joint axis), so the torso constrains
     pads too.
   - Raised arms (the Chaplains) fail: they are by-eye jobs.
3. **Legs on waist adapter 3.**
   - Start from Josh's known seat: the Marta May 2026 Legs 1 on adapter 3 under Torso 2.
   - Map each legs' waist-top flat (the biggest up-facing flat near the top) onto that seat's flat.
   - Sweep the turn ±45° with ICP of the waist block onto the known one.
   - Sit it flush on the adapter's underside.
   - Rest step (slide, turn, lift; the smallest move) until the adapter overlaps no more than in Josh's seat
     (0.11-0.13 mm).
   - The control row gave back his seat to 0.01 mm and 0.6°.
4. **The turn of round joints comes from the buckle, not the shape.**
   - A round waist (Turtle Ninja) or a disc can't fix the turn: it was 45-97° off.
   - Belt mirror symmetry gives the axis but not front from back.
   - **Buckle template:** the belt-front outer skin of one legs whose front is confirmed, matched all round a new legs
     about the adapter axis (through the adapter's **underside centre**). Two templates agree within 3°.
   - One template per buckle style. The Turtle Ninja Mk6 round slotted buckle needs its own.
   - Leave out the Primus Medicae (Apothecary) legs.
5. **Cuts taken from seats.**
   - A cut is a copy of the part's own faces in the matched region, parented to the part with identity local, plus
     `kb_` props.
   - Arm pad spot: the first ray hits from the guide's dome centre (4.04 mm under its crown) within 75° of the guide
     axis, plus one ring. The guide's pose on the arm is kept as `kb_adapter_in_arm`.
   - Legs: the waist block under the waist-top flat (h −5 to +0.6 mm, r < 9 mm).

## What failed (don't repeat)

- ICP on the adapter cap: it locks on the dome tip.
- A world-axis roll rule: it matches the shoulder's bounding box, not the pad.
- A sphere fit of the shoulder plate: it locks on the bicep.
- Pad-inside ICP with a no-penetration lift: Mar Fil pads sink into the arm by design.
- "Flush" and even-gap costs used to find the turn: 13-50° off. (Settling flush after the turn is found is right:
  the stage 4 pattern, step 4.)
- Whole-triangle picks as a cut (ragged; use a Boolean slice) and the bounding box / delta carry (Nov 26).
- A shape-only coarse search: it picks the bicep.
- The "biggest joint flat" as a turn landmark: it isn't stable across arms of the same shoulder (69-97°).
- "Sticks out most" as the front of the legs: it picked the back on 7 of 21.
- ICP from a few start turns (3, 120° apart) on a round joint: it keeps whichever start it began from, so the turn
  is luck (wrist adapter, Nov 30). Sweep the turn instead (above).

## Checks (always, before reporting)

- **By eye**, from the part's own axes: outside face, front edge, under the rim. Show candidates side by side.
  - Legs: a close front render of the belt only, about 13 mm wide (at 50 mm a 12° turn is invisible), with a
    centre line.
  - Fit scores don't separate turns about a flat, so the check must be visual.
- **Numbers on every part:** right side, part-in-host overlap, pad fit.
- **A left arm in a right slot** shows as the elbow bending backwards. Mirror it front to back through the shoulder.

## Working rules

- Josh allows working in his open Blender file over MCP. Long MCP calls time out (more than about 60 s), so run heavy
  fits headless on a saved copy and apply the result live.
- Before changing a pose, keep the old one on the object as a `kb_before_<step>` prop. Back up Josh's files before
  changing them.
- A file's facing:
  - Mar Fil, Turtle Ninja and Marta: out +X, front +Y.
  - Springles `arms.blend` is turned 90°: out +Y, front −X.
  - Some raw Mar Fil arm files are in no marine frame (Intercessor Arm 5 R): start from all six sides.
- Searches match the shape of Josh's mating surfaces only, never whole meshes (`CLAUDE.md`).

## Scripts (`kits/seat/`, run inside Blender)

Moved into the repo in stage 0 (Nov 24): the same code as the Nov 23 scripts, with objects and paths as arguments.
The old copies stay in `~\Desktop\mar fil connectors\_method scripts (2026-11-23)\` as history (one-off probes too).

| Module | What it does | From |
|---|---|---|
| `geom.py` | shared geometry: world vertices, BVH, probe, ICP, flats, sphere fit, the pad inside, angles | `seat_shape2`, `flats`, `legs_core` |
| `pads.py` | the guide on an arm: `outline_seat` (outline ICP), `rest_cost` / `nudge_rest` / `profile`, `joint_seat` and `joint_seat_held` (pads carried by the joint), `swing_fit` | `seat_live6`, `seat_rest`, `profile`, `swing`, `joint_seat`, `joint_run2` |
| `legs.py` | legs on adapter 3: `Known` (Josh's seat), `seat`, `rest`, `clash` | `legs_seat`, `legs_rest`, `legs_check2` |
| `buckle.py` | the buckle template (`template`, `find_buckle`), belt symmetry, `turn_legs` | `tmpl_core`, `tn_tmpl`, `belt_sym`, `buckle_core`, `buckle_apply` |
| `cuts.py` | cuts taken from seats: `pad_spot_cut`, `legs_waist_cut` | `cut_take`, `cut_take_arms` |
| `mirror.py` | `twist_check` / `twist` (a left arm in a right slot), `mirror_live` (the left side shown live) | `cloth_flip` |
| `render.py` | check renders from a part's own axes: `pad_views`, `belt_views`, `shoot` | `render_cmp`, `render_belt`, `buckle_apply` |
| `batch.py` | **batch files**: `build` a batch from a spec (`kits/seat/batches/*.json`), `read` what Josh changed, `compare` two files (docstring) | new |

A seat method runs on a batch with `batch.py -- build SPEC --then SCRIPT.py`: the script gets `objs` (id -> object)
and moves the parts before their seats are recorded.
