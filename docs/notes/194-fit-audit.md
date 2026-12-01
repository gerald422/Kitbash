# 194 Fit audit, read-only (Dec 1)

**Josh:** "is it worth double checking the fits and starting again? it feels like there is little need for my input
here as a lot of the work is already done and could just be made more consistent". Agreed: no restart; a read-only
audit first, then a geometry check whose pass / fail Josh agrees before it runs (memory: state-test-criteria-first).

## The tool
`tools/audit_fits.py` (read-only; `--cache FILE` keeps a copy of all 6,889 sidecars, re-read with `--fresh`) writes
`docs/audit/fit-audit.md` and `fit-audit.csv` (one row per part). It sorts every part's own fit by the marks the new
process writes (`tools/signed_off.py`): `exact` = new (identity = origin on the connector), sockets `kb_josh` /
`kb_shape`, anything else old; and puts each type in its plan stage, with the plan's scope (Marta / CyberBrush /
BBoosty torsos, Marta heads and packs, Turtle Ninja posed torsos, the 28 Mk4 bolters, Terminator / Gravis / Phobos /
Old Style, Rigging Required, hand-less weapons are out).

## What it found (4,863 parts in scope and shown)
- **Finished work is consistent.** Torsos: all 90 have Josh's sockets (46 shown, 44 hidden). Finished types (arms,
  Power Arms, two-armed weapons, heavy weapons, pauldrons, cloaks): 1,317 of 1,473 on new fits (1,044 Josh's or
  approved, 273 pauldrons with the origin on the shell); 4 old; 152 with no fit.
- **The gaps in finished types are the Dec 1 retags and the Power Arms batch files**, not drift:
  - Power Arms 77: the 66 in the two stage 3 batch files (notes 193) and the ones with no shoulder flat.
  - Arms 43 (Marta 42): parts retyped into Arms or mis-typed (Blood Angels accessories, Chalice, blood effects,
    Iron Arm hands, bike set arms, a few left-only arms).
  - Two-Handed Melee 17: the 6 BBoosty Praetor swords and 2 Marta parts retyped on Dec 1, the Techmarine 2H hammer
    P1-P3, Jan / Mar 2026 set arms, BA spear.
  - Pauldrons 10: Marta Blood Angels pads filed under Arms, the Imperial Fists bubble pad.
  - Cloaks 3: Mar Fil Veteran New Unsorted 4-6. Two-Handed Guns 2, Heavy Weapons 1 (Springles Bolt Cannon).
  - Old: 4 Marta "single arm" fits (DW Weapon T Ua 1 waits for stage 5; Combo Weapons Arm 1-2, IH Arm 1).
  - Pad R old on 12 arms (`Nov 20 pad fix`: the TN Mk10 power fists, 2 Marta Combo arms), Pad L old on 4.
- **Old fits elsewhere are stages not reached yet** (heads 357 old, legs 668, shin pads 114, bases 59 ...), and
  stage 5's weapons and hands (in progress: the wrist batches).
- Arms' Pad R / Pad L: 66 Josh's, 1,116 by shape. By shape it landed about 1 mm and 13° off his shells (notes 175-177):
  the loosest finished work, so the first place a geometry check is worth running.

## Next
The geometry check, criteria to agree with Josh first (proposed in chat, Dec 1). The retag leftovers seat in their
new type's stage.
