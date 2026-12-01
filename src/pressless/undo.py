"""Undo: one step back, ending with the site and his files agreeing (PRESS-0015).

The Face owns the order (docs/design.md rule 1): empty the fetch area, fetch the
state before the current commit, read it whole, reconcile the Store with it, then
publish. A definite failure runs the reversals recorded so far, so his files are
never left part old and part new; an upload whose outcome is unknown leaves the
Store as undo made it, because GitHub may already show the older state
(docs/specs/PRESS-0015-undo.md § 4.3).
"""
from __future__ import annotations

import contextlib
import dataclasses
import json
import shutil
import threading
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import NamedTuple

from pressless import (
    builder,
    editor,
    hosts,
    look,
    pressing,
    publisher,
    publishing,
    settings,
    store,
)
from pressless.face import (
    SENTENCES,
    Face,
    Reply,
    Sentence,
    Site,
    gatherer,
    nothing_captured,
    render_notices,
)
from pressless.notices import notify
from pressless.words import say, say_count

FETCH_FOLDER = "fetch"      # inside Pressless's own folder; emptied when the sequence ends
CONTENT = builder.SOURCE_COPY   # the prefix fetched (PRESS-0008 § 4.7)
KEPT_SUFFIX = "-before-undo"


class NothingToUndo(Exception):
    """The state before holds no `content/` (§ 3 decision 5)."""


class FetchAreaInUse(Exception):
    """Step 1 left something in the fetch area: on Windows, a file another
    program holds open (§ 4.3)."""


# Added here rather than in face.py, which cannot import this module back.
SENTENCES[NothingToUndo] = Sentence(
    "failure.undo.NothingToUndo.what",
    Site.UNCHANGED,
    "failure.undo.NothingToUndo.next",
)
SENTENCES[FetchAreaInUse] = Sentence(
    "failure.undo.FetchAreaInUse.what",
    Site.UNCHANGED,
    "failure.undo.FetchAreaInUse.next",
)


@dataclass(frozen=True)
class Undone:
    outcome: publisher.Outcome
    restored: tuple[str, ...]  # addresses the fetched state put back
    demoted: tuple[str, ...]   # entries turned back into drafts
    kept: tuple[str, ...]      # addresses his own versions were kept under
    waiting: tuple[str, ...] = ()   # fixed pages taken off the site, kept waiting
    # PRESS-0354 § 4.6: the host put its earlier version back, so what the
    # Store keeps beyond it reaches the site with the next publish.
    put_back: bool = False


def undo(folder: Path, saved: settings.Settings, key: str, *,
         capture: Callable[[], AbstractContextManager[list[str]]] = nothing_captured,
         notices: list[str] | None = None,
         transport: publisher.Transport | None = None) -> Undone:
    """§ 4.3: empty, fetch, refuse a first publish, read whole, reconcile, publish.

    `capture` wraps the read and the reconcile and nothing else (§ 4.1): both are
    long runs of Store calls that emit a StoreNotice only a capturing caller
    sees, and the fetch emits none.
    """
    folder = Path(folder)
    gathered = notices if notices is not None else []

    captured = gatherer(capture, gathered)

    host = hosts.for_site(saved)
    with fetch_area(folder) as fetch:                                    # steps 1 and 7
        fetched = host.fetch_previous(saved, key, fetch, CONTENT, transport)  # step 2
        if not fetched.paths:                                            # step 3
            raise NothingToUndo("the state before this commit holds no site")

        state = captured(lambda: read_state(fetch, fetched.paths))       # step 4
        reversals: list[Callable[[], None]] = []
        uploading = False
        try:
            changed = captured(lambda: reconcile(folder, state, reversals))   # step 5
            uploading = True
            # A host that keeps earlier versions puts one back; GitHub has the
            # reconciled Store published (PRESS-0354 § 4.2, § 4.6).
            outcome = host.step_back(saved, key, fetched, transport)    # step 6
            put_back = outcome is not None
            if outcome is None:
                outcome = publishing.publish(
                    folder, saved, key, entry=None, emptying=True,
                    capture=capture, notices=gathered, transport=transport).outcome
        except publisher.OutcomeUnknown:
            # The Store stays as undo made it: GitHub may have taken the change,
            # and his files must not disagree with a site that may already show
            # the older state (§ 4.3).
            raise
        except BaseException as stopped:
            if uploading and not isinstance(stopped, Exception):
                # Ctrl-C or SystemExit from step 6 on: publish passes it on as
                # itself, not as OutcomeUnknown, and GitHub may have taken the
                # change just the same (§ 4.3).
                raise
            # A failure while reversing is raised in place of the original, so he
            # is told something is wrong with his files rather than only with
            # GitHub (§ 4.3).
            captured(lambda: reverse(reversals))
            raise

    return Undone(outcome, tuple(changed.restored),
                  tuple(changed.demoted), tuple(changed.kept), tuple(changed.waiting),
                  put_back)


