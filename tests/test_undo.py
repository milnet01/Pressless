# Undo: one step back, ending with the site and his files agreeing (PRESS-0015).
#
# Each test names the invariant it holds, from docs/specs/PRESS-0015-undo.md
# § 5. INV-3, INV-4 and INV-5 live in tests/test_publishing.py, because each is
# about what `publishing._move` does with the mark rather than about the
# sequence.
#
# The Publisher is reached through a fake Transport, as tests/test_publisher.py
# does, and Credentials through a double, so no test reaches the network or a
# real keyring. The fixtures are imported from tests/test_publishing.py rather
# than copied -- the same reuse that file makes of tests/test_publisher.py.
from __future__ import annotations

import base64
import dataclasses
import json
import warnings
from datetime import datetime
from pathlib import Path

import pytest
import test_netlify as netlify_fake
from test_publisher import _blob_hash, _listing, _reads, _Transport, _writes
from test_publishing import _binned, _entry, _folder, _settings, _state

from pressless import builder, face, log, netlify, publisher, publishing, settings, store, undo
from pressless import look as starter_look

KEY = "ghp_SENTINELundoKEY0123456789abcd"
UNDONE = "Undone"
REPLACES = "Replaces"
HEADER = "<header>{{NAVIGATION}}</header>\n"
NAVIGATION = '<nav><a href="{{UP}}blog/index.html" data-nav="Journal">Journal</a></nav>'
FOOTER = "<footer>{{YEAR}}</footer>\n"


def _content(tmp_path: Path, *, published: tuple[store.Entry, ...] = (),
             comments: tuple[tuple[str, tuple[store.Comment, ...]], ...] = (),
             pages: tuple[tuple[str, str], ...] = (),
             furniture: tuple[tuple[str, str], ...] = (),
             templates: tuple[store.Entry, ...] = ()) -> dict[str, bytes]:
    """The `content/` the Builder would have written for this state, as
    repository-relative path -> bytes (PRESS-0008 § 4.7).

    Built by writing through the Store into a throwaway folder and reading the
    bytes back, so a fixture can never hold bytes the Store's own reader would
    refuse -- which would make a test about undo fail for a reason about the
    fixture.
    """
    scratch = tmp_path / "previous"
    scratch.mkdir(exist_ok=True)
    files: dict[str, bytes] = {}
    for entry in published:
        files[f"content/{store.PUBLISHED_FOLDER}/{entry.slug}{store.FILE_SUFFIX}"] = (
            store.write(scratch, entry, draft=False).read_bytes())
    for slug, items in comments:
        files[f"content/{store.COMMENTS_FOLDER}/{slug}{store.COMMENTS_SUFFIX}"] = (
            store.write_comments(scratch, slug, items).read_bytes())
    for name, html in pages:
        files[f"content/{store.PAGES_FOLDER}/{name}{store.HTML_SUFFIX}"] = (
            store.write_html(scratch, store.PAGES_FOLDER, name, html).read_bytes())
    for name, html in furniture:
        files[f"content/{store.FURNITURE_FOLDER}/{name}{store.HTML_SUFFIX}"] = (
            store.write_html(scratch, store.FURNITURE_FOLDER, name, html).read_bytes())
    for entry in templates:
        files[f"content/{store.TEMPLATES_FOLDER}/{entry.slug}{store.FILE_SUFFIX}"] = (
            store.write_template(scratch, entry).read_bytes())
    return files


def _comment(identifier: str) -> store.Comment:
    return store.Comment(identifier=identifier, author="A reader", author_url="",
                         date=datetime(2015, 3, 1, 9, 0), body="Words.", parent="")


def _previous(files: dict[str, bytes], *, refused: bool = False,
              **kwargs) -> _Transport:
    """A transport whose parent commit's tree holds exactly `files`.

    The per-blob answers are prepended to `_reads`, whose own `/git/blobs/`
    entry answers every blob with one body: first match wins, so each file's
    own sha has to be named before it.
    """
    tree = [(path, _blob_hash(data)) for path, data in files.items()]
    blobs = [
        (f"/git/blobs/{_blob_hash(data)}",
         (200, {}, json.dumps({"content": base64.b64encode(data).decode("ascii"),
                               "encoding": "base64"}).encode("utf-8")))
        for data in files.values()
    ]
    # An empty substring matches every URL, so it refuses every write while the
    # reads the fetch makes still answer normally.
    writes = [("", (401, {}, b'{"message": "Bad credentials"}'))] if refused else _writes()
    return _Transport(reads=blobs + _reads(_listing(tree)), writes=writes, **kwargs)


def _furnished(tmp_path: Path) -> dict[str, bytes]:
    """The furniture every fetched state carries, so a build after the undo has
    a header, navigation and footer to render with."""
    return _content(tmp_path, furniture=(("header", HEADER), ("navigation", NAVIGATION),
                                         ("footer", FOOTER)))


def _undo(folder: Path, transport: _Transport, **kwargs) -> undo.Undone:
    from test_publishing import _settings as settings_for
    return undo.undo(folder, settings_for(folder), KEY, transport=transport, **kwargs)


def _files_under(folder: Path) -> dict[str, bytes]:
    """Every file in the Store's own folders, by relative path. Reads BYTES, so
    a test can see a file that appeared as well as one that changed."""
    found = {}
    for name in (store.PUBLISHED_FOLDER, store.DRAFTS_FOLDER, store.PAGES_FOLDER,
                 store.FURNITURE_FOLDER, store.TEMPLATES_FOLDER, store.COMMENTS_FOLDER,
                 *store.WAITING_FOLDERS.values()):
        subfolder = folder / name
        if not subfolder.is_dir():
            continue
        for path in sorted(subfolder.rglob("*")):
            if path.is_file():
                found[str(path.relative_to(folder))] = path.read_bytes()
    return found


# ------------------------------------------------------------------ INV-1 ---


