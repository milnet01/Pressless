# The editor: the list, the box, and the real page beside it (PRESS-0012).
#
# Each test names the invariant it holds, from docs/specs/PRESS-0012-editor.md
# § 5. Names the routes and files must carry are written out here rather than
# imported from editor.py: shared, they would compare the module against itself
# (the trap CLAUDE.md records for test_settings.py).
#
# Every server is started inside the test that uses it, never in a fixture, so
# a red run against a stub fails in the test body for the stub's reason.
from __future__ import annotations

import contextlib
import dataclasses
import hashlib
import html
import http.client
import json
import os
import re
import shutil
import subprocess
import threading
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest
from _face_session import Browser
from test_setup import _saved

from pressless import (
    builder,
    checklist,
    editor,
    editor_scripts,
    face,
    face_scripts,
    marks,
    overview,
    page_editor,
    pressing,
    publishing,
    settings,
    setup,
    starter,
    store,
    takeover,
    words,
)
from pressless.words import say

_NODE = shutil.which("node")

PREVIEW = "preview"
REPLACES = "Replaces"

HEADER = "<header>{{NAVIGATION}}</header>\n"
NAVIGATION = '<nav><a href="{{UP}}blog/index.html" data-nav="Journal">Journal</a></nav>'
FOOTER = "<footer>{{YEAR}}</footer>\n"


class _Browser(Browser):
    def save(self, slug: str, draft: bool, base: str, *, title: str = "A title",
             categories: str = "", tags: str = "", body: str = "Words."
             ) -> tuple[int, dict[str, str], str]:
        return self.request("POST", "/save", {
            "slug": slug, "draft": "1" if draft else "0", "base": base, "title": title,
            "categories": categories, "tags": tags, "body": body})


@contextlib.contextmanager
def _editor(folder: Path) -> Iterator[_Browser]:
    served = face.serve(folder)
    try:
        editor.register(served, folder)
        overview.register(served, folder)
        yield _Browser(served)
    finally:
        served.stop()


def _folder(tmp_path: Path, *, set_up: bool = True) -> Path:
    folder = tmp_path / "data"
    folder.mkdir()
    for name, text in (("header", HEADER), ("navigation", NAVIGATION), ("footer", FOOTER)):
        store.write_html(folder, store.FURNITURE_FOLDER, name, text)
    if set_up:
        settings.save(folder, settings.Settings(
            site_folder=folder / "site", repository="owner/owner.github.io",
            site_address="https://example.org",
            daily_prompt_filter="", untouchable=("CNAME",),
            credentials=settings.Credentials(store="keyring", github_account="github",
                                             google_account=None),
            analytics_property_id=None))
    return folder


def _entry(slug: str, *, body: str = "Words.", title: str = "", date: str = "2020-01-02",
           extra: tuple[tuple[str, str], ...] = ()) -> store.Entry:
    return store.Entry(slug=slug, title=title, date=datetime.fromisoformat(date),
                       categories=(), tags=(), body=body, extra=extra)


def _base(folder: Path, slug: str, *, draft: bool) -> str:
    return hashlib.sha256(store.path_for(folder, slug, draft=draft).read_bytes()).hexdigest()


def _copies(folder: Path, slug: str) -> list[str]:
    found = []
    for draft in store.list_slugs(folder, draft=True):
        entry = store.read(store.path_for(folder, draft, draft=True))
        if (REPLACES, slug) in entry.extra:
            found.append(draft)
    return found


def _binned(folder: Path) -> list[str]:
    bin_folder = folder / "bin"
    if not bin_folder.exists():
        return []
    return sorted(p.name for p in bin_folder.rglob("*") if p.is_file())


def _said(kind: type[Exception]) -> str:
    return html.escape(face.sentence_for(kind("x"), publishing=False).what)


# ------------------------------------------------------------------ INV-1 ---


def test_a_published_entry_is_untouched_by_its_edits(tmp_path):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    published = store.path_for(folder, "seaside", draft=False).read_bytes()
    with _editor(folder) as browser:
        assert browser.request("GET", "/edit?slug=seaside")[0] == 200
        status, _, text = browser.save("seaside", False, _base(folder, "seaside", draft=False),
                                       body="Changed once.")
        assert status == 200, text
        reply = json.loads(text)
        assert reply["draft"] is True and reply["slug"] != "seaside"
        status, _, text = browser.save(reply["slug"], True, reply["base"], body="Twice.")
        assert status == 200, text
        assert json.loads(text)["slug"] == reply["slug"]

        assert store.path_for(folder, "seaside", draft=False).read_bytes() == published
        assert _copies(folder, "seaside") == [reply["slug"]]
        assert editor.working_copy(folder, "seaside") == reply["slug"]
        status, headers, _ = browser.request("GET", "/edit?slug=seaside")
        assert status == 303
        assert headers["Location"] == f"/edit?slug={reply['slug']}"


def test_a_store_failure_drawing_the_editor_is_shown(tmp_path, monkeypatch):
    """PRESS-0012 § 4.4: the editor page's own Store reads run inside the
    capture, so their failure is the Face's sentence. Breaks when the page
    is drawn after the capture ends, and the failure reaches the last
    resort instead."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)

    def unreadable(folder: Path) -> tuple[str, ...]:
        raise store.StoreError("the photographs folder could not be read")

    monkeypatch.setattr(store, "list_photographs", unreadable)
    with _editor(folder) as browser:
        status, _, text = browser.request("GET", "/edit?slug=seaside")
    assert status == 200 and _said(store.StoreError) in text


# ------------------------------------------------------------------ INV-2 ---


def test_a_save_from_a_stale_window_writes_nothing(tmp_path):
    folder = _folder(tmp_path)
    store.write(folder, _entry("draft"), draft=True)
    store.write(folder, _entry("seaside"), draft=False)
    store.write(folder, _entry("harbour"), draft=False)
    with _editor(folder) as browser:
        base = _base(folder, "draft", draft=True)
        assert browser.save("draft", True, base, body="First.")[0] == 200
        status, _, text = browser.save("draft", True, base, body="Second.")
        assert status == 409 and _said(editor.ChangedElsewhere) in text
        assert store.read(store.path_for(folder, "draft", draft=True)).body == "First."

        base = _base(folder, "seaside", draft=False)
        assert browser.save("seaside", False, base)[0] == 200
        assert browser.save("seaside", False, base)[0] == 409
        assert len(_copies(folder, "seaside")) == 1

        base = _base(folder, "harbour", draft=False)
        store.write(folder, _entry("harbour", body="Edited by hand."), draft=False)
        assert browser.save("harbour", False, base)[0] == 409
        assert _copies(folder, "harbour") == []


# ------------------------------------------------------------------ INV-3 ---


def test_a_working_copy_replaces_a_published_entry(tmp_path):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write(folder, _entry("unfinished"), draft=True)
    store.write(folder, _entry("notes", extra=((REPLACES, "unfinished"),)), draft=True)
    assert editor.working_copy(folder, "unfinished") is None

    store.write(folder, _entry("seaside-changes", extra=((REPLACES, "seaside"),)), draft=True)
    assert editor.working_copy(folder, "seaside") == "seaside-changes"

    store.write(folder, _entry("seaside-again", extra=((REPLACES, "seaside"),)), draft=True)
    with pytest.raises(editor.TooManyCopies):
        editor.working_copy(folder, "seaside")


# ------------------------------------------------------------------ INV-6 ---


def test_a_save_never_touches_the_site_folder(tmp_path):
    folder = _folder(tmp_path)
    store.write(folder, _entry("draft"), draft=True)
    store.write(folder, _entry("seaside"), draft=False)
    with _editor(folder) as browser:
        assert browser.save("draft", True, _base(folder, "draft", draft=True))[0] == 200
        assert browser.save("seaside", False, _base(folder, "seaside", draft=False))[0] == 200
    assert not (folder / "site").exists()
    assert list((folder / PREVIEW).rglob("index.html"))


# ----------------------------------------------------------------- INV-10 ---


def test_a_new_entry_gets_a_free_address(tmp_path):
    folder = _folder(tmp_path)
    store.write(folder, _entry("taken"), draft=False)
    with _editor(folder) as browser:
        made = []
        for title in ("Late light — on the water", "", "", "con", "Taken", "a" * 70):
            status, headers, _ = browser.request("POST", "/new", {"title": title})
            assert status == 303, title
            made.append(headers["Location"])
    assert made == ["/edit?slug=late-light-on-the-water", "/edit?slug=untitled",
                    "/edit?slug=untitled-2", "/edit?slug=con-2", "/edit?slug=taken-2",
                    f"/edit?slug={'a' * 60}"]
    assert store.read(store.path_for(folder, "con-2", draft=True)).title == "con"


def test_a_new_entry_the_store_cannot_make_shows_the_failure(tmp_path):
    """PRESS-0308: a forwards file that does not read stops New with the
    failure page, writing nothing, rather than an unanswered error. Breaks
    when free_address or the write sits outside the route's catch."""
    folder = _folder(tmp_path)
    forwards = store.forwards_path_for(folder)
    forwards.parent.mkdir(parents=True, exist_ok=True)
    forwards.write_text("not a mapping", encoding="utf-8")
    with _editor(folder) as browser:
        status, _, page = browser.request("POST", "/new", {"title": "Seaside"})
    # A form's failure is a whole Face page, whose script runs Show details.
    assert status == 200 and page.startswith("<!doctype html>"), page
    assert 'class="failure"' in page
    assert store.list_slugs(folder, draft=True) == ()


# ----------------------------------------------------------------- INV-11 ---


def test_a_save_keeps_his_lines(tmp_path):
    folder = _folder(tmp_path)
    kept = "\n  first\n second\n\nthird  \n"
    store.write(folder, _entry("poem", body=kept), draft=True)
    with _editor(folder) as browser:
        page = browser.request("GET", "/edit?slug=poem")[2]
        found = re.search(r'<textarea name="body"[^>]*>(.*?)</textarea>', page, re.S)
        assert found is not None
        content = found.group(1)
        # An HTML parser drops one line break straight after <textarea>.
        assert content.startswith("\n")
        as_typed = html.unescape(content[1:])
        posted = as_typed.replace("first\n", "first\r\n").replace("second\n\n", "second\r\r")
        status, _, text = browser.save("poem", True, _base(folder, "poem", draft=True),
                                       body=posted)
        assert status == 200, text
    assert store.read(store.path_for(folder, "poem", draft=True)).body == kept


# ----------------------------------------------------------------- INV-12 ---


