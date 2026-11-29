# 179 The Squad Builder's Library section, and retagging parts (Nov 29)

**Josh:** "an additional section in the squad builder that works as the filing cabinet but allows for retagging parts. As an example we have had heads and bike bodies mixed up, accessories being treated as pauldrons". He asked whether to reorganise the folders part-first. Agreed not to: a part's path is its id everywhere (sidecars, the page index, `_hidden.txt`, `_sources.csv`, placement records, backups, his blends), and new downloads arrive maker-first. A part's type is its sidecar's `category`, so the fix is a view plus retagging.

**Page** (`squad-builder/src/app.js`, `shell.html`, `app.css`, built into `Squad Builder.html`):
- A **Library** button opens a full-screen panel with every part, grouped by type (counts per type) or by folder (maker, then kit), with a search.
- Every card has a preview (the existing previews by part id), the part's type in a dropdown, and Hide / Unhide.
- **Retag:** changing the dropdown writes the library's `_retype.txt` (`<path>.stl | <type>`, the same way Hide writes `_hidden.txt`). The part shows under its new type with "was <old type>", and "Retagged only" lists the pending ones. Setting it back removes the line.
- **Shared and demo pages** don't show the button.

**The part list:** the builder's own index is cut-only (877 Mar Fil parts; notes 116). So `tools/library_types.py catalog` writes `_builder/catalog.json` with all 6,887 parts (path, name, type, maker, kit, folder, preview). It takes 7 s. Without it, the page falls back to the index.

**Apply** (`tools/library_types.py apply [--yes]`). It backs up first (`_backups/retype-<date>/before`), then for each line:
- sets `category` in the sidecar (library, and the repo mirror when in step);
- drops the fits that only belonged to the old type (any fit not on the new type's socket in `joints.json`; types with no joint keep none), with their exact / check / notes entries;
- adds a `Retyped` note and refreshes the page index entry (if the part is in it; if the index can't be written back identically it says "run Prepare") and the catalog;
- removes the applied lines from `_retype.txt`. Unknown types or missing parts stay listed.

It was tested on a throwaway library: a Shoulder Pad retyped to Heads lost its Pad R fit and got its note, the catalog and `_retype.txt` were updated, and the repo wasn't touched.

**Checked** in the browser pane against the real library (`squad-builder/test/serve_real.py`, read-only):
- 6,887 parts and 44 types, with previews drawn;
- a retag then undo, the Retagged-only filter, the folder view and search all worked.

Misfiled parts are visible straight away, e.g. Medusas Mortals bolters under Accessories.

**Josh's step:** open the page, use Library to retag, then run `python tools\library_types.py apply --yes` from the Kitbash folder. Retyped parts need seating in their new type's stage before they snap.

**Batch (Nov 29, Josh: "something that allows me to batch retag similar to the batch hide function"):**
- Every card has a tick box; shift-click ticks a run, and **Select all shown** ticks the whole group after the search.
- One type dropdown with **Retag selected**, plus **Hide selected** / **Unhide selected**. Each is one save of `_retype.txt` / `_hidden.txt`.
- Checked in the browser: 19 Accessories bolters selected with Select all shown, a shift-click run of 4 retyped to Two-Handed Guns, 3 hidden and brought back.
