# 185 Hand R by the wrist adapter: carried by shape into batch files (Nov 30, overnight)

**Josh** (going to bed): "start the batches ... please do all of the batches and then show renders as you go but dont
wait for confirmation before continuing. Im assuming you can also set up the mirrors at the same time?"; "please turn
off the pc once you have gotten through everything ... you can use the resources on the pc as needed".

Under the plan (docs/PLAN.md) only his fixed placements are written, so the night makes **batch files for him to
check and move**, not library writes. `write_wrist_batches.py` writes them once he has been through them.

## Scripts (`kits/seat/`)
- `wrist_carry.py`: the carry. The examples are his 19 written seats (notes 184). Each example gives two cuts of its
  own surface in the adapter frame, resampled evenly by area: arms, the wrist end and cuff (turn cut 4 mm deep, 5 mm
  out; shape cut 1.5 mm, 3.2 mm); hands, the wrist stub and the bottom of the fist (turn 4 mm up, 5 mm out; shape
  1.5 mm, 3 mm). A part: the turn cut from 48 turns at its wrist (the old Hand socket / fit says where the wrist is;
  no fit: its round wrist flat), then the shape cut settled; scored by the share of the shape cut within 0.10 mm.
  Left-only parts are fitted as their mirror image.
- `make_wrist_batch.py`: the batch files and a render sheet each. One cell per part (10 across), each with its own
  flat adapter (blue, locked). Hands sit on a locked Arm 2B R (grey); arms carry a locked Chain Sword 1 R (purple) on
  the adapter so the arm's turn shows. Parts yellow (Josh is red-green colourblind). Collections "NN name  73%",
  with CHECK when under 75% or when another turn fits nearly as well.
- `write_wrist_batches.py`: reads every part where it now sits in its cell and writes Hand R (and Hand L: the
  mirror, in the mirror variant or at top level for arms; a left-only part's own Hand L). `--check` first.
  Round trip checked on his 19 seats: 0.000 mm.

## What the check on his examples showed (each predicted from the others)
- **Hands carry well by shape** where the fist is the same sculpt: Chain Sword 1 R from the Bolt Pistol R 2.8 deg,
  the Bolt Pistol from Chain Sword 1 0.9 deg, Marta Pistol 1 from Chain Sword 1 7.9 deg, the Springles knife and axe
  from each other 2.6-4.7 deg. Different sculpts don't: Chain Sword 2 / 3 R from each other 30-36 deg (their wrist
  angle differs, so each needs its own example), the BBoosty pistol 94 deg, Marta Jan 2026 Chain Sword 1 14-173 deg.
