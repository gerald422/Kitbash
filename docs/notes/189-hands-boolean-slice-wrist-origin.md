# 189 Hands: Boolean slice, origin on the wrist, settled flat (Dec 1)

**Josh:** "you are often cutting off random bits of the model ... the gemeotry your taking to match looks ripped off
rather then an interesect boolean"; "do it as a boolean please so that its a clean shape"; "this needs to only be a
relativley small slice of the wrist as its just trying to find the mating face and the rotation"; "if you have found
the wrist change the origin before changing the rotation"; "put an outline of the marfil chainsaw on the adaptor";
"I want them to be settled flat". Memories: spend-usage-to-avoid-rework, state-test-criteria-first.

## The cut (`wrist_carry.py --bool-cut z0,z1`)
- Before: the hand cuts were whole triangles picked by where their centre sat (ragged, caught hafts and pommels).
- Now `bool_cut`: Blender's Boolean INTERSECT (Exact) of the hand with the adapter's own outline (`adapter_outline`:
  the convex D of "Wrist adapter - flat") made a prism, z -0.95..0.75 (his BBoosty slice). The cap faces are the
  cutter's, so only the hand's own surface in it is matched. A clipped-triangle version matched it to 0.01 mm.
- Marta's 7 placed hands, each from the other 61 (one way): the wrist found on 6 of 7 (0.25-0.88 mm, 2-5 deg tilt),
  the turn wrong (oval flipped 152-164 deg, collar a stud out, 48 deg, 15 deg); Techmarine Hammer in the wrong place.
  Marta's wrists are two kinds, flat oval (5) and round studded collar (2) (notes 188 correction).
- `--two-way` (each turn's target slice cut and compared both ways, ~400 Booleans a hand): Josh, "I don't think it
  scales"; off by default.
- `wrist_err`: the check now reports at the wrist (centre mm, tilt, turn), not at the part's origin (a right wrist
  on a long sword read 100 mm out).
- `--whole-part`: a hand with no old fit and no round wrist flat (held helmets, grenades, mags) starts the slice all
  over the part, 4 mm apart (15 Springles hands found this way).

## The files (`make_wrist_batch.py --wrist-origin --settle-flat`)
- Origin on the found wrist, Z up its axis (mesh stored as K . own, `kb_K`; the writer reads it back exactly), so a
  turn is one Z rotation. Mar Fil Chain Sword 1 R as a purple wireframe guide on each adapter (behind on the sheet).
- `settle_flat`: the wrist end face (`end_face`: downward faces near the axis about the adapter top, the flat patch
  only, within 12 deg) tilted flat about its own centre, repeated until it holds (flattest kept). Every file checked:
  worst 0.47 deg; one part with no end face (Marta Techmarine V2 Pdsd). Faces sit ~0.15 mm over the adapter top
  (Josh: "We may drop everything once it's done by a mm").
- His fixes in Marta 02 (19): a Z turn (mostly 180) plus a 3-10 deg lean; the lean was not flat (he: "It's likely
  me who has gotten that wrong"), so `write_wrist_batches.py --settle-flat` keeps his turn and settles flat on write.

## Results
`kits/seat/batches/wrist_hands-2026-12-01-wrist-origin.json`: 417 hands placed, files `Wrist hands 01-12 wrist
origin` (01-05 Marta 204, 06 BBoosty / Bits, 07-09 Bits / Springles / Turtle Ninja, 10 Turtle Ninja, 11-12 the 15
Springles whole-part). 7 Marta loose bits have no wrist (skulls, orc, stick, accessorize, alien). Mar Fil stays on
its carried files (notes 188). Nothing written yet.

## Folder (Dec 1, Josh: "a file tidy up ... so i can be clear on the bits im checking")
`~\Desktop\mar fil connectors\wrist batches\`: `1 Hands to check` (wrist origin 01-12, carried Mar Fil 01-06, from
your old file, plus `_what to check` notes), `2 Arms - later` (arm d files), `3 Old - not to check` (his BBoosty cut,
01c he edited, 01d). The .blend1 backups of the builds went to the Recycle Bin.
