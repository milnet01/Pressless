"""The dashboard (PRESS-0020): how many people read the site, and from where.

A Face page. It answers from a fresh cache, else asks `google_setup.token`
for an access token and `insights.read` for the numbers, and turns every
failure into the Face's sentence. Nothing about writing or publishing depends on it (ADR-0005): the
Visitors tile on Your site, drawn by `overview.py`, reads only the cache, so
Your site never waits on Google.

It offers three windows and no others, which is the fixed, small set
PRESS-0019 § 4.2 requires of it: the cache keeps one reply per window asked
for, and nothing else bounds it. A `days` value outside the set is answered
as the default rather than passed on.

Flags are pictures from `_flag_data`, never flag characters, because Windows
draws a flag character as its two letters (docs/design.md § The dashboard).
"""

from __future__ import annotations

import base64
import dataclasses
import functools
import html
import json
import zlib
from datetime import date, datetime
from pathlib import Path

from pressless import _flag_data, credentials, google_setup, insights, settings
from pressless.face import Face, Request, loaded_settings
from pressless.words import medium_date, mon_year, number, say, say_count, weekday

PAGE = "/visitors"

# (days, the button's key, the sentence's key). 28 is Insights' default,
# and DEFAULT_DAYS must be one of these: sentence finds no key otherwise.
WINDOWS = (
    (7, "dashboard.window.7", "dashboard.window.7.phrase"),
    (28, "dashboard.window.28", "dashboard.window.28.phrase"),
    (365, "dashboard.window.365", "dashboard.window.365.phrase"),
)
DEFAULT_DAYS = insights.DEFAULT_DAYS

# Theme colours only, so the page follows whichever look he picked. One
# movement: the bars grow in once, and not at all where motion is turned down.
STYLE = """<style>
.face .windows a, .face .windows strong { margin-inline-end: 1rem; }
.face .visitors-count { font-size: 1.35rem; margin: .5rem 0 0; display: flex;
  align-items: baseline; flex-wrap: wrap; gap: .2rem .7rem; }
.face .visitors-count b { font: 700 clamp(3rem, 9vw, 4.75rem)/1 Arial, Calibri,
  "Liberation Sans", Helvetica, sans-serif; color: var(--amber-ink);
  font-variant-numeric: tabular-nums; }
.face .strip { list-style: none; display: flex; align-items: flex-end; gap: 3px;
  height: 9rem; margin: 1.5rem 0 .4rem; padding: 0; border-bottom: 2px solid var(--line); }
.face .strip li { flex: 1; height: var(--h); min-height: 4px; position: relative;
  background: var(--amber); border-radius: 5px 5px 0 0; transform-origin: bottom;
  animation: pl-grow .6s cubic-bezier(.2, .8, .2, 1) both; animation-delay: var(--d); }
.face .strip li.none { background: var(--line); }
.face .strip li:hover, .face .strip li:focus { outline: 2px solid var(--ink);
  outline-offset: 2px; }
.face .strip li:hover::after, .face .strip li:focus::after { content: attr(data-tip);
  position: absolute; bottom: calc(100% + .5rem); left: 50%; transform: translateX(-50%);
  white-space: nowrap; background: var(--ink); color: var(--paper); padding: .35rem .7rem;
  border-radius: 8px; font-size: 1rem; z-index: 2; }
.face .strip li:nth-child(-n+4)::after { inset-inline-start: 0; inset-inline-end: auto;
  transform: none; }
.face .strip li:nth-last-child(-n+4)::after { inset-inline-start: auto; inset-inline-end: 0;
  transform: none; }
.face .strip-ends { display: flex; justify-content: space-between; color: var(--soft); }
.face .reading { display: grid; gap: 0 1.25rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 24rem), 1fr)); }
.face .reading .wide { grid-column: 1 / -1; }
.face .ranked { width: 100%; }
.face .ranked th, .face .ranked td { padding-inline-end: 1rem; }
.face .ranked .num { text-align: end; font-variant-numeric: tabular-nums;
  white-space: nowrap; }
.face .ranked th:last-child, .face .ranked td:last-child { padding-inline-end: 0; }
.face .ranked td:first-child { overflow-wrap: anywhere; }
.face .ranked img { width: 1.6em; height: 1.2em; vertical-align: -.2em;
  margin-inline-end: .6em; border: 1px solid var(--line); border-radius: 3px; }
.face .ranked small { display: block; }
.face .meter { display: block; height: .5rem; margin-top: .4rem; border-radius: 99px;
  background: var(--line); overflow: hidden; }
.face .meter i { display: block; height: 100%; width: var(--w); background: var(--amber);
  border-radius: inherit; transform-origin: var(--start); animation: pl-fill .7s ease-out both; }
/* PRESS-0241 § 4.9: a meter grows from where the line starts. */
.face { --start: left; }
[dir="rtl"] .face { --start: right; }
/* A container query, so the text size counts (face.py, PRESS-0338). */
@container (max-width: 640px) {
  .face .pages thead { display: none; }
  .face .pages tr { display: flex; flex-wrap: wrap; gap: 0 1rem;
    border-bottom: 1px solid var(--line); padding: .4rem 0; }
  .face .pages td { border: 0; padding: 0; }
  .face .pages td:first-child { flex: 0 0 100%; margin-bottom: .3rem; }
  .face .pages td.num::before { content: attr(data-label) " "; color: var(--soft); } }
@keyframes pl-grow { from { transform: scaleY(0); } }
@keyframes pl-fill { from { transform: scaleX(0); } }
@media (prefers-reduced-motion: reduce) {
  .face .strip li, .face .meter i { animation: none; } }
</style>"""


