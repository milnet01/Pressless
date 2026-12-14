# Publish: one button writes, builds and publishes (PRESS-0013).
#
# Each test names the invariant it holds, from docs/specs/PRESS-0013-publish.md
# § 5. The words the page must carry are written out here rather than imported:
# shared, they would compare the module against itself (CLAUDE.md, the trap
# recorded for test_settings.py).
#
# GitHub is the Publisher tests' own recording double, answering by URL, and
# Credentials is a double, so no test reaches the network or a real keyring.
from __future__ import annotations

import contextlib
import dataclasses
import hashlib
import html
import json
import shutil
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
import test_netlify as netlify_fake
from _face_session import Browser
from test_editor import _binned
from test_publisher import (
    _is_reference_update,
    _is_write,
    _listing,
    _reads,
    _Transport,
    _tree_creation_paths,
    _writes,
)

from pressless import (
    builder,
    credentials,
    editor,
    face,
    pressing,
    publisher,
    publishing,
    settings,
    store,
)

KEY = "ghp_SENTINELpublishingKEY0123456789"
REPLACES = "Replaces"
UNKNOWN_WORDS = "Pressless cannot tell whether your site changed."
HEADER = "<header>{{NAVIGATION}}</header>\n"
NAVIGATION = '<nav><a href="{{UP}}blog/index.html" data-nav="Journal">Journal</a></nav>'
FOOTER = "<footer>{{YEAR}}</footer>\n"
NOW = datetime(2026, 9, 17, 10, 0, 0, 123456)


def _folder(tmp_path: Path) -> Path:
    folder = tmp_path / "data"
    folder.mkdir()
    for name, text in (("header", HEADER), ("navigation", NAVIGATION), ("footer", FOOTER)):
        store.write_html(folder, store.FURNITURE_FOLDER, name, text)
    settings.save(folder, _settings(folder))
    return folder


def _settings(folder: Path) -> settings.Settings:
    return settings.Settings(
        site_folder=folder / "site", repository="owner/owner.github.io",
        site_address="https://example.org",
        daily_prompt_filter="", untouchable=("CNAME",),
        credentials=settings.Credentials(store="keyring", github_account="github",
                                         google_account=None),
        analytics_property_id=None)


def _entry(slug: str, *, body: str = "Words.", date: str = "2014-11-09 21:32:00",
           extra: tuple[tuple[str, str], ...] = ()) -> store.Entry:
    return store.Entry(slug=slug, title=slug.title(), date=datetime.fromisoformat(date),
                       categories=(), tags=(), body=body, extra=extra)


def _github(**kwargs) -> _Transport:
    return _Transport(reads=_reads(_listing([])), writes=_writes(), **kwargs)


def _refusing() -> _Transport:
    return _Transport(responses=[(401, {}, b'{"message": "Bad credentials"}')])


def _key(monkeypatch: pytest.MonkeyPatch, *, raises: Exception | None = None) -> None:
    def read(kind: str, folder: Path, account: str) -> str:
        if raises is not None:
            raise raises
        return KEY
    monkeypatch.setattr(credentials, "read", read)


def _base(folder: Path, slug: str, *, draft: bool) -> str:
    return hashlib.sha256(store.path_for(folder, slug, draft=draft).read_bytes()).hexdigest()


def _state(folder: Path) -> dict[tuple[bool, str], store.Entry]:
    return {(draft, slug): store.read(store.path_for(folder, slug, draft=draft))
            for draft in (True, False) for slug in store.list_slugs(folder, draft=draft)}


class _Browser(Browser):
    def __init__(self, served: face.Face) -> None:
        super().__init__(served, timeout=30)

    def publish(self, slug: str, draft: bool, base: str, *, body: str | None = None,
                folder: Path) -> tuple[int, str]:
        entry = store.read(store.path_for(folder, slug, draft=draft))
        form = {"slug": slug, "draft": "1" if draft else "0", "base": base,
                "title": entry.title, "categories": "", "tags": "",
                "body": entry.body if body is None else body}
        status, _, page = self.request("POST", "/publish", form)
        return status, page


@contextlib.contextmanager
def _pressless(folder: Path, transport: _Transport) -> Iterator[_Browser]:
    served = face.serve(folder)
    try:
        editor.register(served, folder)
        publishing.register(served, folder, transport=transport)
        yield _Browser(served)
    finally:
        served.stop()


# ------------------------------------------------------------------ INV-1 ---