def test_a_save_keeps_the_date_and_extra_fields(tmp_path):
    folder = _folder(tmp_path)
    mood = (("Mood", "blue"),)
    store.write(folder, _entry("draft", date="2014-11-09 21:32:00", extra=mood), draft=True)
    store.write(folder, _entry("seaside", date="2014-11-09 21:32:00", extra=mood), draft=False)
    with _editor(folder) as browser:
        assert browser.save("draft", True, _base(folder, "draft", draft=True))[0] == 200
        status, _, text = browser.save("seaside", False, _base(folder, "seaside", draft=False))
        assert status == 200, text
        copy = json.loads(text)["slug"]
    for slug, extra in (("draft", mood), (copy, (*mood, (REPLACES, "seaside")))):
        entry = store.read(store.path_for(folder, slug, draft=True))
        assert entry.date == datetime(2014, 11, 9, 21, 32)
        assert entry.extra == extra


# ----------------------------------------------------------------- INV-13 ---


def test_a_preview_failure_keeps_the_save(tmp_path):
    folder = _folder(tmp_path, set_up=False)
    store.write(folder, _entry("draft"), draft=True)
    with _editor(folder) as browser:
        status, _, text = browser.save("draft", True, _base(folder, "draft", draft=True),
                                       body="Kept anyway.")
    assert status == 200, text
    reply = json.loads(text)
    assert reply["preview"] is None
    assert _said(settings.NotSetUp) in reply["failure"]
    assert store.read(store.path_for(folder, "draft", draft=True)).body == "Kept anyway."


# ----------------------------------------------------------------- INV-14 ---


