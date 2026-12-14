"""Publish: one button writes, builds and publishes (PRESS-0013).

The Face owns the order (docs/design.md rule 1): save the box, read Settings
and the key, move the entry into what is published, build, then upload. A
definite failure puts his files back, so his list never says an entry is on
the site when it is not; an upload whose outcome is unknown is left published,
and publishing again settles it (docs/specs/PRESS-0013-publish.md § 4.3).
"""
from __future__ import annotations

import dataclasses
import hashlib
import html
import json
import re
import shutil
import tempfile
import urllib.parse
from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from pressless import (
    builder,
    editor,
    github_setup,
    hosts,
    netlify_setup,
    pressing,
    progress,
    publisher,
    settings,
    starter,
    store,
    takeover,
)
from pressless.face import (
    SENTENCES,
    Face,
    Notice,
    Reply,
    Request,
    Sentence,
    Site,
    details_for,
    gatherer,
    message_box,
    nothing_captured,
    render_notices,
)
from pressless.notices import notify
from pressless.words import say, say_count

MESSAGE = "Publish {slug}"     # the commit message; {slug} is the entry's address

# The header marking a draft undo demoted (PRESS-0015 § 4.5). Nothing parses the
# value -- it is the moment of the demotion, written so that a person reading his
# own file can see what happened. Presence is what is read. Spelled in editor,
# whose list labels it (PRESS-0015 § 4.6) and which this module imports.
UNDONE = editor.UNDONE

# The routes `register` adds beside POST /publish.
REPLACE_ADDRESS = "/publish/replace"
TAKEOVER_ADDRESS = "/publish/takeover"
PLAN_ADDRESS = pressing.PLAN_ADDRESS   # its script asks it, so it is spelled there
SITE_ADDRESS = "/publish/site"

# In Pressless's data folder (`folder` here), so a saved site file carries it,
# and never in the site folder the Publisher sends: an empty file saying the
# site an import brought in is not yet on the web. The publish
# that lands removes it, so Finish setting up waits for that (PRESS-0126 § 4.4,
# PRESS-0422, PRESS-0425).
IMPORTED = "import-unpublished"


def mark_imported(folder: Path) -> None:
    """Note that an import is bringing in a site Pressless has not published.
    An OSError is the caller's."""
    marker = Path(folder) / IMPORTED
    marker.touch()


def imported_unpublished(folder: Path) -> bool:
    return (Path(folder) / IMPORTED).is_file()


# Each failure type below is registered in SENTENCES beside its class, here
# rather than in face.py, which cannot import this module back.


class NothingToPublish(Exception):
    """No published entry would remain (docs/design.md rule 9)."""


SENTENCES[NothingToPublish] = Sentence(
    "failure.publishing.NothingToPublish.what",
    Site.UNCHANGED,
    "failure.publishing.NothingToPublish.next",
)


class JournalOff(Exception):
    """An entry was asked to publish with the journal off (PRESS-0214 § 4.3)."""


SENTENCES[JournalOff] = Sentence(
    "failure.publishing.JournalOff.what",
    Site.UNCHANGED,
    "failure.publishing.JournalOff.next",
)


class WouldReplaceASite(Exception):
    """The starter site's first publish met a repository already holding a
    site (PRESS-0126 § 4.5)."""


SENTENCES[WouldReplaceASite] = Sentence(
    "failure.publishing.WouldReplaceASite.what",
    Site.UNCHANGED,
    "failure.publishing.WouldReplaceASite.next",
)


class TakeoverOwed(Exception):
    """The site is still built by GitHub Actions, so a publish would never reach
    the web, and the build would run over it (PRESS-0333 § 4.5)."""


SENTENCES[TakeoverOwed] = Sentence(
    "failure.publishing.TakeoverOwed.what",
    Site.UNCHANGED,
    "failure.publishing.TakeoverOwed.next",
)


class KeptFolderBuilt(Exception):
    """The built site fills a folder or file Settings keeps on GitHub, which a
    publish would leave as it was (PRESS-0197 § 4.7, PRESS-0227 § 4.4)."""

    def __init__(self, message: str, folder: str) -> None:
        super().__init__(message)
        self.slots = {"folder": folder}


SENTENCES[KeptFolderBuilt] = Sentence(
    "failure.publishing.KeptFolderBuilt.what",
    Site.UNCHANGED,
    "failure.publishing.KeptFolderBuilt.next",
)

# GitHub Pages serves either as a site's front page (PRESS-0126 § 3 decision 5).
A_SITE = frozenset({"index.html", "index.md"})

def way_on(failure: BaseException) -> str:
    """The way to the replace page, beside a WouldReplaceASite failure, or to the
    takeover, beside a TakeoverOwed; a Sentence is escaped text and cannot carry it."""
    if isinstance(failure, TakeoverOwed):
        return f'<p><a href="{TAKEOVER_ADDRESS}">{say("publishing.takeover")}</a></p>'
    if not isinstance(failure, WouldReplaceASite):
        return ""
    return f'<p><a href="{REPLACE_ADDRESS}">{say("publishing.replace")}</a></p>'


