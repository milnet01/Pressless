# PRESS-0241 — review loop log

`review-contract` rows for `docs/specs/PRESS-0241-more-languages.md`.

## Cold-eyes loop log

| Loop | Date | Lanes | Q1 | Q2 | Q3 | Q4 | Outcome |
|------|------|-------|----|----|----|----|---------|
| 1 | 2026-11-18 | 2 | 1 | 5 | 4 | 2 | 12 findings, 11 verified / 1 dismissed (sample pages: local detail). All 11 fixed; one false § 6 clause deleted outside the tally. Cap of 1 reached, calm: no earlier loop's text to land on. Fixes read by no lane. |
| 1-check | 2026-11-18 | none — no reviewer dispatched | 1 | 0 | 0 | 0 | The return check found a loop-1 fix false: a bring-in does write an identity (`_write_all`). § 4.4 corrected; the behaviour is unchanged. |
| impl | 2026-11-20 | none — implementation, no reviewer dispatched | 0 | 0 | 0 | 0 | Machinery built. Choices inside the spec: English is recorded as `""`; `date.medium` keeps the two-digit day; `translations.py stamp` stamps plain strings only, so a stale pair stays stale. |
| amend | 2026-11-23 | none — no reviewer dispatched | 0 | 0 | 0 | 0 | PRESS-0456: § 4.2 and INV-8 — a one form writes `{count}`, never "1"; INV-8 gains the test that holds it. |
| amend | 2026-11-23 | none — no reviewer dispatched | 0 | 0 | 0 | 0 | PRESS-0456: § 4.3 and INV-5 — `computer` takes LANGUAGE's first language Pressless has, and a code may have three letters. |
| amend | 2026-11-24 | none — no reviewer dispatched | 0 | 0 | 0 | 0 | PRESS-0469: § 4.2 — a request speaks one language; `held` and `carried` added. |
| amend | 2026-11-30 | none — no reviewer dispatched | 0 | 0 | 0 | 0 | PRESS-0497 to PRESS-0499: decisions 10-12; § 4.7 counts in more forms; § 4.8 two Chinese scripts; INV-5 widened; INV-10 to INV-13 added. |
| amend | 2026-11-30 | none — no reviewer dispatched | 0 | 0 | 0 | 0 | PRESS-0498: § 4.2 — `date.of.N`, the month after its day, fills `date.long`; test_dates_are_written_from_the_table tests it. |
| amend | 2026-11-30 | none — no reviewer dispatched | 0 | 0 | 0 | 0 | PRESS-0500: decisions 13-14; § 4.9 right to left; INV-14 to INV-16 added; Problem 8; decision 10 and § 9 no longer defer it. |