def test_a_draft_changes_address(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    store.write(folder, _entry("old"), draft=True)
    store.write_comments(folder, "old", (store.Comment(
        identifier="1", author="A reader", author_url="", date=datetime(2020, 1, 3),
        body="Lovely.", parent=""),))
    store.write(folder, _entry("taken"), draft=False)
    store.write(folder, _entry("copy", extra=((REPLACES, "taken"),)), draft=True)
    with _editor(folder) as browser:
        status, _, text = browser.request("POST", "/address", {
            "slug": "old", "base": _base(folder, "old", draft=True), "address": " new "})
        assert status == 200, text
        assert json.loads(text)["slug"] == "new" and json.loads(text)["hint"] is None
        assert store.path_for(folder, "new", draft=True).is_file()
        assert not store.path_for(folder, "old", draft=True).exists()
        assert store.comments_path_for(folder, "new").is_file()
        assert not store.comments_path_for(folder, "old").exists()
        assert _binned(folder) == ["old.json", "old.txt"]

        before = sorted(p.as_posix() for p in folder.rglob("*"))
        for slug, address in (("new", "taken"), ("new", "con"), ("copy", "elsewhere"),
                              ("taken", "elsewhere")):
            draft = slug != "taken"
            status, _, text = browser.request("POST", "/address", {
                "slug": slug, "base": _base(folder, slug, draft=draft), "address": address})
            assert status == 200, (slug, address, text)
            assert json.loads(text)["hint"], (slug, address)
        assert sorted(p.as_posix() for p in folder.rglob("*")) == before

        def refuse(*args, **kwargs):
            raise store.StoreError("the disk is full")

        monkeypatch.setattr(store, "write", refuse)
        status, _, _ = browser.request("POST", "/address", {
            "slug": "new", "base": _base(folder, "new", draft=True), "address": "newer"})
        assert status == 409
        assert store.path_for(folder, "new", draft=True).is_file()
        assert _binned(folder) == ["old.json", "old.txt"]


# ----------------------------------------------------------------- INV-15 ---


def test_throwing_away_changes_bins_the_copy(tmp_path):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    published = store.path_for(folder, "seaside", draft=False).read_bytes()
    store.write(folder, _entry("seaside-changes", extra=((REPLACES, "seaside"),)), draft=True)
    store.write(folder, _entry("plain"), draft=True)
    with _editor(folder) as browser:
        status, headers, _ = browser.request("POST", "/discard", {
            "slug": "seaside-changes",
            "base": _base(folder, "seaside-changes", draft=True)})
        assert status == 303 and headers["Location"] == "/edit?slug=seaside"
        status, _, text = browser.request("POST", "/discard", {
            "slug": "plain", "base": _base(folder, "plain", draft=True)})
        assert status == 200 and text.startswith("<!doctype html>"), text
        assert _said(editor.ChangedElsewhere) in text
    assert store.list_slugs(folder, draft=True) == ("plain",)
    assert _binned(folder) == ["seaside-changes.txt"]
    assert store.path_for(folder, "seaside", draft=False).read_bytes() == published


# -------------------------------------------------------------- PRESS-0128 ---


def _comments(folder: Path, slug: str) -> None:
    store.write_comments(folder, slug, (store.Comment(
        identifier="1", author="A reader", author_url="", date=datetime(2020, 1, 3),
        body="Lovely.", parent=""),))


def test_throwing_an_entry_away_bins_it_with_its_comments(tmp_path):
    """PRESS-0128: the entry the window shows goes to the bin -- a draft, a
    published entry, or a published entry seen through its working copy, which
    takes the copy with it. Its comments file follows it (docs/design.md)."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("plain"), draft=True)
    _comments(folder, "plain")
    store.write(folder, _entry("seaside"), draft=False)
    _comments(folder, "seaside")
    store.write(folder, _entry("seaside-changes", extra=((REPLACES, "seaside"),)), draft=True)
    store.write(folder, _entry("harbour"), draft=False)
    store.write(folder, _entry("kept"), draft=False)
    with _editor(folder) as browser:
        for slug, draft in (("plain", True), ("seaside-changes", True), ("harbour", False)):
            status, _, text = browser.request("POST", "/throw", {
                "slug": slug, "draft": "1" if draft else "0",
                "base": _base(folder, slug, draft=draft)})
            assert status == 200, (slug, text)
            assert json.loads(text)["thrown"] is True, slug
    assert store.list_slugs(folder, draft=True) == ()
    assert store.list_slugs(folder, draft=False) == ("kept",)
    assert not store.comments_path_for(folder, "plain").exists()
    assert not store.comments_path_for(folder, "seaside").exists()
    assert _binned(folder) == ["harbour.txt", "plain.json", "plain.txt", "seaside-changes.txt",
                               "seaside.json", "seaside.txt"]


def test_throwing_away_a_stale_window_moves_nothing(tmp_path):
    """PRESS-0128: a window that has not seen the file, or shows a published
    entry that has since gained a working copy, throws nothing away."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("plain"), draft=True)
    store.write(folder, _entry("seaside"), draft=False)
    stale = _base(folder, "seaside", draft=False)
    store.write(folder, _entry("seaside-changes", extra=((REPLACES, "seaside"),)), draft=True)
    with _editor(folder) as browser:
        for form in ({"slug": "plain", "draft": "1", "base": "0" * 64},
                     {"slug": "seaside", "draft": "0", "base": stale},
                     {"slug": "gone", "draft": "1", "base": "0" * 64}):
            status, _, text = browser.request("POST", "/throw", form)
            assert status == 409 and _said(editor.ChangedElsewhere) in text, form
    assert _binned(folder) == []
    assert store.list_slugs(folder, draft=True) == ("plain", "seaside-changes")
    assert store.list_slugs(folder, draft=False) == ("seaside",)


def test_the_editor_offers_to_throw_the_entry_away(tmp_path):
    """PRESS-0128: every editor page carries the button, and says whether the
    entry is on his site, which decides what he is told before it goes."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("plain"), draft=True)
    store.write(folder, _entry("seaside"), draft=False)
    store.write(folder, _entry("harbour"), draft=False)
    store.write(folder, _entry("harbour-changes", extra=((REPLACES, "harbour"),)), draft=True)
    with _editor(folder) as browser:
        for slug, on_site in (("plain", "0"), ("seaside", "1"), ("harbour-changes", "1")):
            status, _, page = browser.request("GET", f"/edit?slug={slug}")
            assert status == 200, slug
            assert 'data-editor="throw"' in page, slug
            assert f'data-on-site="{on_site}"' in page, slug


# ----------------------------------------------------------------- INV-16 ---


def test_the_list_shows_copies_and_unreadable_files(tmp_path):
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write(folder, _entry("seaside-changes", extra=((REPLACES, "seaside"),)), draft=True)
    store.write(folder, _entry("plain"), draft=True)
    store.path_for(folder, "broken", draft=True).write_bytes(b"\xff\xfe not an entry")
    with _editor(folder) as browser:
        status, _, page = browser.request("GET", "/journal")
    assert status == 200
    assert "/edit?slug=seaside" in page and "/edit?slug=plain" in page
    assert "/edit?slug=seaside-changes" not in page
    assert "broken" in page


def test_a_published_entry_page_carries_its_working_copy_state(tmp_path):
    """PRESS-0162 (review-code L4.3): the first save turns a published
    entry's page into a working copy's editor without a reload, and the page
    carried only the published wording -- no Bin this proof button until
    he reopened it (PRESS-0012 4.7). Both states are now in the page, the
    second hidden, and the script shows it and names the copy on a save.
    Driven in Chrome 2026-09-27: hidden before a save, shown after, naming
    `seaside-changes`, and the discard removed the copy."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    with _editor(folder) as browser:
        status, _, page = browser.request("GET", "/edit?slug=seaside")
    assert status == 200
    assert '<form data-when="1" hidden method="post" action="/discard">' in page
    assert "Bin this proof" in page
    assert "#standing input[name=slug]" in page, "the script does not name the copy"


def test_every_editor_page_carries_the_line_a_press_moves_it_to(tmp_path):
    """PRESS-0185: a press puts a draft, or a proof, on his site without
    reloading the page, and the line above the form went on saying it was
    not there. Both pages now carry the published wording, hidden until the
    script shows it. Driven in Chrome by scripts/by-hand-browser-checks.py."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("plain"), draft=True)
    store.write(folder, _entry("harbour"), draft=False)
    store.write(folder, _entry("harbour-changes", extra=((REPLACES, "harbour"),)), draft=True)
    on_site = '<p data-when="0"{}>This entry is on your site.'
    with _editor(folder) as browser:
        draft_status, _, draft = browser.request("GET", "/edit?slug=plain")
        proof_status, _, proof = browser.request("GET", "/edit?slug=harbour-changes")
    assert (draft_status, proof_status) == (200, 200)
    assert '<p id="draft-standing">A draft. It is not on your site.</p>' in draft
    assert '<div id="standing" hidden>' in draft and on_site.format("") in draft
    assert '<div id="standing">' in proof and on_site.format(" hidden") in proof
    assert '<p data-when="1">These changes are not on your site yet.</p>' in proof
    assert 'getElementById("draft-standing")' in draft, "the script keeps the draft line"
    # PRESS-0186: a proof's page holds the address of the entry it replaces,
    # hidden, for the press that makes this a published entry's page.
    field = '<span id="address"{}><label>Address <input name="address" value="{}">'
    assert field.format(" hidden", "harbour") in proof
    assert field.format("", "plain") in draft


def test_the_editor_shows_the_cheat_sheet(tmp_path):
    """PRESS-0018: the box he writes in carries the cheat sheet beside it,
    generated from Marks' table, with a link to the printable page."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    with _editor(folder) as browser:
        status, _, page = browser.request("GET", "/edit?slug=seaside")
    assert status == 200
    for row in marks.MARKS:
        assert html.escape(row.explains) in page, row.name
    assert 'href="/cheat-sheet"' in page


def test_the_editor_offers_the_previews_true_colours(tmp_path):
    """PRESS-0187: a dark look dims the preview; the switch undoes it."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    with _editor(folder) as browser:
        status, _, page = browser.request("GET", "/edit?slug=seaside")
    assert status == 200
    assert re.search(r'<input type="checkbox" data-true-colours>', page), page


def test_the_list_says_which_draft_undo_took_off(tmp_path):
    """PRESS-0015 INV-15 (PRESS-0249): after an undo, the entry it took off
    the site and his later changes to it were listed under one title with
    nothing to tell them apart. A copy naming an unmarked draft is no copy."""
    folder = _folder(tmp_path)
    mark = ((publishing.UNDONE, "2026-10-10 09:00:00"),)
    store.write(folder, _entry("test-entry", title="Windows test entry", extra=mark),
                draft=True)
    store.write(folder, _entry("test-entry-changes", title="Windows test entry",
                               extra=((REPLACES, "test-entry"),)), draft=True)
    store.write(folder, _entry("plain", title="Windows test entry"), draft=True)
    store.write(folder, _entry("plain-changes", title="Windows test entry",
                               extra=((REPLACES, "plain"),)), draft=True)
    with _editor(folder) as browser:
        status, _, page = browser.request("GET", "/journal")
    assert status == 200
    rows = {slug: row for row in re.findall(r"<li>.*?</li>", page)
            for slug in re.findall(r'/edit\?slug=([\w-]+)"', row)}
    assert "taken off your site by Undo" in rows["test-entry"]
    assert "your later changes" in rows["test-entry-changes"]
    for slug in ("plain", "plain-changes"):
        assert "taken off" not in rows[slug] and "later changes" not in rows[slug], slug


def test_a_copy_of_an_unreadable_entry_is_not_listed_as_a_draft(tmp_path):
    """PRESS-0162 (review-code L4.2): `published` was built from the entries
    that READ, while working_copy and the editor ask list_slugs -- so a
    working copy of a published entry that will not read was listed as an
    ordinary draft, and the list and the editor disagreed about one file."""
    folder = _folder(tmp_path)
    store.path_for(folder, "seaside", draft=False).parent.mkdir(exist_ok=True)
    store.path_for(folder, "seaside", draft=False).write_bytes(b"\xff\xfe not an entry")
    store.write(folder, _entry("seaside-changes", extra=((REPLACES, "seaside"),)), draft=True)
    with _editor(folder) as browser:
        status, _, page = browser.request("GET", "/")
    assert status == 200
    assert "/edit?slug=seaside-changes" not in page, page


# ----------------------------------------------------------------- INV-17 ---


def test_a_preview_photograph_is_the_original(tmp_path):
    folder = _folder(tmp_path)
    original = b"\xff\xd8 the original's bytes"
    target = store.photograph_path_for(folder, "seaside dusk.jpg")
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(original)
    (target.parent / "nested").mkdir()
    (target.parent / "nested" / "inner.jpg").write_bytes(b"nested bytes")
    store.write(folder, _entry("seaside", body="{photo: seaside dusk.jpg}"), draft=False)
    with _editor(folder) as browser:
        assert browser.request("GET", "/edit?slug=seaside")[0] == 200
        pages = list((folder / PREVIEW).rglob("index.html"))
        assert len(pages) == 1
        assert "/originals/seaside%20dusk.jpg" in pages[0].read_text(encoding="utf-8")
        status, _, body = browser.request("GET", "/originals/seaside%20dusk.jpg")
        assert status == 200 and body.encode("utf-8", "replace")[-20:] == original[-20:]
        assert browser.request("GET", "/originals/nested%2finner.jpg")[0] == 404


def _get_kept(browser: _Browser, path: str, tag: str | None = None
              ) -> tuple[int, dict[str, str], bytes]:
    """A GET as a browser holding `tag` for `path` sends it."""
    conn = http.client.HTTPConnection("127.0.0.1", browser.port, timeout=10)
    try:
        conn.putrequest("GET", path, skip_host=True, skip_accept_encoding=True)
        conn.putheader("Host", browser.host)
        conn.putheader("Cookie", browser.cookie)
        if tag is not None:
            conn.putheader("If-None-Match", tag)
        conn.endheaders()
        response = conn.getresponse()
        return response.status, dict(response.getheaders()), response.read()
    finally:
        conn.close()


@pytest.mark.parametrize("address", ["/originals/", "/preview/photographs/"])
def test_a_re_used_photograph_name_never_shows_the_old_picture(tmp_path, address):
    """PRESS-0478: a preview's photograph is kept by the browser and asked
    for again on each reload; it is sent again only when its bytes differ.
    Breaks when the tag follows the file's size and time rather than its
    bytes, or when an unchanged photograph is sent whole again."""
    folder = _folder(tmp_path)
    target = store.photograph_path_for(folder, "dusk.jpg")
    target.parent.mkdir(exist_ok=True)
    old, new = b"\xff\xd8 the old picture", b"\xff\xd8 the new picture"
    target.write_bytes(old)
    with _editor(folder) as browser:
        status, headers, body = _get_kept(browser, address + "dusk.jpg")
        tag = headers.get("ETag", "")
        assert (status, body, headers.get("Cache-Control")) == (200, old, "no-cache")
        assert tag
        status, headers, body = _get_kept(browser, address + "dusk.jpg", tag)
        assert (status, body, headers.get("ETag")) == (304, b"", tag)
        # Binned, and a new photograph given the same name: same size, same time.
        held = target.stat()
        target.unlink()
        target.write_bytes(new)
        os.utime(target, ns=(held.st_atime_ns, held.st_mtime_ns))
        status, headers, body = _get_kept(browser, address + "dusk.jpg", tag)
        assert (status, body) == (200, new)
        assert headers.get("ETag") not in ("", None, tag)


# ----------------------------------------------------------------- INV-18 ---


def test_the_editor_sits_behind_the_faces_boundary(tmp_path):
    folder = _folder(tmp_path)
    store.write(folder, _entry("draft"), draft=True)
    (folder / PREVIEW).mkdir()
    (folder / PREVIEW / "page.html").write_text("<p>page</p>", encoding="utf-8")
    form = {"slug": "draft", "draft": "1", "base": _base(folder, "draft", draft=True),
            "title": "", "categories": "", "tags": "", "body": "Saved at last."}
    with _editor(folder) as browser:
        assert browser.request("GET", "/", cookie=False)[0] == 403
        assert browser.request("GET", "/preview/page.html", cookie=False)[0] == 403
        assert browser.request("POST", "/save", form, cookie=False)[0] == 403
        assert browser.request("POST", "/save", form, origin="http://127.0.0.1:1")[0] == 403
        assert store.read(store.path_for(folder, "draft", draft=True)).body == "Words."
        assert browser.request("POST", "/save", form)[0] == 200
    assert store.read(store.path_for(folder, "draft", draft=True)).body == "Saved at last."


# ----------------------------------------------------------------- INV-19 ---


def test_a_save_turns_names_into_addresses(tmp_path):
    """§ 4.8 step 3: a typed category or tag is stored as an address, and a part
    that leaves nothing usable is left out with a notice naming it (PRESS-0148)."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("draft"), draft=True)
    with _editor(folder) as browser:
        status, _, text = browser.save("draft", True, _base(folder, "draft", draft=True),
                                       categories="Poems, Short Stories, poems, !!!, Con, a--b",
                                       tags="Live Shows")
    assert status == 200, text
    reply = json.loads(text)
    saved = store.read(store.path_for(folder, "draft", draft=True))
    assert saved.categories == ("poems", "short-stories", "a--b")
    assert saved.tags == ("live-shows",)
    notices = html.unescape(reply["notices"])
    assert "!!!" in notices and "Con" in notices, notices
    assert reply["failure"] is None and reply["preview"], reply


# ----------------------------------------------------------------- INV-20 ---


def test_the_preview_frame_runs_no_script(tmp_path):
    """§ 4.7 (PRESS-0169): the frame is same-origin with the Face, so a script
    in it could send a publish or an undo with his cookie. Scripts go, not
    same-origin: without it the frame's stylesheet and photograph requests
    carry no SameSite=Strict cookie and the Face refuses them.
    """
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    with _editor(folder) as browser:
        page = browser.request("GET", "/edit?slug=seaside")[2]
    frames = re.findall(r"<iframe\b[^>]*>", page)
    assert len(frames) == 1, frames
    assert re.search(r'\bsandbox="allow-same-origin"', frames[0]), frames[0]


# -------------------------------------------------------------- PRESS-0182 ---
# docs/specs/PRESS-0182-published-address.md: a published entry changes its
# address and the old one forwards to it.


def _move(browser: _Browser, folder: Path, slug: str, address: str, *, draft: bool
          ) -> dict:
    status, _, text = browser.request("POST", "/address", {
        "slug": slug, "draft": "1" if draft else "0",
        "base": _base(folder, slug, draft=draft), "address": address})
    assert status == 200, text
    return json.loads(text)


def test_a_published_address_change_forwards_the_old_one(tmp_path):
    """INV-2: the entry moves within published/, its old file and comments go
    to the bin, the comments follow it, and the old address forwards.

    Breaks when step 4 is skipped, or the entry is written as a draft."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("a", title="Seaside", body="The sea."), draft=False)
    _comments(folder, "a")
    before = store.read(store.path_for(folder, "a", draft=False))
    comments = store.read_comments(store.comments_path_for(folder, "a"))
    with _editor(folder) as browser:
        reply = _move(browser, folder, "a", "b", draft=False)
    assert reply["slug"] == "b" and reply["draft"] is False and reply["hint"] is None
    assert reply["base"] == _base(folder, "b", draft=False)
    assert store.list_slugs(folder, draft=False) == ("b",)
    assert store.list_slugs(folder, draft=True) == ()
    moved = store.read(store.path_for(folder, "b", draft=False))
    assert moved == dataclasses.replace(before, slug="b")
    assert store.read_comments(store.comments_path_for(folder, "b")) == comments
    assert not store.comments_path_for(folder, "a").exists()
    assert _binned(folder) == ["a.json", "a.txt"]
    assert store.read_forwards(folder) == {"a": "b"}


def test_a_second_move_retargets_the_first_forward(tmp_path):
    """INV-3: a chain points at the newest address, and a draft an undo
    demoted takes its forwards with it.

    Breaks when step 4 adds the new pair without retargeting, or skips
    drafts, leaving `a` aimed at a free `b`."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("a"), draft=False)
    with _editor(folder) as browser:
        _move(browser, folder, "a", "b", draft=False)
        _move(browser, folder, "b", "c", draft=False)
    assert store.read_forwards(folder) == {"a": "c", "b": "c"}

    (tmp_path / "demoted").mkdir()
    demoted = _folder(tmp_path / "demoted")
    store.write(demoted, _entry("b"), draft=True)
    store.write_forwards(demoted, {"a": "b"})
    with _editor(demoted) as browser:
        _move(browser, demoted, "b", "c", draft=True)
    assert store.read_forwards(demoted) == {"a": "c"}


def test_moving_back_drops_the_forward_it_lands_on(tmp_path):
    """INV-4: a to b and back to a leaves {b: a} and no loop.

    Breaks when step 4 keeps the key equal to the new address."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("a"), draft=False)
    with _editor(folder) as browser:
        _move(browser, folder, "a", "b", draft=False)
        reply = _move(browser, folder, "b", "a", draft=False)
    assert reply["hint"] is None and reply["slug"] == "a"
    assert store.read_forwards(folder) == {"b": "a"}


def test_a_forwarded_address_stays_reserved(tmp_path):
    """INV-5: a forwarded address is refused to every entry but the one it
    forwards to. With no entry at `a`, only the forward can make free_address
    skip it.

    Breaks when free_address or /address consults store.exists alone."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("b"), draft=False)
    store.write(folder, _entry("c"), draft=True)
    store.write_forwards(folder, {"a": "b"})
    assert editor.free_address(folder, "a") == "a-2"
    with _editor(folder) as browser:
        before = sorted(p.as_posix() for p in folder.rglob("*"))
        reply = _move(browser, folder, "c", "a", draft=True)
        assert reply["hint"] == "Another entry's old address forwards from there."
        assert sorted(p.as_posix() for p in folder.rglob("*")) == before
        reply = _move(browser, folder, "b", "a", draft=False)
    assert reply["hint"] is None
    assert store.list_slugs(folder, draft=False) == ("a",)
    assert store.read_forwards(folder) == {"b": "a"}


def test_an_address_change_waits_for_the_proof(tmp_path):
    """INV-6: a published entry with a working copy, and the working copy
    itself, are refused with their hints and nothing is written.

    Breaks when the published entry is moved and its copy's Replaces then
    names nothing."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write(folder, _entry("seaside-changes", extra=((REPLACES, "seaside"),)), draft=True)
    with _editor(folder) as browser:
        before = sorted(p.as_posix() for p in folder.rglob("*"))
        published = _move(browser, folder, "seaside", "harbour", draft=False)
        proof = _move(browser, folder, "seaside-changes", "harbour", draft=True)
        assert sorted(p.as_posix() for p in folder.rglob("*")) == before
    assert published["hint"] == ("Press your changes to your site, or bin this proof, "
                                 "then change the address.")
    assert proof["hint"] == "A proof's address cannot be changed."


def test_throwing_an_entry_away_removes_its_forwards(tmp_path):
    """INV-7: throwing away a published entry removes every pair aimed at it,
    from its own page and from its working copy's.

    Breaks when the step keys on the draft field, so a throw from the proof's
    page bins the entry and leaves its old address reserved."""
    for route in ("own page", "proof"):
        (tmp_path / route.replace(" ", "-")).mkdir()
        folder = _folder(tmp_path / route.replace(" ", "-"))
        store.write(folder, _entry("b"), draft=False)
        store.write(folder, _entry("y"), draft=False)
        store.write_forwards(folder, {"a": "b", "x": "y"})
        slug, draft = "b", False
        if route == "proof":
            store.write(folder, _entry("b-changes", extra=((REPLACES, "b"),)), draft=True)
            slug, draft = "b-changes", True
        with _editor(folder) as browser:
            status, _, text = browser.request("POST", "/throw", {
                "slug": slug, "draft": "1" if draft else "0",
                "base": _base(folder, slug, draft=draft)})
        assert status == 200, (route, text)
        assert store.read_forwards(folder) == {"x": "y"}, route


# PRESS-0214 INV-8 (docs/specs/PRESS-0214-journal-switch.md § 4.5).


def test_the_journal_button_switches_it(tmp_path):
    """INV-8. Breaks when the post sets a fixed value rather than the opposite."""
    folder = _folder(tmp_path)
    options = folder / "options" / "options.json"
    with _editor(folder) as browser:
        status, headers, _ = browser.request("POST", "/journal")
        assert status == 303 and headers.get("Location") == "/journal"
        assert json.loads(options.read_text(encoding="utf-8")) == {"journal": False}
        _, _, off = browser.request("GET", "/journal")
        browser.request("POST", "/journal")
        assert json.loads(options.read_text(encoding="utf-8")) == {"journal": True}
        status, _, page = browser.request("GET", "/journal")
    assert status == 200 and 'action="/journal"' in page
    # PRESS-0133's 0.8.0 run: both states are in the page, and the one shown
    # must be the one the options file holds.
    for shown, said, button in ((off, "editor.journal.off", "editor.journal.turn_on"),
                                (page, "editor.journal.on", "editor.journal.turn_off")):
        assert f"<p>{say(said)}" in shown and f"<span>{say(button)}</span>" in shown, said


# PRESS-0126 INV-15 (docs/specs/PRESS-0126-starter-site.md § 4.6).


def test_the_style_code_is_served_before_any_preview(tmp_path):
    """INV-15. Breaks when /preview/look/ is answered from the preview
    folder, so a screen is unstyled until a preview is built."""
    folder = _folder(tmp_path)
    store.write_style_code(folder, "body { color: black; }\n")
    assert not (folder / "preview").exists()
    with _editor(folder) as browser:
        status, _, css = browser.request("GET", "/preview/look/style.css")
    assert status == 200 and css == "body { color: black; }\n"


def test_view_your_site_sits_by_press_to_site_in_both_editors(tmp_path):
    """PRESS-0234. Breaks when either editor loses the button beside Press to
    site, puts a status between its buttons, or a publish in the page leaves
    the button greyed out."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_html(folder, store.PAGES_FOLDER, "index",
                     "<html><body>\n<p>Home words.</p>\n</body></html>\n")
    beside = ('Press to site</button>\n <button type="button" '
              'data-view-site="https://example.org">View your site</button>')
    served = face.serve(folder)
    try:
        editor.register(served, folder)
        page_editor.register(served, folder)
        setup.register(served, folder)
        browser = _Browser(served)
        for path in ("/edit?slug=seaside", "/page?kind=pages&name=index"):
            status, _, page = browser.request("GET", path)
            assert status == 200 and beside in page, path
            # One status line of its own, below the row (no status between buttons).
            assert ('Undo the last press</button></p>\n<p id="publish-status" '
                    'class="press-status" role="status">On your site</p>') in page, path
        # A starter site never published has nothing to see yet.
        (folder / starter.MARKER).write_bytes(b"")
        for path in ("/edit?slug=seaside", "/page?kind=pages&name=index"):
            page = browser.request("GET", path)[2]
            assert beside.replace(">View", " disabled>View") in page, path
        assert "Not on your site yet</p>" in page
    finally:
        served.stop()
    for name, script in (("entry", editor._EDITOR_SCRIPT), ("page", page_editor._PAGE_SCRIPT)):
        # PRESS-0235: the words come from the table, so the anchor is their use.
        after = script.split('say("script.press.published")', 1)[1]
        added = after.split("} catch", 1)[0]
        assert "window.presslessPress.viewable()" in added, name
    viewable = pressing.SCRIPT.split("const viewable = ", 1)[1].split("};", 1)[0]
    assert 'document.querySelector("button[data-view-site]")' in viewable
    assert "view.disabled = false" in viewable


