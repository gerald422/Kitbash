# 183 Wrist tags in the Library section (Nov 29)

**Josh:** "Is it worth putting in some form of tagging here? E.g the three wrist types or if it's bionic. If I can batch tag them I'm fine to do that". Then: "Ok to build it now. I believe this will also apply to the other makers in some form as well."

**Store:** the library's `_wrist.txt`, one line each:
```
<path>.stl | <adapter> | <fitting> | <Bionic or -> | <guess or Josh>
```
- **Adapter** (hands only): which of his wrist adapters the hand sits on: Flat, Pointing, Relaxed or Pistol.
- **Fitting** (hands and arms): the maker's wrist: Flat wrist (Marta, TN, Mar Fil), Springles, BBoosty or Redwarden.
- **Bionic:** its own yes/no, because a bionic hand keeps its maker's wrist.

There is no apply step: a wrist tag changes nothing else in the part. The hand carry reads the file.

**Page** (Library section):
- Every hand card (Melee, Pistols, Hands, Shields) has Adapter, Fitting and Bionic. Arm cards have Fitting and Bionic.
- The batch bar has Adapter, Fitting and Bionic selectors, each of which can keep, set or clear its value, plus **Set wrist** for the ticked parts.
- Anything set on the page is marked Josh's. Guesses show dashed, and **Wrist guesses only** lists the parts still unconfirmed.
- Saved straight away, like Hide.

**Guesses:** `tools/wrist_tags.py [--yes]` (backs up the old file; never changes Josh's lines). It wrote 1,948 guesses:
- Fitting by maker.
- Bionic from the name.
- Pistol adapter for Pistols.
- Melee angles left blank: they come from the shape match once his example hands are seated in `Hands on the wrist adapter - setup (2026-11-29).blend` (notes 182).
- CyberBrush, WargamesPrint and Old Style get no fitting guess.

**Checked** in the browser pane against the real library (read-only):
- A batch Set wrist on four BBoosty chain swords set Pointing, kept BBoosty and Bionic, and marked them his.
- Unticking a card's Bionic worked.
- The guess cards show dashed.
