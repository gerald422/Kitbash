# 193 Power Arms seated on the spacer by shoulder shape, settled flush (Dec 1)

**Josh:** "seat the 96 power arms on the shoulder"; on the plan and pass/fail: "can you use the settle again to seat
them on the arm arm spacer on the torso? aside from that sounds good"; then "to be frank id expect the shoulders here to
be identical to the rest of the arms from the creators".

**Scope:** 76 of the 96 Power Arms with no shoulder fit (Marta Tacticus 62, Turtle Ninja 8, BBoosty 6). Out by the
plan: Marta Terminator 14, Gravis 5, one Turtle Ninja "Rigging Required". None had an old shoulder fit, and their
files are in no shared frame (sibling arms' shoulders 2-30 mm apart), so a sibling's fit was no start.

**How his arms sit (survey of 98 written arms, `scratch arm_seat_survey`):** the arm's shoulder flat looks back at the
torso and sits past the spacer's arm seat by a depth fixed per maker (Marta 0.32-0.37 mm, his 0.32 mm shift; Turtle
Ninja 0.29-0.38; BBoosty and CyberBrush ~0.2; Mar Fil 0.0-0.2; Springles ~0.52), tilted 2-5 deg (the carried seats).

**`kits/seat/shoulder_carry.py`:**
- Slice: Blender Boolean INTERSECT (Exact) of each written arm, in the socket frame, with a cylinder about the spacer
  axis; only the arm's own faces, sampled by area. Same-sculpt mode (`--pool-run`, Josh's point): every written arm
  of the maker is an example (Marta 166, Turtle Ninja 164, BBoosty 38; slices cached), r 6.5, x -0.6..3.0.
- Candidate shoulder flats on the new arm (faces binned by normal and plane, touching groups of 8-60 mm2), each put on
  the spacer as the examples' flats sit; every example at 12 turns, best 12 refined with the turn every 10 deg.
- **The settle (Josh):** the flat made flush with the arm seat (tilt about its centre) and slid to the maker's depth
  (median of the examples); the turn kept.
- First try (8 random examples, r 4.5): spacer within 0.16-0.39 mm and 2.5 deg but turns 18-60 deg off; wider slices
  matched worse.
- **Val, same sculpt (5 Marta written arms from the other 165; pass = spacer centre <= 0.5 mm, axis <= 5 deg):**
  4 of 5 pass (0.01-0.32 mm, 2.4-4.8 deg; the ~2.4 deg is the settle against his carried tilt); turn within 15 deg on
  2 of 5 (others -22, -24); matches 0.014-0.06 mm median. Miss: Mithraism Arm 6 (matched a shoulder-like spot 13 mm
  away).
- **Run:** 66 of 76 seated. BBoosty Consul axe / glaive / hammer = the Consul Arm Empty R exactly (share 1.00,
  0.003 mm); most Marta 0.45-0.65 at 0.06-0.10 mm (no identical shoulder among his written arms by this slice);
  Turtle Ninja Mk6 claws 0.61-0.78. Not found (no flat patch): Marta Gurls 1H Handle 4, Medi Arm Thing, Aug 2025 Crow
  Mummy Claws R, Arm 6 / Arm 8 With Clow, TN Moritat Plasma / Volkite Pistol Arms L and R, TN Mk4 Lightning Claws.
  Settle odd on two: Apoth Arm With You Are Next Point L (14 deg), Techmarine V2 Arm 4 L (3.9 deg left).
- Seats: `kits/seat/batches/power_arms-seats-*-2026-12-01.json`.

**Batch files** (`make_arm_batch.py --seats`, new): `~\Desktop\mar fil connectors\batches\03 Stage 3 - Power Arms,
Marta (2026-12-01).blend` (57) and `... TN and BBoosty (2026-12-01).blend` (9): Torso 2, the spacer, the arm (left
sculpts as their mirror image), helmet / pack / legs; Josh sets the turns (and depth where needed); the write is
`batch.py write` as stage 3. Close renders: shoulders flush on the spacer; the Turtle Ninja Bent / Relaxed claws and
the Consul weapon arms are turned up and out.