def press_failure(face: Face, failure: BaseException) -> str:
    """A press's failure as every press screen and the AI helper's door show
    it: the sentence, naming the publishing key, and the way on where the
    failure has one. An unforeseen failure left the site unchanged, since the
    Publisher raises OutcomeUnknown itself where an upload may be unknown
    (PRESS-0013 § 4.2)."""
    return (face.fail(failure, publishing=False,
                      secret=say("failure.secret.publishing_key"))
            + way_on(failure))


@dataclass(frozen=True)
class Published:
    outcome: publisher.Outcome
    copy_kept: bool          # § 4.3 step 5 could not bin the working copy


def _now() -> datetime:
    return datetime.now()


def undone_stamp() -> str:
    """The moment of a demotion, for the `UNDONE` header (PRESS-0015 § 4.5)."""
    return _now().replace(microsecond=0).isoformat(sep=" ")


def publish(folder: Path, saved: settings.Settings, key: str, *, entry: str | None,
            emptying: bool = False, taking_over: bool = False,
            capture: Callable[[], AbstractContextManager[list[str]]] = nothing_captured,
            notices: list[str | Notice] | None = None,
            transport: publisher.Transport | None = None,
            noted: Callable[[str], None] = lambda _line: None) -> Published:
    """§ 4.3: move the entry, guard, build, upload, finish. `capture` wraps every
    step but the upload, and what each capture gathers is added to `notices`.
    Why a working copy could not be binned goes to `noted`, the Face's log."""
    folder = Path(folder)
    gathered = notices if notices is not None else []

    captured = gatherer(capture, gathered)

    # PRESS-0214 § 4.3: before the move, so nothing has moved to put back.
    if entry is not None and not captured(lambda: store.journal_on(folder)):
        raise JournalOff("the journal is off")
    moved = captured(lambda: _move(folder, entry))

    def guard_and_build() -> None:
        _refuse(folder, saved, key, transport, taking_over=taking_over)
        if not emptying:
            _guard(folder, saved, key, transport)
        progress.count("progress.building")
        builder.build(folder, saved, saved.site_folder)
        _refuse_kept(folder, saved, saved.site_folder)

    def bin_the_copy() -> bool:
        """Bin the working copy the move left. True where that failed, so the
        copy is kept."""
        if moved is None or not moved.copy:
            return False
        try:
            for path in moved.copy:
                captured(lambda target=path: store.move_to_bin(folder, target))
        except Exception as exc:  # noqa: BLE001 -- never replaces the publish's result (§ 4.3 step 5)
            noted(details_for(exc))
            return True
        return False

    interrupted = False
    try:
        captured(guard_and_build)
        message = MESSAGE.format(slug=moved.published if moved else "site")
        try:
            outcome = hosts.for_site(saved).publish(saved, saved.site_folder, key, message,
                                                    transport)
        except publisher.PublishError:
            raise
        except Exception as exc:  # noqa: BLE001 -- GitHub may have taken it (§ 4.3)
            raise publisher.OutcomeUnknown(
                f"the upload stopped on {type(exc).__name__}") from None
        except BaseException:
            # Stopped mid-upload -- Ctrl-C, SystemExit: GitHub may have taken
            # it, so nothing is put back (§ 4.6), and the stop goes on up.
            interrupted = True
            raise
    except publisher.OutcomeUnknown:
        if bin_the_copy():
            gathered.append(Notice(say("notice.publishing.kept_copy_unknown"), Site.UNKNOWN))
        raise
    except BaseException:
        if moved is not None and not interrupted:
            captured(moved.put_back)   # a failure here is raised in place of the original
        raise
    def forget_the_starter() -> None:
        # PRESS-0126 § 4.5: the publish landed, so the starter is on the web.
        try:
            starter.mark_published(folder)
        except OSError:
            notify(store.StoreNotice("notice.publishing.starter_kept"), stacklevel=2)

    def forget_the_import() -> None:
        # PRESS-0422: and so is a site an import brought in.
        try:
            (Path(folder) / IMPORTED).unlink(missing_ok=True)
        except OSError:
            notify(store.StoreNotice("notice.publishing.import_kept"), stacklevel=2)

    captured(forget_the_starter)
    captured(forget_the_import)
    return Published(outcome, bin_the_copy())


@dataclass
class _Moved:
    published: str                  # the address now published
    copy: list[Path]                # the drafts to bin once published; may be empty
    put_back: Callable[[], None]


def _refuse(folder: Path, saved: settings.Settings, key: str,
            transport: publisher.Transport | None, *, taking_over: bool = False) -> None:
    """The refusals a press makes before it builds, which write nothing. Both
    are about a GitHub repository, so a site on another host skips them
    (PRESS-0354 § 4.2)."""
    if saved.host != "github":
        return
    if takeover.owed(folder) and not taking_over:    # PRESS-0333 § 4.5
        raise TakeoverOwed("the site is still built by GitHub Actions")
    # PRESS-0126 § 4.5: the starter's first publish, whether or not
    # emptying, refuses where the repository holds a site, until the user
    # agrees to replace it. The fold is PRESS-0009 § 4.4's.
    if starter.unpublished(folder) and not starter.replace_agreed(folder) and any(
            settings.root_key(name) in A_SITE
            for name in publisher.root_entries(saved, key, transport)):
        raise WouldReplaceASite("the repository already holds a site")


