# 178 Pad L on every left-only arm, mirrored (Nov 28)

**Josh:** "Shouldn't anything for l be mirrored to the r anyway?" Yes. A left-only arm, a sculpt with no right copy (363 of them), is mirrored into a right arm, the way stage 3 showed them. It is then placed as a right arm, and its Pad R is mirrored back to give Pad L = MX . Pad R . MX. On a left arm the pauldron is the mirror image (TIOW mirrorLeft), so a left pauldron = arm socket . mirrored pauldron.
- **Right twin, 3 arms:** where the maker's right arm with the swapped name is its exact mirror (whole mirrored arm onto it, under 0.02 mm), the twin's written Pad R is carried across. Example: Mar Fil Intercessor Bolter A1 L.
- **By shape, 360 arms:** the same two-cut method as the right arms (notes 176), run on the mirrored arm. The shape cut lands a median 67%: 129 at 75% or more, 172 at 50-75%, 59 under 50%.
- **Written by** `kits/seat/write_pad_r.py --left` from `kits/seat/batches/pad_l_all-2026-11-28.json`.
  - Every older Pad L went (new fits only), 341 of them.
  - Read back exact. Backup: `_backups/pad-l-2026-11-28 2252/before`.
  - One repo copy (Marta Aug 2025 Arm 3 L) was behind the library (an old Pad L added on the PC). It was brought into step afterwards.
- **Render check:** Torso 2 with a random right arm and left arm from the same maker, the same random pauldron on both (mirrored on the left). Both sides sat as mirror images.
- **Run** over 12 Blenders (`pad_r_all.py --left --part K/N`).

**Next:** the two-armed weapons (Two-Handed Guns / Melee with shoulders): Pad R on the right shoulder, Pad L by mirroring the whole piece. Josh: leave out the two-handed weapons with no arms (Two-Handed Held).