def test_a_draft_is_dated_and_published(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    monkeypatch.setattr(publishing, "_now", lambda: NOW)
    _key(monkeypatch)
    github = _github()
    with _pressless(folder, github) as browser:
        status, text = browser.publish("seaside", True, _base(folder, "seaside", draft=True),
                                       folder=folder)
    assert status == 200, text
    reply = json.loads(text)
    assert reply["published"] is True and reply["slug"] == "seaside"
    assert reply["busy"] is False  # PRESS-0235 § 4.4
    assert reply["draft"] is False
    assert store.list_slugs(folder, draft=True) == ()
    published = store.read(store.path_for(folder, "seaside", draft=False))
    assert published.date == datetime(2026, 9, 17, 10, 0, 0)
    assert "blog/2026/09/17/seaside/index.html" in (_tree_creation_paths(github) or set())


# ------------------------------------------------------------------ INV-2 ---


def test_a_working_copy_is_published_over_its_entry(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Before."), draft=False)
    store.write(folder, _entry("seaside-changes", body="After.", date="2020-01-01 00:00:00",
                               extra=((REPLACES, "seaside"),)), draft=True)
    _key(monkeypatch)
    with _pressless(folder, _github()) as browser:
        status, text = browser.publish("seaside-changes", True,
                                       _base(folder, "seaside-changes", draft=True),
                                       folder=folder)
    assert status == 200, text
    published = store.read(store.path_for(folder, "seaside", draft=False))
    assert published.body == "After."
    assert published.date == datetime(2014, 11, 9, 21, 32)
    assert all(name != REPLACES for name, _ in published.extra)
    assert store.list_slugs(folder, draft=True) == ()
    assert _binned(folder) == ["seaside-changes.txt"]


def test_a_copy_left_behind_is_said(tmp_path, monkeypatch):
    """§ 4.2: a working copy that cannot be binned after a publish that
    succeeded is named in the reply, and its site part says the site was
    updated -- never that it did not change (PRESS-0145)."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Before."), draft=False)
    store.write(folder, _entry("seaside-changes", body="After.", date="2020-01-01 00:00:00",
                               extra=((REPLACES, "seaside"),)), draft=True)
    _key(monkeypatch)

    def cannot_bin(folder, path):
        raise store.StoreError("the bin is not writable")

    monkeypatch.setattr(store, "move_to_bin", cannot_bin)
    with _pressless(folder, _github()) as browser:
        status, text = browser.publish("seaside-changes", True,
                                       _base(folder, "seaside-changes", draft=True),
                                       folder=folder)
    assert status == 200, text
    reply = json.loads(text)
    assert reply["published"] is True, reply
    notices = html.unescape(reply["notices"])
    assert "was left in place after publishing" in notices, notices
    assert "Your site has been updated." in notices, notices
    assert "Your site has not changed." not in notices, notices
    # PRESS-0480: why it was left is in the log, for Send my log.
    assert "the bin is not writable" in (folder / "pressless.log").read_text(encoding="utf-8")


# ------------------------------------------------------------------ INV-3 ---


def test_a_failed_publish_puts_the_files_back(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Before."), draft=False)
    store.write(folder, _entry("seaside-changes", body="After.",
                               extra=((REPLACES, "seaside"),)), draft=True)
    store.write(folder, _entry("harbour"), draft=True)
    saved = _settings(folder)
    before = _state(folder)

    for entry in ("seaside-changes", "harbour"):
        with pytest.raises(publisher.Refused):
            publishing.publish(folder, saved, KEY, entry=entry, transport=_refusing())
        assert _state(folder) == before, entry
        assert _binned(folder) == []

    def stopped(*args, **kwargs):
        raise builder.BuildStopped("a file cannot be built")

    monkeypatch.setattr(builder, "build", stopped)
    for entry in ("seaside-changes", "harbour"):
        with pytest.raises(builder.BuildStopped):
            publishing.publish(folder, saved, KEY, entry=entry, transport=_github())
        assert _state(folder) == before, entry
        assert _binned(folder) == []


def test_a_stop_during_the_upload_puts_nothing_back(tmp_path, monkeypatch):
    """PRESS-0162 (review-code L7.3): a KeyboardInterrupt mid-upload is not
    an Exception, so it reached the put-back -- though GitHub may already
    have taken the upload, and § 4.6 never puts back an entry whose
    publish outcome is unknown. The stop still goes on up."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("harbour"), draft=True)
    saved = _settings(folder)

    def interrupted(*args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(publisher, "publish", interrupted)
    with pytest.raises(KeyboardInterrupt):
        publishing.publish(folder, saved, KEY, entry="harbour", transport=_github())
    assert store.list_slugs(folder, draft=False) == ("harbour",)
    assert store.list_slugs(folder, draft=True) == ()



class _Ended(BaseException):
    """The process ending under a publish: nothing after it runs."""


def test_a_publish_a_stop_cuts_short_leaves_the_site_whole(tmp_path, monkeypatch):
    """PRESS-0410: a plain stop does not wait for editor.LOCK, and the Face's
    threads die with the process, so a stop can end a publish part way. What
    is left is the files at that instant, copied here at the first upload:
    the entry moved and the site built, nothing sent. The branch never moved,
    because its update is the last request (PRESS-0009 INV-3). Publishing
    again from those files sends the entry (PRESS-0013 § 6)."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    monkeypatch.setattr(publishing, "_now", lambda: NOW)
    left = tmp_path / "left"

    class Stopped(_Transport):
        def request(self, method, url, body, headers):
            if _is_write(method) and "/git/blobs" in url:
                self.requests.append((method, url, body, headers))
                shutil.copytree(folder, left)   # what the ended process leaves
                raise _Ended
            return super().request(method, url, body, headers)

    stopped = Stopped(reads=_reads(_listing([])), writes=_writes())
    with pytest.raises(_Ended):
        publishing.publish(folder, _settings(folder), KEY, entry="seaside", transport=stopped)
    assert not [request for request in stopped.requests if _is_reference_update(*request[:2])]
    assert store.list_slugs(left, draft=False) == ("seaside",)
    assert store.list_slugs(left, draft=True) == ()

    again = _github()
    publishing.publish(left, _settings(left), KEY, entry=None, transport=again)
    assert "blog/2026/09/17/seaside/index.html" in (_tree_creation_paths(again) or set())
    assert _is_reference_update(*again.requests[-1][:2])

# ------------------------------------------------------------------ INV-4 ---


def test_an_unknown_outcome_stays_published(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Before."), draft=False)
    store.write(folder, _entry("seaside-changes", body="After.",
                               extra=((REPLACES, "seaside"),)), draft=True)
    _key(monkeypatch)
    with _pressless(folder, _github(fail_at="/git/refs")) as browser:
        status, text = browser.publish("seaside-changes", True,
                                       _base(folder, "seaside-changes", draft=True),
                                       folder=folder)
    assert status == 200, text
    reply = json.loads(text)
    assert reply["published"] is False and UNKNOWN_WORDS in reply["failure"]
    assert store.read(store.path_for(folder, "seaside", draft=False)).body == "After."
    assert _binned(folder) == ["seaside-changes.txt"]
    assert reply["slug"] == "seaside" and reply["draft"] is False


def test_an_unknown_outcome_says_the_copy_was_left(tmp_path, monkeypatch):
    """§ 4.3: a working copy that cannot be binned after an unknown outcome is
    named in a notice whose site part is unknown (PRESS-0147)."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Before."), draft=False)
    store.write(folder, _entry("seaside-changes", body="After.",
                               extra=((REPLACES, "seaside"),)), draft=True)
    _key(monkeypatch)

    def cannot_bin(folder, path):
        raise store.StoreError("the bin is not writable")

    monkeypatch.setattr(store, "move_to_bin", cannot_bin)
    with _pressless(folder, _github(fail_at="/git/refs")) as browser:
        status, text = browser.publish("seaside-changes", True,
                                       _base(folder, "seaside-changes", draft=True),
                                       folder=folder)
    assert status == 200, text
    reply = json.loads(text)
    assert reply["published"] is False and UNKNOWN_WORDS in reply["failure"]
    assert store.list_slugs(folder, draft=True) == ("seaside-changes",)
    notices = html.unescape(reply["notices"])
    assert "waiting draft from this publish was left in place" in notices, notices
    assert "Pressless cannot tell whether your site changed." in notices, notices
    assert "was left in place after publishing" not in notices, notices
    assert "Your site has been updated." not in notices, notices
    assert "the bin is not writable" in (folder / "pressless.log").read_text(encoding="utf-8")


# ------------------------------------------------------------------ INV-5 ---


def test_nothing_moves_without_a_key(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    _key(monkeypatch, raises=credentials.NotStored("no key"))
    github = _github()
    with _pressless(folder, github) as browser:
        status, text = browser.publish("seaside", True, _base(folder, "seaside", draft=True),
                                       folder=folder)
    assert status == 200, text
    assert json.loads(text)["published"] is False
    # press_failure names the secret: "that secret" sends him looking for one.
    assert "Pressless does not have your publishing key yet." in html.unescape(
        json.loads(text)["failure"])
    assert store.list_slugs(folder, draft=True) == ("seaside",)
    assert store.read(store.path_for(folder, "seaside", draft=True)).date == datetime(
        2014, 11, 9, 21, 32)
    assert github.requests == []


# ------------------------------------------------------------------ INV-6 ---


def _entries_gone(folder: Path) -> settings.Settings:
    """A site published with an entry, whose Store then lost it: the accident
    the guard is for. The site folder still holds the entry's page."""
    saved = _settings(folder)
    store.write(folder, _entry("seaside"), draft=True)
    publishing.publish(folder, saved, KEY, entry="seaside", transport=_github())
    store.path_for(folder, "seaside", draft=False).unlink()
    return saved


def test_publishing_nothing_is_refused(tmp_path):
    folder = _folder(tmp_path)
    saved = _entries_gone(folder)
    built = _hashes(saved.site_folder)
    github = _github()
    with pytest.raises(publishing.NothingToPublish):
        publishing.publish(folder, saved, KEY, entry=None, transport=github)
    assert _hashes(saved.site_folder) == built
    assert github.requests == []

    publishing.publish(folder, saved, KEY, entry=None, emptying=True, transport=github)
    assert _hashes(saved.site_folder) != built
    assert github.requests


def test_a_site_that_never_had_an_entry_publishes(tmp_path):
    """PRESS-0358. Breaks when the guard refuses a site whose last build held
    no entry page, or a starter's first publish."""
    folder = _folder(tmp_path)
    saved = _settings(folder)
    store.write_journal(folder, False)
    publishing.publish(folder, saved, KEY, entry=None, transport=_github())
    store.write_journal(folder, True)
    github = _github()
    publishing.publish(folder, saved, KEY, entry=None, transport=github)
    assert github.requests

    (tmp_path / "new").mkdir()
    starter = _starter_folder(tmp_path / "new")
    store.write_journal(starter, True)
    github = _github()
    publishing.publish(starter, _settings(starter), KEY, entry=None, transport=github)
    assert github.requests


def test_a_site_never_built_here_is_refused(tmp_path):
    """PRESS-0358, PRESS-0446. Breaks when no site folder is read as no
    entries lost where the repository still holds an entry page: a Store
    restored without its entries has no last build to show for them."""
    folder = _folder(tmp_path)
    saved = _settings(folder)
    github = _Transport(reads=_reads(_listing([("blog/2014/11/09/seaside/index.html", "s")])),
                        writes=_writes())
    with pytest.raises(publishing.NothingToPublish):
        publishing.publish(folder, saved, KEY, entry=None, transport=github)
    assert not saved.site_folder.exists()
    assert not any(_is_write(method) for method, *_ in github.requests)

    saved.site_folder.mkdir()
    with pytest.raises(publishing.NothingToPublish):
        publishing.publish(folder, saved, KEY, entry=None, transport=github)
    with pytest.raises(publishing.NothingToPublish):
        publishing.preview(folder, saved, KEY, transport=github)
    assert not any(_is_write(method) for method, *_ in github.requests)


def test_a_site_started_blank_publishes(tmp_path):
    """PRESS-0446: setup without the starter leaves the journal on, no entry
    and no site folder, and a repository holding no entry page has none to
    lose. Breaks when the guard refuses it, or reads a page beside an entry
    page's address as one."""
    folder = _folder(tmp_path)
    saved = _settings(folder)
    store.write_html(folder, store.PAGES_FOLDER, "about", "<p>About.</p>")
    github = _Transport(reads=_reads(_listing([("blog/index.html", "s"),
                                               ("blog/2014/11/09/index.html", "s")])),
                        writes=_writes())
    assert publishing.preview(folder, saved, KEY, transport=github).pages
    publishing.publish(folder, saved, KEY, entry=None, transport=github)
    assert any(_is_reference_update(method, url) for method, url, *_ in github.requests)


def test_the_preview_refuses_as_the_press_does(tmp_path):
    """PRESS-0358. Breaks when the preview skips the guard, and so lists pages
    for a press that then refuses."""
    folder = _folder(tmp_path)
    saved = _entries_gone(folder)
    before = _hashes(folder)
    with pytest.raises(publishing.NothingToPublish):
        publishing.preview(folder, saved, KEY, transport=_github())
    assert _hashes(folder) == before

    store.write(folder, _entry("low-tide"), draft=True)
    publishing.preview(folder, saved, KEY, entry="low-tide", transport=_github())


# ------------------------------------------------------------------ INV-7 ---


def test_the_key_is_never_shown(tmp_path, monkeypatch, capfd):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    store.write(folder, _entry("harbour"), draft=True)
    _key(monkeypatch)
    bodies = []
    with _pressless(folder, _github()) as browser:
        bodies.append(browser.publish("seaside", True, _base(folder, "seaside", draft=True),
                                      folder=folder)[1])
    with _pressless(folder, _refusing()) as browser:
        bodies.append(browser.publish("harbour", True, _base(folder, "harbour", draft=True),
                                      folder=folder)[1])
    assert "Refused" not in bodies[0] and json.loads(bodies[1])["published"] is False
    log = (folder / "pressless.log").read_text(encoding="utf-8")
    out, err = capfd.readouterr()
    for text in (*bodies, log, out, err):
        assert KEY not in text


# ------------------------------------------------------------------ INV-9 ---


def test_a_failed_publish_names_the_saved_file(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    _key(monkeypatch)
    with _pressless(folder, _refusing()) as browser:
        status, text = browser.publish("seaside", False,
                                       _base(folder, "seaside", draft=False),
                                       body="Changed.", folder=folder)
    assert status == 200, text
    reply = json.loads(text)
    copy = editor.working_copy(folder, "seaside")
    assert reply["published"] is False and copy is not None
    assert reply["slug"] == copy and reply["draft"] is True
    assert reply["base"] == _base(folder, copy, draft=True)


# ---------------------------------------- PRESS-0015 INV-3, INV-4, INV-5 ---
#
# The three that live here rather than in tests/test_undo.py: each is about
# what `publishing._move` does with the mark undo leaves, not about the undo
# sequence (docs/specs/PRESS-0015-undo.md § 5).


UNDONE = "Undone"


def test_a_demoted_draft_keeps_its_date(tmp_path, monkeypatch):
    """PRESS-0015 INV-3: publishing a demoted draft again keeps the date it
    carried as a published entry, and strips the mark."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", date="2014-11-09 21:32:00",
                               extra=((UNDONE, "2026-09-21 14:02:11"),)), draft=True)
    monkeypatch.setattr(publishing, "_now", lambda: NOW)
    _key(monkeypatch)
    with _pressless(folder, _github()) as browser:
        status, text = browser.publish("seaside", True, _base(folder, "seaside", draft=True),
                                       folder=folder)
    assert status == 200, text
    published = store.read(store.path_for(folder, "seaside", draft=False))
    assert published.date == datetime(2014, 11, 9, 21, 32)
    assert all(name != UNDONE for name, _ in published.extra)
    assert UNDONE not in store.path_for(folder, "seaside", draft=False).read_text("utf-8")


def test_a_copy_of_a_demoted_entry_publishes_over_it(tmp_path, monkeypatch):
    """PRESS-0015 INV-4: a working copy whose `Replaces` names a demoted draft
    publishes over that address, and both drafts are binned."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Before.", date="2014-11-09 21:32:00",
                               extra=((UNDONE, "2026-09-21 14:02:11"),)), draft=True)
    store.write(folder, _entry("seaside-changes", body="After.",
                               date="2020-01-01 00:00:00",
                               extra=((REPLACES, "seaside"),)), draft=True)
    monkeypatch.setattr(publishing, "_now", lambda: NOW)
    _key(monkeypatch)
    with _pressless(folder, _github()) as browser:
        status, text = browser.publish("seaside-changes", True,
                                       _base(folder, "seaside-changes", draft=True),
                                       folder=folder)
    assert status == 200, text
    published = store.read(store.path_for(folder, "seaside", draft=False))
    assert published.body == "After."
    assert published.date == datetime(2014, 11, 9, 21, 32)
    assert all(name not in (REPLACES, UNDONE) for name, _ in published.extra)
    assert store.list_slugs(folder, draft=True) == ()
    assert _binned(folder) == ["seaside-changes.txt", "seaside.txt"]


def test_a_replaces_naming_a_plain_draft_is_not_a_copy(tmp_path, monkeypatch):
    """PRESS-0015 INV-5: the widening in INV-4 keys on the mark, not on
    `Replaces` alone -- otherwise one draft would destroy another."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Mine.", date="2014-11-09 21:32:00"),
                draft=True)
    store.write(folder, _entry("seaside-changes", body="After.",
                               extra=((REPLACES, "seaside"),)), draft=True)
    monkeypatch.setattr(publishing, "_now", lambda: NOW)
    _key(monkeypatch)
    with _pressless(folder, _github()) as browser:
        status, text = browser.publish("seaside-changes", True,
                                       _base(folder, "seaside-changes", draft=True),
                                       folder=folder)
    assert status == 200, text
    assert store.list_slugs(folder, draft=False) == ("seaside-changes",)
    published = store.read(store.path_for(folder, "seaside-changes", draft=False))
    assert published.body == "After."
    left = store.read(store.path_for(folder, "seaside", draft=True))
    assert left.body == "Mine." and left.date == datetime(2014, 11, 9, 21, 32)


def test_a_move_that_cannot_publish_leaves_the_draft_as_it_was(tmp_path, monkeypatch):
    """PRESS-0135 #26: step 1 rewrites an ordinary draft (dated, its marks
    stripped) and then publishes it. Where that publish fails -- a slug already
    published, a refused rename -- nothing had been recorded to put back, so
    the draft stayed rewritten. It is written back before the failure is
    raised.

    Breaks when the draft is rewritten and not restored on a failed move.
    """
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside", body="Mine.", extra=((publishing.UNDONE, "then"),)),
                draft=True)
    before = store.path_for(folder, "seaside", draft=True).read_bytes()

    def refused(*args, **kwargs):
        raise store.SlugInUse("seaside is already published")

    monkeypatch.setattr(store, "publish", refused)
    with pytest.raises(store.SlugInUse):
        publishing.publish(folder, _settings(folder), "a-key", entry="seaside",
                           transport=_github())
    assert store.path_for(folder, "seaside", draft=True).read_bytes() == before


# PRESS-0214 INV-5, INV-6 (docs/specs/PRESS-0214-journal-switch.md § 4.3).


def test_the_guard_runs_only_with_a_journal(tmp_path):
    """INV-5. Breaks when the guard ignores the switch, or is dropped."""
    folder = _folder(tmp_path)
    saved = _entries_gone(folder)
    store.write_journal(folder, False)
    github = _github()
    publishing.publish(folder, saved, KEY, entry=None, transport=github)
    assert github.requests

    store.write_journal(folder, True)
    saved = _entries_gone(folder)
    with pytest.raises(publishing.NothingToPublish):
        publishing.publish(folder, saved, KEY, entry=None, transport=_github())


def test_an_entry_will_not_publish_with_the_journal_off(tmp_path):
    """INV-6. Breaks when the check runs after the move, or not at all."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    store.write_journal(folder, False)
    before = _state(folder)
    github = _github()
    with pytest.raises(publishing.JournalOff):
        publishing.publish(folder, _settings(folder), KEY, entry="seaside", transport=github)
    assert _state(folder) == before
    assert github.requests == []
    assert face.sentence_for(publishing.JournalOff("x"), publishing=False).what


