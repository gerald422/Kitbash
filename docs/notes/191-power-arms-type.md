# 191 Power Arms: arms with the weapon, fist or claw built in (Dec 1)

**Josh:** "Let's put them into a new category of arms which are power arms or similar. They should pick up the arms
pauldron and arm placement and no wrist placement" (the whole arms, fists and claws of the retag pass, notes 190).

## The type
- `joints.json`: `Power Arms` = the Arms joint (`Shoulder`, sided, mirror), folder words "power arms" / "power arm".
  `gen_joints.py` -> add-on DEFAULT_JOINTS (TIOW Inbox 1.17.14), bridge `_library.json`, `partTypes.json`; the page's
  JOINTS table and its Arms step (`types`), `build_index.py` SLOT_FITS (Shoulder), `prepare_builder.py` WANT,
  `plan_names.py` ("Arm"). Installed (`kb.py install power-arms`, backups `_backups\power-arms`).
- Pauldron: the pad step hosts on the arm slot whatever its type, so a Power Arm takes a pad on its Pad socket as an
  arm does. Wrist: the page already skips the hand slot on an arm with no Hand socket.

## The parts (219, `tools/library_types.py apply`)
- `not_arms.txt` (123: his fist / claw / gun / handle arms, Nov 30), `not_hands.txt` arms holding a weapon, claws,
  power fists (now Arms or Melee), and the pass-2 report's 32 whole arms + 5 claws.
- Left out: the Iron Arm / Deathwatch forearm pieces (not on the shoulder), the non-hands, the MH Scythe (Two-Handed
  Melee), and the two arms he held back (DW Weapon T Ua 1, CyberBrush Spear Arm 1).
- 72 carried Hand fits dropped (none he checked); 123 keep their Shoulder fit, 96 need seating on the shoulder. All
  219: `noHand` true, Hand sockets removed (1 had one). Backups `_backups\retype-2026-12-01 1846` / `1847`,
  `power-arms-nohand-2026-12-01-1847`.
- The first apply stopped after 97 parts: refreshing the page index needs numpy, and Windows Python has none. Run
  `tools\library_types.py apply` with Blender's Python (`Blender 5.1\5.1\python\bin\python.exe`); the 97 notes were
  corrected from the first backup.