def test_the_fetch_area_is_emptied_at_both_ends(tmp_path, monkeypatch):
    """The fetch area is emptied before fetching and again however the sequence
    ends -- so undo never reads a fetch area it did not just create."""
    def stray(folder: Path) -> Path:
        fetch = folder / undo.FETCH_FOLDER
        fetch.mkdir(parents=True, exist_ok=True)
        left = fetch / "left-from-last-time.txt"
        left.write_text("stale", encoding="utf-8")
        return left

    def empty(folder: Path) -> bool:
        fetch = folder / undo.FETCH_FOLDER
        return fetch.is_dir() and not any(fetch.rglob("*"))

    # Success.
    (tmp_path / "ok").mkdir(exist_ok=True)
    folder = _folder(tmp_path / "ok")
    store.write(folder, _entry("seaside", body="Now."), draft=False)
    files = {**_furnished(tmp_path), **_content(tmp_path, published=(_entry("seaside"),))}
    left = stray(folder)
    _undo(folder, _previous(files))
    assert empty(folder) and not left.exists()

    # A definite failure -- the key is refused.
    (tmp_path / "refused").mkdir(exist_ok=True)
    folder = _folder(tmp_path / "refused")
    store.write(folder, _entry("seaside", body="Now."), draft=False)
    left = stray(folder)
    with pytest.raises(publisher.PublishError):
        _undo(folder, _previous(files, refused=True))
    assert empty(folder) and not left.exists()

    # An unknown outcome -- no answer on the reference update itself.
    (tmp_path / "unknown").mkdir(exist_ok=True)
    folder = _folder(tmp_path / "unknown")
    store.write(folder, _entry("seaside", body="Now."), draft=False)
    left = stray(folder)
    with pytest.raises(publisher.OutcomeUnknown):
        _undo(folder, _previous(files, fail_at="/git/refs"))
    assert empty(folder) and not left.exists()


# ------------------------------------------------------------------ INV-2 ---


def test_an_entry_the_previous_state_lacks_becomes_a_draft(tmp_path):
    """An entry the fetched state does not hold is demoted, never deleted."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Kept."), draft=False)
    store.write(folder, _entry("harbour", body="Newer."), draft=False)
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside", body="Kept."),))}

    result = _undo(folder, _previous(files))

    assert result.demoted == ("harbour",)
    assert "harbour" in store.list_slugs(folder, draft=True)
    assert "harbour" not in store.list_slugs(folder, draft=False)
    demoted = store.read(store.path_for(folder, "harbour", draft=True))
    assert demoted.body == "Newer."
    assert any(name == UNDONE for name, _ in demoted.extra)
    assert _binned(folder) == []


def test_an_entry_thrown_away_comes_back(tmp_path):
    """PRESS-0128: an entry he threw away and pressed off his site comes back,
    comments and all, when he undoes that press."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("harbour"), draft=False)
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside", body="Thrown."),
                                             _entry("harbour")),
                        comments=(("seaside", (_comment("1"),)),))}

    _undo(folder, _previous(files))

    assert store.read(store.path_for(folder, "seaside", draft=False)).body == "Thrown."
    assert [c.identifier for c in store.read_comments(
        store.comments_path_for(folder, "seaside"))] == ["1"]


# ------------------------------------------------------------------ INV-6 ---


def test_his_own_version_is_kept_beside_the_one_put_back(tmp_path):
    """A version of his that undo writes over is kept as a draft under a free
    address, with no `Replaces` naming the entry it was kept from."""
    folder = _folder(tmp_path)
    # A published entry whose Store version differs.
    store.write(folder, _entry("seaside", body="His newer words.",
                               extra=((REPLACES, "seaside"),)), draft=False)
    # A draft whose slug the fetched state publishes, carrying a Replaces that
    # names some OTHER entry -- § 3 decision 7 says that one survives.
    store.write(folder, _entry("harbour", body="His draft.",
                               extra=((REPLACES, "elsewhere"),)), draft=True)
    store.write(folder, _entry("elsewhere", body="Other."), draft=False)
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside", body="The older words."),
                                             _entry("harbour", body="The older harbour."),
                                             _entry("elsewhere", body="Other.")))}

    result = _undo(folder, _previous(files))

    assert sorted(result.kept) == ["harbour-before-undo", "seaside-before-undo"]
    kept = store.read(store.path_for(folder, "seaside-before-undo", draft=True))
    assert kept.body == "His newer words."
    assert kept.date == datetime(2014, 11, 9, 21, 32)
    assert kept.slug == "seaside-before-undo"
    # It was kept FROM a file carrying `Replaces: seaside`, so this is the case
    # that would refute the clause rather than one that cannot.
    assert (REPLACES, "seaside") not in kept.extra

    copy = store.read(store.path_for(folder, "harbour-before-undo", draft=True))
    assert copy.body == "His draft."
    assert (REPLACES, "elsewhere") in copy.extra   # § 3 decision 7

    assert store.read(store.path_for(folder, "seaside", draft=False)).body == "The older words."
    assert store.read(store.path_for(folder, "harbour", draft=False)).body == (
        "The older harbour.")