def empty_fetch(fetch: Path) -> None:
    """§ 4.3 steps 1 and 7. Undo never reads a fetch area it did not just create:
    PRESS-0009 § 4.5 leaves a window where a failed fetch leaves the folder part
    old and part new, and says this item must not assume otherwise. So
    anything left in it -- a file another program holds open on Windows --
    raises FetchAreaInUse rather than being read."""
    shutil.rmtree(fetch, ignore_errors=True)
    fetch.mkdir(parents=True, exist_ok=True)
    if any(fetch.iterdir()):
        raise FetchAreaInUse("the fetch area could not be emptied")


# Held for the length of each sequence in the fetch area. editor.LOCK does not
# serve: the takeover page reads the build files from a GET, which holds no
# editor.LOCK, and emptied the area under an undo in it (PRESS-0474). Taken
# before any capture, never inside one.
_FETCH_LOCK = threading.RLock()


@contextlib.contextmanager
def fetch_area(folder: Path) -> Iterator[Path]:
    """The fetch area in `folder` for the length of a sequence, held from every
    other: emptied before (`empty_fetch`, which may raise) and quietly after.
    Undo, a take-in and a takeover's read all use it."""
    fetch = Path(folder) / FETCH_FOLDER
    with _FETCH_LOCK:
        empty_fetch(fetch)
        try:
            yield fetch
        finally:
            empty_fetch_quietly(fetch)


def empty_fetch_quietly(fetch: Path) -> None:
    """`empty_fetch` at the end of a sequence, never raised: the next fetch
    empties the area again and reads nothing it finds, and a raise here would
    replace what the sequence did, such as a publish that landed reported as
    failing (§ 4.3). Undo, a take-in and a takeover's read all end so."""
    try:
        empty_fetch(fetch)
    except (OSError, FetchAreaInUse):
        pass


# --------------------------------------------------------------- reading ---


class _ForwardsFile(NamedTuple):
    path_for: Callable[[Path], Path]
    read: Callable[[Path], dict[str, str]]
    write: Callable[[Path, dict[str, str]], None]


# Each forwards file the Store holds, by its name: where it sits, its reader
# and its writer (PRESS-0182 § 4.4, PRESS-0195 § 4.6).
_FORWARDS = {
    store.FORWARDS_FILE: _ForwardsFile(store.forwards_path_for, store.read_forwards,
                                       store.write_forwards),
    store.PAGE_FORWARDS_FILE: _ForwardsFile(store.page_forwards_path_for,
                                            store.read_page_forwards,
                                            store.write_page_forwards),
    store.ADDRESS_FORWARDS_FILE: _ForwardsFile(store.address_forwards_path_for,
                                               store.read_address_forwards,
                                               store.write_address_forwards),
}