def _refuse_kept(folder: Path, saved: settings.Settings, built: Path) -> None:
    """PRESS-0197 § 4.7: the Publisher leaves a kept folder alone, so a build
    into `built` filling one would be dropped in silence."""
    kept = {settings.root_key(name): name.rstrip("/") for name in saved.untouchable}
    produced = {name.casefold() for name in builder.roots_produced(folder)}
    for child in sorted(built.iterdir()):
        if child.name.casefold() in produced and child.name.casefold() in kept:
            folder_name = kept[child.name.casefold()]
            raise KeptFolderBuilt(f"the build fills {folder_name}, which Settings keeps",
                                  folder_name)


def _guard(folder: Path, saved: settings.Settings, key: str,
           transport: publisher.Transport | None) -> None:
    """Design rule 9: a site whose journal is on, when no published entry
    would remain. It guards a Store that lost its entries, so it passes where
    Pressless can see there were none to lose (PRESS-0358): a starter's first
    publish, and a site whose last build wrote no entry page. A site folder
    never built into shows nothing, so the repository is read instead, and
    one holding no entry page passes too: a site started blank (PRESS-0446)."""
    if not store.journal_on(folder) or store.list_slugs(folder, draft=False):
        return
    if starter.unpublished(folder) or builder.built_without_entries(saved.site_folder):
        return
    if not builder.built_into(saved.site_folder) and not any(
            builder.is_entry_page(path)
            for path in hosts.for_site(saved).remote_paths(saved, key, transport)):
        return
    raise NothingToPublish("no published entry would remain")


@dataclass(frozen=True)
class Preview:
    """What a press would change on the site (PRESS-0345 § 4.2)."""
    pages: dict[str, str]   # each HTML page it would write: its path, and its title
    added: int              # the other files it would write
    removed: int            # every file it would delete
    # PRESS-0354 § 4.5: how often a host with a limit was published to lately,
    # in words, and whether that is near the limit; "" where there is none.
    allowance: str = ""
    warn: bool = False


def preview(folder: Path, saved: settings.Settings, key: str, *,
            entry: str | None = None,
            page: builder.Html | builder.WaitingLook | None = None,
            transport: publisher.Transport | None = None) -> Preview:
    """PRESS-0345 § 4.2: build as if `entry` or `page` were pressed, the
    waiting look among pages (PRESS-0196 § 4.4), into a
    scratch folder with photographs named rather than resized, and plan the
    publish of that. Nothing in the Store or the site folder changes, and the
    scratch folder goes whatever happens. Raises as the press would."""
    folder = Path(folder)
    if entry is not None and not store.journal_on(folder):   # PRESS-0214 § 4.3
        raise JournalOff("the journal is off")
    _refuse(folder, saved, key, transport)
    if entry is None:   # pressing an entry publishes it, so one would remain
        _guard(folder, saved, key, transport)
    change = _going(folder, entry).published if entry is not None else page
    scratch = Path(tempfile.mkdtemp(prefix="press-plan-", dir=folder))
    try:
        into = scratch / "site"
        built = builder.build(folder, saved, into, change=change, photographs=False)
        _refuse_kept(folder, saved, into)
        planned = hosts.for_site(saved).plan(saved, into, key, transport,
                                             named=frozenset(built.named))
        # The source copy holds HTML too, but no page a reader opens.
        pages = {path: _title(into / path, path) for path in planned.uploaded
                 if path.endswith(".html") and not path.startswith(builder.SOURCE_COPY)}
        return Preview(pages, len(planned.uploaded) - len(pages), len(planned.removed),
                       *_allowance(saved, key, transport))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


ALLOWANCE_WARNING = 15     # publishes in 30 days from which the preview warns


def _allowance(saved: settings.Settings, key: str,
               transport: publisher.Transport | None) -> tuple[str, bool]:
    """PRESS-0354 § 4.5's count line, and PRESS-0503's warning where the host
    keeps the site private; whether the line warns. A read that fails leaves
    its part out or says so, and the preview carries on; publishing is never
    refused."""
    host = hosts.for_site(saved)
    said, warn = _count_line(host, saved, key, transport)
    if said == say("publishing.allowance.unknown"):
        return said, warn   # the host did not answer: not asked twice, nor waited on twice
    try:
        private = host.kept_private(saved, key, transport)
    except publisher.PublishError:
        private = False     # the warning is left out; the publish is never refused
    if private:
        return " ".join(filter(None, (said, say("publishing.private")))), True
    return said, warn


def _count_line(host: hosts.Host, saved: settings.Settings, key: str,
                transport: publisher.Transport | None) -> tuple[str, bool]:
    """§ 4.5: the count's line and whether it warns; a count that fails is said."""
    try:
        count = host.recent_publishes(saved, key, transport)
    except publisher.PublishError:
        return say("publishing.allowance.unknown"), False
    if count is None:
        return "", False
    said = say_count(count, "publishing.allowance_one", "publishing.allowance")
    if count >= ALLOWANCE_WARNING:
        return f"{said} {say('publishing.allowance.warning')}", True
    return said, False


