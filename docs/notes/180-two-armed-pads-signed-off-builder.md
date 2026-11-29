# 180 Two-armed weapons' pads, and a Squad Builder of signed-off parts only (Nov 29)

## Pad R and Pad L on the two-armed weapons

**Josh:** "Yes, start them"; then, for the Two-Handed Held weapons with no arms (mostly Springles): "Don't add those
yet please the others are fine".

Method: `kits/seat/pad_r_all.py --two`, the same shape method as the arms (notes 176):
- **Pad R:** the shell on the right shoulder, from a turn cut and a shape cut.
- **Pad L:** the whole piece is mirrored (A_m = MX·A_x·MX), placed as a right arm, and the result mirrored back (as notes 178).
- **Maker pool:** now matched by family (`rel.split("/")[0].split(" - ")[0]`), so "Marta PunkGirl - Weapons" uses the Marta Tacticus arm types. The six Marta combo weapons had no pool without this; they were rerun with `--only`.

**Written:** 188 weapons (Mar Fil 150, Marta 31, CyberBrush 7), each with Pad R and Pad L.
- Writer: `kits/seat/write_pad_r.py`, R, then `--left`.
- Record: `kits/seat/batches/pad_two_all-2026-11-29.json`.
- Read back exact; every write was backed up to `_backups/pad-r-…` and `pad-l-…`.
- Median share 0.76. The six combo weapons landed lower (0.55–0.70); worth a look when marines are built at scale.

**Repo mirror:** three repo mirror sidecars were behind the library (Josh's later spacer fixes on Bolter C8, Bolter 1A and Power Hammer 2B). The mirror was brought into step from the library.

## Signed-off parts only on the Squad Builder

**Josh:** "it should now only have parts that are signed off and we have agreed on regardless of maker"; "Signed off parts only for the rebuild".

`tools/signed_off.py [--yes]` rewrites `_builder/cut_only.json`, the list `build_index.py` keeps to. It was the Nov 19 Mar Fil cut-only list, and the old one is backed up to `_backups/signed-off-<date>`.

A part counts as signed off when either:
- its own joint's fit is in `exact` (written by the new process), or
- it has a socket with `kb_josh` or `kb_shape`.

Only those fits and sockets reach the page, and a maker's copy (variant) is treated the same way. Keys use `_sources.csv`'s spelling, because folder case can differ on disk (three Gurls arms were missed on the first run).

After Prepare, the page has 1,417 parts, with previews for all:

| Type | Parts |
|---|---|
| Arms | 816 |
| Shoulder Pads | 273 |
| Two-Handed Guns | 126 |
| Chests | 90 |
| Two-Handed Melee | 66 |
| Heavy Weapons | 19 |
| Trophies | 9 |
| Tabards, Legs | 4 each |
| Melee | 3 |
| Heads | 2 |
| Five other types | 1 each |

No legs, heads or hand weapons are signed off at scale yet, so a whole marine can't be built on the page until those stages are done.

**Hands, tried and set aside:** `kits/seat/hand_shape_test.py` and `kits/seat/wrist_flat_test.py`.
- The flat-wrist-on-the-adaptor test placed the clean flat melee wrists (Pointed and Relaxed references right).
- It failed on guns (it picked other flats), on Springles, BBoosty and Redwarden (no flat wrist), and for the turn.
- Next is the agreed route: about 9 hand fits on Josh's wrist adaptor, plus 4–5 adaptor seats on the wrists, matched by shape.