def test_a_kept_published_version_carries_no_replaces(tmp_path):
    """§ 4.4: a published entry is nobody's working copy, so the draft kept
    from it carries no `Replaces` at all -- one naming some other entry
    included, which a hand edit or another Pressless can leave there.

    Breaks when the kept draft keeps a `Replaces` naming another entry, which
    would make it a working copy of that entry and publish over it."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("elsewhere", body="Other."), draft=False)
    store.write(folder, _entry("cove", body="His newer cove.",
                               extra=((REPLACES, "elsewhere"),)), draft=False)
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("cove", body="The older cove."),
                                             _entry("elsewhere", body="Other.")))}

    result = _undo(folder, _previous(files))

    assert result.kept == ("cove-before-undo",)
    kept = store.read(store.path_for(folder, "cove-before-undo", draft=True))
    assert kept.body == "His newer cove."
    assert not [pair for pair in kept.extra if pair[0] == REPLACES], kept.extra


# ----------------------------------------------------------------- INV-13 ---


def test_a_second_undo_keeps_no_copy_of_the_demoted_draft(tmp_path):
    """A demoted draft that a later undo publishes unchanged is binned, not
    kept; one he has edited since is kept, and so is an unmarked draft."""
    folder = _folder(tmp_path)
    mark = ((UNDONE, "2026-09-26 10:00:00"),)
    store.write(folder, _entry("untouched", body="Same words.", extra=mark), draft=True)
    store.write(folder, _entry("edited", body="Edited since.", extra=mark), draft=True)
    store.write(folder, _entry("plain", body="Plain words."), draft=True)
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("untouched", body="Same words."),
                                             _entry("edited", body="Before the edit."),
                                             _entry("plain", body="Plain words.")))}

    result = _undo(folder, _previous(files))

    assert sorted(result.kept) == ["edited-before-undo", "plain-before-undo"]
    assert sorted(store.list_slugs(folder, draft=False)) == ["edited", "plain", "untouched"]
    drafts = store.list_slugs(folder, draft=True)
    assert "untouched" not in drafts and "untouched-before-undo" not in drafts
    # PRESS-0249: the kept draft drops the mark, or the list calls an entry
    # that is back on the site taken off it.
    kept = store.read(store.path_for(folder, "edited-before-undo", draft=True))
    assert UNDONE not in dict(kept.extra)


# ------------------------------------------------------------------ INV-7 ---


def test_a_file_the_previous_state_lacks_is_kept(tmp_path):
    """A template or furniture file the fetched state does not hold is kept
    untouched, and a fixed page it does not hold is kept as its waiting copy
    -- an undo removes nothing of his from the Store (PRESS-0399)."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_html(folder, store.PAGES_FOLDER, "about", "<p>About me.</p>")
    # A page with a waiting copy already: the copy is his, and stays.
    store.write_html(folder, store.PAGES_FOLDER, "notes", "<p>Published notes.</p>")
    store.write_html(folder, store.PAGES_FOLDER, "notes", "<p>His unpublished notes.</p>",
                     waiting=True)
    store.write_template(folder, _entry("poem", body="A template."))
    # A page the fetched state DOES hold, so the same run covers both
    # directions: what is not named is kept, what is named is put back. Without
    # the second, skipping the whole non-entry restore passes every test --
    # measured with mutation_probe, which is how this assertion got here.
    store.write_html(folder, store.PAGES_FOLDER, "colophon", "<p>His newer colophon.</p>")
    store.write_template(folder, _entry("sonnet", body="His newer sonnet."))
    store.write_comments(folder, "seaside", (_comment("2"),))
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside"),),
                        pages=(("colophon", "<p>The older colophon.</p>"),),
                        templates=(_entry("sonnet", body="The older sonnet."),),
                        comments=(("seaside", (_comment("1"),)),))}

    result = _undo(folder, _previous(files))

    def waiting(name: str) -> str:
        return store.read_html(store.html_path_for(folder, store.PAGES_FOLDER, name,
                                                   waiting=True))

    # The pages come off the site and are kept as drafts, as an entry is.
    assert store.list_html(folder, store.PAGES_FOLDER) == ("colophon",)
    assert waiting("about") == "<p>About me.</p>"
    assert waiting("notes") == "<p>His unpublished notes.</p>"
    assert store.read(store.template_path_for(folder, "poem")).body == "A template."
    assert store.read_html(store.html_path_for(folder, store.PAGES_FOLDER, "colophon")) == (
        "<p>The older colophon.</p>")
    assert store.read(store.template_path_for(folder, "sonnet")).body == "The older sonnet."
    restored = store.read_comments(store.comments_path_for(folder, "seaside"))
    assert [one.identifier for one in restored] == ["1"]
    # The superseded version goes to the bin first, so nothing of his is lost
    # (§ 4.4). Every removal the reconcile makes is a move_to_bin (§ 4.7).
    # The published "about" is in its waiting copy, and "notes" in the bin.
    assert _binned(folder) == ["about.html", "colophon.html", "notes.html",
                               "seaside.json", "sonnet.txt"]
    site = _settings(folder).site_folder
    built = sorted(p.relative_to(site).as_posix() for p in site.rglob("*.html"))
    assert "pages/colophon.html" in built, built
    assert "pages/about.html" not in built and "pages/notes.html" not in built, built
    # PRESS-0416: the reply names the pages it took off the site.
    assert result.waiting == ("about", "notes")


def test_the_summary_says_a_page_was_taken_off_the_site(tmp_path):
    """PRESS-0416: a page undo takes off the site is said in the summary, as an
    entry turned back into a draft is; without it the reply reads as if
    nothing of his site went missing."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_html(folder, store.PAGES_FOLDER, "about", "<p>About me.</p>")
    files = {**_furnished(tmp_path), **_content(tmp_path, published=(_entry("seaside"),))}

    result = _undo(folder, _previous(files))

    assert result.waiting == ("about",)
    assert undo._summary(result) == (
        "Your site is back the way it was: 1 page taken off your site and kept waiting.")


# ----------------------------------------------------------------- INV-16 ---


def test_a_second_undo_keeps_no_waiting_copy_of_the_page_it_puts_back(tmp_path):
    """The page counterpart of INV-13: a waiting copy equal to the page the
    fetched state publishes, where the Store publishes no page by that name,
    is the one a first undo made, and goes to the bin. One he has changed
    since is kept, and so is any waiting copy of a page still on the site."""
    folder = _folder(tmp_path)
    for name, text in (("gallery", "<p>Gallery.</p>"), ("studio", "<p>His newer studio.</p>"),
                       ("about", "<p>About.</p>")):
        store.write_html(folder, store.PAGES_FOLDER, name, text, waiting=True)
    store.write_html(folder, store.PAGES_FOLDER, "about", "<p>About.</p>")
    files = {**_furnished(tmp_path),
             **_content(tmp_path, pages=(("gallery", "<p>Gallery.</p>"),
                                         ("studio", "<p>The older studio.</p>"),
                                         ("about", "<p>About.</p>")))}

    _undo(folder, _previous(files))

    assert store.list_html(folder, store.PAGES_FOLDER) == ("about", "gallery", "studio")
    assert store.list_html(folder, store.PAGES_FOLDER, waiting=True) == ("about", "studio")
    assert store.read_html(store.html_path_for(
        folder, store.PAGES_FOLDER, "studio", waiting=True)) == "<p>His newer studio.</p>"
    assert _binned(folder) == ["gallery.html"]


# ------------------------------------------------------------------ INV-8 ---


def test_undoing_to_an_empty_site_is_not_refused(tmp_path):
    """Undo's publish passes `emptying=True`, so the no-published-entry guard
    does not refuse a previous state that held no entry."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    files = _furnished(tmp_path)

    result = _undo(folder, _previous(files))

    assert result.demoted == ("seaside",)
    assert store.list_slugs(folder, draft=False) == ()


# ------------------------------------------------------------------ INV-9 ---