def _title(page: Path, path: str) -> str:
    """The page's <title>, or its path where it has none."""
    found = re.search(r"<title>(.*?)</title>", page.read_text(encoding="utf-8"), re.S | re.I)
    title = html.unescape(found.group(1)).strip() if found else ""
    return title or path


@dataclasses.dataclass(frozen=True)
class _Going:
    """What § 4.3 step 1 would publish for a draft, read and not written: the
    entry as it goes on the site, and what it replaces there (PRESS-0345 § 4.2
    reads it too, so a preview builds the entry a press publishes)."""
    path: Path                         # the draft's file
    draft: store.Entry
    published: store.Entry             # as it goes on the site
    over: str                          # "published", "demoted" or "" (a new entry)
    demoted_path: Path | None = None   # for "demoted"
    remembered: store.Entry | None = None  # for "published": what it replaces


def _going(folder: Path, entry: str) -> _Going:
    path = store.path_for(folder, entry, draft=True)
    draft = store.read(path)
    stripped = tuple(field for field in draft.extra
                     if field[0] not in (editor.REPLACES, UNDONE))
    named = editor.replaces_field(draft)

    if named is not None and named in store.list_slugs(folder, draft=False):
        remembered = store.read(store.path_for(folder, named, draft=False))
        return _Going(path, draft, dataclasses.replace(
            draft, slug=named, date=remembered.date, extra=stripped), "published",
            remembered=remembered)

    # PRESS-0015 § 4.5: a draft whose `Replaces` names a draft carrying the mark
    # is a working copy of the entry undo demoted. The mark is what makes this
    # safe -- without it any draft naming another would publish over it.
    if named is not None and named in store.list_slugs(folder, draft=True):
        demoted_path = store.path_for(folder, named, draft=True)
        demoted = store.read(demoted_path)
        if any(name == UNDONE for name, _ in demoted.extra):
            return _Going(path, draft, dataclasses.replace(
                draft, slug=named, date=demoted.date, extra=stripped), "demoted",
                demoted_path=demoted_path)

    # A draft carrying the mark keeps its date: § 2 item 3's branch would
    # otherwise date an entry from years ago to today and put it at the top of
    # his site (PRESS-0015 § 4.5).
    marked = any(name == UNDONE for name, _ in draft.extra)
    dated = draft.date if marked else _now().replace(microsecond=0)
    return _Going(path, draft, dataclasses.replace(draft, date=dated, extra=stripped), "")


def _move(folder: Path, entry: str | None) -> _Moved | None:
    """§ 4.3 step 1, as _going decides it."""
    if entry is None:
        return None
    going = _going(folder, entry)
    slug = going.published.slug

    if going.over == "published":
        remembered = going.remembered
        store.write(folder, going.published, draft=False)
        return _Moved(slug, [going.path], lambda: store.write(folder, remembered, draft=False))

    if going.over == "demoted":
        store.write(folder, going.published, draft=False)
        # Nothing else removes a file the Store did not hold before, so the
        # put-back bins what was just written and leaves his two drafts as
        # they were (§ 4.5).
        return _Moved(slug, [going.path, going.demoted_path],
                      lambda: store.move_to_bin(
                          folder, store.path_for(folder, slug, draft=False)))

    store.write(folder, going.published, draft=True)
    try:
        store.publish(folder, entry)
    except BaseException:
        # Nothing is recorded to put back yet, so the rewrite is undone here; a
        # failure writing it back is raised in its place (PRESS-0135).
        store.write(folder, going.draft, draft=True)
        raise

    def put_back() -> None:
        store.unpublish(folder, entry)
        store.write(folder, going.draft, draft=True)

    return _Moved(entry, [], put_back)


def register(face: Face, folder: Path, *,
             transport: publisher.Transport | None = None) -> None:
    """Add `POST /publish` to `face` (§ 4.2)."""
    folder = Path(folder)
    face.add_page("POST", "/publish",
                  lambda request: _publish(face, folder, request, transport))
    # PRESS-0345 § 4.3: what a press would change, asked before it runs.
    face.add_page("POST", PLAN_ADDRESS,
                  lambda request: _plan(face, folder, request, transport))
    # PRESS-0353 § 4.3: Your site's Publish, the whole site as it stands.
    face.add_page("POST", SITE_ADDRESS,
                  lambda request: _publish_site(face, folder, transport))
    face.add_page("GET", REPLACE_ADDRESS, lambda request: _replace(face, folder, request))
    face.add_page("POST", REPLACE_ADDRESS, lambda request: _replace(face, folder, request))
    face.add_page("GET", TAKEOVER_ADDRESS,
                  lambda request: _takeover_page(face, folder, transport))
    face.add_page("POST", TAKEOVER_ADDRESS,
                  lambda request: _take_over(face, folder, transport))


