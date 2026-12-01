# 187 Reusing Josh's old hand-placed file (Dec 1-2 overnight)

**Josh:** "Can i ask you to look in this file `~\Desktop\Operation Marine\3rd attempt finalising actual.blend` and then
check the right arm melee collection. I have already set by hand a ton of these with the origin where it should be. Is
there anyway to ruse this work rather then me going 1 by 1?"; "I dont really care about the adaptor position at this
point"; "a lot of what we are reworking is done there in some form. Its just not programtic and was all done by hand";
going to bed: "please actually also look at the parts/file don't just use shape match etc. You can also use the snap
functionality ... WE DO NOT WANT TO RECUT OR MOVE EVERYTHING AGAIN BY HAND. We are already on the 6th iteration".
(Memory: reuse-operation-marine-no-redo.)

## What the file is
His own snap tool (`ws_snap`): socket empties on hosts, named `<host>_socket_<name>`, parts parented / snapped to
them. Torso 2 ("23-Torso-2.001") has Head, Backpack, arm__Torso_r, HeresyArms_r; every Mar Fil Assault B arm has
Right Arm Melee, Wrist (Wrist_socket_r / Wrist Right arm) and Wrist_Armout_r; Bladeguard arms Right Arm Melee; the
jump pack fins, wing mounts, the Primaris backpack topper (27 toppers on it), legs on a base, heresy legs on adaptors.
Hands, pistols and forearm armour sit at the world origin in their socket's frame.

## Scripts (`kits/seat/`)
- `read_josh_hands.py`: each object of a collection -> its library part (sidecar `original.name`; the same triangle
  list fitted with size, else by shape with size; error < 0.05 = the same mesh) and own -> his world.
- `josh_old_frames.py`: his socket empties in each host's own coordinates, against ours on the same host.
- `josh_old_hands.py`: hands in his hand frame -> Hand R fits. The link is his written adapter examples that are also
  in the collection (Chain Sword 1-3 R: within 0.07-0.27 mm and 1.8-5.5 deg of their mean; Bolt Pistol R for the
  pistols). His socket axes are a fixed ~90 deg turn from his hand frame, so the examples, not the empties, give it.
- `josh_old_on_host.py`: parts placed on his Torso 2 -> fits on our sockets of Torso 2, compared with now.

## Results
- **Hands: 50** (`kits/seat/batches/hands-from-josh-old-file.json`; file `wrist batches\Wrist hands 01 from your old
  file ...`, sheet beside it): Mar Fil Assault power swords A1/B1/C1-C3, power hammers A1/A2/B1/B3, power axes A2/A3/
  B1-B3/C1-C3, Eviscerators 1-3, combat knives 1-3, chain swords 1-3, Bladeguard Axe 3A/3B Bionic; Assault Bolt /
  Plasma / Volkite / Heavy Bolt Pistol R; Veteran Guns 5A-5I, Combi Weapon 4A-4C, Pistol; Marta Techmarine V2 Hand With
  Chains, Techmarine Hammer, Jul 2025 Flail With Palm, Jan 2026 Chain Sword 2; BBoosty Power Axe Bionic Hand. Close
  renders on Arm 2B R: on the wrist as he had them. (Marta Feb 2026 Naginata, Terminator, left out: scope.)
- **Forearm R** (stage 4, waiting for a reference): his Wrist_Armout_r socket on all 12 Mar Fil Assault B arms (the
  same frame on every arm: 2.96 mm / 111 deg from Hand R) and CyberBrush Forearm 1-3 in it; render on Arms 2B, 1B, 6B,
  10B R: on the outer forearm on each.
- **Checks (no change needed):** his helmets on Torso 2 (23 Mar Fil) are 0.2-1.4 mm / 1-9 deg from the fits now, one
  offset per kit (his stage 2 Neck fix); BBoosty backpacks 1.9-2.3 mm / 0.1 deg (his stage 2 Back fix); Jump Pack 1
  0.39 mm; Mar Fil two-armed weapons 0.14-0.38 mm (stage 3 written). His Head socket is 0.11 mm / 2.5 deg from our
  Neck. Springles heresy arms sit off Torso 2 in his file (raw size, put aside): turn agrees (1.6 deg), not used.
- **For later stages, in the file:** 27 backpack toppers on the Primaris topper socket and 12 on a heresy backpack
  (not found by name: match by shape later), Bladecrow wings and wing mounts on the jump pack (stage 9), legs on a
  base and heresy legs on adaptors (stage 7), claws, Narthecium arms, heavy weapons with cables.
