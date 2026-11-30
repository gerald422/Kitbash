# 184 Hand R by the wrist adapter: the example seats written (Nov 30)

Josh, on the hands setup file (notes 182): "I belive everything is now placed correctly". He deleted the BBoosty
Consul Power Axe ("an arm with a weapon attached rather then a weapon or an arm"), so it is not written. He moved the
flat and master adapters 0.2 mm in -Y: "the origin was offset ... how i have placed it sets the world origin to the
center of the adaptor" (checked: the flat adapter's centre is 0.04 mm from the origin, top at z 0).

**Chain swords checked first.** His new Chain Sword 1-3 R seats (on 2B, which has 2A's wrist) were 92-98 deg round the
wrist axis from his Nov 25 exact fits on Arm 2A R (0.4-0.6 mm apart), all three the same way. Rendered on the marine
(Nov 25 vs new) he chose: "The new (orange) is right". So those three exact fits and 2A's Josh socket are replaced.

**Written** (`kits/seat/write_adapter_seats.py`, backup `_backups\adapter seats 2026-11-30 0023`), 19 sidecars:
- The adapter frame = the world frame turned to the Hand R socket axes (the axis-aligned frame nearest Arm 2B R's old
  Hand R socket, 5.4 deg from it: X -X, Y -Z (into the arm), Z -Y in the setup file).
- 7 arms, Hand R socket = where the adapter sits in the wrist: Arm 2B R, Arm 2A R (from the copy where it sat flush,
  before 2B), Marta Jul 2025 Arm 2 R and Arm 6 Bionic R, Springles Pattern C Duel Melee Arm 1 R, BBoosty Medusas
  Mortals Arm 1 R and Arm 1 Bionic R. Marked `kb_josh` and `kb_adapter`. Hand L = the X-mirror (2B: in its mirror
  variant; the others at top level, new).
- 12 hands, Hand R fit = the hand on the adapter, exact: Mar Fil Assault Chain Sword 1-3 R and Bolt Pistol R, Mar Fil
  Bladeguard Sword 1A Bionic, Marta Jan 2026 Chain Sword 1, Marta Jun 2026 Pistol 1, Marta Jul 2026 Bionic Hand Sword,
  Springles Carsoran Power Axe A V1, Springles Combat Knife V1 (its first fit), BBoosty Iron Father Bolt Pistol,
  BBoosty Medusas Chain Sword Bionic Hand. Chain Sword 1 R's mirror variant got the mirrored Hand L.
- Left as they were: the top-level Hand L fits of the Marta and BBoosty Iron Father hands (old frame; the left pass
  redoes them).
- Check from disk: every hand on 2B against his file 0.0000 mm 0.000 deg; every arm's seat against the adapter
  0.0000 mm. Render on Torso 2: Chain Sword 1 R on each of the 7 arms, and all 12 hands on 2B (yellow on grey).

**Until the carry:** other arms keep their old Hand R sockets and other hands their old fits, so an old arm with a
new hand (or the reverse) lands wrong. Next: carry these by wrist shape in batches (arms by fitting, hands by fitting
and adapter, `_wrist.txt`, notes 183), Josh checks each batch.