def _sign_in_again() -> str:
    return f'<p>{say("dashboard.sign_in_again", page=google_setup.PAGE)}</p>'


def register(face: Face, folder: Path, *,
             client: insights.Transport | None = None) -> None:
    """Add the dashboard page; Your site draws its tile (PRESS-0353). `client`
    is the Transport double a test hands in, as `google_setup.register` takes."""
    folder = Path(folder)
    face.add_page("GET", PAGE,
                  lambda request: _show(face, folder, request, client)
                  + f'<p><a href="/">{say("script.undo.back")}</a></p>')


def _days(raw: str) -> int:
    try:
        days = int(raw)
    except ValueError:
        return DEFAULT_DAYS
    return days if any(days == window[0] for window in WINDOWS) else DEFAULT_DAYS


def sentence(days: int) -> str:
    return say(next(key for count, _, key in WINDOWS if count == days))


def set_up(saved: settings.Settings) -> bool:
    return bool(saved.analytics_property_id) and saved.credentials.google_account is not None


def figures(folder: Path, days: int, *, client: insights.Transport | None = None
            ) -> insights.Report:
    """The figures `_show` shows, for the AI door (PRESS-0337 § 4.5), with the
    Google token fetched here so it never reaches the caller. A `days` value
    outside WINDOWS is answered as the default, as the page does. Raises
    NotConfigured where the dashboard was never set up; what `settings.load`,
    the token and `insights.read` raise passes through, and the door says
    each."""
    days = _days(str(days))
    saved = settings.load(folder)
    if not set_up(saved):
        raise insights.NotConfigured(
            "no Analytics property id or no Google sign-in in Settings")
    got = _kept_or_token(folder, days, client)
    if isinstance(got, insights.Report):
        return got
    return insights.read(saved, got, folder, days=days, client=client)


def _kept_or_token(folder: Path, days: int,
                   client: insights.Transport | None) -> insights.Report | str:
    """The reply kept for the window where it is fresh, so no token is asked
    for; else a Google token; else, where Google cannot be reached for one,
    the last reply kept, marked stale. Raises Unreachable where none is kept.
    The page and `figures` both start here, so they answer alike."""
    held = insights.fresh(folder, days, client=client)
    if held is not None:
        return held
    try:
        return google_setup.token(folder)
    except insights.Unreachable:
        kept = _kept(folder, days)
        if kept is None:
            raise
        return kept


def _kept(folder: Path, days: int) -> insights.Report | None:
    """The last reply kept for this window, marked stale, or None.

    For when no token can be had because Google cannot be reached: Insights
    answers from its cache only where it was handed a token, so the page asks
    the cache itself rather than show an error over numbers it holds.
    """
    kept = insights.kept(folder, days)
    return dataclasses.replace(kept, stale=True) if kept is not None else None


# ---------------------------------------------------------------- the page ----


def _show(face: Face, folder: Path, request: Request,
          client: insights.Transport | None) -> str:
    days = _days(request.query.get("days", ""))
    saved, shown = loaded_settings(face, folder)
    head = STYLE + f'<h1>{say("dashboard.title")}</h1>'
    if saved is None:
        return shown + head + f'<p>{say("setup.first")}</p>'
    if not set_up(saved):
        return shown + head + f'<p>{say("dashboard.off", page=google_setup.PAGE)}</p>'
    head += _windows(days)
    try:
        got = _kept_or_token(folder, days, client)
    except insights.Unreachable as exc:
        return shown + head + face.fail(exc, publishing=False)
    except (insights.InsightsError, *credentials.FAILURES) as exc:
        return (shown + head
                + face.fail(exc, publishing=False, secret=say("failure.secret.google_sign_in"))
                + _sign_in_again())
    if isinstance(got, insights.Report):
        report = got
    else:
        try:
            report = insights.read(saved, got, folder, days=days, client=client)
        except insights.Refused as exc:
            return (shown + head
                    + face.fail(exc, publishing=False, secret=say("failure.secret.google_sign_in"))
                    + _sign_in_again())
        except insights.InsightsError as exc:
            return shown + head + face.fail(exc, publishing=False)
    return shown + head + _report(report, saved.site_address)