def settings_and_key(folder: Path, gathered: Callable) -> tuple[settings.Settings, str]:
    """Settings, loaded through `gathered`, and the publishing key, fetched
    where the press runs so the key never reaches its caller (PRESS-0337
    § 4.7). Every press reads them through here."""
    saved = gathered(lambda: settings.load(folder))
    return saved, key_for(folder, saved)


def key_for(folder: Path, saved: settings.Settings) -> str:
    """The key the site's host takes: GitHub's key or sign-in, or the Netlify
    pass (PRESS-0354 § 4.3 step 5)."""
    if saved.host == "netlify":
        return netlify_setup.token(folder, saved.credentials.store,
                                   saved.credentials.netlify_account or "")
    return github_setup.token(folder, saved.credentials.store,
                              saved.credentials.github_account)


def press_preview(folder: Path, *, entry: str | None = None,
                  page: tuple[str, str] | None = None, look: bool = False,
                  transport: publisher.Transport | None = None) -> Preview:
    """PRESS-0345 § 4.3: the preview of pressing the entry `entry`, or the page
    or part `page` (kind, name) as its waiting copy holds it, or the waiting
    look where `look` (PRESS-0196 § 4.4), or the site as it stands. Writes
    nothing."""
    saved, key = settings_and_key(folder, lambda step: step())
    if entry is not None:
        return preview(folder, saved, key, entry=entry, transport=transport)
    held: builder.Html | builder.WaitingLook | None = None
    if look and store.look_waits(folder):
        held = builder.WAITING_LOOK
    elif page is not None:
        waiting = store.html_path_for(folder, *page, waiting=True)
        if waiting.is_file():
            held = builder.Html(*page, store.read_html(waiting))
    return preview(folder, saved, key, page=held, transport=transport)


def _plan(face: Face, folder: Path, request: Request,
          transport: publisher.Transport | None) -> Reply:
    """PRESS-0345 § 4.3: `press_preview` for the entry `slug`, or the page or part
    `kind` and `name`, or the waiting look where it names `look` (PRESS-0196
    § 4.4), or the site where the form names none (PRESS-0353 § 4.3). The
    editor saves first, so the Store holds what would be pressed.
    It builds under editor.LOCK, as a press does (PRESS-0013 § 4.1)."""
    form = {name: values[0]
            for name, values in request.form(blanks=True, strict=True).items()}
    try:
        with editor.LOCK:
            if "slug" in form:
                shown = press_preview(folder, entry=form["slug"], transport=transport)
            elif "look" in form:     # PRESS-0196 § 4.4
                shown = press_preview(folder, look=True, transport=transport)
            elif "kind" in form or "name" in form:
                shown = press_preview(folder, page=(form.get("kind", ""), form.get("name", "")),
                             transport=transport)
            else:
                shown = press_preview(folder, transport=transport)
    except Exception as exc:  # noqa: BLE001 -- every failure is shown as a press's is
        failure = press_failure(face, exc)
        return Reply(json.dumps({"failure": failure}).encode("utf-8"), "application/json")
    return Reply(json.dumps({
        "failure": None, "pages": sorted(shown.pages.values()),
        "added": shown.added, "removed": shown.removed,
        "allowance": shown.allowance, "warn": shown.warn,
    }).encode("utf-8"), "application/json")


def _publish(face: Face, folder: Path, request: Request,
             transport: publisher.Transport | None) -> Reply:
    """§ 4.2, run as a press (PRESS-0235 § 4.4)."""
    fields = request.form(blanks=True, strict=True)
    form = {name: values[0] for name, values in fields.items()}

    def busy(said: str) -> Reply:
        """Nothing saved: the page keeps the file it posted (PRESS-0235 § 4.4)."""
        return Reply(json.dumps({
            "published": False, "slug": form.get("slug", ""),
            "draft": form.get("draft") == "1", "base": form.get("base", ""),
            "failure": None, "notices": "", "busy": True, "said": said,
        }).encode("utf-8"), "application/json")

    return pressing.run(pressing.PUBLISH, busy,
                        lambda told: _pressed(face, folder, form, transport, told))


def _publish_site(face: Face, folder: Path,
                  transport: publisher.Transport | None) -> Reply:
    """PRESS-0353 § 4.3: `press_site`, run as a press (PRESS-0235 § 4.4)."""

    def busy(said: str) -> Reply:
        return Reply(json.dumps({"published": False, "failure": None, "notices": "",
                                 "busy": True, "said": said}).encode("utf-8"),
                     "application/json")

    def press(told: Callable[[pressing.Outcome], None]) -> Reply:
        notices: list[str | Notice] = []
        with editor.LOCK:
            try:
                result = press_site(folder, capture=face.capture, notices=notices,
                                    transport=transport)
            except Exception as exc:  # noqa: BLE001 -- every failure is shown on the screen
                failure: str | None = press_failure(face, exc)
            else:
                failure = None
                if result.copy_kept:
                    notices.append(Notice(say("notice.publishing.kept_copy"), Site.UPDATED))
        told(pressing.ended(pressing.PUBLISH, failure is None, failure))
        return Reply(json.dumps({"published": failure is None, "failure": failure,
                                 "notices": render_notices(notices), "busy": False,
                                 }).encode("utf-8"), "application/json")

    return pressing.run(pressing.PUBLISH, busy, press)