def test_no_entry_remaining_names_a_step_the_person_can_take() -> None:
    """PRESS-0355: a new site with the journal on and nothing published meets
    this refusal on its first press, with nothing lost and nobody to send
    details to. Breaks when its next step names no way out of that."""
    step = face.sentence_for(publishing.NothingToPublish("x"), publishing=False).next
    assert "Publish an entry first" in step
    assert "Turn the journal off" in step


# PRESS-0126 INV-9 to INV-12 (docs/specs/PRESS-0126-starter-site.md § 4.5).
# The marker's name is written out rather than imported.

MARKER = "starter-unpublished"


def _starter_folder(tmp_path: Path) -> Path:
    folder = _folder(tmp_path)
    store.write_journal(folder, False)
    (folder / MARKER).write_bytes(b"")
    return folder


def _holding(*names: str, refuse_writes: bool = False) -> _Transport:
    writes = [("", (401, {}, b'{"message": "Bad credentials"}'))] if refuse_writes else _writes()
    return _Transport(reads=_reads(_listing([(name, "sha") for name in names])), writes=writes)


def test_the_starter_will_not_replace_a_site(tmp_path):
    """INV-9. Breaks when the check folds no case, runs after the build, or
    treats any root entry as a site."""
    for case, root, refused in (("html", ("Index.html",), True),
                                ("md", ("index.md",), True),
                                ("readme", ("README.md",), False)):
        base = tmp_path / case
        base.mkdir()
        folder = _starter_folder(base)
        saved = _settings(folder)
        github = _holding(*root)
        if refused:
            with pytest.raises(publishing.WouldReplaceASite):
                publishing.publish(folder, saved, KEY, entry=None, transport=github)
            assert not saved.site_folder.exists(), case
            assert all(method == "GET" for method, *_ in github.requests), case
        else:
            publishing.publish(folder, saved, KEY, entry=None, transport=github)
            assert saved.site_folder.is_dir(), case


