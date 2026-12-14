# PRESS-0354 — review loop log

`review-contract` rows for `docs/specs/PRESS-0354-netlify-publishing.md`.

## Cold-eyes loop log

| Loop | Date | Lanes | Q1 | Q2 | Q3 | Q4 | Outcome |
|------|------|-------|----|----|----|----|---------|
| 1 | 2026-12-01 | 2 | 2 | 4 | 7 | 2 | 15 findings (19 lane findings merged to 14, plus 1 from the packet build): 14 verified and 14 fixed, 1 dismissed. Every lane held every question. The dismissed one: § 3 decision 6 says a Netlify pass never expires, and the cited page does not say so; no built line changes. Two open questions resolved with no finding. Capped at the one-round budget, so no lane has read these 14 fixes. Calm cap: no earlier loop wrote text here. There is no second share, because the gated change is the whole document. Netlify's run-time behaviour was out of reach (the unrunnable region), so § 15 question 4 is left to the maintainer. |
| check | 2026-12-01 | 0 | - | - | - | - | Not a review; no reviewer dispatched. § 15 questions 1 and 4 settled on a real account: the redirect address is accepted, and a restore updates `published_at`. A restore answered 200, so § 4.6 accepts 200 or 201. |
| impl | 2026-12-01 | 0 | - | - | - | - | Not a review; no reviewer dispatched. § 4.8: a Netlify site's Settings section is named Netlify and asks for no repository or key; found while writing the manual. |
| impl | 2026-12-14 | 0 | - | - | - | - | Not a review; no reviewer dispatched. PRESS-0503, from the by-hand run: a made site switches team login off (§ 4.4), the preview names a private site (§ 4.5), a deploy address's 401 or 403 is `SitePrivate` (§ 4.6), Netlify's path stops naming GitHub (§§ 4.7, 4.8), and the records line counts its rows (§ 4.9). INV-20 to INV-24. |