@dataclass(frozen=True)
class State:
    """The fetched state, read through the Store's own reader for each kind
    (§ 4.4). Read whole before anything is written, so a file the Store cannot
    read raises with the Store untouched (INV-11)."""
    entries: dict[str, store.Entry] = field(default_factory=dict)
    comments: dict[str, tuple[store.Comment, ...]] = field(default_factory=dict)
    pages: dict[str, str] = field(default_factory=dict)
    furniture: dict[str, str] = field(default_factory=dict)
    templates: dict[str, store.Entry] = field(default_factory=dict)
    # PRESS-0182, PRESS-0195: the fetched forwards files, keyed by name like
    # the other kinds; empty where the fetched state has none.
    forwards: dict[str, dict[str, str]] = field(default_factory=dict)
    # PRESS-0214: the fetched options; {} where the fetched state has none,
    # which is every option at its default.
    options: dict = field(default_factory=dict)
    # PRESS-0213: the fetched identity -- the site has one identity file, so
    # one value; None where the fetched state has none, which keeps the Store's.
    identity: store.Identity | None = None
    # PRESS-0196 § 4.7: the fetched look files by name, as text; empty where
    # the fetched state has none, which keeps the Store's look.
    look: dict[str, str] = field(default_factory=dict)
    # PRESS-0218 § 4.4: the content/ paths read passed over, which a take-in
    # names as not coming across. Undo has no use for them.
    skipped: tuple[str, ...] = ()


def read_state(fetch: Path, paths: tuple[str, ...]) -> State:
    """§ 4.3 step 4, and a take-in's read (PRESS-0218 § 4.2), so the two cannot
    disagree about which `content/` paths are Store files. `paths` are
    repository-relative and the layout under `fetch` is the same strings
    (PRESS-0009 § 4.5), so each file is `fetch / path`. A path outside
    `content/` is not this read's, and is neither read nor skipped."""
    state = State()
    identity = None
    skipped = []
    prefix = CONTENT.rstrip("/")
    for relative in paths:
        parts = PurePosixPath(relative).parts
        if not parts or parts[0] != prefix:
            continue
        if len(parts) != 3:
            skipped.append(relative)
            continue
        kind, name = parts[1], parts[2]
        path = fetch.joinpath(*parts)
        # Each name is put to the Store's own path_for here, while nothing has
        # moved: refused later, in the reconcile, it failed after entries were
        # already written (INV-11, PRESS-0162).
        if kind == store.PUBLISHED_FOLDER and name.endswith(store.FILE_SUFFIX):
            stem = _stem(name, store.FILE_SUFFIX)
            store.path_for(fetch, stem, draft=False)
            state.entries[stem] = store.read(path)
        elif kind == store.COMMENTS_FOLDER and name.endswith(store.COMMENTS_SUFFIX):
            stem = _stem(name, store.COMMENTS_SUFFIX)
            store.comments_path_for(fetch, stem)
            state.comments[stem] = store.read_comments(path)
        elif kind == store.PAGES_FOLDER and name.endswith(store.HTML_SUFFIX):
            stem = _stem(name, store.HTML_SUFFIX)
            store.html_path_for(fetch, store.PAGES_FOLDER, stem)
            state.pages[stem] = store.read_html(path)
        elif kind == store.FURNITURE_FOLDER and name.endswith(store.HTML_SUFFIX):
            stem = _stem(name, store.HTML_SUFFIX)
            store.html_path_for(fetch, store.FURNITURE_FOLDER, stem)
            state.furniture[stem] = store.read_html(path)
        elif kind == store.TEMPLATES_FOLDER and name.endswith(store.FILE_SUFFIX):
            stem = _stem(name, store.FILE_SUFFIX)
            store.template_path_for(fetch, stem)
            state.templates[stem] = store.read(path)
        elif kind == store.FORWARDS_FOLDER and name in _FORWARDS:
            # The fetch area's content/ is laid out as the Store is (PRESS-0182
            # § 4.4); a renamed page's forwards sit beside (PRESS-0195 § 4.6).
            state.forwards[name] = _FORWARDS[name].read(fetch / prefix)
        elif kind == store.OPTIONS_FOLDER and name == store.OPTIONS_FILE:
            state.options.update(store.read_options(fetch / prefix))
        elif kind == store.IDENTITY_FOLDER and name == store.IDENTITY_FILE:
            identity = store.read_identity(fetch / prefix)
        elif kind == store.LOOK_FOLDER and name in store.LOOK_FILES:
            text = store.read_look_file(fetch / prefix, name)
            if text is not None:
                state.look[name] = text
        else:
            skipped.append(relative)
    return dataclasses.replace(state, identity=identity, skipped=tuple(skipped))