def press_entry(folder: Path, form: dict[str, str], *,
                capture: Callable[[], AbstractContextManager[list[str]]] = nothing_captured,
                notices: list[str | Notice] | None = None,
                transport: publisher.Transport | None = None,
                noted: Callable[[str], None] = lambda _line: None
                ) -> tuple[store.Entry, Published]:
    """§ 4.2's press: save the form, then publish the entry it wrote. Raises
    editor.SAVE_FAILURES from the save, or what `publish` raises. The caller
    holds editor.LOCK (PRESS-0337 § 4.7)."""
    gathered = notices if notices is not None else []
    written, _ = gatherer(capture, gathered)(lambda: editor.save(folder, form))
    return written, _press_written(folder, written, capture=capture, notices=gathered,
                                   transport=transport, noted=noted)


def _press_written(folder: Path, written: store.Entry, *,
                   capture: Callable[[], AbstractContextManager[list[str]]],
                   notices: list, transport: publisher.Transport | None,
                   noted: Callable[[str], None] = lambda _line: None) -> Published:
    """`press_entry` after its save, which the screen's press splits from the
    save to answer each failure differently."""
    saved, key = settings_and_key(folder, gatherer(capture, notices))
    return publish(folder, saved, key, entry=written.slug, capture=capture,
                   notices=notices, transport=transport, noted=noted)


def press_site(folder: Path, *,
               capture: Callable[[], AbstractContextManager[list[str]]] = nothing_captured,
               notices: list[str | Notice] | None = None,
               transport: publisher.Transport | None = None) -> Published:
    """The whole site as the Store holds it, published with the key fetched
    here. The caller holds editor.LOCK (PRESS-0337 § 4.7)."""
    gathered = notices if notices is not None else []
    saved, key = settings_and_key(folder, gatherer(capture, gathered))
    return publish(folder, saved, key, entry=None, capture=capture, notices=gathered,
                   transport=transport)


def _pressed(face: Face, folder: Path, form: dict[str, str],
             transport: publisher.Transport | None,
             told: Callable[[pressing.Outcome], None]) -> Reply:
    notices: list[str] = []

    gathered = gatherer(face.capture, notices)

    with editor.LOCK:
        try:
            written, _ = gathered(lambda: editor.save(folder, form))
        except editor.SAVE_FAILURES as exc:
            failed = face.fail(exc, publishing=False)
            told(pressing.ended(pressing.PUBLISH, False, failed))
            body = render_notices(notices) + failed
            return Reply(body.encode("utf-8"), "text/html; charset=utf-8", status=409)

        try:
            result = _press_written(folder, written, capture=face.capture, notices=notices,
                                    transport=transport, noted=face.note)
        except Exception as exc:  # noqa: BLE001 -- every failure is shown beside the save
            failure: str | None = press_failure(face, exc)
            published = False
        else:
            failure = None
            published = True
            if result.copy_kept:
                notices.append(Notice(say("notice.publishing.kept_copy"), Site.UPDATED))
        told(pressing.ended(pressing.PUBLISH, published, failure))
        slug, draft, base = gathered(lambda: _left(folder, written))

    return Reply(json.dumps({
        "published": published, "slug": slug, "draft": draft, "base": base,
        "failure": failure, "notices": render_notices(notices), "busy": False,
        # PRESS-0346 § 4.5: what was pressed, so the entry's views stay in step.
        "body": written.body, "outline": editor.outline(written.body),
    }).encode("utf-8"), "application/json")


def _left(folder: Path, written: store.Entry) -> tuple[str, bool, str]:
    """The file the page saves to next, read from disk (§ 4.2): the working copy
    of the published entry where one is left, else the published entry, else
    the draft."""
    published = store.list_slugs(folder, draft=False)
    named = editor.replaces_field(written)
    target = named if named in published else written.slug
    if target in published:
        try:
            copy = editor.working_copy(folder, target)
        except editor.TooManyCopies:
            copy = None
        if copy is None:
            return target, False, _digest(store.path_for(folder, target, draft=False))
        return copy, True, _digest(store.path_for(folder, copy, draft=True))
    return written.slug, True, _digest(store.path_for(folder, written.slug, draft=True))


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _replace(face: Face, folder: Path, request: Request) -> str:
    """PRESS-0126 § 4.5: the user's say-so to replace the site on GitHub. It
    trims the untouchable list as asked and records the say-so in the marker,
    which stays until a publish lands (PRESS-0393). It publishes nothing: a
    refused publish put its change back, so the next one carries it."""
    with editor.LOCK, face.capture() as notices:
        body = _replace_page(face, folder, request)
    return render_notices(notices) + body