def test_the_list_names_the_site_it_edits(tmp_path):
    """The list says which site it is for: the Store's name, Settings'
    address. Nothing where the address cannot be read yet."""
    assert overview._site_line(tmp_path) == ""
    _saved(tmp_path)
    store.write_identity(tmp_path, store.Identity("Field Notes"))
    line = overview._site_line(tmp_path)
    assert "<b>Field Notes</b>" in line
    assert 'href="https://example.org"' in line and ">example.org</a>" in line


def test_your_pages_labels_each_page_like_the_fixed_ones(tmp_path):
    """PRESS-0237: a page's name is shown as a label, as Home, Header and
    Footer are, never as its file name."""
    for name in ("index", "about", "my-shows"):
        store.write_html(tmp_path, store.PAGES_FOLDER, name, "<p>Words.</p>")
    for name in store.FURNITURE_NAMES:
        store.write_html(tmp_path, store.FURNITURE_FOLDER, name, "<p>Part.</p>")
    found = editor._pages(tmp_path)
    listed = found.pages + found.parts
    for label in ("Home", "About", "My shows", "Header", "Footer"):
        assert f">{label}</a>" in listed, label
    assert ">about</a>" not in listed and ">my-shows</a>" not in listed


def test_the_parts_of_every_page_are_listed_apart(tmp_path):
    """PRESS-0341: Header, Footer and Navigation sit in a card of their own
    that says a change to one shows on every page, not among the pages.
    Breaks when they are listed with the pages again."""
    store.write_html(tmp_path, store.PAGES_FOLDER, "index", "<p>Words.</p>")
    for name in store.FURNITURE_NAMES:
        store.write_html(tmp_path, store.FURNITURE_FOLDER, name, "<p>Part.</p>")
    with _editor(tmp_path) as browser:
        listing = browser.request("GET", "/pages")[2]
    cards = {heading: inside for heading, inside in re.findall(
        r'<section class="card"><h2>(.*?)</h2>(.*?)</section>', listing, re.S)}
    assert ">Home</a>" in cards["Your pages"]
    parts = cards["Parts of every page"]
    assert "shows on every page" in parts
    for label in ("Header", "Footer", "Navigation"):
        assert f">{label}</a>" in parts and f">{label}</a>" not in cards["Your pages"], label


def test_messages_open_over_the_page_and_status_lines_keep_room(tmp_path):
    """PRESS-0236: failures, notices and the address hint are written into
    boxes that open over the page, and the list's Undo line has room kept,
    so nothing beside a control moves. Breaks when one goes back into the
    page's flow."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    with _editor(folder) as browser:
        listing = browser.request("GET", "/")[2]
        page = browser.request("GET", "/edit?slug=seaside")[2]
    for shown, inner in ((page, "failure"), (page, "notices"), (page, "address-hint"),
                         (listing, "failure")):
        assert re.search(rf'<dialog class="message"[^>]*><div id="{inner}">', shown), inner
    assert '<p id="undo-status" class="press-status"' in listing
    assert "dialog.message" in face_scripts.SCRIPT and "showModal" in face_scripts.SCRIPT


# ------------------------------------------------------------- PRESS-0309 ---

# The entry's script under node, on a stand-in page: every element is a plain
# object. Each harness adds its own `fetch` and steps.
_STAND_IN = """
const made = {};
const element = (key) => made[key] || (made[key] = {
  key, dataset: {}, hidden: false, textContent: "", innerHTML: "", value: "",
  disabled: false, handlers: {}, elements: null,
  addEventListener(type, handler) { this.handlers[type] = handler; },
  remove() {}, appendChild() {}, focus() {}, setSelectionRange() {}, click() {},
});
const form = element("#editor");
form.dataset = {slug: "old", draft: "1", base: "b1", missing: "[]", missingFiles: "[]",
                onSite: "0"};