def test_the_first_publish_cannot_be_undone(tmp_path):
    """A previous state holding no `content/` is refused, and nothing moves."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write(folder, _entry("harbour"), draft=True)
    before = _state(folder)

    # The parent commit's tree holds a README and no content/ at all.
    with pytest.raises(undo.NothingToUndo):
        _undo(folder, _previous({"README.md": b"# a site\n"}))

    assert _state(folder) == before
    assert _binned(folder) == []


# ----------------------------------------------------------------- INV-10 ---


def test_a_definite_failure_puts_the_files_back(tmp_path, monkeypatch):
    """A definite failure runs the reversals; an unknown outcome does not."""
    def stocked(where: Path) -> Path:
        where.mkdir(parents=True, exist_ok=True)
        folder = _folder(where)
        store.write(folder, _entry("seaside", body="His newer words."), draft=False)
        store.write(folder, _entry("harbour", body="Newer."), draft=False)
        store.write(folder, _entry("tideline", body="His draft."), draft=True)
        store.write_html(folder, store.PAGES_FOLDER, "about", "<p>His about.</p>")
        # PRESS-0399: pages the fetched state lacks come off the site, one
        # with a waiting copy already and one without.
        store.write_html(folder, store.PAGES_FOLDER, "gallery", "<p>His gallery.</p>")
        store.write_html(folder, store.PAGES_FOLDER, "notes", "<p>Notes.</p>")
        store.write_html(folder, store.PAGES_FOLDER, "notes", "<p>Newer notes.</p>",
                         waiting=True)
        return folder

    files = {**_furnished(tmp_path),
             **_content(tmp_path,
                        published=(_entry("seaside", body="The older words."),
                                   _entry("tideline", body="The older tideline.")),
                        pages=(("about", "<p>The older about.</p>"),))}

    # The key is refused: a definite failure.
    folder = stocked(tmp_path / "refused")
    before = _files_under(folder)
    with pytest.raises(publisher.PublishError):
        _undo(folder, _previous(files, refused=True))
    after = _files_under(folder)
    assert after == before, sorted(set(after) ^ set(before))

    # The build raises: a definite failure before GitHub is reached at all.
    folder = stocked(tmp_path / "build")
    before = _files_under(folder)

    def raising(*args, **kwargs):
        raise builder.BuildStopped("the site could not be built")

    monkeypatch.setattr(builder, "build", raising)
    with pytest.raises(builder.BuildStopped):
        _undo(folder, _previous(files))
    monkeypatch.undo()
    after = _files_under(folder)
    assert after == before, sorted(set(after) ^ set(before))

    # No answer on the reference update: the Store holds the undone state.
    folder = stocked(tmp_path / "unknown")
    with pytest.raises(publisher.OutcomeUnknown):
        _undo(folder, _previous(files, fail_at="/git/refs"))
    assert store.read(store.path_for(folder, "seaside", draft=False)).body == (
        "The older words.")
    assert "harbour" in store.list_slugs(folder, draft=True)
    assert "gallery" in store.list_html(folder, store.PAGES_FOLDER, waiting=True)


# ----------------------------------------------------------------- INV-11 ---


def test_an_unreadable_fetched_file_moves_nothing(tmp_path):
    """Nothing in the Store moves before the fetched state has been read whole."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="His newer words."), draft=False)
    store.write(folder, _entry("harbour", body="Newer."), draft=False)
    before = _state(folder)

    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside", body="Older."),))}
    files[f"content/{store.PUBLISHED_FOLDER}/tideline{store.FILE_SUFFIX}"] = (
        b"Title: broken\nDate: not-a-date\n\nBody.\n")

    with pytest.raises(store.StoreError) as raised:
        _undo(folder, _previous(files))

    assert "tideline" in str(raised.value)
    assert _state(folder) == before
    assert _binned(folder) == []


def test_a_fetched_name_the_store_refuses_moves_nothing(tmp_path):
    """INV-11 for a NAME (PRESS-0162, review-code L7.5): a furniture file
    outside FURNITURE_NAMES read fine and was refused only in the reconcile,
    after entries had been written. It is refused while nothing has moved."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="His newer words."), draft=False)
    before = _state(folder)

    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside", body="Older."),))}
    files[f"content/{store.FURNITURE_FOLDER}/sidebar{store.HTML_SUFFIX}"] = b"<p>x</p>\n"

    with pytest.raises(store.StoreError) as raised:
        _undo(folder, _previous(files))

    assert "sidebar" in str(raised.value)
    assert _state(folder) == before
    assert _binned(folder) == []


# ----------------------------------------------------------------- INV-12 ---


def test_the_key_is_never_shown(tmp_path, capfd):
    """The key never reaches a page, the log or the console."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Now."), draft=False)
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside", body="Older."),))}
    opened = log.open_log(folder)
    try:
        _undo(folder, _previous(files))
        with pytest.raises(publisher.PublishError) as raised:
            _undo(folder, _previous(files, refused=True))
    finally:
        opened.close()

    assert KEY not in str(raised.value) and KEY not in repr(raised.value)
    logged = log.path_for(folder)
    assert logged.is_file(), "nothing was logged, so the log half checked nothing"
    assert KEY not in logged.read_text("utf-8", errors="replace")
    printed = capfd.readouterr()
    assert KEY not in printed.out and KEY not in printed.err


# ------------------------------------------------------------ PRESS-0135 ---


_STORE_CALLS = ("write", "write_html", "write_template", "write_comments",
                "move_to_bin", "unpublish", "publish")