def test_the_marker_outlives_only_a_failed_publish(tmp_path):
    """INV-10. Breaks when the marker is removed before the upload, or never."""
    folder = _starter_folder(tmp_path)
    saved = _settings(folder)
    with pytest.raises(publisher.PublishError):
        publishing.publish(folder, saved, KEY, entry=None,
                           transport=_holding(refuse_writes=True))
    assert (folder / MARKER).exists()
    publishing.publish(folder, saved, KEY, entry=None, transport=_github())
    assert not (folder / MARKER).exists()


def test_an_imported_site_publishes_as_before(tmp_path):
    """INV-11. Breaks when the check runs on every publish."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    github = _github()
    publishing.publish(folder, _settings(folder), KEY, entry=None, transport=github)
    assert github.requests
    assert not any(url.endswith("/commits/HEAD") for _method, url, *_ in github.requests)


def test_replace_needs_the_name_and_publishes_nothing(tmp_path):
    """INV-12. Breaks when the name is not checked, the marker goes before a
    publish lands, or the page publishes. Then a publish replaces the site,
    and only its landing removes the marker (PRESS-0393)."""
    from test_editor import _Browser as _PageBrowser
    folder = _starter_folder(tmp_path)
    github = _github()
    served = face.serve(folder)
    try:
        publishing.register(served, folder, transport=github)
        browser = _PageBrowser(served)
        _, _, page = browser.request("GET", "/publish/replace")
        browser.request("POST", "/publish/replace", {"repository": "someone/else"})
        kept = settings.load(folder).untouchable
        marked = (folder / MARKER).exists()
        status, _, _ = browser.request(
            "POST", "/publish/replace", {"repository": " owner/owner.github.io "})
    finally:
        served.stop()
    assert 'name="keep"' in page and "CNAME" in page
    assert kept == ("CNAME",) and marked
    assert status == 200
    assert settings.load(folder).untouchable == ()
    assert (folder / MARKER).exists()
    assert github.requests == []
    publishing.publish(folder, settings.load(folder), KEY, entry=None,
                       transport=_holding("index.html"))
    assert not (folder / MARKER).exists()


def test_confirming_the_replace_forgets_the_refusal(tmp_path, monkeypatch):
    """PRESS-0272. Breaks when the replace confirmation leaves the
    WouldReplaceASite outcome standing, so its box reopens on the next page."""
    folder = _starter_folder(tmp_path)
    store.write_journal(folder, True)
    store.write(folder, _entry("seaside"), draft=True)
    monkeypatch.setattr(publishing, "_now", lambda: NOW)
    _key(monkeypatch)
    with _pressless(folder, _holding("index.html")) as browser:
        status, text = browser.publish("seaside", True, _base(folder, "seaside", draft=True),
                                       folder=folder)
        assert status == 200, text
        assert json.loads(text)["published"] is False
        refused = pressing.state()["failure"]
        status, _, _ = browser.request(
            "POST", "/publish/replace", {"repository": "owner/owner.github.io"})
    assert status == 200
    assert refused and "Replace the site on GitHub" in refused
    assert pressing.state()["failure"] is None


# ------------------------------------------------------- PRESS-0197 INV-8 ---


def test_a_kept_folder_the_build_fills_stops_the_publish(tmp_path):
    """PRESS-0197 INV-8. Breaks when the file is dropped silently, or the
    Publisher is reached."""
    page = ("<html><body><main><!-- pressless:page -->\n"
            '<!-- pressless:download --><p class="pressless-download">'
            '<a href="files/a.pdf" download>A</a></p><!-- /pressless:download -->\n'
            "<!-- /pressless:page --></main></body></html>\n")
    for case, kept, refused in (("kept", ("CNAME", "Files"), True),
                                ("not kept", ("CNAME",), False)):
        base = tmp_path / case
        base.mkdir()
        folder = _folder(base)
        store.write(folder, _entry("seaside"), draft=False)
        store.write_html(folder, store.PAGES_FOLDER, "index", page)
        kept_file = store.file_path_for(folder, "a.pdf")
        kept_file.parent.mkdir()
        kept_file.write_bytes(b"%PDF- made up")
        saved = dataclasses.replace(_settings(folder), untouchable=kept)
        github = _github()
        if refused:
            with pytest.raises(publishing.KeptFolderBuilt) as caught:
                publishing.publish(folder, saved, KEY, entry=None, transport=github)
            assert github.requests == [], "the Publisher was reached"
            sentence = face.sentence_for(caught.value, publishing=True)
            assert "Files" in sentence.what and "Files" in sentence.next, sentence
        else:
            publishing.publish(folder, saved, KEY, entry=None, transport=github)
            assert github.requests
            assert (saved.site_folder / "files" / "a.pdf").is_file()


# ------------------------------------------------------------- PRESS-0345 ---


def _hashes(folder: Path) -> dict[str, str]:
    return {path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(folder.rglob("*")) if path.is_file()}


def test_a_preview_changes_nothing(tmp_path, monkeypatch):
    """PRESS-0345 INV-4. Breaks when the preview moves the draft, builds into
    the site folder, or keeps its scratch folder, even after a build stops."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    before = _hashes(folder)
    publishing.preview(folder, _settings(folder), KEY, entry="seaside", transport=_github())
    assert _hashes(folder) == before

    def stopped(*args, **kwargs):
        raise builder.BuildStopped("a photograph could not be read")
    monkeypatch.setattr(builder, "build", stopped)
    with pytest.raises(builder.BuildStopped):
        publishing.preview(folder, _settings(folder), KEY, entry="seaside",
                           transport=_github())
    assert _hashes(folder) == before