form.elements = new Proxy({}, {get: (_, name) => element("field " + name)});
globalThis.window = globalThis;
window.addEventListener = () => {};
window.confirm = () => true;
globalThis.history = {replaceState() {}};
globalThis.document = {
  getElementById: (id) => element("#" + id),
  querySelector: (selector) => element(selector),
  querySelectorAll: () => [],
};
globalThis.say = (key) => key;
// The page's timers, its one-second save delay among them, run fifty times
// faster. The harness's own pauses keep real time and ten times the save
// delay, wider than Windows' 15.6 ms timer tick.
const realTimeout = setTimeout;
globalThis.setTimeout = (callback, ms = 0, ...rest) => realTimeout(callback, ms / 50, ...rest);
const pause = (ms) => new Promise((resolve) => realTimeout(resolve, ms));
"""

# The race: `fetch` is recorded, and /address answers only when told to.
_RACE_HARNESS = _STAND_IN + """
const posts = [];
let answerAddress;
globalThis.fetch = (address, request) => {
  const fields = Object.fromEntries(new URLSearchParams(request.body.toString()));
  posts.push({address, fields, during: answerAddress !== undefined});
  const reply = address === "/address"
    ? new Promise((resolve) => { answerAddress = resolve; })
    : Promise.resolve({slug: fields.slug, draft: true, base: "saved", notices: ""});
  return reply.then((body) => ({status: 200, text: async () => JSON.stringify(body)}));
};
%s
(async () => {
  element('input[name=address]').value = "new";
  element("button[data-editor=address]").handlers.click();
  while (answerAddress === undefined) await pause(10);
  form.elements.body.value = "typed while the address changed";
  form.handlers.input({target: {name: "body"}});
  await pause(200);
  answerAddress({slug: "new", draft: true, base: "b2", notices: "", hint: null});
  answerAddress = undefined;
  await pause(200);
  process.stdout.write(JSON.stringify(posts));
})();
"""


# PRESS-0339: a save is in flight when Press to site is clicked; /save
# answers only when told to.
_PRESS_HARNESS = _STAND_IN + """
let answerSave;
const posted = [];
// PRESS-0345: the box's answer, Publish now or Not yet, from the command line.
window.presslessCheck = async () => { posted.push("check"); return process.argv[2] === "go"; };
globalThis.fetch = (address, request) => {
  posted.push(address);
  const reply = address === "/save"
    ? new Promise((resolve) => { answerSave = resolve; })
    : Promise.resolve({slug: "old", draft: false, base: "b3", notices: "", published: true,
                       failure: ""});
  return reply.then((body) => ({status: 200, text: async () => JSON.stringify(body)}));
};
// Every line the status shows, in order.
const line = element("#publish-status"), shown = [];
let current = "";
Object.defineProperty(line, "textContent", {
  get: () => current, set: (text) => { current = text; shown.push(text); }});
%s
(async () => {
  const press = element("button[data-editor=publish]");
  form.elements.body.value = "typed";
  form.handlers.input({target: {name: "body"}});
  while (answerSave === undefined) await pause(10);
  const pressed = press.handlers.click();
  const clicked = [line.textContent, press.disabled];
  answerSave({slug: "old", draft: true, base: "b2", notices: ""});
  await pressed;
  process.stdout.write(JSON.stringify({clicked, shown, posted, off: press.disabled}));
})();
"""


# PRESS-0016 and PRESS-0197: the one upload every editor's view posts
# through, run against a refusal, a dropped connection and a kept file.
_UPLOAD_HARNESS = """
const shown = {};
globalThis.document = {getElementById: (id) => shown[id] || (shown[id] = {innerHTML: ""})};
globalThis.window = globalThis;
globalThis.say = (key) => key;
const said = {textContent: ""}, during = [];
const answers = [
  () => Promise.resolve({status: 409, text: async () => "refused"}),
  () => Promise.reject(new TypeError("no connection")),
  () => Promise.resolve({status: 200,
                         text: async () => JSON.stringify({name: "a.jpg", notices: "noted"})}),
];
globalThis.fetch = () => { during.push(said.textContent); return answers.shift()(); };
%s
(async () => {
  const stopped = [];
  const stop = (text) => stopped.push(text);
  const file = {name: "a b.jpg"};
  const refused = await window.presslessUpload("/photograph", file, stop, said);
  const failure = shown.failure.innerHTML;
  const dropped = await window.presslessUpload("/photograph", file, stop, said);
  const kept = await window.presslessUpload("/file", file, stop, said);
  process.stdout.write(JSON.stringify({refused, failure, dropped, stopped, kept, during,
                                       after: said.textContent,
                                       notices: shown.notices.innerHTML}));
})();
"""


_STOP_HARNESS = """
const shown = {};
globalThis.document = {getElementById: (id) => shown[id] || (shown[id] = {})};
globalThis.window = globalThis;
globalThis.say = (key) => key;
%s
let stopped = false;
window.presslessStop(() => { stopped = true; })("refused");
process.stdout.write(JSON.stringify({stopped, status: shown["save-status"].textContent,
                                     failure: shown.failure.innerHTML}));
"""


def test_the_undo_row_leads_with_its_buttons_and_says_a_press_runs():
    """PRESS-0015 § 4.6 and PRESS-0353 § 4.3: what Your site puts before Undo
    shares its row, and a running press marks the status line. Breaks when
    `before` lands outside the row, or the running mark is dropped."""
    row = editor.undo_row("Undoing <now>", running=True, before="<a>Publish</a>")
    assert row.startswith('<p><a>Publish</a><button type="button" data-undo>')
    assert ('<p id="undo-status" class="press-status" role="status" data-press="running">'
            "Undoing &lt;now&gt;</p>") in row
    assert ' data-press="running"' not in editor.undo_row("", running=False)



# PRESS-0480: three saves; between the second and third, a press's refusal
# fills the failure box, as a refused Remove or Rename does.
_SEND_HARNESS = """
const shown = {};
globalThis.document = {getElementById: (id) => shown[id] || (shown[id] = {innerHTML: ""})};
globalThis.window = globalThis;
globalThis.say = (key) => key;
const replies = [{failure: "no preview"}, {failure: null}, {failure: null}];
globalThis.fetch = async () => ({status: 200,
                                 text: async () => JSON.stringify(replies.shift())});
%s
const send = window.presslessSend({address: "/save", posting: () => "", fields: () => "",
                                   unsaved: () => {}, stop: () => {}, saved: () => {}});
(async () => {
  const box = () => shown.failure.innerHTML;
  await send();
  const own = box();
  await send();
  const cleared = box();
  shown.failure.innerHTML = "refused";
  await send();
  process.stdout.write(JSON.stringify({own, cleared, kept: box()}));
})();
"""


@pytest.mark.skipif(_NODE is None, reason="needs node to run the page's script")
def test_a_save_clears_only_the_failure_a_save_showed(tmp_path):
    """PRESS-0480: a save that answers clean clears a failure an earlier save
    showed, and leaves one a press showed meanwhile, such as a refused Remove
    or Rename, until it is read. Breaks when a clean save empties the failure
    box whatever it holds, or stops clearing its own."""
    harness = tmp_path / "send.js"
    harness.write_text(_SEND_HARNESS % editor_scripts.SAVING_SCRIPT, encoding="utf-8")
    run = subprocess.run([_NODE, str(harness)], capture_output=True, check=True,  # noqa: S603
                         timeout=30)
    assert json.loads(run.stdout) == {"own": "no preview", "cleared": "", "kept": "refused"}


@pytest.mark.skipif(_NODE is None, reason="needs node to run the page's script")
def test_both_editors_stop_saving_alike(tmp_path):
    """PRESS-0012 § 4.8: saving stops with its flag set, "not saved" on the
    status line and the failure shown, in either editor. Breaks when the
    shared stop leaves one of the three out, or an editor keeps its own."""
    harness = tmp_path / "stop.js"
    harness.write_text(_STOP_HARNESS % editor_scripts.SAVING_SCRIPT, encoding="utf-8")
    run = subprocess.run([_NODE, str(harness)], capture_output=True, check=True,  # noqa: S603
                         timeout=30)
    assert json.loads(run.stdout) == {"stopped": True, "status": "script.editor.not_saved",
                                      "failure": "refused"}
    for script in (editor._EDITOR_SCRIPT, page_editor._PAGE_SCRIPT):
        assert script.count("window.presslessStop(") == 1
        assert script.count('"script.editor.not_saved"') == 1    # SAVING_SCRIPT's own


def _arguments(script: str, call: str) -> list[list[str]]:
    """Each call's arguments in `script`, split at its own commas."""
    found = []
    for start in [m.end() for m in re.finditer(re.escape(call), script)]:
        depth, args, at = 0, [], start
        for i in range(start, len(script)):
            if script[i] in "([{":
                depth += 1
            elif script[i] in ")]}" and depth:
                depth -= 1
            elif script[i] == ")" or (script[i] == "," and not depth):
                args.append(script[at:i].strip())
                at = i + 1
                if script[i] == ")":
                    break
        found.append(args)
    return found


@pytest.mark.skipif(_NODE is None, reason="needs node to run the page's script")
def test_every_upload_says_how_it_ended(tmp_path):
    """A photograph or file posted from either editor's view shows a refusal,
    stops saving where the Face cannot be reached, and shows a kept file's
    notices. Each says it is adding while it posts. Breaks when a view posts
    on its own and a dropped connection says nothing, the notices are
    dropped, or an upload shows nothing until it ends."""
    harness = tmp_path / "upload.js"
    harness.write_text(_UPLOAD_HARNESS % editor_scripts.UPLOAD_SCRIPT, encoding="utf-8")
    run = subprocess.run([_NODE, str(harness)], capture_output=True, check=True,  # noqa: S603
                         timeout=30)
    seen = json.loads(run.stdout)
    assert (seen["refused"], seen["failure"]) == (None, "refused")
    assert (seen["dropped"], seen["stopped"]) == (None, [""])
    assert seen["kept"] == {"name": "a.jpg", "notices": "noted"} and seen["notices"] == "noted"
    assert seen["during"] == ["script.editor.adding_photograph"] * 2 + ["script.editor.adding_file"]
    assert seen["after"] == ""
    for script in (editor._VISUAL_SCRIPT, editor._EDITOR_SCRIPT, page_editor._VISUAL_SCRIPT):
        assert '"/photograph?name=' not in script and "presslessUpload(" in script
        assert all(len(args) == 4 for args in _arguments(script, "presslessUpload("))
    assert '"/file?name=' not in page_editor._VISUAL_SCRIPT
    # PRESS-0197 § 4.4: a kept file's address comes from the server, as a
    # photograph's does; the script never builds one.
    assert "encodeURIComponent" not in page_editor._VISUAL_SCRIPT


