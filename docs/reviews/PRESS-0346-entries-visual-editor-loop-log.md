# PRESS-0346 — review loop log

`review-contract` rows for `docs/specs/PRESS-0346-entries-visual-editor.md`.

## Cold-eyes loop log

| Loop | Date | Lanes | Q1 | Q2 | Q3 | Q4 | Outcome |
|------|------|-------|----|----|----|----|---------|
| impl | 2026-11-06 | none — fold-back after building PRESS-0346; no reviewer dispatched | 0 | 0 | 0 | 0 | § 4.5: word joiner between touching asterisks; a failed preview no longer falls back to marks; loose words in a quotation are a paragraph. |
| amend | 2026-11-17 | none — PRESS-0372; no reviewer dispatched | 0 | 0 | 0 | 0 | § 4.5 step 2: a body with no blocks is written once. § 4.2: the empty paragraph takes no caret on load, since a rebuild would take it from the title. |
| amend | 2026-11-23 | none — PRESS-0441; no reviewer dispatched | 0 | 0 | 0 | 0 | § 4.5: a marks box saved as more blocks while the page changed posts its span again, keeping what was typed. |
| amend | 2026-11-24 | none — PRESS-0476; no reviewer dispatched | 0 | 0 | 0 | 0 | § 4.4: the scripts both editors load (`TYPING_SCRIPT`, `SAVING_SCRIPT`, `LEAVING_SCRIPT`) are in `editor_scripts.py`, moved out of `editor.py` with their bytes unchanged. |
| amend | 2026-12-01 | none — amendment from PRESS-0483; no reviewer dispatched | 0 | 0 | 0 | 0 | § 4.5 and INV-6: the `file` row is never typed on, and `from_inline` never makes one. |