def _stem(name: str, suffix: str) -> str:
    return name[: -len(suffix)]


# ----------------------------------------------------------- reconciling ---


@dataclass
class _Changed:
    restored: list[str] = field(default_factory=list)
    demoted: list[str] = field(default_factory=list)
    kept: list[str] = field(default_factory=list)
    waiting: list[str] = field(default_factory=list)


def reconcile(folder: Path, state: State, reversals: list[Callable[[], None]]) -> _Changed:
    """§ 4.4. Every write goes through the Store's own calls, never by copying
    bytes (§ 3 decision 11), and every removal is `store.move_to_bin` (§ 4.7).
    A reversal is recorded after each step succeeds, so a failure part-way
    through a branch undoes exactly the steps that happened (PRESS-0135)."""
    changed = _Changed()
    published = set(store.list_slugs(folder, draft=False))
    drafts = set(store.list_slugs(folder, draft=True))
    # What the reconcile is about to write, which a kept address must not take
    # (§ 4.4): the fetched slugs, and the old addresses its forwards file sends
    # on, restored after the entries.
    reserved = {*state.entries, *state.forwards.get(store.FORWARDS_FILE, {})}

    for slug, fetched in state.entries.items():
        if slug in published:
            _restore_over_published(folder, slug, fetched, reversals, changed, reserved)
        elif slug in drafts:
            _restore_over_draft(folder, slug, fetched, reversals, changed, reserved)
        else:
            store.write(folder, fetched, draft=False)
            reversals.append(_bin_later(folder, slug, draft=False))
            changed.restored.append(slug)

    for slug in sorted(published - set(state.entries)):
        _demote(folder, slug, reversals, changed)

    _restore_other_kinds(folder, state, reversals, changed)
    return changed


def _restore_over_published(folder: Path, slug: str, fetched: store.Entry,
                            reversals: list[Callable[[], None]], changed: _Changed,
                            reserved: set[str]) -> None:
    """The Store publishes it. Nothing where it does not differ; otherwise his
    version is kept as a draft and the fetched entry written over it (§ 4.4)."""
    remembered = store.read(store.path_for(folder, slug, draft=False))
    if remembered == fetched:
        return
    kept = _keep(folder, remembered, slug, reserved, published=True)
    reversals.append(_bin_later(folder, kept, draft=True))
    store.write(folder, fetched, draft=False)
    reversals.append(lambda: store.write(folder, remembered, draft=False))
    changed.kept.append(kept)
    changed.restored.append(slug)


def _restore_over_draft(folder: Path, slug: str, fetched: store.Entry,
                        reversals: list[Callable[[], None]], changed: _Changed,
                        reserved: set[str]) -> None:
    """A draft holds that slug. His draft is kept under a free address with its
    own fields, the old draft file is binned, and the fetched entry is published
    — otherwise one slug would name two files, which docs/design.md rules out."""
    his = store.read(store.path_for(folder, slug, draft=True))
    # The draft a first press demoted, put back unchanged by a second: nothing
    # of his differs, so it is binned rather than kept (§ 4.4, INV-13).
    demoted = (any(name == publishing.UNDONE for name, _ in his.extra)
               and dataclasses.replace(his, extra=_without(his.extra, publishing.UNDONE))
               == fetched)
    kept = None if demoted else _keep(folder, his, slug, reserved, published=False)
    if kept:
        reversals.append(_bin_later(folder, kept, draft=True))
    store.move_to_bin(folder, store.path_for(folder, slug, draft=True))
    # His draft is written back rather than moved out of the bin: nothing
    # moves a file out of the bin, and the binned copy is the spare copy of
    # what is now back in place (§ 4.3 step 5).
    reversals.append(lambda: store.write(folder, his, draft=True))
    store.write(folder, fetched, draft=False)
    reversals.append(_bin_later(folder, slug, draft=False))
    if kept:
        changed.kept.append(kept)
    changed.restored.append(slug)