@pytest.mark.skipif(_NODE is None, reason="needs node to run the page's script")
@pytest.mark.parametrize("answer", ["go", "wait"])
def test_press_says_publishing_the_instant_it_is_clicked(answer, tmp_path):
    """PRESS-0339: the line says Publishing, and the button is off, as soon
    as Press to site is clicked, though a save in flight is waited out
    first; that save's answer does not put the standing words back. Breaks
    when the words wait for the save, or the save's answer overwrites them."""
    harness = tmp_path / "press.js"
    harness.write_text(_PRESS_HARNESS % editor._EDITOR_SCRIPT, encoding="utf-8")
    run = subprocess.run([_NODE, str(harness), answer], capture_output=True,  # noqa: S603
                         check=True, timeout=30)
    seen = json.loads(run.stdout)
    assert seen["clicked"] == ["script.press.checking", True]
    # PRESS-0345 INV-6: the press is posted only after Publish now.
    assert seen["posted"][-2:] == (["/save", "check"] if answer == "wait"
                                   else ["check", "/publish"])
    if answer == "go":
        assert seen["shown"] == ["script.press.checking", "script.press.publishing",
                                 "script.press.published"]
    else:
        assert seen["shown"] == ["script.press.checking", "script.standing.off_site"]
        assert seen["off"] is False


# PRESS-0346 § 4.5: the visual view's model, driven through a frame with
# just enough of a document to pair, pick, type and remove. The case to run
# comes from the command line.
_VISUAL_HARNESS = _STAND_IN + r"""
class El {
  constructor(doc, localName, own = "") {
    Object.assign(this, {ownerDocument: doc, localName, own, children: [], parent: null,
                         attrs: {}});
  }
  get textContent() { return this.own + this.children.map((c) => c.textContent).join(""); }
  set textContent(text) { this.own = text; this.children = []; }
  get innerHTML() { return this.textContent; }
  set innerHTML(text) { this.textContent = text; }
  append(...added) {
    for (const e of added) { e.remove(); e.parent = this; this.children.push(e); }
  }
  appendChild(e) { this.append(e); }
  remove() {
    if (this.parent) this.parent.children.splice(this.parent.children.indexOf(this), 1);
    this.parent = null;
  }
  after(e) { e.remove(); e.parent = this.parent;
             this.parent.children.splice(this.parent.children.indexOf(this) + 1, 0, e); }
  before(e) { e.remove(); e.parent = this.parent;
              this.parent.children.splice(this.parent.children.indexOf(this), 0, e); }
  contains(e) { for (; e; e = e.parent) if (e === this) return true; return false; }
  setAttribute(name, value) { this.attrs[name] = value; }
  removeAttribute(name) { delete this.attrs[name]; }
  getAttribute(name) { return name in this.attrs ? this.attrs[name] : null; }
  focus() {}
  querySelector(tag) {
    for (const c of this.children) {
      const found = c.localName === tag ? c : c.querySelector(tag);
      if (found) return found;
    }
    return null;
  }
}
const kase = process.argv[2];
const paragraph = (marks) => ({kind: "paragraph", typed: true, marks});
const doc = {readyState: "complete", body: {}, URL: "http://face/preview/", handlers: {},
             head: {appendChild() {}},
             createElement: (name) => new El(doc, name),
             addEventListener(type, handler) { this.handlers[type] = handler; },
             getSelection: () => ({rangeCount: 0, collapse() {}})};
const holder = new El(doc, "div");
holder.setAttribute("class", "entry-body");
const blocks = kase === "reshaped-list"
  ? [paragraph("one"), {kind: "list", typed: false, marks: "- a"}, paragraph("three")]
  : [paragraph("one"), paragraph("two")];
holder.append(...blocks.map((block) => new El(doc, "p", block.marks)));
doc.querySelectorAll = () => kase === "no-body" ? [] : [holder];
Object.assign(element("#preview"), {contentDocument: doc,
                                     contentWindow: {scrollY: 0, scrollTo() {}}});
form.dataset.view = "visual";
element("#blocks").textContent = JSON.stringify({
  blocks, body_class: "entry-body", link: "^https?://",
  colours: {named: {}, picked: null}, originals: "/originals/"});
const panel = element("#panel");
panel.querySelector = (selector) => element(selector);
panel.querySelectorAll = () => [];
globalThis.Node = {ELEMENT_NODE: 1};
window.presslessTyping = {text: (t) => t, inline: (el) => el.textContent};
window.presslessEntryPage = {changed() {}, switchTo() {}, stop() {}};
%s
const entry = window.presslessEntry;
const [one, two] = holder.children;
const pick = (el) => doc.handlers.click({target: el, preventDefault() {}});
const type = (el, words) => { el.textContent = words; doc.handlers.input({target: el}); };
const mark = (value) => panel.handlers.input({stopPropagation() {},
                                             target: {dataset: {field: "marks"}, value}});
const posts = [];
const post = () => { const p = entry.post(); posts.push({blocks: p.blocks, removed: p.removed});
                     return p; };
if (kase === "removed") {
  pick(two);
  type(two, "");
  const first = post();
  element("[data-act=remove]").handlers.click();
  first.saved({outline: [paragraph("one")], preview: ""});
} else if (kase === "no-body") {
  element("#add-kind").value = "paragraph";
  element("[data-act=add]").handlers.click();
} else if (kase === "reshaped-list") {
  pick(one); mark("x\n\ny");
  pick(holder.children[2]); mark("z");
  const first = post();
  pick(one); mark("x2");
  first.saved({outline: [paragraph("x"), paragraph("y"), blocks[1], paragraph("z")],
               preview: "/preview/a.html"});
} else {
  pick(one); mark("x\n\ny");
  const first = post();
  if (kase === "reshaped-typed") { pick(two); type(two, "two typed"); }
  first.saved({outline: [paragraph("x"), paragraph("y"), paragraph("two")],
               preview: "/preview/a.html"});
}
post();
process.stdout.write(JSON.stringify(posts));
"""


@pytest.mark.skipif(_NODE is None, reason="needs node to run the page's script")
@pytest.mark.parametrize(("case", "last"), [
    ("removed", {"blocks": [{"keep": 0}], "removed": []}),
    ("no-body", {"blocks": [{"keep": 0}, {"keep": 1}], "removed": []}),
    ("reshaped", {"blocks": [{"keep": 0}, {"keep": 1}, {"keep": 2}], "removed": []}),
    ("reshaped-typed", {"blocks": [{"marks": "x\n\ny"}, {"paragraph": "two typed"}],
                        "removed": [0, 1, 2]}),
    ("reshaped-list", {"blocks": [{"marks": "x2"}, {"marks": "- a"}, {"marks": "z"}],
                       "removed": [0, 1, 2, 3]}),
])
def test_a_visual_save_keeps_saving_what_the_page_shows(case, last, tmp_path):
    """PRESS-0346 § 4.5: each block index is named once, and what is typed
    while a save is out is posted by the next. Breaks when a block emptied by
    one save and removed while it was out is named again by the next, which
    the Face refuses; when a block added while the preview has no body throws
    and stops saving; or when a marks box saved as more blocks throws away
    words typed meanwhile in another block, or posts a list between two
    marks boxes as a paragraph."""
    harness = tmp_path / "visual.js"
    harness.write_text(_VISUAL_HARNESS % editor._VISUAL_SCRIPT,
                       encoding="utf-8")
    run = subprocess.run([_NODE, str(harness), case], capture_output=True,  # noqa: S603
                         check=True, timeout=30)
    seen = [{"blocks": json.loads(p["blocks"]), "removed": json.loads(p["removed"])}
            for p in json.loads(run.stdout)]
    assert seen[-1] == last


@pytest.mark.skipif(_NODE is None, reason="needs node to run the page's script")
def test_an_edit_during_an_address_change_is_saved_at_the_new_address(tmp_path):
    """PRESS-0309: typing while /address runs posts no save beside it, which
    would carry the address and base the change is moving. The edit is saved
    once the change answers, under the new address and base. Breaks when the
    address button posts without holding saves back."""
    harness = tmp_path / "race.js"
    harness.write_text(_RACE_HARNESS % editor._EDITOR_SCRIPT, encoding="utf-8")
    run = subprocess.run([_NODE, str(harness)], capture_output=True,  # noqa: S603
                         check=True, timeout=30)
    posts = json.loads(run.stdout)
    assert [post["address"] for post in posts if post["during"]] == []
    saves = [post["fields"] for post in posts if post["address"] == "/save"]
    assert saves and saves[-1]["slug"] == "new" and saves[-1]["base"] == "b2"
    assert saves[-1]["body"] == "typed while the address changed"


# The warning line, read once the script has drawn the page.
_MISSING_HARNESS = _STAND_IN + """
form.dataset.missing = '["a.jpg"]';
form.dataset.missingFiles = '["b.pdf", "c.zip"]';
globalThis.say = (key, slots) => key + (slots ? " " + slots.names : "");
globalThis.fetch = () => new Promise(() => {});
%s
const line = element("#photograph-missing");
process.stdout.write(JSON.stringify({hidden: line.hidden, text: line.textContent}));
"""


@pytest.mark.skipif(_NODE is None, reason="needs node to run the page's script")
def test_the_warning_names_missing_photographs_and_files(tmp_path):
    """PRESS-0502: the line under the press row says which photographs and
    which linked files Pressless lacks, a sentence each, counted apart.
    Breaks when the files are dropped or worded as photographs."""
    harness = tmp_path / "missing.js"
    harness.write_text(_MISSING_HARNESS % editor._EDITOR_SCRIPT, encoding="utf-8")
    run = subprocess.run([_NODE, str(harness)], capture_output=True,  # noqa: S603
                         check=True, timeout=30)
    assert json.loads(run.stdout) == {
        "hidden": False,
        "text": "script.editor.missing_one a.jpg script.editor.missing_file_many b.pdf, c.zip"}


# ------------------------------------------------------------- PRESS-0344 ---


def _checklist(folder: Path) -> list[tuple[bool, str]]:
    served = face.serve(folder)
    try:
        editor.register(served, folder)
        overview.register(served, folder)
        listing = _Browser(served).request("GET", "/")[2]
    finally:
        served.stop()
    shown = re.search(r'<section class="card" id="checklist">(.*?)</section>', listing, re.S)
    return [] if shown is None else [
        (done == "done", words) for done, words in
        re.findall(r'<li class="(done|to-do)">.*?<a [^>]*>(.*?)</a>', shown.group(1), re.S)]