def _windows(days: int) -> str:
    links = []
    for count, key, _ in WINDOWS:
        label = say(key)
        if count == days:
            links.append(f'<strong aria-current="page">{label}</strong>')
        else:
            links.append(f'<a href="{PAGE}?days={count}">{label}</a>')
    return f'<p class="windows">{"".join(links)}</p>'


def _report(report: insights.Report, address: str = "") -> str:
    fetched = when(report.fetched_at)
    if report.stale:
        # Stale after a refusal too (PRESS-0019 § 4.4), so the way back shows.
        updated = f'<p>{say("dashboard.stale", when=fetched)}</p>' + _sign_in_again()
    else:
        updated = f'<p>{say("dashboard.updated", when=fetched)}</p>'
    window = sentence(report.days)
    if report.people == 0:
        count = say("dashboard.count.none", window=window)
    else:
        count = say_count(report.people, "dashboard.count.one", "dashboard.count.many",
                          window=window)
    page = f'<p class="visitors-count">{count}</p>' + _strip(report.daily) + updated
    cards = [_countries(report.countries), _regions(report.regions), _sources(report.sources),
             _pages(report.pages, address)]
    return page + '<div class="reading">' + "".join(cards) + "</div>"


def _strip(days: tuple[insights.Day, ...]) -> str:
    """One bar per day (per month for a long window), tallest = busiest."""
    if not days:
        return ""
    top = max(day.people for day in days) or 1
    bars = []
    for i, day in enumerate(days):
        tip = say("dashboard.day", day=_day_name(day.label),
                  people=people(day.people) if day.people else say("dashboard.nobody"))
        none = ' class="none"' if day.people == 0 else ""
        bars.append(f'<li{none} tabindex="0" data-tip="{html.escape(tip, quote=True)}" '
                    f'aria-label="{html.escape(tip, quote=True)}" '
                    f'style="--h:{100 * day.people / top:.1f}%;--d:{min(i, 60) * 12}ms"></li>')
    by = say("dashboard.each_month" if len(days[0].label) == 7 else "dashboard.each_day")
    by = html.escape(by, quote=True)
    return (f'<ol class="strip" aria-label="{by}">{"".join(bars)}</ol>'
            f'<p class="strip-ends"><span>{html.escape(_day_name(days[0].label))}</span>'
            f"<span>{html.escape(_day_name(days[-1].label))}</span></p>")


def _day_name(label: str) -> str:
    """A strip's end, `Thu 5 Mar` for a day or `Mar 2026` for a month."""
    try:
        if len(label) == 7:
            year, month = label.split("-")
            return mon_year(date(int(year), int(month), 1))
        return weekday(date.fromisoformat(label))
    except ValueError:
        return label


def _meter(value: int, top: int) -> str:
    return f'<span class="meter"><i style="--w:{100 * value / (top or 1):.1f}%"></i></span>'


def panel(title: str, head: str, rows: str, cards_when_narrow: bool = False) -> str:
    """A ranked table in a card. `cards_when_narrow` widens the card and, on a
    narrow screen, turns each row into a card of its own (the `.pages` rules),
    which names each number by its cell's `data-label`: give every number
    cell one."""
    kind, table = (("card wide", "ranked pages") if cards_when_narrow
                   else ("card", "ranked"))
    return (f'<section class="{kind}"><h2>{title}</h2><table class="{table}">'
            f"<thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></section>")


def _countries(countries: tuple[insights.Country, ...]) -> str:
    if not countries:
        return ""
    top = max(country.people for country in countries)
    rows = "".join(
        f"<tr><td>{_flag(country.code)}{html.escape(_name(country.code))}"
        f"{_meter(country.people, top)}</td><td class=\"num\">{number(country.people)}</td></tr>"
        for country in countries)
    return panel(say("dashboard.where"),
                 f'<th scope="col">{say("dashboard.country")}</th>'
                 f'<th scope="col" class="num">{say("dashboard.people")}</th>', rows)