def _demote(folder: Path, slug: str, reversals: list[Callable[[], None]],
            changed: _Changed) -> None:
    """An entry the Store publishes and the fetched state does not hold is turned
    back into a draft carrying the mark (§ 4.4, § 4.5). It is never deleted.

    Marked while still published, then moved: cut short between the two, it is
    still published, and the next press demotes it. Moved first, it would be a
    draft without the mark, which no press settles (§ 6)."""
    remembered = store.read(store.path_for(folder, slug, draft=False))
    marked = dataclasses.replace(
        remembered, extra=_without(remembered.extra, publishing.UNDONE)
        + ((publishing.UNDONE, publishing.undone_stamp()),))
    store.write(folder, marked, draft=False)
    reversals.append(lambda: store.write(folder, remembered, draft=False))
    store.unpublish(folder, slug)
    reversals.append(lambda: store.publish(folder, slug))
    changed.demoted.append(slug)


def _restore_look(folder: Path, fetched: dict[str, str],
                  reversals: list[Callable[[], None]]) -> None:
    """PRESS-0196 § 4.7: the look's files, `store.LOOK_FILES`, as one unit. A fetched state
    holding none keeps the Store's look, as one without an identity keeps the
    Store's; so does one whose choices.json cannot be read, and it says so.
    Otherwise each Store file that differs from its fetched version, or that
    the fetched state lacks, goes to the bin, and the fetched ones are written."""
    if not fetched:
        return
    if store.LOOK_CHOICES_NAME in fetched:
        try:
            look.from_json(fetched[store.LOOK_CHOICES_NAME])
        except look.LookUnreadable:
            notify(store.StoreNotice("notice.undo.look_kept"), stacklevel=2)
            return
    for name in store.LOOK_FILES:
        _restore_one(folder, store.look_path_for(folder, name),
                     store.read_look_file(folder, name), fetched.get(name),
                     lambda text, n=name: store.write_look_file(folder, n, text),
                     reversals)


def _restore_other_kinds(folder: Path, state: State,
                         reversals: list[Callable[[], None]], changed: _Changed) -> None:
    """Every other kind the fetched state holds is written where it differs or is
    absent, the superseded version going to the bin first. A fixed page the
    fetched state does NOT hold comes off the site as its waiting copy; every
    other file it does not hold is kept untouched (§ 4.4), so an undo removes
    nothing of his from the Store."""
    live = set(store.list_html(folder, store.PAGES_FOLDER))
    for name, html in sorted(state.pages.items()):
        if name not in live:
            _bin_demoted_page(folder, name, html, reversals)
        _restore_html(folder, store.PAGES_FOLDER, name, html, reversals)
    for name in sorted(live - set(state.pages)):
        _demote_page(folder, name, reversals)
        changed.waiting.append(name)
    for name, html in sorted(state.furniture.items()):
        _restore_html(folder, store.FURNITURE_FOLDER, name, html, reversals)

    for name, template in sorted(state.templates.items()):
        path = store.template_path_for(folder, name)
        _restore_one(folder, path, store.read(path) if path.is_file() else None,
                     template, lambda t: store.write_template(folder, t), reversals)

    for name, forwards in sorted(state.forwards.items()):
        kind = _FORWARDS[name]
        path = kind.path_for(folder)
        _restore_one(folder, path, kind.read(folder) if path.is_file() else None,
                     forwards, lambda f, w=kind.write: w(folder, f), reversals)

    if state.identity is not None:                       # PRESS-0213 § 4.5
        _restore_one(folder, store.identity_path_for(folder),
                     store.read_identity(folder), state.identity,
                     lambda i: store.write_identity(folder, i), reversals)

    _restore_look(folder, state.look, reversals)

    # PRESS-0214 § 4.4: the one kind whose ABSENCE is restored. An absent
    # options file means the journal is on, so keeping his file over a fetched
    # state without one would leave it off after undoing to a state where it
    # was on.
    path = store.options_path_for(folder)
    remembered_options = store.read_options(folder)
    if remembered_options != state.options:
        existed = path.is_file()
        if existed:
            store.move_to_bin(folder, path)
            reversals.append(lambda o=remembered_options: store.write_options(folder, o))
        if state.options:
            store.write_options(folder, state.options)
            if not existed:     # a reversal never bins a file it is putting back
                reversals.append(lambda p=path: store.move_to_bin(folder, p))

    for slug, comments in sorted(state.comments.items()):
        path = store.comments_path_for(folder, slug)
        _restore_one(folder, path, store.read_comments(path) if path.is_file() else None,
                     comments, lambda c, s=slug: store.write_comments(folder, s, c),
                     reversals)


