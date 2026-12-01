# 188 Hands carried from his 62 placed hands (Dec 2)

**Josh:** "focus on the hands only and how the previous fits can be used to scale out to the other hands that have been
struggling so far". Then: "there are still a significant number of power fists and power claws along with arms with
weapons held ... it may be throwing off your calculations"; "Double check bboosty please"; "I see two power fists and
4 arms holding an axe/hammer".

## Not hands
`kits/seat/not_hands.txt` (90): whole arms holding a weapon, power fists, lightning claws, and a few non-hands (drone,
pack, fins, a cable, a torso piece), sorted by eye on render sheets of every hand part (BBoosty Consul / Iron Father
arms after Josh spotted them). `wrist_carry.py` targets and `write_wrist_batches.py` skip them.

## Examples and the search (`kits/seat/wrist_carry.py`)
- Examples: his 12 written adapter hands + the 50 from his old file (notes 187), `--extra`.
- `best_hand`: find the wrist on the part twice (the 2 mm slab cut alone; the larger cut with the fist bottom, then
  turned with the slab) from the old wrist point and the round wrist flat (`hand_starts`), keep the better fit; then
  every example a cheap look from there, the best 3 (+2 of the maker) the full turn sweep; nearer kin wins unless
  10 points worse.
- `--val-hands` (each placed hand from the other 61): Mar Fil 44 of 46 within 0.5 mm / 10 deg, median 0.16 mm 2.3 deg.
  Right ones fit 94-100%, wrong ones 56-78% (so CHECK under 90%). Marta / BBoosty / Springles / Bladeguard Axe 3A miss:
  no example of the same fist sculpt. His BBoosty cut's region (0.9 mm below the adapter top to 0.7 above, r 1.8:
  the stub inside the adapter) tried for all: 40 of 58, not better overall (`--his-region`).
- The slab lost BBoosty (median ~60%) where his own cut gives 95% (notes 185): BBoosty stays on his cut (01d file).

## Results
`kits/seat/batches/wrist_hands-2026-12-02-marfil.json`: 281 Mar Fil hands, 199 at 90% or more (Assault 24/24,
Intercessors 107/117, Veterans 17/25, Bladeguard 48/98, Outriders 2/10, Techmarine 1/4). Files `Wrist hands 01-06
carried - Mar Fil` with sheets. Marta, Turtle Ninja, Bits, Springles: no same-sculpt examples (TN and Bits none):
they wait for his hands-to-fit placements, then carry by family.

## Correction (Dec 1, Josh: "Are you sure that martas are all different scuplts on the wrist joint?")
Wrong: Marta's 7 placed hands are not 7 different wrists. Close renders of the stub only (z -4..1 in the adapter frame,
where he put them): 5 have a flat oval wrist end on the adapter top, like Mar Fil's (Jan 2026 Chain Sword 1 / 2, Jul
2025 Flail With Palm, Jun 2026 Pistol 1, Techmarine V2 Hand With Chains); 2 have a round studded bionic collar (Jul
2026 Bionic Hand Sword, Techmarine Hammer). The misses were the search: it landed on the wrong end (Chain Sword 2:
109 mm off, on a pommel / blade end), flipped the oval 180 deg (Pistol 1: 163 deg) or turned the collar a stud step
(Bionic Hand Sword: 53 deg). 215 Marta hands are left after not_hands.txt.
