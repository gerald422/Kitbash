# 176 Pad R on every right arm by shape (Nov 28)

**Josh:** "the shape is what matters. not the cut. not the geometry". The shoulders have one consistent shape and are then posed. He cut two dome patches on Assault Arm 1 R-A (`~/Desktop/mar fil connectors/assault arm cuts.blend`).

**Method** (`kits/seat/cut_shape_place.py` for the Assault tests, then `kits/seat/pad_r_all.py` for every arm):
- **Shape only:** a cut is resampled evenly over its surface by area, so its own vertices and triangles never count. Cutter faces left in a boolean cut are dropped (faces not on the source arm). The fit is one way, cut to arm, so the arm beyond the cut and the cut's edge never count.
- **Two cuts per arm type** (each arm Josh set a shell on, plus 2B R with its written Pad R):
  - The **turn cut** is everything the shell covers, rim included. A wrong turn lands far worse (24-38% against 85-99% for the right one), so it says which way round.
  - The **shape cut** is the dome under the crown (the inner 60%). On 2B R it is Josh's own Assault cuts.
  - The turn cut is fitted from 48 starting turns, because posed arms turn the shoulder. The shape cut is then settled locally from there (it moves 2-6 degrees).
  - Judged by the share of the shape cut within 0.10 mm (0.05 was too tight across arms). The arm's kit's types are tried first, then its maker's if none lands 75%.
- **Why both:** Josh's dome cuts alone match the shape (85-99% at 0.10 mm), but a dome patch also fits turned round (82-86%). They flipped his 3B R shell (155 degrees).

**Bug found and fixed:** `[3] or miss` on a BVH nearest result counted a point exactly on the surface (distance 0.0) as a miss. `geom.near_d` is now used in `icp` and the seat tools, so earlier scores were too low.

**Results:**
- **Check:** each of Josh's 64 shells predicted from his other types landed a median 1.00 mm and 13 degrees off. 45 were within 2 mm and 20 degrees. 3 flipped: Techmarine Arm 4 R, Marta May 2026 Arm 2 and Bike Chaplain Arm 1 R (raised).
- **All right arms:** 380 placed, plus the 66 types. The shape cut lands a median 72%: 175 at 75% or more, 168 at 50-75%, 37 under 50% (most in Marta bionics, TN Mk4 / Mk6 / Mk10). A random render of 8 across the bands looked right.
- **Speed:** split over 12 Blenders (`--part K/N`).
- **Josh (Nov 28):** "happy enough with this for now", to revisit when marines are built at scale.

**Not written yet:** the result is `pad_r_all.json` (scratchpad); writing the arms' Pad R sockets waits on Josh. Left arms (Pad L) aren't done.