def _restore_html(folder: Path, kind: str, name: str, html: str,
                  reversals: list[Callable[[], None]]) -> None:
    path = store.html_path_for(folder, kind, name)
    _restore_one(folder, path, store.read_html(path) if path.is_file() else None,
                 html, lambda h: store.write_html(folder, kind, name, h), reversals)


def _demote_page(folder: Path, name: str, reversals: list[Callable[[], None]]) -> None:
    """A fixed page the Store publishes and the fetched state does not hold
    comes off the site and is kept as its waiting copy, as an entry is kept as
    a draft (§ 4.4). A waiting copy he already has is his and stays, and the
    published version goes to the bin (docs/design.md § What undo actually does)."""
    live = store.html_path_for(folder, store.PAGES_FOLDER, name)
    html = store.read_html(live)
    waiting = store.html_path_for(folder, store.PAGES_FOLDER, name, waiting=True)
    if not waiting.is_file():
        store.write_html(folder, store.PAGES_FOLDER, name, html, waiting=True)
        reversals.append(lambda: store.move_to_bin(folder, waiting))
    store.move_to_bin(folder, live)
    reversals.append(lambda: store.write_html(folder, store.PAGES_FOLDER, name, html))


def _bin_demoted_page(folder: Path, name: str, html: str,
                      reversals: list[Callable[[], None]]) -> None:
    """The page counterpart of INV-13. A page the Store does not publish, whose
    waiting copy equals the page the fetched state puts back, is the copy a
    first press demoted, and a second press bins it: nothing of his differs
    from what is published. A page holds no mark, so its text is the test."""
    waiting = store.html_path_for(folder, store.PAGES_FOLDER, name, waiting=True)
    if not waiting.is_file() or store.read_html(waiting) != html:
        return
    store.move_to_bin(folder, waiting)
    reversals.append(
        lambda: store.write_html(folder, store.PAGES_FOLDER, name, html, waiting=True))


def _restore_one[T](folder: Path, path: Path, remembered: T | None, wanted: T | None,
                 write: Callable[[T], None],
                 reversals: list[Callable[[], None]]) -> None:
    """One file of one kind (§ 4.4): nothing where `remembered` (the Store's
    version, None where it has none) equals `wanted` (the fetched one).
    Otherwise the Store's version goes to the bin and `wanted` is written by
    `write`, each step recording its reversal. A `wanted` of None writes
    nothing, which only the look's files ask for (PRESS-0196 § 4.7). The
    options file does not come here: its absence is restored."""
    if remembered == wanted:
        return
    if remembered is not None:
        store.move_to_bin(folder, path)
        reversals.append(lambda: write(remembered))
    if wanted is not None:
        write(wanted)
        if remembered is None:
            reversals.append(lambda: store.move_to_bin(folder, path))


def _keep(folder: Path, entry: store.Entry, restored: str, reserved: set[str], *,
          published: bool) -> str:
    """His version, as a draft under a free address none of `reserved` names
    (§ 4.4). It keeps its own fields, so a draft that was a working copy of
    some OTHER entry stays one —
    but never a `Replaces` naming the entry just put back, which § 3 decision 7
    rules out and `editor.TooManyCopies` would then refuse, and never the
    `Undone` mark, or the list calls an entry back on the site taken off it,
    and never a vote key, since it becomes another entry (PRESS-0211 § 4.2).
    A `published` entry is nobody's working copy, so its kept draft carries
    no `Replaces` at all (§ 4.4)."""
    wanted = editor.free_address(folder, restored + KEPT_SUFFIX, reserved=reserved)
    extra = tuple(pair for pair in _without(_without(entry.extra, publishing.UNDONE),
                                            store.VOTE_KEY)
                  if not (pair[0] == editor.REPLACES and (published or pair[1] == restored)))
    store.write(folder, dataclasses.replace(entry, slug=wanted, extra=extra), draft=True)
    return wanted