- **Arms don't, across makers.** The wrist is round, so the shape says the turn only within a maker's own sculpts:
  BBoosty Arm 1 R and Arm 1 Bionic R from each other 7-16 deg; Mar Fil from Marta 85-131 deg, Springles from Marta
  173 deg. Neither "the arm's body points the same way" (the setup file's rule) nor "the same hand frame on the
  marine" reproduces his accepted arm turns (the example arms are posed up to 115 deg apart). So arms use only their
  own maker's examples; a maker with none (Turtle Ninja, CyberBrush, ...) gets the flat-wrist examples and is a
  CHECK.
- First run was too slow (3.5 min a hand; the 48-turn fit refined 6 solutions on 3000 points). The light fit refines
  3 on 1500 (6x faster) and tries the maker's own examples first; a nearer example wins unless another scores 10
  points more.

## Left out
- Shields (no example on the adapter yet; Shield R's Nov 25 fit is on 2A's old socket, so it is off until then).
- Arms with the hand sculpted on (`noHand`), `not_arms.txt`, arms with no shoulder fit.
- Parts with no old fit and no round wrist flat: listed in the results as skipped.

## Results
Files: `~\Desktop\mar fil connectors\wrist batches\` (31 .blend, 5.7 GB, a .png sheet beside each); results kept
in `kits/seat/batches/wrist_arms-2026-11-30.json` and `wrist_hands-2026-11-30.json`.
- **Arms: 671 in 14 files** (357 right, 314 left-only shown mirrored). 357 at 75% or more. 122 had no wrist socket:
  the wrist found by shape (92) or guessed at the far end (30), named "(no wrist socket)": mostly power fists, claws
  and gun arms, for Josh to delete if they are not plain arms. By maker the shape cut landed (median): Turtle Ninja
  84-85%, Springles 82%, Marta 80%, Mar Fil 72%, BBoosty 53%.
- **Hands: 819 in 17 files** (633 right, 186 left-only shown mirrored). 132 at 75% or more; most Marta (median 41%),
  BBoosty (43%) and the Springles held equipment are CHECK. 23 had no old fit and no round wrist flat (held helmets,
  grenades, mags, accessories): not in the files. The Marta Gravis and Terminator parts (75) were left out (scope,
  Nov 15). The 28 started from their wrist flat were first fitted at the wrong spot (the frame's inverse); fixed
  and rerun.
- CHECK (in the collection name) is set for most parts, since "another turn fits nearly as well" is common on round
  wrists: arms 521, hands 702. The renders are the real check.

## Left side ("set up the mirrors")
Left-only parts are in the files as their mirror image; `write_wrist_batches.py` writes their Hand L as the mirror
of what he leaves. Right parts get Hand L as the mirror of their Hand R (arms: in the mirror variant, else top
level; hands: in the mirror variant). Open for Josh: 367 right hand parts (mostly Marta) also have their own
top-level Hand L fit from the old hand rule (not a mirror: 9-43 mm and 8-166 deg from one). `--drop-old-left` removes
them so TIOW mirrors the part; off until he says.

## Next (with Josh)
He goes through the files (deleting what isn't a plain arm or hand, moving what's wrong), then
`write_wrist_batches.py -- <files> --check`, then without --check. Repeated fixes across a maker get carried first.

## Arm b files (Nov 30 morning)
Josh, on the BBoosty arms: "It appears as though your trying to adjust the arm to match the wrist ... This should be a
shape match from the one wrist that i placed. It should then match onto each arm and rotate as needed to be in the
same place each time." The carry already did that (his wrist's cut fitted onto each arm, the adapter carried
through), but the files showed it the other way round: the adapter fixed in each cell and the arm turned to it.
`Wrist arms NNb` files: each arm locked as it sits on Torso 2 by its shoulder fit (left-only arms mirrored), the
adapter (blue, "adapter NN (move me)") on its wrist by the carried socket, Chain Sword 1 R (purple) riding on the
adapter. He moves the adapter; `write_wrist_batches.py` reads it against the locked arm (kb_kind arm_adapter,
kb_arm_world, kb_mad). Round trip on his 7 example arms: 0.000 mm. The first arm files stay as they were.

## The turn sweep (Nov 30 midday): now the way every carry is done
Josh, on the b files: "Some of these are perfect and some have issues ... both the wrists and the adaptor are the same
across them all"; "They are similar enough that you can't see a difference by eye"; "it does kill off the automation if
I do need to do it". He was right: it was the search, not the sculpt. Sweeping the turn of his Arm 1 R cut round five
BBoosty arms showed one clean peak: Arm 2 Sh R 100% at 150 deg from the batch's turn (55%), Arm 4 R 100% a few deg
from the batch's 89%. fit_light only started 3 turns 120 deg apart and a round wrist never pulls ICP round.
- `wrist_carry.turn_sweep`: after fit_light finds the wrist and its axis, the example is turned about its adapter axis
  every 10 deg, each turn settled (turn cut, then shape cut) and scored by the shape share; the best kept. Doubt
  (`turn_other`) is the best turn more than 60 deg away (results marked `sweep: 60`; the first 01 test run used 20 deg,
  `sweep: 1`, and the batch label ignores it).
- Batch 01 (50 arms) rerun: 25 -> 42 at 75% or more. Mar Fil all 94-100%; BBoosty plain and Sh arms 100%; Arm 3
  Bionic R 41 -> 90%. Still low: the six BBoosty "Bionic 2" arms (all ~53%: a different wrist, one fix of his carries
  to the rest) and Chaplain Arm R / Consul Arm Empty R (~30%). Built as `Wrist arms 01c` (01b untouched).
- Josh: "make sure this gets logged as the way to do it so that in future this is the first approach taken". Logged
  first in the kitbash-seat-by-shape skill ("The first approach for any carry") and in memory.
- Full rerun of all arms and hands with the sweep started; c files follow.
- Full arm rerun (`kits/seat/batches/wrist_arms-2026-11-30-sweep.json`): 420 of 671 at 75% or more (was 357);
  median BBoosty 52 -> 88%, Mar Fil 59 -> 71%, Marta 80 -> 86%, Springles 82 -> 85%, Turtle Ninja 81%. Arm c files
  01c-14c built; the a and b files recycled (none touched by Josh).
- **Round wrists.** Of the arms at 75% or more, BBoosty 0 and Mar Fil 2 have another turn over 60 deg away within 3
  points, but Marta 38 of 79, Springles 77 of 113 and Turtle Ninja all 106: their wrist hole and end are plain round,
  so the mating shape can't set the turn. A wider cut (7 mm out) added nothing; 8 mm and 6 mm deep reaches the cuff
  sculpt and the fit drops to about 50% (different sculpts). Labelled "(round wrist: turn not set by shape)"; these
  need Josh's turn once per family, or a rule he agrees.
- **Arm-pose rule (Josh: "Arm pose rule on a subset please").** `wrist_carry.elbow_angle`: on a round wrist (another
  turn over 60 deg away within 3 points), of the turns that fit as well, the one with the adapter at the example's
  angle to the elbow bend (the line to the shoulder seen down the wrist axis); `--pose` (ties only), `--pose-all`
  (the rule alone, a test). Check on his examples: it doesn't reproduce his turns where it decides: Mar Fil 2A from
  2B 142 deg off, Marta Arm 6 Bionic from Arm 2 124 deg (both near-straight forearms, bend 0.05-0.15); Marta Arm 2
  from Arm 6 Bionic 174 deg (a poor fit, 26%). Only 2 examples per maker, so weak either way. 30 tied arms (10 Marta,
  10 Springles, 10 Turtle Ninja) run with it: `Wrist arms 01 pose test` for Josh to judge by eye
  (`kits/seat/batches/wrist_arms-2026-11-30-pose-test.json`).
- Josh, on the pose test: "They do look right". So the rule is used on every round wrist (logged in the skill and
  memory as the tie-break when the shape can't choose). 350 arms now take their turn from it (25 with a near-straight
  forearm, bend under 0.2, where it says little); results `kits/seat/batches/wrist_arms-2026-11-30-pose.json`. Arm d
  files 01d-14d built from them.
- Josh: "There seems to be some power fists and power claws included in the arms that need to be moved/retagged";
  asked, he chose "weapon, not an arm" for them and the same for the arms with no wrist socket (the hand built onto
  the gun or handle). 123 added to `kits/seat/not_arms.txt` for the weapons stage: 38 power fists / lightning claws
  (Mar Fil Assault and Veteran, Turtle Ninja Mk10, Mk7-8, Mk4) and 85 gun / handle arms (Mar Fil Intercessor bolters,
  plasma, pyreblasters, Desolator, Outrider handles, Veteran guns, Bladeguard handled swords, Springles slung arms,
  Turtle Ninja Mk4 / Mk6 bolter arms). They stay in the d files (not rebuilt) but `write_wrist_batches.py` skips
  anything on that list.
- Full hand rerun with the sweep (`kits/seat/batches/wrist_hands-2026-11-30-sweep.json`, the 819 of the first run;
  the 75 Gravis / Terminator parts it also picked up left out again, scope Nov 15): 148 at 75% or more (was 132);
  median BBoosty 43 -> 48%, Mar Fil 69 -> 71%, Marta 37 -> 46%, Springles 50 -> 54%, Turtle Ninja 52 -> 56%. Hands
  gain little: most fists are a different sculpt from his 12 examples (not missed turns), so a family needs an example.
  Plain round stubs (another turn within 3 points): 103, labelled; no pose rule for hands. Hand c files 01c-17c built;
  the first hand files recycled (untouched).

## Hands by Josh's wrist cut (Nov 30 evening)
Josh, on my "the fists are different sculpts": "i do not believe you are correct. I have put in a bboosty wrist cut.
Can you try to match that against the hands please" (`~\Desktop\mar fil connectors\wrist batches\bboosty wrist.blend`:
the wrist stub of BBoosty Chain Sword Bionic Hand Angle Grip, a Boolean piece). He was right; two faults of mine:
- **The cut's caps.** A Boolean cut is a closed piece: its cut faces are on no part, so they never match (only 76% of
  his cut lay on its own hand). `hand_cut_carry.py` keeps only the cut's points on the part's surface.
- **The start.** A hand's old wrist point (from the old hand rule) was 8 mm from its stub, past the fit's reach, so
  even his cut on its own hand landed 27-35%. `wrist_carry.start_grid` adds starts all over the part's surface within
  12 mm (one per 3 mm cell); `fit_light(..., centres)` tries them all and refines the best 8.
- With both: his cut lands 100% on his placed Chain Sword Bionic Hand (the anchor: where the stub sits on the adapter)
  and on its own hand; the 51 BBoosty hands go from median 48% to 95% (41 at 75% or more, was 4; the rest are power
  fists, axes, hammers, the Consul and Iron Father parts). `Wrist hands 01d - BBoosty` built from it
  (`kits/seat/batches/wrist_hands-2026-11-30-bboosty-cut.json`).
- The start fault hit every hand in the overnight and c runs, so the hand c files are not to be trusted where they
  are low.

## Hands by hand (Nov 30, late)
Josh: "As this is now getting on my nerves I'm just going to do this by hand. Put one adaptor and every right hand that
needs a fit into one blend file please ... pointed with the longest part up and all pointing in one direction ... If
one blend file is too big chunk it into a few". `kits/seat/make_hands_by_hand.py` writes
`~\Desktop\mar fil connectors\hands to fit\` (25 files, 3.6 GB, cut at 8M triangles): one flat adapter at the world
origin (locked) and the hands stood up (`hand_setup_upright.upright`, heads up for axes / hammers / maces), bottoms on
the origin, a collection each, only the first shown. Right parts by maker; the left-only parts in their own
"left-only" files, shown as their mirror image. The 819 of the carry (not his 12 examples, not Gravis / Terminator,
not the 23 held items with no wrist). `write_wrist_batches.py` reads his moves from them (kb_cell = origin).