def test_a_preview_lists_what_is_pressed(tmp_path, monkeypatch):
    """PRESS-0345 INV-5. Breaks when the preview builds without the pressed
    change, or with a change other than the one the move publishes."""
    monkeypatch.setattr(publishing, "_now", lambda: NOW)
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    new = publishing.preview(folder, _settings(folder), KEY, entry="seaside",
                             transport=_github())
    assert "blog/2026/09/17/seaside/index.html" in new.pages
    assert "Seaside" in new.pages["blog/2026/09/17/seaside/index.html"]

    store.publish(folder, "seaside")
    store.write(folder, _entry("seaside-changes", body="After.", date="2020-01-01 00:00:00",
                               extra=((REPLACES, "seaside"),)), draft=True)
    copy = publishing.preview(folder, _settings(folder), KEY, entry="seaside-changes",
                              transport=_github())
    assert "blog/2014/11/09/seaside/index.html" in copy.pages
    assert not any("seaside-changes" in path for path in copy.pages)

    page = builder.Html(store.PAGES_FOLDER, "about", "<title>About us</title><p>Hi</p>")
    shown = publishing.preview(folder, _settings(folder), KEY, page=page, transport=_github())
    assert any(path.endswith("about.html") and title == "About us"
               for path, title in shown.pages.items())


