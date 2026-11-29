# 182 The hands setup file (Nov 29)

**Josh:** "Yes go ahead". This is the wrist adapter plan agreed on Nov 22: about 9 hand fits on the adapter, and 4-5 adapter seats on the wrists.

`kits/seat/make_hand_setup.py` writes `~\Desktop\mar fil connectors\Hands on the wrist adapter - setup (2026-11-29).blend`. It is a copy of his `Wrist adapters (2026-11-22).blend`, and that file itself is unchanged.

**What the copy keeps:** his four adapters (flat, pointing, relaxed, pistol) and the Turtle Ninja hands and arm, exactly as he placed them.

**What it adds:** two rows of raw library parts. Each part's mesh is its STL in its own coordinates, at sidecar scale; the object is only moved, so its middle sits on its spot. A seat he makes therefore reads straight back as own -> adapter. Each object also stores `kb_part` and `kb_kind`.

**Row 1, "Hands to seat on the adapter" (y -60):**
1. Mar Fil Assault Chain Sword 1 R
2. Mar Fil Assault Chain Sword 2 R
3. Mar Fil Assault Chain Sword 3 R
4. Mar Fil Bolt Pistol R
5. Mar Fil Bladeguard Sword 1A Bionic
6. Marta Jan 2026 Chain Sword 1
7. Marta Jun 2026 Pistol 1
8. Marta Jul 2026 Bionic Hand Sword
9. Springles Carsoran Power Axe A V1
10. Springles Combat Knife V1
11. BBoosty Consul Power Axe
12. BBoosty Iron Father Bolt Pistol
13. BBoosty Medusas Chain Sword Bionic Hand

**Row 2, "Arms to take the adapter" (y +60):** each arm has a flat adapter copy beside it.
1. Mar Fil Assault Arm 2A R
2. Marta Jul 2025 Arm 2 R
3. Marta Jul 2025 Arm 6 Bionic R
4. Springles Pattern C Duel Melee Arm 1 R
5. BBoosty Medusas Arm 1 R
6. BBoosty Medusas Arm 1 Bionic R

Redwarden has no arms or hands in the library (pads, heads and a chest only), so it has none here.

**Next:**
- Josh seats the hands on the adapter variant each one belongs to, and an adapter on each wrist.
- Then the rest are carried by the shape of the wrist's mating surface (skill `kitbash-seat-by-shape`) in batches.

## On the adapter (later Nov 29)

