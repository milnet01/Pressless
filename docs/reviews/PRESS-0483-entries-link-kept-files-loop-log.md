# PRESS-0483 — review loop log

`review-contract` rows for `docs/specs/PRESS-0483-entries-link-kept-files.md`.

## Cold-eyes loop log

| Loop | Date | Lanes | Q1 | Q2 | Q3 | Q4 | Outcome |
|------|------|-------|----|----|----|----|---------|
| 1 | 2026-12-01 | 2, cold, every lane holding every question — genre pinned `spec`; gating the new spec (commit ecb05a4). Packet carried the four sibling specs' cited sections, windows on `marks`, `builder`, `editor`, `files_screen`, `store` and Import, and executed facts. One round, the project's budget for a new spec | 1 | 0 | 3 | 0 | 4 verified, 4 fixed, 1 dismissed. §4.1 defines a file mark's name (its `arg` stripped) and `marks.file_names`, which also reads quotations; §4.3, §4.5 and INV-4 take names from it. §4.1 adds `Mark.needs_file_src`; §4.6 has every wrap-row selection leave such a row out, `editor._colours` included. Dismissed: an archive run crashing on a file mark — `test_marks_archive` asserts no brace-bearing body before it renders. No lane read the fixes. |
| impl | 2026-12-01 | none: implementation, no reviewer dispatched | 0 | 0 | 0 | 0 | INV-4: an entry page sits five folders deep, not four, so its link climbs five. |
| amend | 2026-12-01 | none: PRESS-0502 answers § 15 question 1, no reviewer dispatched | 0 | 0 | 0 | 0 | § 6, § 9 and § 15 name PRESS-0502 as the editor's flag for a missing file. |