def test_a_preview_lists_no_source_copy(tmp_path, monkeypatch):
    """PRESS-0345 § 4.3. Breaks when the source copy under content/ is listed
    as pages, which names a page twice and a part by its path."""
    monkeypatch.setattr(publishing, "_now", lambda: NOW)
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    shown = publishing.preview(folder, _settings(folder), KEY, entry="seaside",
                               transport=_github())
    assert "blog/index.html" in shown.pages
    assert not [path for path in shown.pages if path.startswith("content/")]
    assert shown.added >= 3   # the header, navigation and footer copies among them


def test_the_plan_route_answers_titles_and_counts(tmp_path, monkeypatch):
    """PRESS-0345 § 4.3. Breaks when the route publishes, answers no titles,
    or reads a forged page name."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    store.write_html(folder, store.PAGES_FOLDER, "about", "<title>About us</title>",
                     waiting=True)
    _key(monkeypatch)
    (folder / MARKER).write_bytes(b"")   # a first publish: the guard passes it
    github = _github()
    with _pressless(folder, github) as browser:
        entry = json.loads(browser.request("POST", publishing.PLAN_ADDRESS,
                                           {"slug": "seaside"})[2])
        page = json.loads(browser.request("POST", publishing.PLAN_ADDRESS,
                                          {"kind": "pages", "name": "about"})[2])
        forged = json.loads(browser.request("POST", publishing.PLAN_ADDRESS,
                                            {"kind": "pages", "name": "../settings"})[2])
    assert entry["failure"] is None and "Seaside" in " ".join(entry["pages"])
    assert "About us" in page["pages"]
    assert forged["failure"] and "pages" not in forged
    assert not any(method != "GET" for method, _u, _b, _h in github.requests)
    assert store.list_slugs(folder, draft=True) == ("seaside",)


# ------------------------------------------------- 2026-11-16 review fixes ---


def test_the_preview_refuses_a_kept_folder_the_build_fills(tmp_path):
    """PRESS-0345 § 4.2: the preview raises as the press would. Breaks when it
    skips PRESS-0197 § 4.7's check, so the box offers Publish now for a press
    that then refuses."""
    page = ("<html><body><main><!-- pressless:page -->\n"
            '<!-- pressless:download --><p class="pressless-download">'
            '<a href="files/a.pdf" download>A</a></p><!-- /pressless:download -->\n'
            "<!-- /pressless:page --></main></body></html>\n")
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_html(folder, store.PAGES_FOLDER, "index", page)
    kept_file = store.file_path_for(folder, "a.pdf")
    kept_file.parent.mkdir()
    kept_file.write_bytes(b"%PDF- made up")
    saved = dataclasses.replace(_settings(folder), untouchable=("CNAME", "Files"))
    with pytest.raises(publishing.KeptFolderBuilt):
        publishing.preview(folder, saved, KEY, transport=_github())


def test_the_plan_route_holds_the_editor_lock(tmp_path, monkeypatch):
    """PRESS-0013 § 4.1: every write, preview and publish runs under
    editor.LOCK. Breaks when the plan route builds while another tab's press
    or undo moves the Store's files."""
    folder = _folder(tmp_path)
    held: list[bool] = []

    def planned(*args, **kwargs) -> publishing.Preview:
        held.append(editor.LOCK.locked())
        return publishing.Preview({}, 0, 0)

    monkeypatch.setattr(publishing, "press_preview", planned)
    with _pressless(folder, _github()) as browser:
        browser.request("POST", publishing.PLAN_ADDRESS, {})
    assert held == [True]


