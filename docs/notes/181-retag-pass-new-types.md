# 181 Retag pass by pictures; Shoulder Shields and Weapon Heads; full-body poses hidden (Nov 29)

**Josh:** "will likely leave the retagging unless it can be delegated to another model", then "Hand it off please".

**The pass.** A Sonnet agent looked at preview sheets of each type's parts that aren't signed off (5,473 of them) and appended 256 suggestions to `_retype.txt`. The sheets come from a scratch script that renders 48 tiles per sheet.
- Nothing was applied: they wait in the Library section's "Retagged only" view.
- Checked: every path exists, there are no duplicates, and none sets a part to the type it already has.
- Looked at by picture: the small and misfile-prone types (Unsorted, Accessories, Plate Accessories, Shields, Hands, Knee Pads, Pistols, Hand-less Weapons, Backpacks, Arms, Melee).
- Partly by name only: Heads, Legs, Chests, Two-Handed Held.
- Not looked at by picture: the rest of Shoulder Pads and the small types.

**Josh on new categories:** "I'm not sure I agree with the tags as they don't really tell you where the parts will be placed… sheathed weapons could be on many different parts of the marine. The same with banners control panels etc."
- A type has to say where the part lands.
- So Sheathed Weapons, Banners, Control Panels, Effects, Hair, Mounts and so on were not made. Those parts stay in their placement types.

**Shoulder Shields** (Josh: "fine and can go in"). This is a new type on the pad joint (`Pad`, sided, left mirrored, like Shoulder Pads), and it is in the page's Shoulder pads step. 18 are queued in `_retype.txt`:
- WargamesPrint BL Shoulder Shield 1-10
- Marta Gurls Shoulder Shield 1-7
- Marta Deathwatch DW Black Shield

**Weapon Heads** (Josh: "surprised a weapon head tag or similar didn't come up"). Marta's Gurls and Relic Captain kits are modular:
- hands holding a bare stub (`1H Handle n` in Hands, `2H Handle n` in Two-Handed Held), each ending in a ball socket;
- small heads with a peg that plugs into it.

The heads were filed as Hand-less Weapons, and the pass saw only "blades". New type `Weapon Heads`, socket `Weapon Head`, landing on the stub. It has no page step yet: one comes with the weapons stage. Queued: Gurls Blade 1-5, Feb 2026 Blade 1, Sharks Hammerhead Sharks.

Left for Josh: Loyalty 6-1 "2H Hammer … P1-P3" (Pres and plain). These look like a print-split hammer with supports baked in, filed as Legs.

**Joint tables.** Both types were added to `joints.json` and `gen_joints.py` was run:
- the add-on's DEFAULT_JOINTS, now TIOW Inbox 1.17.13;
- `bridge/_library.json`, whose partTypes were added by hand;
- `partTypes.json`, the page's JOINTS table and the short names in `plan_names.py`.

All of it was installed with `kb.py install` (backups `_backups/shoulder-shields`, `weapon-heads`) and recorded. Checked in the browser pane: the Library's type list has both new types.

**Full-body poses hidden** (Josh: "Hide any full body poses as I won't be using them"). All 44 parts (torso and legs in one piece) were checked on a sheet:
- the 22 Medusas Mortals poses
- Marta's Sonia/Sonja figures and the Executions orc
- BBoosty Chaplain, Consul, Iron Father and Praetor bodies
- TN Moritat and Librarian
- TN Mk4 Tactical bodies

32 lines were added to `_hidden.txt`; the 12 TN Mk4 bodies were already in it. The file was backed up to `_backups/hidden-<date>`.