def test_a_failure_at_any_step_of_the_reconcile_puts_everything_back(tmp_path, monkeypatch):
    """PRESS-0135 #23, #24: § 4.3 and § 6 -- a definite failure during the
    reconcile runs the reversals recorded so far, so his files are as they
    were. Every Store call the reconcile makes is failed in turn.

    Breaks when a reversal is recorded before the step it undoes (it then
    fails on a file that was never written and stops the rest), or only once
    a whole branch has succeeded (a failure inside the branch is then never
    reversed -- a demotion loses its Undone mark and nothing notices).
    """
    def stocked(where: Path) -> Path:
        where.mkdir(parents=True, exist_ok=True)
        folder = _folder(where)
        store.write(folder, _entry("seaside", body="His newer words."), draft=False)
        store.write(folder, _entry("harbour", body="Newer."), draft=False)
        store.write(folder, _entry("tideline", body="His draft."), draft=True)
        store.write_html(folder, store.PAGES_FOLDER, "about", "<p>His about.</p>")
        store.write_html(folder, store.PAGES_FOLDER, "studio", "<p>Studio.</p>", waiting=True)
        # PRESS-0399: pages the fetched state lacks come off the site, one
        # with a waiting copy already and one without.
        store.write_html(folder, store.PAGES_FOLDER, "gallery", "<p>His gallery.</p>")
        store.write_html(folder, store.PAGES_FOLDER, "notes", "<p>Notes.</p>")
        store.write_html(folder, store.PAGES_FOLDER, "notes", "<p>Newer notes.</p>",
                         waiting=True)
        return folder

    files = {**_furnished(tmp_path),
             **_content(tmp_path,
                        published=(_entry("seaside", body="The older words."),
                                   _entry("tideline", body="The older tideline.")),
                        pages=(("about", "<p>The older about.</p>"),
                               ("contact", "<p>A page he no longer has.</p>"),
                               ("studio", "<p>Studio.</p>")))}

    real = {name: getattr(store, name) for name in _STORE_CALLS}
    calls = []

    def counting(name):
        def call(*args, **kwargs):
            calls.append(name)
            if len(calls) == failing[0]:
                raise OSError("the disk refused this one")
            return real[name](*args, **kwargs)
        return call

    failing = [0]
    for name in _STORE_CALLS:
        monkeypatch.setattr(store, name, counting(name))
    counted = stocked(tmp_path / "count")
    calls.clear()
    _undo(counted, _previous(files))
    made = len(calls)
    assert made > 5, f"the reconcile made only {made} Store calls; the fixture reaches too little"

    for step in range(1, made + 1):
        failing[0] = 0
        folder = stocked(tmp_path / f"fail-{step}")
        before = _files_under(folder)
        calls.clear()
        failing[0] = step
        with pytest.raises(OSError):
            _undo(folder, _previous(files))
        after = _files_under(folder)
        assert after == before, (
            f"failing Store call {step} ({calls[step - 1]}) left "
            f"{sorted(k for k in set(after) | set(before) if after.get(k) != before.get(k))}"
        )


class _Interrupting(_Transport):
    """Raises KeyboardInterrupt on the reference update, as Ctrl-C mid-upload
    does: `publishing.publish` passes it on as itself, not as OutcomeUnknown."""

    def request(self, method, url, body, headers):
        if method != "GET" and "/git/refs" in url:
            raise KeyboardInterrupt
        return super().request(method, url, body, headers)


def test_an_interruption_mid_upload_leaves_the_files_undone(tmp_path, monkeypatch):
    """INV-10 (PRESS-0015 § 4.3): an interruption from step 6 on may have left
    GitHub holding the older state, so the Store stays as undo made it; one
    during the reconcile left GitHub untouched, so every file goes back."""
    def stocked(where: Path) -> Path:
        where.mkdir(parents=True, exist_ok=True)
        folder = _folder(where)
        store.write(folder, _entry("seaside", body="His newer words."), draft=False)
        store.write(folder, _entry("harbour", body="Newer."), draft=False)
        return folder

    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside", body="The older words."),))}

    folder = stocked(tmp_path / "upload")
    previous = _previous(files)
    interrupting = _Interrupting(reads=previous._reads, writes=previous._writes)
    with pytest.raises(KeyboardInterrupt):
        _undo(folder, interrupting)
    assert store.read(store.path_for(folder, "seaside", draft=False)).body == (
        "The older words.")
    assert "harbour" in store.list_slugs(folder, draft=True)

    folder = stocked(tmp_path / "reconcile")
    before = _files_under(folder)
    real = store.write
    calls = []

    def interrupted(*args, **kwargs):
        calls.append(1)
        if len(calls) == 2:
            raise KeyboardInterrupt
        return real(*args, **kwargs)

    monkeypatch.setattr(store, "write", interrupted)
    with pytest.raises(KeyboardInterrupt):
        _undo(folder, _previous(files))
    monkeypatch.undo()
    assert len(calls) == 2, "the reconcile never reached its second write"
    after = _files_under(folder)
    assert after == before, sorted(set(after) ^ set(before))


# ----------------------------------------------------------------- INV-14 ---


def test_an_unforeseen_failure_says_the_site_is_unchanged(tmp_path, monkeypatch):
    """§ 4.2 (PRESS-0172): steps 1 to 5 change nothing on GitHub and step 6
    turns an unforeseen upload failure into OutcomeUnknown, so an unforeseen
    failure reaching the route left the site unchanged."""
    from test_publishing import _key
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Now."), draft=False)
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside", body="Older."),))}
    _key(monkeypatch)

    def unforeseen(*args, **kwargs):
        raise RuntimeError("nothing Pressless expected")

    monkeypatch.setattr(undo, "read_state", unforeseen)
    served = face.serve(folder)
    try:
        reply = undo._undo(served, folder, _previous(files))
    finally:
        served.stop()
    answer = json.loads(reply.body)
    assert answer["undone"] is False
    assert answer["busy"] is False  # PRESS-0235 § 4.4
    assert face.Site.UNCHANGED.words in answer["failure"], answer["failure"]
    assert face.Site.UNKNOWN.words not in answer["failure"]


@pytest.mark.parametrize("failure", [OSError("the area could not be recreated"),
                                     undo.FetchAreaInUse("a file is held open")])
def test_a_failed_final_empty_keeps_the_outcome(tmp_path, monkeypatch, failure):
    """§ 4.3 step 7 never raises: step 1 of the next undo empties the area
    again, and a raise here would replace what the sequence did. Windows
    leaves a held file behind as FetchAreaInUse, so that is swallowed too."""
    real = undo.empty_fetch
    calls = []

    def second_fails(fetch: Path) -> None:
        calls.append(fetch)
        if len(calls) % 2 == 0:
            raise failure
        real(fetch)

    monkeypatch.setattr(undo, "empty_fetch", second_fails)
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside", body="Older."),))}

    (tmp_path / "ok").mkdir()
    folder = _folder(tmp_path / "ok")
    store.write(folder, _entry("seaside", body="Now."), draft=False)
    assert isinstance(_undo(folder, _previous(files)), undo.Undone)

    (tmp_path / "fetch").mkdir()
    folder = _folder(tmp_path / "fetch")
    store.write(folder, _entry("seaside", body="Now."), draft=False)
    with pytest.raises(publisher.Unreachable):
        _undo(folder, _previous(files, fail_at="", fail_on_read=True))
    assert len(calls) == 4, "step 7 did not run on both undos"