def test_the_list_opens_on_a_checklist_that_ticks_as_the_site_is_set_up(tmp_path):
    """PRESS-0344: a starter site shows five things to finish, each ticked
    once the Store shows it done, and the list goes when all are. Breaks
    when an item is read from the wrong place, or the list outstays its use."""
    folder = tmp_path / "data"
    folder.mkdir()
    starter.fill(folder, "Field Notes")
    store.write_identity(folder, store.Identity("Field Notes"))
    assert [done for done, _ in _checklist(folder)] == [False] * 5
    store.write_identity(folder, store.Identity("Field Notes", "Notes from the field",
                                                icon="shore.jpg"))
    store.write_html(folder, store.PAGES_FOLDER, "index", "<p>My own words.</p>",
                     waiting=True)
    assert [done for done, _ in _checklist(folder)] == [True, True, True, False, False]
    store.write_html(folder, store.FURNITURE_FOLDER, "navigation", "<nav>Mine</nav>")
    starter.mark_published(folder)
    assert _checklist(folder) == []


def test_a_site_taken_over_is_not_on_the_web_until_it_is_published(tmp_path):
    """PRESS-0393. A site brought in from a repository GitHub Actions builds
    has no starter marker, but nothing of Pressless's is on the web until the
    first publish ends the takeover. Breaks when Put your site on the web
    ticks while the takeover is owed, or its link misses the takeover page."""
    folder = tmp_path / "data"
    folder.mkdir()
    store.write_identity(folder, store.Identity("Field Notes", "Notes from the field",
                                                icon="shore.jpg"))
    # The site taken in, with a Home page and a menu of its own.
    store.write_html(folder, store.PAGES_FOLDER, "index", "<p>Their own home.</p>")
    store.write_html(folder, store.FURNITURE_FOLDER, "navigation", "<nav>Theirs</nav>")
    takeover.mark(folder, (".github/workflows/pages.yml",))
    assert [done for done, _ in _checklist(folder)] == [True, True, True, True, False]
    assert f'href="{publishing.TAKEOVER_ADDRESS}"' in checklist.render(folder)
    takeover.unmark(folder)
    assert _checklist(folder) == []


def test_a_blank_site_shows_nothing_done_that_was_not_done(tmp_path):
    """PRESS-0419, PRESS-0423. Setup without the starter leaves an identity
    and nothing else. Home and the menu are to do, their links opening the
    Pages screen, which adds each; Home stays to do until his words replace
    the starter's, and a menu he added is done. The web stays to do until
    something of his is pressed, its link opening the Pages screen too.
    Breaks when a page or part that never existed, or a site with nothing
    published, reads as done, or a link opens a failure."""
    folder = tmp_path / "data"
    folder.mkdir()
    store.write_identity(folder, store.Identity("Field Notes", "Notes from the field",
                                                icon="shore.jpg"))
    assert _checklist(folder) == [(True, "Describe your site in a line"),
                                  (True, "Choose your site's icon"),
                                  (False, "Make the Home page your own"),
                                  (False, "Set up the menu"),
                                  (False, "Put your site on the web")]
    links = re.findall(r'<a href="([^"]*)">', checklist.render(folder))[2:]
    assert links == [editor.PAGES_ADDRESS] * 3, links
    served = face.serve(folder)
    try:
        editor.register(served, folder)
        page_editor.register(served, folder)
        status, _, page = _Browser(served).request("GET", html.unescape(links[0]))
    finally:
        served.stop()
    assert status == 200 and 'class="failure"' not in page, links[0]
    store.write_html(folder, store.PAGES_FOLDER, "about", "<p>About me.</p>", waiting=True)
    assert [done for done, _ in _checklist(folder)] == [True, True, False, False, False]
    store.write_html(folder, store.PAGES_FOLDER, "about", "<p>About me.</p>")
    page_editor.add_home(folder)
    assert [done for done, _ in _checklist(folder)] == [True, True, False, False, True]
    assert page_editor.add_menu(folder) is True
    assert [done for done, _ in _checklist(folder)] == [True, True, False, True, True]
    store.write_html(folder, store.PAGES_FOLDER, "index", "<p>My own words.</p>")
    assert _checklist(folder) == []


def test_an_untouched_starter_stays_to_do_after_a_rename_or_new_words(tmp_path):
    """PRESS-0383. Home and the menu are compared with what fill wrote, not
    with the starter as worded now. Breaks when renaming the site, or a
    Pressless that rewords the starter, ticks them though nothing changed."""
    folder = tmp_path / "data"
    folder.mkdir()
    starter.fill(folder, "Field Notes")
    store.write_identity(folder, store.Identity("Shore Notes"))
    with words.use({"starter.welcome": "Welcome, {name}, reworded",
                    "starter.home": "Home, reworded"}):
        assert [done for done, _ in _checklist(folder)] == [False] * 5
    store.write_html(folder, store.PAGES_FOLDER, "index", "<p>My own words.</p>")
    assert [done for done, _ in _checklist(folder)] == [False, False, True, False, False]


def test_the_cards_stand_open_and_a_refused_names_hint_shows(tmp_path):
    """PRESS-0353 § 4.4 (was PRESS-0344's folded lists): every card on the
    Pages and Journal screens stands open with no count in its heading, and
    the Pages screen carries a refused page name's hint. Breaks when a card
    folds shut or a heading carries a count again."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("seaside"), draft=True)
    with _editor(folder) as browser:
        journal = browser.request("GET", "/journal")[2]
        pages = browser.request("GET", "/pages")[2]
        hinted = browser.request("GET", "/pages?page_hint=taken")[2]
    assert '<section class="card"><h2>Drafts</h2>' in journal
    for shown in (journal, pages):
        assert "<details class=\"card fold\"" not in shown
        assert not re.search(r"<h2>[^<]*\(\d+\)</h2>", shown)
    assert say("page_hint.taken") not in pages
    assert say("page_hint.taken") in hinted


# ------------------------------------------- PRESS-0346: the visual view ---


def _visual(browser: _Browser, folder: Path, slug: str, blocks: list, removed: list,
            *, draft: bool = True) -> tuple[int, dict[str, str], str]:
    return browser.request("POST", "/save", {
        "slug": slug, "draft": "1" if draft else "0", "base": _base(folder, slug, draft=draft),
        "title": "A title", "categories": "", "tags": "", "view": "visual",
        "blocks": json.dumps(blocks), "removed": json.dumps(removed)})


def _body(folder: Path, slug: str) -> str:
    return store.read(store.path_for(folder, slug, draft=True)).body


ODD_BODIES = (
    "\n\n  First, with  spaces.  \nIts second line.\n\n\n\n{photo: a.jpg | Late light}\n"
    "> a quotation\n>\n>   its second paragraph\n>\n\n***x*** and *y*\n\n",
    ">\n\nAfter a lone mark.\n \t\nThe end   ",
    "",
)


def test_a_visual_save_of_nothing_changed_keeps_every_byte(tmp_path):
    """PRESS-0346 INV-1: a visual save keeping every block in its place
    writes the body it read, byte for byte."""
    folder = _folder(tmp_path)
    with _editor(folder) as browser:
        for number, body in enumerate(ODD_BODIES):
            slug = f"odd-{number}"
            store.write(folder, _entry(slug, body=body), draft=True)
            read = _body(folder, slug)
            kept = [{"keep": at} for at in range(len(marks.parse(read)))]
            status, _, text = _visual(browser, folder, slug, kept, [])
            assert status == 200, text
            assert _body(folder, slug) == read
            assert json.loads(text)["body"] == read


def test_a_body_without_blocks_is_written_once():
    """PRESS-0346 § 4.5 step 2: a body with no blocks is one gap, both the
    text before the first block and after the last. Breaks when a save
    writes it twice, which every later save then doubled again."""
    for body in ("\n", ">", " \t\n\n"):
        assert editor.put_blocks(body, [], []) == body
    assert editor.put_blocks("\n", [{"paragraph": "Words."}], []) == "Words.\n"
    assert editor.put_blocks(">", [{"paragraph": "Words."}], []) == "Words.\n\n>"


def test_a_built_block_with_another_kinds_key_is_refused():
    """PRESS-0346 § 4.5: each item built anew carries its kind's keys and no
    others. Breaks when an extra key is passed over in silence."""
    for item in ({"paragraph": "Words.", "x": "y"}, {"quote": ["Words."], "caption": "c"},
                 {"photo": "a.jpg", "paragraph": "Words."}):
        with pytest.raises(editor.BlocksUnreadable):
            editor.put_blocks("", [item], [])
    assert editor.put_blocks("", [{"photo": "a.jpg", "caption": "Late"}], []) == (
        "{photo: a.jpg | Late}")


def test_unchanged_blocks_keep_their_bytes(tmp_path):
    """PRESS-0346 INV-2: blocks the save does not change keep their bytes
    while another is changed, one is added and one is moved."""
    folder = _folder(tmp_path)
    body = ("A paragraph to change.\n\n>   hand spaced\n>quotation\n\n"
            "{photo:   a.jpg  }\n***x***  stays odd\n")
    store.write(folder, _entry("draft", body=body), draft=True)
    gaps, texts = marks.sources(_body(folder, "draft"))
    with _editor(folder) as browser:
        status, _, text = _visual(browser, folder, "draft", [
            {"keep": 1}, {"paragraph": "Changed <strong>now</strong>."},
            {"photo": "b.jpg", "caption": "Added"}, {"keep": 2}, {"keep": 3}], [0])
    assert status == 200, text
    written = _body(folder, "draft")
    for kept in texts[1:]:
        assert kept in written
    assert written == (gaps[0] + texts[1] + "\n\nChanged **now**.\n\n{photo: b.jpg | Added}"
                       + "\n\n" + texts[2] + gaps[3] + texts[3] + gaps[-1])


def test_a_visual_save_that_would_not_read_back_writes_nothing(tmp_path, monkeypatch):
    """PRESS-0346 INV-4: a body that would not read back as the posted
    blocks, and a list leaving a block unnamed, write nothing and answer 409."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("draft", body="One.\n\nTwo."), draft=True)
    before = store.path_for(folder, "draft", draft=True).read_bytes()
    with _editor(folder) as browser:
        # Step 1: block 1 is neither kept nor removed.
        status, _, text = _visual(browser, folder, "draft", [{"keep": 0}], [])
        assert status == 409
        assert _said(editor.BlocksUnreadable) in text
        # Step 3: a write that drops the bold, and makes no check of its own.
        monkeypatch.setattr(marks, "write", lambda block: "plain words")
        status, _, text = _visual(browser, folder, "draft", [
            {"keep": 0}, {"paragraph": "<strong>bold</strong> words"}], [1])
        assert status == 409
        assert _said(editor.BlocksUnreadable) in text
    assert store.path_for(folder, "draft", draft=True).read_bytes() == before


