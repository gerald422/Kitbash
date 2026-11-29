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