def _without(extra: tuple[tuple[str, str], ...], name: str) -> tuple[tuple[str, str], ...]:
    return tuple(pair for pair in extra if pair[0] != name)


def _bin_later(folder: Path, slug: str, *, draft: bool) -> Callable[[], None]:
    return lambda: store.move_to_bin(folder, store.path_for(folder, slug, draft=draft))


def reverse(reversals: list[Callable[[], None]]) -> None:
    """§ 4.3: the reversals recorded so far, in reverse order."""
    for back in reversed(reversals):
        back()


# ----------------------------------------------------------------- route ---


def register(face: Face, folder: Path, *,
             transport: publisher.Transport | None = None) -> None:
    """Add `POST /undo` to `face` (§ 4.2)."""
    folder = Path(folder)
    face.add_page("POST", "/undo",
                  lambda request: _undo(face, folder, transport))


def _undo(face: Face, folder: Path, transport: publisher.Transport | None) -> Reply:
    """§ 4.2, run as a press (PRESS-0235 § 4.4). A failure at any step answers
    200 rather than an error status, so the page can render it beside what it
    already shows."""
    def busy(said: str) -> Reply:
        return Reply(json.dumps({
            "undone": False, "failure": None, "notices": "", "summary": None,
            "busy": True, "said": said,
        }).encode("utf-8"), "application/json")

    return pressing.run(pressing.UNDO, busy,
                        lambda told: _pressed(face, folder, transport, told))


def press_undo(folder: Path, *,
               capture: Callable[[], AbstractContextManager[list[str]]] = nothing_captured,
               notices: list[str] | None = None,
               transport: publisher.Transport | None = None) -> Undone:
    """§ 4.2's press: `undo` with the key fetched here, so it never reaches the
    caller. The caller holds editor.LOCK (PRESS-0337 § 4.7)."""
    gathered = notices if notices is not None else []
    saved, key = publishing.settings_and_key(folder, gatherer(capture, gathered))
    return undo(folder, saved, key, capture=capture, notices=gathered, transport=transport)


def _pressed(face: Face, folder: Path, transport: publisher.Transport | None,
             told: Callable[[pressing.Outcome], None]) -> Reply:
    notices: list[str] = []

    with editor.LOCK:
        try:
            result = press_undo(folder, capture=face.capture, notices=notices,
                                transport=transport)
        except Exception as exc:  # noqa: BLE001 -- every failure is shown on the page
            # Steps 1 to 5 change nothing on GitHub and step 6 raises OutcomeUnknown
            # for every failure an upload can leave unknown, so an unforeseen
            # failure here left the site unchanged (§ 4.2).
            failure: str | None = publishing.press_failure(face, exc)
            summary: str | None = None
        else:
            failure = None
            summary = _summary(result)
        told(pressing.ended(pressing.UNDO, failure is None, failure))

    return Reply(json.dumps({
        "undone": failure is None, "failure": failure,
        "notices": render_notices(notices), "summary": summary, "busy": False,
    }).encode("utf-8"), "application/json")


def _summary(result: Undone) -> str:
    """One clause each for `restored`, `demoted`, `kept` and `waiting` (§ 4.2)."""
    clauses = []
    if result.restored:
        clauses.append(say("undo.restored", count=_count(len(result.restored))))
    if result.demoted:
        clauses.append(say_count(len(result.demoted), "undo.demoted_one", "undo.demoted_many",
                                 count=_count(len(result.demoted))))
    if result.kept:
        clauses.append(say_count(len(result.kept), "undo.kept_one", "undo.kept_many",
                                 count=_count(len(result.kept))))
    if result.waiting:
        pages = len(result.waiting)
        clauses.append(say("undo.waiting",
                           count=say_count(pages, "undo.one_page", "undo.pages")))
    after = f" {say('undo.next_publish')}" if result.put_back else ""
    if not clauses:
        return say("undo.unchanged") + after
    return say("undo.summary", clauses=", ".join(clauses)) + after


def _count(number: int) -> str:
    return say_count(number, "undo.one_entry", "undo.entries")