def _regions(regions: tuple[insights.Region, ...]) -> str:
    if not regions:
        return ""
    top = max(region.people for region in regions)
    rows = "".join(
        f"<tr><td>{_flag(region.country)}{html.escape(region.name)}"
        f"{_meter(region.people, top)}</td><td class=\"num\">{number(region.people)}</td></tr>"
        for region in regions)
    return panel(say("dashboard.where_within"),
                  f'<th scope="col">{say("dashboard.region")}</th>'
                  f'<th scope="col" class="num">{say("dashboard.people")}</th>', rows)


# Google's channel groups, and the keys of his words for them. Anything new
# falls back to Google's.
_CHANNELS = {
    "Organic Search": "dashboard.channel.organic_search",
    "Paid Search": "dashboard.channel.paid_search",
    "Direct": "dashboard.channel.direct",
    "Referral": "dashboard.channel.referral",
    "Organic Social": "dashboard.channel.organic_social",
    "Paid Social": "dashboard.channel.paid_social",
    "Email": "dashboard.channel.email",
    "Organic Video": "dashboard.channel.organic_video",
    "Unassigned": "dashboard.channel.unassigned",
}


def _sources(sources: tuple[insights.Source, ...]) -> str:
    if not sources:
        return ""
    top = max(source.visits for source in sources)
    rows = []
    for source in sources:
        key = _CHANNELS.get(source.channel)
        how = html.escape(say(key) if key else source.channel)
        where = "" if source.source in ("(direct)", insights.NOT_SET, "") else source.source
        if source.channel.endswith("Search") and "." not in where:
            where = where.title()   # "google" is an engine's name, so "Google"
        detail = f"<small>{html.escape(where)}</small>" if where else ""
        rows.append(f"<tr><td>{how}{detail}{_meter(source.visits, top)}</td>"
                    f'<td class="num">{number(source.visits)}</td>'
                    f'<td class="num">{number(source.people)}</td></tr>')
    return panel(say("dashboard.how"),
                 f'<th scope="col">{say("dashboard.came_from")}</th>'
                 f'<th scope="col" class="num">{say("dashboard.visits")}</th>'
                 f'<th scope="col" class="num">{say("dashboard.people")}</th>', "".join(rows))


def _pages(pages: tuple[insights.Page, ...], address: str) -> str:
    if not pages:
        return ""
    top = max(page.views for page in pages)
    base = address.rstrip("/")
    rows = []
    views = html.escape(say("dashboard.views"), quote=True)
    readers = html.escape(say("dashboard.people"), quote=True)
    spent = html.escape(say("dashboard.time_on_page"), quote=True)
    for page in pages:
        shown = html.escape(page.path)
        link = (f'<a href="{html.escape(base + page.path, quote=True)}" target="_blank" '
                f'rel="noopener">{shown}</a>' if base and page.path.startswith("/") else shown)
        rows.append(f"<tr><td>{link}{_meter(page.views, top)}</td>"
                    f'<td class="num" data-label="{views}">{number(page.views)}</td>'
                    f'<td class="num" data-label="{readers}">{number(page.people)}</td>'
                    f'<td class="num" data-label="{spent}">'
                    f"{_duration(page.seconds)}</td></tr>")
    return panel(say("dashboard.what"),
                 f'<th scope="col">{say("dashboard.page")}</th>'
                 f'<th scope="col" class="num">{views}</th>'
                 f'<th scope="col" class="num">{readers}</th>'
                 f'<th scope="col" class="num">{spent}</th>', "".join(rows),
                  cards_when_narrow=True)


def _duration(seconds: float) -> str:
    whole = round(seconds)
    if whole <= 0:
        return "–"
    minutes, rest = divmod(whole, 60)
    if minutes:
        return say("dashboard.minutes", minutes=str(minutes), seconds=f"{rest:02d}")
    return say("dashboard.seconds", seconds=str(rest))


def people(count: int) -> str:
    return say_count(count, "dashboard.people.one", "dashboard.people.many")


def when(moment: float) -> str:
    local = datetime.fromtimestamp(moment)
    return say("dashboard.when", date=medium_date(local), clock=f"{local:%H:%M}")


def _name(code: str) -> str:
    if code == insights.UNKNOWN_COUNTRY:
        return say("dashboard.unknown_country")
    return say("country." + code) if code in _flag_data.NAMES else code


def _flag(code: str) -> str:
    """The flag as an inline picture, or nothing where there is none."""
    picture = _pictures().get(code)
    if picture is None:
        return ""
    encoded = base64.b64encode(picture.encode("utf-8")).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{encoded}" alt="">'


@functools.cache
def _pictures() -> dict[str, str]:
    """Unpacked once, on the first flag drawn, not at launch."""
    return json.loads(zlib.decompress(base64.b64decode(_flag_data.PACKED)))