def _replace_page(face: Face, folder: Path, request: Request) -> str:
    e = html.escape
    if not starter.unpublished(folder):
        return (f"<h1>{say('publishing.nothing.heading')}</h1><p>{say('publishing.nothing')} "
                f'<a href="/">{say("face.your_site")}</a></p>')
    try:
        saved = settings.load(folder)
    except (settings.NotSetUp, settings.SettingsError) as exc:
        return face.fail(exc, publishing=False)
    hint = ""
    if request.method == "POST":
        fields = request.form(blanks=True)
        typed = (fields.get("repository") or [""])[0].strip()
        if typed == saved.repository:
            keep = set(fields.get("keep", []))
            kept = tuple(entry for entry in saved.untouchable if entry in keep)
            try:
                if kept != saved.untouchable:
                    settings.save(folder, dataclasses.replace(saved, untouchable=kept))
                starter.agree_to_replace(folder)
            except (settings.SettingsError, OSError) as exc:
                return face.fail(exc, publishing=False)
            pressing.forget()  # PRESS-0272: this answers the refusal's box
            return (f"<h1>{say('publishing.ready.heading')}</h1>"
                    f"<p>{say('publishing.ready', repository=e(saved.repository))}</p>"
                    f'<p class="nav"><a href="/">{say("face.your_site")}</a></p>')
        hint = message_box("repository-hint", say("publishing.hint"), focus="repository")
    boxes = "".join(
        f'<li><label><input type="checkbox" name="keep" value="{e(entry, quote=True)}" '
        f"checked> {e(entry)}</label></li>" for entry in saved.untouchable)
    left = (f"<p>{say('publishing.keep')}</p><ul>{boxes}</ul>" if boxes
            else f"<p>{say('publishing.keep_none')}</p>")
    return (f"<h1>{say('publishing.replace')}</h1>"
            f"<p>{say('publishing.replace.intro', repository=e(saved.repository))}</p>"
            f'<form method="post" action="{REPLACE_ADDRESS}">{left}'
            f"<p><label>{say('publishing.replace.confirm', repository=e(saved.repository))} "
            '<input type="text" name="repository" autocomplete="off"></label></p>'
            f"{hint}<p><button>{say('publishing.replace.button')}</button></p></form>")


# ------------------------------------------------------- PRESS-0333 § 4.5 ----


def _takeover_page(face: Face, folder: Path, transport: publisher.Transport | None,
                   hint: str = "") -> str:
    """What will change, a link to remove each build file, and the go-ahead."""
    if not takeover.owed(folder):
        return (f"<h1>{say('publishing.nothing.heading')}</h1><p>{say('publishing.nothing')} "
                f'<a href="/">{say("face.your_site")}</a></p>')
    e = html.escape
    try:
        saved, key = settings_and_key(folder, lambda step: step())
        shown = publisher.pages(saved.repository, key, transport)
        # Read while the page loads, so within what a browser waits for (PRESS-0490).
        files = takeover.build_files(folder, saved, key, shown, transport,
                                     longest_reset_wait=publisher.PAGE_RESET_WAIT_SECONDS)
        branch = publisher.default_branch(saved.repository, key, transport)
        entries = publisher.root_entries(saved, key, transport)
    except Exception as exc:  # noqa: BLE001 -- every failure is shown on the page
        return press_failure(face, exc)
    stale = any(entry.casefold() == publisher.CNAME.casefold() for entry in entries)
    rows = takeover.change_rows(takeover.named(folder) or files, saved.site_address, shown,
                                stale and not shown.domain)
    links = "".join(
        f'<li><a href="{e(_delete_link(saved.repository, branch, name), quote=True)}" '
        f'target="_blank" rel="noopener">'
        f"{say('publishing.takeover.delete', file=e(name))}</a></li>" for name in files)
    removing = (f"<p>{say('publishing.takeover.steps')}</p><ul>{links}</ul>" if files
                else f"<p>{say('publishing.takeover.removed')}</p>")
    return (f"<h1>{say('publishing.takeover')}</h1>" + hint
            + f"<p>{say('publishing.takeover.intro', repository=e(saved.repository))}</p><ul>"
            + "".join(f"<li>{row}</li>" for row in rows) + "</ul>" + removing
            + f'<form method="post" action="{TAKEOVER_ADDRESS}">'
            + f"<p><button>{say('publishing.takeover.button')}</button></p>"
            + '<p class="press-status" role="status"></p></form>'
            + f"<script>{_WORKING_SCRIPT}</script>")


# PRESS-0339: the takeover publishes before its page answers, which can take a
# minute, so the press says so at once. The button goes off after the submit
# event, once the form's data is taken.
_WORKING_SCRIPT = """(() => {
  const form = document.currentScript.previousElementSibling;
  form.addEventListener("submit", () => {
    form.querySelector("[role=status]").textContent = say("script.press.publishing");
    setTimeout(() => { form.querySelector("button").disabled = true; });
  });
})();"""


def _delete_link(repository: str, branch: str, path: str) -> str:
    """GitHub's own page for removing a file: a workflow file changes only with a
    permission Pressless does not hold, and the person's own sign-in has it."""
    quoted = "/".join(urllib.parse.quote(part, safe="") for part in
                      (*repository.split("/"), "delete", *branch.split("/"), *path.split("/")))
    return f"https://github.com/{quoted}"