# -------------------------------------------------------------- PRESS-0182 ---
# docs/specs/PRESS-0182-published-address.md § 4.4: the forwards file comes
# back with the entries it forwards to.


def test_undo_restores_the_forwards(tmp_path):
    """INV-11: a fetched state holding the forwards file leaves the Store's
    forwards equal to it, the replaced file in the bin.

    Breaks when _read skips the forwards kind, as it skips every kind it
    does not name."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_forwards(folder, {"x": "seaside"})
    scratch = tmp_path / "previous-forwards"
    scratch.mkdir()
    fetched = store.write_forwards(scratch, {"a": "seaside"}).read_bytes()
    files = {**_furnished(tmp_path), **_content(tmp_path, published=(_entry("seaside"),)),
             "content/forwards/forwards.json": fetched}

    _undo(folder, _previous(files))

    assert store.read_forwards(folder) == {"a": "seaside"}
    assert "forwards.json" in _binned(folder)


def test_undo_keeps_forwards_the_fetched_state_lacks(tmp_path):
    """INV-11: a fetched state with no forwards file keeps the Store's, as for
    every other kind.

    Breaks when a missing fetched file is read as an empty mapping and
    written over his."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_forwards(folder, {"a": "seaside"})
    files = {**_furnished(tmp_path), **_content(tmp_path, published=(_entry("seaside"),))}

    _undo(folder, _previous(files))

    assert store.read_forwards(folder) == {"a": "seaside"}
    assert "forwards.json" not in _binned(folder)


def test_undo_restores_page_forwards(tmp_path):
    """PRESS-0195 INV-14: a fetched state holding pages.json leaves the
    Store's page forwards equal to it, and one without it keeps the Store's.

    Breaks when _read skips the page forwards, or content() leaves them out."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_page_forwards(folder, {"gigs": "shows"})
    scratch = tmp_path / "previous-page-forwards"
    scratch.mkdir()
    fetched = store.write_page_forwards(scratch, {"old": "about"}).read_bytes()
    base = {**_furnished(tmp_path), **_content(tmp_path, published=(_entry("seaside"),))}

    _undo(folder, _previous(base))
    assert store.read_page_forwards(folder) == {"gigs": "shows"}

    _undo(folder, _previous({**base, "content/forwards/pages.json": fetched}))
    assert store.read_page_forwards(folder) == {"old": "about"}
    assert "pages.json" in _binned(folder)


# PRESS-0214 INV-7 (docs/specs/PRESS-0214-journal-switch.md § 4.4): absence
# means on, so a fetched state without the options file resets the switch.


def test_undo_restores_the_journal_switch(tmp_path):
    """INV-7. Breaks when undo ignores the file, or keeps the Store's where
    the fetched state has none."""
    for case in ("held", "absent"):
        root = tmp_path / case
        root.mkdir()
        folder = _folder(root)
        store.write(folder, _entry("seaside"), draft=False)
        store.write_journal(folder, False)
        files = {**_furnished(root), **_content(root, published=(_entry("seaside"),))}
        if case == "held":
            scratch = root / "previous-options"
            scratch.mkdir()
            files["content/options/options.json"] = (
                store.write_journal(scratch, True).read_bytes())

        _undo(folder, _previous(files))

        assert store.journal_on(folder) is True, case
        assert "options.json" in _binned(folder), case
        assert store.options_path_for(folder).is_file() is (case == "held"), case


# PRESS-0213 INV-7 (docs/specs/PRESS-0213-site-identity.md § 4.5).


def test_undo_restores_the_identity_and_keeps_it_when_absent(tmp_path):
    """INV-7. Breaks when undo ignores the file, or wipes the name where the
    fetched state has none."""
    for case in ("held", "absent"):
        root = tmp_path / case
        root.mkdir()
        folder = _folder(root)
        store.write(folder, _entry("seaside"), draft=False)
        store.write_identity(folder, store.Identity("Now"))
        files = {**_furnished(root), **_content(root, published=(_entry("seaside"),))}
        if case == "held":
            scratch = root / "previous-identity"
            scratch.mkdir()
            files["content/identity/identity.json"] = (
                store.write_identity(scratch, store.Identity("Then")).read_bytes())

        _undo(folder, _previous(files))

        expected = "Then" if case == "held" else "Now"
        assert store.read_identity(folder) == store.Identity(expected), case
        assert ("identity.json" in _binned(folder)) is (case == "held"), case


# PRESS-0196 INV-11 (docs/specs/PRESS-0196-site-look.md § 4.7).

LOOK_FILES = (store.LOOK_CHOICES_NAME, store.EXTRA_CSS_NAME, store.STYLE_CODE_NAME)


def _look(folder: Path) -> dict[str, bytes | None]:
    found = {}
    for name in LOOK_FILES:
        path = store.look_path_for(folder, name)
        found[name] = path.read_bytes() if path.is_file() else None
    return found


def test_undo_restores_the_look_as_one_unit(tmp_path):
    """INV-11. Breaks when undo restores choices.json without its style.css,
    or replaces the Store's look with none or with one it cannot read."""
    for case in ("earlier", "none", "unreadable"):
        root = tmp_path / case
        root.mkdir()
        folder = _folder(root)
        store.write(folder, _entry("seaside"), draft=False)
        starter_look.save(folder, starter_look.defaults("sunrise"), "")
        now = _look(folder)
        files = {**_furnished(root), **_content(root, published=(_entry("seaside"),))}
        scratch = root / "previous-look"
        scratch.mkdir()
        starter_look.save(scratch, starter_look.defaults("harbour"), "h1 { color: red; }")
        then = _look(scratch)
        if case != "none":
            files.update({f"content/{store.LOOK_FOLDER}/{name}": data
                          for name, data in then.items()})
        if case == "unreadable":
            files[f"content/{store.LOOK_FOLDER}/{store.LOOK_CHOICES_NAME}"] = b'{"version": 2}'

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            _undo(folder, _previous(files))

        assert _look(folder) == (then if case == "earlier" else now), case
        binned = set(_binned(folder)) & set(LOOK_FILES)
        assert binned == (set(LOOK_FILES) if case == "earlier" else set()), case
        kept = [w for w in caught if isinstance(w.message, store.StoreNotice)
                and w.message.key == "notice.undo.look_kept"]
        assert bool(kept) is (case == "unreadable"), case