# ---------------------------------------------------------- PRESS-0354 ----


def _on_netlify_site(folder: Path) -> settings.Settings:
    saved = dataclasses.replace(
        _settings(folder), host="netlify", netlify_site=netlify_fake.SITE, repository="",
        credentials=dataclasses.replace(_settings(folder).credentials,
                                        netlify_account="netlify"))
    settings.save(folder, saved)
    return saved


@pytest.mark.parametrize(("published", "warns"), [(14, False), (15, True)])
def test_the_netlify_warning_starts_at_15(tmp_path, published, warns):
    """PRESS-0354 INV-11: the preview says how often the site was published
    to Netlify in 30 days, and warns from 15. Breaks when the warning shows
    at 14, or not at 15."""
    folder = _folder(tmp_path)
    saved = _on_netlify_site(folder)
    store.write(folder, _entry("seaside"), draft=False)
    fake = netlify_fake.FakeNetlify()
    for day in range(published):
        fake.seed({"a.html": b"%d" % day}, created=netlify_fake.NOW - timedelta(days=day))
    shown = publishing.preview(folder, saved, KEY, transport=fake)
    assert f"Published to Netlify {published} times in the last 30 days." in shown.allowance
    assert shown.warn is warns
    assert ("takes every site on the account offline" in shown.allowance) is warns
    assert all(method == "GET" for method, _, _ in fake.requests)


