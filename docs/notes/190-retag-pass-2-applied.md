# 190 Retag pass 2, and both passes applied (Dec 1)

**Josh:** "We had discussed off loading this to sonnet or similar and having it go through and retagging the entire
database"; "it might be worth having another pass to look again"; "I'm fine to accept suggestions in the first and
second pass for now as it's only retagging". Prompted by two-handed weapons and left hands in the Marta hand files.

## Pass 2 (a Sonnet agent, by picture)
- Rendered every part itself (the library previews are mesh .bin files), 160 px tiles for Hands / Melee / Pistols and
  the pending lines, 128 px for the rest. Report: `D:\Kitbash Library\_retype_pass2_report.md`.
- Appended 18 lines: Melee -> Two-Handed Melee 8 (BBoosty Praetor two-handed power swords 6, Marta MH Scythe, Jul 2025
  Axe With Palms), Hand-less Weapons / Legs -> Bike Parts 4, Unsorted -> Hand-less Weapons 2, Arms -> Bases 2,
  Accessories -> Buckles 1, Legs -> Plate Accessories 1.
- Re-checked the 344 pending lines: agrees with 318, disagrees with 26.

## Applied (`tools/library_types.py apply --yes`)
- 339 parts: every agreed line, plus 3 the second pass changed (Bike Chaplain Absolvor Pistol R, Assault Bolt / Heavy
  Bolt Pistol Charging B -> Pistols). Backup `_backups\retype-2026-12-01 1357\before`; `_retype.txt` before it in
  `_backups\retype-hold-2026-12-01-1356`.
- 122 parts lost fits of their old type (Hand R/L on whole arms and two-handed weapons, hip / belt fits on accessories
  now heads or toppers ...); none of them was a fit Josh checked.
- Held in `_retype.txt` for Josh (23): power fists, orc-head palms, the 2H Handles (notes 181 keeps them Two-Handed
  Held), Wings (not a type), the Heavy Gurl figures (full bodies: hide?), Hellblaster, power pack arms.
- Fixed: `keeps()` took a type's socket as one name; Bike Parts, Legs, Accessories, Grenades, Seals, Trophies list
  several (apply crashed on the first Bike Parts line).
- `write_wrist_batches.py` now skips a hand whose part is no longer Melee / Pistols / Hands (the two-handed ones in
  the wrist origin files).

## Still open from the report
Left / right: one clear mismatch (Marta Aug 2025 Crow Mummy Claws R has only a Hand L fit) and lists of parts whose
sidecar carries both sides. Whole arms with weapons, lightning claws, power fists: no type decided (Josh). Not sure:
creatures in hands, chest add-on plates, effects, Unsorted armour.

## The held lines (Dec 1, evening)
Josh went through the 23 in the Library section (Chrome; Opera GX, the Windows default, errors on the folder pick):
dropped the Hellblaster pack and both orc-head palms (they stay as they are), set the power pack arms to
Mechadendrites, kept the rest. 20 applied (backup `_backupsetype-2026-12-01 1837efore`): power fists -> Arms,
Heavy Gurl figures -> Legs, the 2H Handles -> Hands, Aug 2025 power packs -> Wings. No fit he checked was dropped.
`_retype.txt` is empty.