def test_address_forwards_come_back(tmp_path):
    """PRESS-0210 INV-12: a fetched state holding addresses.json leaves the
    Store's address forwards equal to it, and a build carries the file.

    Breaks when _Build.content or undo._FORWARDS lacks the file."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_address_forwards(folder, {"x.html": "index"})
    scratch = tmp_path / "previous-addresses"
    scratch.mkdir()
    fetched = store.write_address_forwards(scratch, {"about.html": "index"}).read_bytes()
    files = {**_furnished(tmp_path), **_content(tmp_path, published=(_entry("seaside"),)),
             "content/forwards/addresses.json": fetched}

    _undo(folder, _previous(files))

    assert store.read_address_forwards(folder) == {"about.html": "index"}
    into = tmp_path / "built"
    builder.build(folder, _settings(tmp_path), into)
    assert (into / "content/forwards/addresses.json").is_file()


# ------------------------------------------- PRESS-0376: review 2026-11-16 ---


def test_an_options_file_written_over_is_written_back_not_binned(tmp_path, monkeypatch):
    """§ 4.3's table: a reversal of "wrote over a file that was there" writes
    the remembered value back, and never bins the file it is putting back.
    Both binnings land in one second here, as on a quick failure.

    Breaks when the options branch records a bin reversal for a file that
    was there: the second bin of options.json in one second is refused, the
    refusal replaces the real failure, and the reversals before it never run."""
    monkeypatch.setattr(store, "_now", lambda: datetime(2026, 11, 17, 9, 0, 0))  # noqa: DTZ001
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_journal(folder, False)
    remembered = store.options_path_for(folder).read_bytes()
    scratch = tmp_path / "previous-options"
    scratch.mkdir()
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside"),),
                        comments=(("seaside", (_comment("1"),)),)),
             "content/options/options.json": store.write_journal(scratch, True).read_bytes()}

    def refused(*args, **kwargs):
        raise OSError("the disk refused the comments")

    monkeypatch.setattr(store, "write_comments", refused)
    with pytest.raises(OSError, match="refused the comments"):
        _undo(folder, _previous(files))
    assert store.options_path_for(folder).read_bytes() == remembered
    assert store.journal_on(folder) is False


def test_a_kept_address_is_not_one_the_fetched_state_publishes(tmp_path):
    """§ 4.4: his version is kept under an address the fetched state does not
    publish, whatever order the fetched entries come in, so one slug never
    names two entries (docs/design.md § What may depend on what).

    Breaks when the kept address is chosen from the Store alone: here the
    fetched `seaside-before-undo` is written after it, as a published entry
    beside his kept draft of the same slug."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="His newer words."), draft=False)
    state = undo.State(entries={"seaside": _entry("seaside", body="The older words."),
                                "seaside-before-undo": _entry("seaside-before-undo",
                                                              body="An older entry.")})

    changed = undo.reconcile(folder, state, [])

    assert changed.kept == ["seaside-before-undo-2"]
    assert store.read(store.path_for(folder, "seaside-before-undo-2", draft=True)).body == (
        "His newer words.")
    assert store.list_slugs(folder, draft=True) == ("seaside-before-undo-2",)


def test_a_kept_address_is_not_one_the_fetched_forwards_send_on(tmp_path):
    """§ 4.4 and PRESS-0182: the fetched forwards file is restored after the
    entries, so a kept address must not be one of its old addresses, or his
    draft would sit at an address that forwards elsewhere.

    Breaks when the kept address is checked against the Store's forwards
    alone."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="His newer words."), draft=False)
    scratch = tmp_path / "previous-forwards"
    scratch.mkdir()
    files = {**_furnished(tmp_path),
             **_content(tmp_path, published=(_entry("seaside", body="The older words."),
                                             _entry("harbour"))),
             "content/forwards/forwards.json": store.write_forwards(
                 scratch, {"seaside-before-undo": "harbour"}).read_bytes()}

    result = _undo(folder, _previous(files))

    assert list(result.kept) == ["seaside-before-undo-2"]
    assert store.read_forwards(folder) == {"seaside-before-undo": "harbour"}


def test_a_fetch_area_that_cannot_be_emptied_stops_the_undo(tmp_path, monkeypatch):
    """INV-1 and § 4.3 step 1: undo never reads a fetch area it did not just
    create. Where a file survives the emptying -- one another program holds
    open on Windows -- undo stops with its own failure, before the fetch, and
    the Store is untouched.

    Breaks when step 1 swallows the failure to empty the area and goes on."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Now."), draft=False)
    fetch = folder / undo.FETCH_FOLDER
    fetch.mkdir()
    (fetch / "held-open.txt").write_text("stale", encoding="utf-8")
    monkeypatch.setattr(undo.shutil, "rmtree", lambda *args, **kwargs: None)
    before = _files_under(folder)
    transport = _previous({**_furnished(tmp_path),
                           **_content(tmp_path, published=(_entry("seaside"),))})

    with pytest.raises(undo.FetchAreaInUse):
        _undo(folder, transport)

    assert _files_under(folder) == before
    assert transport.requests == [], "undo fetched into an area it could not empty"
    sentence = face.sentence_for(undo.FetchAreaInUse("x"), publishing=False)
    assert sentence.site is face.Site.UNCHANGED


