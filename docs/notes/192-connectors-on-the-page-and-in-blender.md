# 192 The shoulder spacer and pauldron guide brought by the page and TIOW Inbox; page index refreshed (Dec 1)

**Josh:** "make sure that everything that we have worked on has been written to squad builder? Im currently sseeing a
lot of issues when trying to use the arms, pauldrons etc"; then "the arm adaptor doesnt seem to be being placed on the
arm. That may be causing the issue but pieces are not sitting correctly. As an example Bug hunters axe arm on tnmk6
assault torso f2 with a bbosty prator shoulderpad and bboosty paragon blade arm"; "there are also only 4 legs available".

## What was wrong

- **The connectors were never brought.** Every arm fit is written against the spacer's arm seat and every pad fit
  against the guide (`batch.py joint_of`: the printed connector is collapsed out, its pose kept in the host socket's
  `props.kb_connectors`). The page and TIOW Inbox placed the arm and pad exactly (his example sent through TIOW 1.17.14
  headless matched the page to 0.01 mm), but with no spacer and no guide: a 2.7 mm gap at every shoulder and the pad
  floating on nothing.
- **The page index was a little behind** the signed-off list: 9 hands (notes 184), the Hand R / L sockets on 7 arms,
  and `noHand` on the Power Arms (the weapons step was still offered). `tools/signed_off.py --yes` and Prepare
  (`--skip-anchors`) brought it in step; a dry-run rebuild now matches the index exactly (1,426 parts).
- The BBoosty Praetor Paragon Blade arms are `noPad` (their shoulder is sculpted): no pad goes on them. Sent anyway
  (by hand in the test), TIOW parks the pad at the torso's origin; the page doesn't send it.
- **Only 4 legs:** the page shows signed-off parts only (notes 180), and the legs stage hasn't been through the batches.

## The change

- **Library:** `Bits\Connectors\Shoulder Spacer.stl` and `Pauldron Guide.stl`, each in its own frame
  (`batch.CONNECTORS`: spacer origin = centre of its torso face; guide origin on its crown), category `Connectors`
  (a no-joint type in `joints.json`). Never picked.
- **Index** (`build_index.py`): a socket with `kb_connectors` gets `"conn": [{"k", "m"}]` (own -> socket); the index
  lists the two connectors under `"connectors"` with previews. 90 torsos x Shoulder R / L carry the spacer; every
  written Pad R / L (arms, power arms, two-armed) the guide.
- **Page:** `bringConnectors` draws each connector (purple) at host socket . conn, mirrored on a left socket (the
  same rule as the batch files), with the part that sits on it; a two-armed piece brings both spacers. Not sent: TIOW
  brings them.
- **TIOW Inbox 1.17.15:** socket empties keep `tiow_connectors`; after a snap, `bring_connectors` imports the STL from
  the library and parents it to the host (replacing the one on that socket); mirrored sidecars mirror it;
  `_remove_part` removes a host's connectors. His example: both spacers and the guide land where the page shows them.
- Installed (`kb.py install connectors`), verify 20 of 20.