def test_words_no_mark_can_keep_are_not_saved(tmp_path):
    """PRESS-0346 § 6: a link marks cannot hold is refused, and nothing is
    written."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("draft", body="One."), draft=True)
    before = store.path_for(folder, "draft", draft=True).read_bytes()
    with _editor(folder) as browser:
        status, _, text = _visual(browser, folder, "draft", [
            {"paragraph": '<a href="mailto:x@example.org">mail</a>'}], [0])
    assert status == 409
    assert _said(marks.Unwritable) in text
    assert store.path_for(folder, "draft", draft=True).read_bytes() == before


def test_a_visual_save_over_a_changed_file_writes_nothing(tmp_path):
    """PRESS-0346 INV-5."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("draft", body="One."), draft=True)
    base = _base(folder, "draft", draft=True)
    store.write(folder, _entry("draft", body="Changed elsewhere."), draft=True)
    with _editor(folder) as browser:
        status, _, text = browser.request("POST", "/save", {
            "slug": "draft", "draft": "1", "base": base, "title": "", "categories": "",
            "tags": "", "view": "visual", "blocks": json.dumps([{"paragraph": "Mine."}]),
            "removed": json.dumps([0])})
    assert status == 409
    assert _said(editor.ChangedElsewhere) in text
    assert _body(folder, "draft") == "Changed elsewhere."


def test_a_value_mark_is_not_typed_on(tmp_path):
    """PRESS-0346 INV-6: a block holding a mark the page cannot show as
    typed is marked not typed on, so its marks are changed in the panel."""
    shown = editor.outline("Since {years_since: 2010-01-01} years.\n\n"
                           "{rainbow}x{/}\n\n> *quoted* {accent}x{/}\n\n{photo: a.jpg | A &amp; B}")
    assert [(item["kind"], item["typed"]) for item in shown] == [
        ("paragraph", False), ("paragraph", False), ("quote", True), ("photo", False)]
    assert shown[3]["caption"] == "A & B"
    assert shown[0]["marks"] == "Since {years_since: 2010-01-01} years."


def test_a_visual_save_writes_marks_and_answers_the_outline(tmp_path):
    """PRESS-0346 § 4.5: built blocks are written as marks, a marks item as
    typed, and the reply carries the new body's outline."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("draft", body="Old."), draft=True)
    with _editor(folder) as browser:
        status, _, text = _visual(browser, folder, "draft", [
            {"quote": ["one<br>two", "", "three"]}, {"marks": "{rainbow}hi{/}\r\n"},
            {"paragraph": "  "}], [0])
    assert status == 200, text
    assert _body(folder, "draft") == "> one\n> two\n>\n> three\n\n{rainbow}hi{/}"
    assert [item["kind"] for item in json.loads(text)["outline"]] == ["quote", "paragraph"]


def test_the_entry_panels_data_cannot_close_its_script(tmp_path):
    """PRESS-0346 § 4.2: the outline carries the writer's marks into an inline
    script block, escaped as page_editor's panel data is, so no body can
    close the element. Breaks when the panel uses json.dumps alone."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("draft", body="</script><!--<script>pwn()</script>"), draft=True)
    with _editor(folder) as browser:
        page = browser.request("GET", "/edit?slug=draft&view=visual")[2]
    block = page.split('id="blocks">', 1)[1].split("</script>", 1)[0]
    assert "<" not in block and ">" not in block
    assert json.loads(block)["blocks"][0]["marks"] == "</script><!--<script>pwn()</script>"


def test_an_entry_opens_in_the_view_last_chosen(tmp_path):
    """PRESS-0346 § 4.1: the visual view by default; a view asked for is
    remembered, and so is one switched to in place."""
    folder = _folder(tmp_path)
    store.write(folder, _entry("draft"), draft=True)
    view = re.compile(r'<form id="editor"[^>]* data-view="(\w+)"')
    with _editor(folder) as browser:
        assert view.search(browser.request("GET", "/edit?slug=draft")[2])[1] == "visual"
        assert view.search(browser.request("GET", "/edit?slug=draft&view=marks")[2])[1] == "marks"
        assert view.search(browser.request("GET", "/edit?slug=draft")[2])[1] == "marks"
        assert browser.request("POST", "/edit/view", {"view": "visual"})[0] == 200
        assert view.search(browser.request("GET", "/edit?slug=draft")[2])[1] == "visual"


# ------------------------------------------------------------- PRESS-0275 ---


def _get_bytes(browser: _Browser, path: str) -> tuple[int, str, bytes]:
    conn = http.client.HTTPConnection("127.0.0.1", browser.port, timeout=10)
    try:
        conn.putrequest("GET", path, skip_host=True, skip_accept_encoding=True)
        conn.putheader("Host", browser.host)
        conn.putheader("Cookie", browser.cookie)
        conn.endheaders()
        response = conn.getresponse()
        return response.status, response.getheader("Content-Type", ""), response.read()
    finally:
        conn.close()


def test_jpeg_xl_view_copy(tmp_path, monkeypatch):
    """PRESS-0275 INV-7: the original's address and its .jxl.webp address
    both answer a WebP view copy, never the JPEG XL bytes; without the
    decoder, both are 404."""
    import _jxl_standin as standin
    folder = _folder(tmp_path)
    original = store.photograph_path_for(folder, "seaside.jxl")
    original.parent.mkdir(parents=True)
    original.write_bytes(standin.CONTAINER)
    standin.installed(monkeypatch, tmp_path / "own", standin.png(tmp_path / "p.png"))
    with _editor(folder) as browser:
        for path in ("/originals/seaside.jxl", "/preview/photographs/seaside.jxl.webp",
                     "/originals/seaside.jxl.webp", "/preview/photographs/seaside.jxl"):
            status, kind, body = _get_bytes(browser, path)
            assert (status, kind) == (200, "image/webp"), path
            assert body.startswith(b"RIFF") and body[8:12] == b"WEBP", path
        assert (folder / "jpeg-xl-views" / "seaside.jxl.webp").is_file()
        monkeypatch.setenv("PRESSLESS_FOLDER", str(tmp_path / "elsewhere"))
        (folder / "jpeg-xl-views" / "seaside.jxl.webp").unlink()
        assert _get_bytes(browser, "/originals/seaside.jxl")[0] == 404


def test_the_editor_page_fetches_nothing_from_the_web(tmp_path):
    """PRESS-0012 § 3 decision 4: the site's stylesheets the entry editor links
    into its page fetch no stylesheet, font or picture from the web. Breaks
    when the page's policy leaves any of the three open."""
    folder = _folder(tmp_path)
    store.write_style_code(folder, '@import url("https://example.org/a.css");')
    store.write(folder, _entry("draft"), draft=True)
    with _editor(folder) as browser:
        status, headers, page = browser.request("GET", "/edit?slug=draft")
    assert status == 200 and '/preview/look/style.css"' in page
    policy = set(headers["Content-Security-Policy"].split("; "))
    assert {"style-src 'self' 'unsafe-inline'", "font-src 'self'",
            "img-src 'self' data:"} <= policy, policy


def test_two_requests_make_one_view_copy(tmp_path, monkeypatch):
    """PRESS-0275 § 4.7: the frame and the panel ask for the same view copy
    at once, and it is made once, both getting it. Breaks when a second
    request remakes it over the file the first is sending, which Windows
    refuses (a 404)."""
    folder = _folder(tmp_path)
    original = store.photograph_path_for(folder, "seaside.jxl")
    original.parent.mkdir(parents=True)
    original.write_bytes(b"a stand-in original")
    made, second = [], threading.Event()

    class Watched:
        """The lock, saying when the second request reaches it."""
        def __init__(self) -> None:
            self.lock, self.asked = threading.Lock(), 0

        def __enter__(self) -> None:
            self.asked += 1
            if self.asked == 2:
                second.set()
            self.lock.acquire()

        def __exit__(self, *_: object) -> None:
            self.lock.release()

    def held_copy(_original: Path, target: Path) -> None:
        # The first copy waits for the second request: at the lock, or here
        # where nothing holds it off.
        made.append(target)
        if len(made) == 2:
            second.set()
        assert second.wait(10)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"a stand-in view")

    monkeypatch.setattr(editor, "_VIEWS_LOCK", Watched())
    monkeypatch.setattr(builder, "webp_copy", held_copy)
    answers: list[object] = []

    def ask() -> None:
        try:
            answers.append(editor.photograph_file(folder, "seaside.jxl"))
        except Exception as exc:  # noqa: BLE001 -- the assertion below names it
            answers.append(exc)

    asked = [threading.Thread(target=ask) for _ in range(2)]
    for thread in asked:
        thread.start()
    for thread in asked:
        thread.join()
    assert len(made) == 1
    assert answers == [made[0], made[0]]


def test_a_view_copy_is_remade_when_the_original_is_newer(tmp_path, monkeypatch):
    """PRESS-0275 § 4.7: an older view copy is replaced."""
    import _jxl_standin as standin
    folder = _folder(tmp_path)
    original = store.photograph_path_for(folder, "seaside.jxl")
    original.parent.mkdir(parents=True)
    original.write_bytes(standin.CONTAINER)
    standin.installed(monkeypatch, tmp_path / "own", standin.png(tmp_path / "p.png"))
    view = folder / "jpeg-xl-views" / "seaside.jxl.webp"
    view.parent.mkdir()
    view.write_bytes(b"stale")
    os.utime(view, (1, 1))
    assert editor.photograph_file(folder, "seaside.jxl") == view
    assert view.read_bytes()[8:12] == b"WEBP"
    assert editor.photograph_file(folder, "seaside.jpg") == store.photograph_path_for(
        folder, "seaside.jpg")


def test_an_address_keeps_its_own_alphabet():
    """PRESS-0012 § 4.1 (PRESS-0175): a title in another alphabet gives an
    address in it, not UNTITLED. Breaks when address_for folds to ASCII."""
    from pressless import editor as editor_module
    assert editor_module.address_for("Привет мир") == "привет-мир"
    assert editor_module.name_address("Ελληνικά") == "ελληνικά"
    assert editor_module.address_for("Café Olé!") == "cafe-ole"


def test_a_file_mark_is_not_typed_on():
    """PRESS-0483 INV-9: a block holding a file mark is never typed on, and
    from_inline never makes one. Breaks when the file row joins _TYPED or
    _TYPED_MARKS because it is a wrap row whose content is marks."""
    from pressless import editor as editor_module
    from pressless import marks
    shown = editor_module.outline("see {file: a.pdf}this{/}")
    assert [(item["kind"], item["typed"]) for item in shown] == [("paragraph", False)], shown
    assert marks.from_inline('<a href="a.pdf">x</a>') is None