def _take_over(face: Face, folder: Path, transport: publisher.Transport | None) -> str:
    """§ 4.5's POST, run as a press."""
    def busy(said: str) -> str:
        return message_box("takeover-hint", html.escape(said))

    return pressing.run(pressing.PUBLISH, busy,
                        lambda told: _takeover_pressed(face, folder, transport, told))


def _takeover_pressed(face: Face, folder: Path, transport: publisher.Transport | None,
                      told: Callable[[pressing.Outcome], None]) -> str:
    if not takeover.owed(folder):
        told(pressing.quiet())      # nothing was owed, so nothing was published
        return _takeover_page(face, folder, transport)
    notices: list[str | Notice] = []
    gathered = gatherer(face.capture, notices)
    left_undone = ""    # the sentence a failure after the publish adds

    def stopped(exc: BaseException) -> str:
        failed = press_failure(face, exc) + left_undone
        told(pressing.ended(pressing.PUBLISH, False, failed))
        return render_notices(notices) + failed

    with editor.LOCK:
        try:
            saved, key = settings_and_key(folder, gathered)
            shown = publisher.pages(saved.repository, key, transport)                 # step 1
            if takeover.build_files(folder, saved, key, shown, transport):
                hint = message_box("takeover-hint", say("publishing.takeover.still_there"))
                told(pressing.ended(pressing.PUBLISH, False, hint))
                return _takeover_page(face, folder, transport, hint)
            final = dataclasses.replace(                                              # step 3
                saved, untouchable=publisher.kept_on_a_branch(saved.untouchable, shown.domain))
            if final != saved:
                gathered(lambda: settings.save(folder, final))
            if not shown.built_elsewhere:
                if shown.serves_root:
                    # Step 5 may have switched Pages and stopped before its
                    # build was asked for; the marker says it never finished.
                    publisher.request_build(final.repository, key, transport)
                gathered(lambda: takeover.unmark(folder))
                told(pressing.quiet())      # the switch was made elsewhere
                return f"<p>{say(_already_key(shown))}</p>"
            published = publish(folder, final, key, entry=None, taking_over=True,     # step 4
                                capture=face.capture, notices=notices, transport=transport)
            left_undone = f"<p>{say('publishing.takeover.not_switched')}</p>"
            publisher.switch_pages_to_branch(final.repository, key, shown.domain,     # step 5
                                             transport)
            left_undone = ""
            files = takeover.named(folder)
            # kept_on_a_branch folds case, so the removed CNAME may be lower case.
            stale = any(path.casefold() == publisher.CNAME.casefold()
                        for path in published.outcome.removed)
            gathered(lambda: _forget_the_takeover(folder))                           # step 6
        except Exception as exc:  # noqa: BLE001 -- every failure is shown on the page
            return stopped(exc)
    told(pressing.ended(pressing.PUBLISH, True))
    return render_notices(notices) + _takeover_report(final, shown, files, stale,
                                                      published.outcome)


def _forget_the_takeover(folder: Path) -> None:
    """Step 6: the site has changed, so a marker that will not go is a notice,
    never a failure; the next press finds the switch made and removes it."""
    try:
        takeover.unmark(folder)
    except OSError:
        notify(store.StoreNotice("notice.publishing.takeover_kept"), stacklevel=2)


def _already_key(shown: publisher.Pages) -> str:
    if not shown.on:
        return "publishing.takeover.already.off"
    return ("publishing.takeover.already.root" if shown.serves_root
            else "publishing.takeover.already.elsewhere")


def _takeover_report(final: settings.Settings, shown: publisher.Pages, files: tuple[str, ...],
                     stale: bool, outcome: publisher.Outcome) -> str:
    """Step 6: what changed, told afterwards (INV-14). `shown` is Pages before the switch."""
    e = html.escape
    domain = shown.domain
    rows = [say("publishing.takeover.done.pages")]
    rows += [say("publishing.takeover.done.file", file=f"<code>{e(name)}</code>") for name in files]
    rows.append(say("publishing.takeover.done.address", address=e(final.site_address)))
    if shown.branch:
        rows.append(say("publishing.takeover.done.branch",
                        branch=f"<code>{e(shown.branch)}</code>"))
    if domain:
        rows.append(say("publishing.takeover.done.domain", domain=e(domain)))
    rows.append(say("publishing.takeover.done.added"))
    if domain:
        rows.append(say("publishing.takeover.done.added_domain"))
    if stale:
        rows.append(say("publishing.takeover.done.stale"))
    uploaded, removed = len(outcome.uploaded), len(outcome.removed)
    rows.append(say("publishing.takeover.done.earlier") if not outcome.commit else say(
        "publishing.takeover.done.counts",
        uploaded=say_count(uploaded, "publishing.takeover.done.uploaded.one",
                           "publishing.takeover.done.uploaded.many"),
        removed=say_count(removed, "publishing.takeover.done.removed.one",
                          "publishing.takeover.done.removed.many")))
    return (f"<h1>{say('publishing.takeover.done.heading')}</h1><ul>"
            + "".join(f"<li>{row}</li>" for row in rows) + "</ul>"
            + f"<p>{say('publishing.takeover.done.wait')}</p>"
            + f'<p class="nav"><a href="/">{say("face.your_site")}</a></p>')