def test_a_demotion_cut_short_is_settled_by_the_next_press(tmp_path, monkeypatch):
    """§ 6: closing the console mid-undo leaves the Store as far as it got, and
    pressing Undo again settles it. A demotion is two Store calls; killed
    between them, the entry must be either still published, so the next press
    demotes it, or a draft carrying the mark. A draft without the mark is
    neither: the next press leaves it alone, and publishing it later dates an
    old entry as new, which § 4.5's mark exists to prevent.

    Breaks when the entry leaves published/ before its marked text is
    written."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Newer words."), draft=False)

    class Killed(BaseException):
        """The process ending; nothing after it runs, reversals included."""

    moves = []
    for name in ("write", "unpublish"):
        real = getattr(store, name)

        def counted(*args, _real=real, **kwargs):
            moves.append(1)
            if len(moves) == 2:
                raise Killed
            return _real(*args, **kwargs)

        monkeypatch.setattr(store, name, counted)
    with pytest.raises(Killed):
        undo._demote(folder, "seaside", [], undo._Changed())
    monkeypatch.undo()

    if "seaside" in store.list_slugs(folder, draft=False):
        undo._demote(folder, "seaside", [], undo._Changed())   # the next press
    left = store.read(store.path_for(folder, "seaside", draft=True))
    assert any(name == UNDONE for name, _ in left.extra), (
        "the cut-short demotion left a draft without the mark, which no press "
        "settles")
    assert left.body == "Newer words."


# ------------------------------------------- PRESS-0354 § 4.6: Undo on Netlify ---


def _on_netlify(folder: Path) -> settings.Settings:
    saved = dataclasses.replace(
        _settings(folder), host="netlify", netlify_site=netlify_fake.SITE, repository="",
        credentials=settings.Credentials(store="keyring", github_account="github",
                                         google_account=None, netlify_account="netlify"))
    settings.save(folder, saved)
    return saved


def _publish_netlify(folder: Path, fake: netlify_fake.FakeNetlify, *slugs: str) -> str:
    """Publish the site with `slugs` added as published entries; the live deploy."""
    for slug in slugs:
        store.write(folder, _entry(slug, body=f"About {slug}."), draft=False)
    publishing.publish(folder, settings.load(folder), KEY, entry=None, transport=fake)
    return fake.live


@pytest.mark.parametrize("restore_updates", [True, False])
def test_netlify_undo_restores_and_toggles(tmp_path, restore_updates):
    """PRESS-0354 INV-12: Undo restores the deploy with the latest
    `published_at` other than the live one, its only write is the restore,
    and a second press restores the deploy the first replaced. Breaks when
    the second press restores a third deploy, or a new deploy is made."""
    folder = _folder(tmp_path)
    _on_netlify(folder)
    fake = netlify_fake.FakeNetlify(restore_updates=restore_updates)
    first = _publish_netlify(folder, fake, "seaside")
    second = _publish_netlify(folder, fake, "harbour")
    assert first != second
    made = len(fake.deploys)

    fake.requests.clear()
    result = undo.undo(folder, settings.load(folder), KEY, transport=fake)
    assert fake.live == first
    assert [(method, url.rsplit("/", 1)[-1]) for method, url, _ in fake.writes()] == [
        ("POST", "restore")]
    assert len(fake.deploys) == made
    assert result.demoted == ("harbour",)
    assert "harbour" in store.list_slugs(folder, draft=True)
    assert result.put_back and "with your next publish" in undo._summary(result)

    undo.undo(folder, settings.load(folder), KEY, transport=fake)
    assert fake.live == second
    assert "harbour" in store.list_slugs(folder, draft=False)

    if restore_updates:
        # publish, publish, Undo, publish, Undo: the last Undo reaches the
        # deploy live before the third publish, which the first Undo restored.
        undo.undo(folder, settings.load(folder), KEY, transport=fake)
        assert fake.live == first
        third = _publish_netlify(folder, fake, "lighthouse")
        assert third not in (first, second)
        undo.undo(folder, settings.load(folder), KEY, transport=fake)
        assert fake.live == first


def test_netlify_undo_downloads_only_from_the_deploy(tmp_path):
    """PRESS-0354 INV-13: Undo downloads only from the earlier deploy's own
    address, and only where it is Netlify's. Breaks when any download goes to
    another host."""
    folder = _folder(tmp_path)
    _on_netlify(folder)
    fake = netlify_fake.FakeNetlify()
    first = _publish_netlify(folder, fake, "seaside")
    _publish_netlify(folder, fake, "harbour")
    before = _files_under(folder)
    fake.deploys[first]["deploy_ssl_url"] = "https://d1--sea.example.org"
    fake.requests.clear()

    with pytest.raises(publisher.PublishError):
        undo.undo(folder, settings.load(folder), KEY, transport=fake)
    assert all(url.startswith(netlify_fake.API) for _, url, _ in fake.requests)
    assert fake.writes() == []
    assert _files_under(folder) == before


@pytest.mark.parametrize("case", ["no earlier deploy", "not made by Pressless",
                                  "deleted by Netlify"])
def test_netlify_nothing_to_undo(tmp_path, case):
    """PRESS-0354 INV-14: with no earlier deploy, no `pressless-files.json`,
    or a 404 for the earlier deploy itself, Undo raises NoPreviousState or
    PreviousGone and changes no Store file. Breaks when any case writes the
    Store or restores a deploy."""
    folder = _folder(tmp_path)
    _on_netlify(folder)
    fake = netlify_fake.FakeNetlify()
    if case == "not made by Pressless":
        fake.seed({"index.html": b"<p>someone else's</p>"})
    first = _publish_netlify(folder, fake, "seaside")
    if case == "deleted by Netlify":
        _publish_netlify(folder, fake, "harbour")
        fake.fail = lambda method, url, _: ((404, {"message": "Not Found"})
                                            if first in url else None)
    before = _files_under(folder)
    fake.requests.clear()

    expected = (netlify.PreviousGone if case == "deleted by Netlify"
                else publisher.NoPreviousState)
    with pytest.raises(expected) as refused:
        undo.undo(folder, settings.load(folder), KEY, transport=fake)
    if case != "deleted by Netlify":
        assert not isinstance(refused.value, netlify.PreviousGone)
    assert fake.writes() == []
    assert _files_under(folder) == before


@pytest.mark.parametrize("status", [401, 403])
def test_netlify_undo_on_a_private_site_says_it_is_private(tmp_path, status):
    """PRESS-0503: where Netlify keeps the site private, the earlier deploy's
    own address refuses Undo's download, and Undo says the site is private,
    never that the sign-in was refused. Breaks when it reads as SignInRefused,
    or changes a Store file."""
    folder = _folder(tmp_path)
    _on_netlify(folder)
    fake = netlify_fake.FakeNetlify()
    _publish_netlify(folder, fake, "seaside")
    _publish_netlify(folder, fake, "harbour")
    fake.fail = lambda method, url, _: ((status, {"message": "Login Redirect"})
                                        if not url.startswith(netlify_fake.API) else None)
    before = _files_under(folder)
    fake.requests.clear()

    with pytest.raises(netlify.SitePrivate) as refused:
        undo.undo(folder, settings.load(folder), KEY, transport=fake)
    assert not isinstance(refused.value, publisher.SignInRefused)
    assert fake.writes() == []
    assert _files_under(folder) == before
    sentence = face.sentence_for(refused.value, publishing=False)
    assert "private" in sentence.what and "Visitor access" in sentence.next