@pytest.mark.parametrize(("fields", "private"), [
    ({"sso_login": True}, True), ({"has_password": True}, True), ({"sso_login": False}, False)])
def test_a_private_netlify_site_is_named_in_the_preview(tmp_path, fields, private):
    """PRESS-0503: the preview warns where Netlify keeps the site private,
    behind team login or a visitor password, and says where to change it.
    Breaks when a private site goes unnamed, or a public one is named."""
    folder = _folder(tmp_path)
    saved = _on_netlify_site(folder)
    store.write(folder, _entry("seaside"), draft=False)
    fake = netlify_fake.FakeNetlify()
    fake.site_fields.update(fields)
    shown = publishing.preview(folder, saved, KEY, transport=fake)
    assert ("Netlify is keeping this site private" in shown.allowance) is private
    assert ("Visitor access" in shown.allowance) is private
    assert shown.warn is private
    assert all(method == "GET" for method, _, _ in fake.requests)


def test_a_failed_count_is_said_and_the_preview_carries_on(tmp_path):
    """§ 4.5: a count Netlify does not answer is said; the preview still shows."""
    folder = _folder(tmp_path)
    saved = _on_netlify_site(folder)
    store.write(folder, _entry("seaside"), draft=False)
    fake = netlify_fake.FakeNetlify()
    fake.fail = lambda method, url, _: (500, {}) if "state=ready" in url else None
    shown = publishing.preview(folder, saved, KEY, transport=fake)
    assert shown.allowance == "Pressless could not ask Netlify how many publishes are left."
    assert not shown.warn and shown.pages


def test_a_failed_count_asks_netlify_nothing_more(tmp_path):
    """PRESS-0503: where the count went unanswered, the private-site check is
    not sent, so a Netlify that is slowing Pressless down is not waited on
    twice. Breaks when the site's own record is read after a failed count."""
    folder = _folder(tmp_path)
    saved = _on_netlify_site(folder)
    store.write(folder, _entry("seaside"), draft=False)
    fake = netlify_fake.FakeNetlify()
    fake.fail = lambda method, url, _: (500, {}) if "state=ready" in url else None
    publishing.preview(folder, saved, KEY, transport=fake)
    site = f"/sites/{saved.netlify_site}"
    assert not [url for method, url, _ in fake.requests
                if method == "GET" and url.split("?")[0].endswith(site)]


def test_a_github_preview_says_nothing_of_a_limit(tmp_path):
    """§ 4.5: GitHub has no limit to show."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    shown = publishing.preview(folder, _settings(folder), KEY, transport=_github())
    assert (shown.allowance, shown.warn) == ("", False)


def test_a_press_on_netlify_reads_the_netlify_pass(tmp_path, monkeypatch):
    """§ 4.3 step 5: a Netlify site's press reads the pass filed under its
    Netlify account, never the GitHub key."""
    folder = _folder(tmp_path)
    _on_netlify_site(folder)
    asked = []
    monkeypatch.setattr(credentials, "read",
                        lambda kind, where, account: asked.append(account) or "a pass")
    saved, key = publishing.settings_and_key(folder, lambda step: step())
    assert (saved.host, key, asked) == ("netlify", "a pass", ["netlify"])