**Josh:** "They should go fully on" (the adapter's frame, rotation included). "Try to find the wrist but mostly this is setting the file up so I can move them onto the correct position if needed."

The file was rebuilt the same day, before he had opened it. Every example now sits on the flat adapter by a best guess, each in its own collection under:
- "Hands on the adapter (check and move)"
- "Arms on the adapter (check and move)"

Only the first hand and the first arm are shown; the rest have their eyes off. Each object carries `kb_guess`.

**Hands:** the round flat wrist face (`wrist_flat_test.py`) has its centre on the adapter's origin and its normal down. The hand is turned to the mean turn of his Turtle Ninja hands.
- Right: the Mar Fil chain swords 1-3, the bolt pistol, the Marta bionic hand and the BBoosty pistol.
- Wrong end, the pommel: the Marta chain sword, the Springles axe and the BBoosty axe.
- Not found: the Springles knife, left standing above the adapter.

**Arms:** each arm's old Hand R socket marks the wrist (centre, with Y into the arm). It is put on the adapter's underside, facing +Z, and the arm is turned the way his Turtle Ninja arm sits. All six land within 1.2 mm.

**Bug found:** `o.matrix_world = [list(r) for r in M]` with numpy rows went in transposed. It is now `Matrix(M.tolist())`. Nothing else in the repo assigns a matrix that way.

## Stood up, plus a torso (Nov 29 evening)

Josh straightened his TN Chainsword Neutral blade-up on the adapter as the example: "essentially the longest part should be pointing up", "mine isnt perfectly straight but it should be", "dont worry about the wrist for now". He also asked for a torso "as it helps to judge it relatively".

`kits/seat/hand_setup_upright.py` edits his saved file in place (his 21:10 save kept as "... (Josh 21-10, before upright).blend"):
- **Hands:** the area-weighted long axis exactly +Z, the bulky end (the hand) down, the head up for axes / hammers / maces / mauls. The bottom goes on the origin. The wrist is not used. Pistols lean, because an L shape's long axis is its diagonal.
- **Torso:** Mar Fil Torso 2 from the Mar Fil reference, carried by Arm 2A R, which is already on the adapter here. The two arm meshes have a different vertex order, so they are matched by ICP from the as-kept axes (0.0000 mm). The PCA starts settled at 0.24 mm, and the TN lean file's Mk10 torso doesn't have its arm seated. It hangs upside down under the adapter, as the arm does.
- His TN chainsword and the arms are not touched.

## On the marine, by the written fits (Nov 29, late)

The stood-up hands read as left hands next to the arms, and the torso wasn't on its arm. Josh: "you are wrong. Actually look at the file"; the arm on the torso "was done and should be correct everytime"; then "please redo the file using the torso and arm fits as they are ideally with the wrists landing at the world origin ... as long as they are now correct and not left or right mixed up".

What went wrong:
- **Hands:** the arms were upside down under the adapter. A right hand seated on such an arm points its weapon down. The hands, turned blade-up, were therefore facing the wrong way for those arms, though not mirrored.
- **Torso:** it was carried from the arm's position in "Kitbash reference NEW". That file's Arm 2A R doesn't sit on its torso, so the torso came out wrong. Placement must come from the written fits, never from a reference file's layout.

`kits/seat/hand_setup_on_marine.py` rebuilt the file from his 21:23 save; his TN and adapter changes were kept.
- **Arms:** each sits on Mar Fil Torso 2 by its exact Shoulder R fit (all six have one). The pair is moved, not turned, so that arm's Hand R socket centre is on the origin. Each arm has its own copy of the torso.
- **Hands:** each goes on Arm 2A R's wrist by its Hand R fit. Chain Swords 1-3 use exact fits; the rest use their older fits; all are right hands. The Springles knife has no fit and no wrist face, so it stands 25 mm beside the wrist for him to place.

`hand_setup_upright.py` is kept for its `upright()` helper and its torso-by-fit code; its `--hands` stand-up is superseded.

## Put back to the original (Nov 29, 21:50)

Josh: "can we start this again ... lets just go back to how it was originally as this is becoming harder then it should be". The file was rebuilt with `make_hand_setup.py` from his Wrist adapters file: hands and arms on the flat adapter, as first given. It was checked identical to his 21:10 save apart from his TN chainsword example. The stood-up and on-the-marine versions were set aside, and his 21:10 and 21:23 saves are kept beside it. Next steps are his call.

## Arms flush with the adapter (Nov 29, 23:39)

Josh: the adapters "should be sitting just inside the arm really so the top face is flush with the top face of the arm.
They really only have thickness to act as an adaptor for those with rounded wrist spaces". make_hand_setup.py had put
each arm's wrist on the adapter's underside, so the adapter stood 0.9 mm proud. Each library arm was moved so its wrist
end face (the biggest upward flat at the wrist) is level, centred and at z = 0, the adapter's top, as his TN arm sits:
Mar Fil 2A R up 0.67 and levelled 3.5 deg, Marta 2 / Marta 6 Bionic / Springles up 0.9, BBoosty Arm 1 R up 0.89 and
0.3 mm across, levelled 4.2 deg, BBoosty Bionic up 0.37, levelled 2.5 deg. The BBoosty cuffs rise past the face round
the hand, as made. Hands untouched. Backup: "... (before flush 2339).blend". make_hand_setup.py still seats arms on the
underside: a rebuild needs the same lift.

## Arm 2B R as the reference arm (Nov 29, 23:44)

Josh: "Can we use the 2b arm as the reference rather then a please? it makes it much easier to work out the angle" (its
forearm plate shows the turn). Arm 2B R replaces Arm 2A R, first in "Arms on the adapter" and the one showing: put
where 2A's Hand R socket was (2A x 2A's Hand R x inverse 2B's Hand R), then its wrist end face levelled at z = 0 (it
moved 0.05 mm, so the two sockets agree). Backup: "... (before 2B 2344).blend". make_hand_setup.py still lists 2A.
