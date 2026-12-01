# INV-1 to INV-13 for PRESS-0008 (the Builder). Pure: every Store and every
# image is built in the test, so this runs in CI. INV-14 lives in
# test_failure_messages.py and INV-15 in test_builder_archive.py.
#
# Why this exists: docs/specs/PRESS-0008-builder.md is the contract. The
# Builder is the only part that can keep a draft off the site (S7), and every
# address it writes is one a reader already holds (§2). Each test below is
# named for the invariant it locks, per that spec's §5 and §10.
#
# Every address here is example.org and every name is made up: nothing names a
# real person or site.
from __future__ import annotations

import ast
import hashlib
import importlib.util
import io
import locale
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import weakref
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

import pytest
from PIL import Image, ImageCms

import pressless.builder as builder
from pressless import blocks, marks, safe_write, starter, store
from pressless import look as starter_look
from pressless.builder import (
    LONGEST_SIDE,
    PER_PAGE,
    ROOT_OUTPUT,
    BuildStopped,
    Built,
    SiteFolderUnusable,
    build,
    furniture_spans,
    web_photograph,
)
from pressless.settings import Credentials, Settings

SENTINEL = "zqxsentinelzqx"

HEADER = (
    "<!-- header: the comment the build removes -->\n"
    '  <header class="site">\n'
    '    <a class="logo{{ANIM1}}" href="{{UP}}index.html">Home</a>\n'
    '    <p class="line{{ANIM2}}{{ANIM3}}">A line</p>\n'
    "{{NAVIGATION}}\n"
    "  </header>\n"
)
NAVIGATION = (
    "    <!-- the menu keeps this comment -->\n"
    '    <nav class="primary" aria-label="Primary">\n'
    '      <a href="{{UP}}index.html" data-nav="Home">Home</a>\n'
    '      <a href="{{UP}}pages/about.html" data-nav="about">About</a>\n'
    '      <a href="{{UP}}pages/about.html" data-nav="about">About again</a>\n'
    '      <a href="{{UP}}blog/index.html" data-nav="Journal">Journal</a>\n'
    "    </nav>"
)
FOOTER = (
    "<!-- footer: the comment the build removes -->\n"
    '  <footer><p>&copy; {{YEAR}} <a href="{{UP}}pages/privacy.html">Privacy</a></p></footer>\n'
)


def _settings(**overrides) -> Settings:
    values = {
        "site_folder": Path("/writer/Pressless/site"),
        "repository": "owner/name",
        "site_address": "https://example.org/",
        "daily_prompt_filter": "dailyprompt-*",
        "untouchable": ("CNAME", "assets"),
        "credentials": Credentials(store="keyring", github_account="publishing-key",
                                   google_account=None),
        "analytics_property_id": None,
    }
    values.update(overrides)
    return Settings(**values)


def _entry(slug, date="2020-01-02 03:04:05", *, title="", body="Words.", categories=(),
           tags=(), extra=()) -> store.Entry:
    return store.Entry(slug=slug, title=title,
                       date=datetime.strptime(date, "%Y-%m-%d %H:%M:%S"),
                       categories=tuple(categories), tags=tuple(tags), body=body,
                       extra=tuple(extra))


def _comment(identifier="1", body="Lovely.", author="A reader") -> store.Comment:
    return store.Comment(identifier=identifier, author=author, author_url="",
                         date=datetime(2020, 1, 3, 4, 5, 6), body=body, parent="")


def _store(tmp_path: Path, *, furniture=True, pages=None) -> Path:
    folder = tmp_path / "data"
    folder.mkdir(parents=True)
    if furniture:
        for name, text in (("header", HEADER), ("navigation", NAVIGATION),
                           ("footer", FOOTER)):
            store.write_html(folder, store.FURNITURE_FOLDER, name, text)
    for name, text in (pages if pages is not None else {
        "index": "<html><body>\n<!-- HEADER:START nonav animate -->\n<!-- HEADER:END -->\n"
                 "<p>Home</p>\n</body></html>\n",
    }).items():
        store.write_html(folder, store.PAGES_FOLDER, name, text)
    return folder


def _photograph(folder: Path, name: str, data: bytes) -> None:
    target = store.photograph_path_for(folder, name)
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(data)


def _image(fmt: str, size=(40, 30), colour=(200, 40, 40), **save) -> bytes:
    out = io.BytesIO()
    Image.new("RGB", size, colour).save(out, fmt, **save)
    return out.getvalue()


def _files(root: Path) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())


def _html_files(root: Path):
    for path in root.rglob("*.html"):
        if "content" not in path.relative_to(root).parts:
            yield path


def _digest(root: Path) -> dict[str, str]:
    return {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
            for name in _files(root)}


def _entry_page(into: Path, entry: store.Entry) -> Path:
    return into / "blog" / f"{entry.date:%Y/%m/%d}" / entry.slug / "index.html"


# ------------------------------------------------------------------ INV-1 ---


def test_no_draft_reaches_the_folder(tmp_path):
    """INV-1: a draft's words reach no file in `into`, unless the Face hands
    it as `change` -- and even then, not `content/`."""
    folder = _store(tmp_path)
    store.write(folder, _entry("shown", body="Published words."), draft=False)
    draft = _entry(f"draft-{SENTINEL}", title=f"Title {SENTINEL}",
                   body=f"Body {SENTINEL}", tags=(f"tag-{SENTINEL}",))
    store.write(folder, draft, draft=True)
    store.write_comments(folder, draft.slug, (_comment(body=f"Said {SENTINEL}"),))

    into = tmp_path / "site"
    build(folder, _settings(), into)
    leaked = [name for name in _files(into)
              if SENTINEL.encode() in (into / name).read_bytes() or SENTINEL in name]
    assert not leaked, f"a draft's words reached {leaked}"
    assert _entry_page(into, _entry("shown")).is_file()

    preview = tmp_path / "preview"
    build(folder, _settings(), preview, photo_src=lambda name: name, change=draft)
    assert _entry_page(preview, draft).is_file(), "the change was not built"
    leaked = [name for name in _files(preview / "content")
              if SENTINEL.encode() in (preview / "content" / name).read_bytes()
              or SENTINEL in name]
    assert not leaked, f"content/ took the change's words: {leaked}"


# ------------------------------------------------------------------ INV-2 ---


def test_a_filtered_entry_is_kept_off_every_page(tmp_path):
    """INV-2: a filtered entry is on no page, listing or sitemap line, and is in
    content/ with its comments."""
    folder = _store(tmp_path)
    hidden = _entry("hidden-answer", "2021-05-06 07:08:09",
                    tags=("dailyprompt-1234", "loss"), categories=("quotes",))
    shown = _entry("shown-answer", "2021-05-05 07:08:09", tags=("dailyprompt",))
    store.write(folder, hidden, draft=False)
    store.write(folder, shown, draft=False)
    store.write_comments(folder, hidden.slug, (_comment(),))

    into = tmp_path / "site"
    built = build(folder, _settings(), into)

    assert built.filtered == ("hidden-answer",)
    assert (into / "content/published/hidden-answer.txt").is_file()
    assert (into / "content/comments/hidden-answer.json").is_file()
    for path in _html_files(into):
        assert "hidden-answer" not in path.read_text(encoding="utf-8"), path
    assert "hidden-answer" not in (into / "sitemap.xml").read_text(encoding="utf-8")
    assert not (into / "blog/tag/dailyprompt-1234").exists()
    assert not (into / "blog/tag/loss").exists(), "a tag page lists only a filtered entry"
    assert not (into / "blog/category/quotes").exists()
    assert _entry_page(into, shown).is_file()
    assert (into / "blog/tag/dailyprompt/index.html").is_file()


# ------------------------------------------------------------------ INV-3 ---


def test_pages_sit_at_their_addresses(tmp_path):
    """INV-3: every page sits at §4.3's address, and a listing breaks every
    PER_PAGE entries in §4.2's order."""
    folder = _store(tmp_path, pages={
        "index": "<p>home</p>\n",
        "about": "<p>about</p>\n",
    })
    entries = [
        _entry(f"entry-{n:02d}", f"2019-{(n % 12) + 1:02d}-{(n % 27) + 1:02d} 10:00:00",
               title=f"Entry {n}", categories=("poetry",), tags=("night",))
        for n in range(PER_PAGE - 1)
    ]
    # Two sharing a date, both newer than the rest: `b-tie` must follow `a-tie`.
    entries.append(_entry("b-tie", "2023-06-01 12:00:00", title="Tie B"))
    entries.append(_entry("a-tie", "2023-06-01 12:00:00", title="Tie A"))
    oldest = _entry("the-oldest", "2001-01-01 00:00:00", title="Oldest")
    entries.append(oldest)
    assert len(entries) == PER_PAGE + 2
    for entry in entries:
        store.write(folder, entry, draft=False)

    into = tmp_path / "site"
    build(folder, _settings(), into)

    assert (into / "index.html").read_text(encoding="utf-8") == "<p>home</p>\n"
    assert (into / "pages/about.html").is_file()
    assert not (into / "about.html").exists()
    for entry in entries:
        assert _entry_page(into, entry).is_file(), entry.slug
    journal = (into / "blog/index.html").read_text(encoding="utf-8")
    second = (into / "blog/page/2/index.html").read_text(encoding="utf-8")
    assert not (into / "blog/page/1").exists()
    assert "the-oldest" in second and "the-oldest" not in journal
    assert journal.index("a-tie/") < journal.index("b-tie/")
    assert (into / "blog/category/poetry/index.html").is_file()
    assert (into / "blog/tag/night/index.html").is_file()
    assert (into / "blog/archive/index.html").is_file()
    assert (into / "blog/page/2/index.html").is_file()
    assert not (into / "blog/page/3").exists()


# ------------------------------------------------------------------ INV-4 ---


def test_the_folder_is_what_it_declares(tmp_path):
    """INV-4: Built.files is exactly the set of files under `into`, each under
    ROOT_OUTPUT, and no segment begins with a dot."""
    folder = _store(tmp_path, pages={"index": "<p>home</p>\n", "about": "<p>a</p>\n"})
    store.write(folder, _entry("with-picture", body="{photo: a b.png | A caption}",
                               categories=("poetry",), tags=("night",)), draft=False)
    store.write_comments(folder, "with-picture", (_comment(),))
    store.write(folder, _entry("a-draft"), draft=True)
    store.write_template(folder, _entry("a-template"))
    _photograph(folder, "a b.png", _image("PNG"))

    into = tmp_path / "site"
    built = build(folder, _settings(), into)
    assert isinstance(built, Built)
    assert list(built.files) == _files(into)
    assert list(built.files) == sorted(built.files)
    for name in built.files:
        assert name.split("/")[0] in ROOT_OUTPUT, name
        assert not any(part.startswith(".") for part in name.split("/")), name
    assert "photographs/a b.png" in built.files
    assert web_photograph("a b.png") == "photographs/a%20b.png"
    assert "content/templates/a-template.txt" in built.files

    store.write(folder, _entry("hidden-picture", body="{photo: .hidden.jpg}"), draft=False)
    _photograph(folder, ".hidden.jpg", _image("JPEG"))
    with pytest.raises(BuildStopped, match=r"\.hidden\.jpg"):
        build(folder, _settings(), into)


# ------------------------------------------------------------------ INV-5 ---


def test_a_failed_build_changes_nothing(tmp_path):
    """INV-5: a failed build leaves `into` byte-identical and no
    .pressless-new folder; a folder holding a stray is never replaced."""
    folder = _store(tmp_path)
    store.write(folder, _entry("first", "2020-01-01 00:00:00"), draft=False)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    before = _digest(into)
    new = tmp_path / "site.pressless-new"

    store.write(folder, _entry("zz-last", "1999-01-01 00:00:00",
                               body="{photo: missing.jpg}"), draft=False)
    with pytest.raises(BuildStopped, match="missing.jpg"):
        build(folder, _settings(), into)
    assert _digest(into) == before
    assert not new.exists()
    store.move_to_bin(folder, store.path_for(folder, "zz-last", draft=False))

    store.write(folder, _entry("badly-filed", categories=("Not A Slug",)), draft=False)
    with pytest.raises(BuildStopped, match="badly-filed"):
        build(folder, _settings(), into)
    assert _digest(into) == before
    assert not new.exists()
    assert not (tmp_path / "site.pressless-old").exists()

    mistaken = tmp_path / "mistaken"
    mistaken.mkdir()
    (mistaken / "notes.txt").write_text("mine", encoding="utf-8")
    with pytest.raises(SiteFolderUnusable):
        build(folder, _settings(), mistaken)
    assert (mistaken / "notes.txt").read_text(encoding="utf-8") == "mine"
    assert _files(mistaken) == ["notes.txt"]

    with pytest.raises(SiteFolderUnusable):
        build(folder, _settings(), tmp_path / "no-such-parent" / "site")


def test_an_interrupted_build_is_recovered(tmp_path):
    """INV-5, §4.8's leftovers: a stopped app leaves a new folder, an old one,
    or both, and the next build settles each."""
    folder = _store(tmp_path)
    store.write(folder, _entry("first"), draft=False)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    before = _digest(into)
    new, old = tmp_path / "site.pressless-new", tmp_path / "site.pressless-old"

    # Stopped between the two renames: `into` absent, old present.
    into.rename(old)
    new.mkdir()
    (new / "index.html").write_text("half", encoding="utf-8")
    build(folder, _settings(), into)
    assert _digest(into) == before
    assert not new.exists() and not old.exists()

    # Stopped between the renames, and the next build fails: the site folder
    # still comes back, because it is renamed back before anything is tried.
    into.rename(old)
    store.write(folder, _entry("unbuildable", body="{photo: missing.jpg}"), draft=False)
    with pytest.raises(BuildStopped):
        build(folder, _settings(), into)
    assert _digest(into) == before
    assert not old.exists()
    store.move_to_bin(folder, store.path_for(folder, "unbuildable", draft=False))

    # Stopped after the second rename: both present.
    shutil.copytree(into, old)
    build(folder, _settings(), into)
    assert not old.exists()
    assert _digest(into) == before


def test_a_folder_held_for_a_moment_on_windows_is_still_replaced(
    tmp_path, monkeypatch
):
    """§4.8 step 2 on Windows (PRESS-0365): a program holding a file inside a
    folder for a moment makes Windows refuse that folder's rename, as a
    scanner refuses a file's (PRESS-0001 §4.4). Each of the two renames is
    refused once here, and the build still replaces the folder.

    Breaks when a step-2 rename is made without safe_write.patiently: the
    build then stops with SiteFolderUnusable, as it did on the Windows box.
    """
    folder = _store(tmp_path)
    store.write(folder, _entry("first"), draft=False)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    store.write(folder, _entry("second"), draft=False)
    monkeypatch.setattr(safe_write, "_is_windows", lambda: True)
    monkeypatch.setattr(safe_write.time, "sleep", lambda seconds: None)
    refused = []
    real_rename = os.rename

    def held_once(source, target):
        step = (Path(source).name, Path(target).name)
        if step not in refused:
            refused.append(step)
            raise PermissionError(13, "Access is denied")
        return real_rename(source, target)

    monkeypatch.setattr(os, "rename", held_once)

    build(folder, _settings(), into)

    assert refused == [("site", "site.pressless-old"), ("site.pressless-new", "site")]
    assert _entry_page(into, _entry("second")).is_file()
    assert not (tmp_path / "site.pressless-old").exists()


# ------------------------------------------------------------------ INV-6 ---

_BUILD_IN_A_SUBPROCESS = """
import sys
import threading
import time
from pathlib import Path
sys.path.insert(0, sys.argv[1])
sys.path.insert(0, sys.argv[2])
from test_builder import _settings
from pressless.builder import build
from test_builder import REPRODUCIBLE_TODAY
build(Path(sys.argv[3]), _settings(), Path(sys.argv[4]), today=REPRODUCIBLE_TODAY)
"""
REPRODUCIBLE_TODAY = datetime(2026, 3, 4).date()


def test_a_build_is_reproducible(tmp_path):
    """INV-6: two builds of an unchanged Store given the same `today` write
    byte-identical folders -- across hash seeds and file-creation order."""
    folder = _store(tmp_path, pages={"index": "<p>home</p>\n", "about": "<p>a</p>\n",
                                     "music": "<p>m</p>\n"})
    for n in range(PER_PAGE + 3):
        store.write(folder, _entry(
            f"entry-{n}", f"20{10 + n % 9}-0{1 + n % 9}-1{n % 9} 0{n % 9}:00:00",
            title=f"E{n}" if n % 3 else "", body=f"Line {n}\nnext\n\n{{photo: p{n % 2}.jpg}}",
            categories=("poetry", "random-thoughts")[: 1 + n % 2],
            tags=tuple(f"t{k}" for k in range(n % 5))), draft=False)
        store.write_comments(folder, f"entry-{n}", (_comment(), _comment("2", "Two")))
    _photograph(folder, "p0.jpg", _image("JPEG", (2000, 900)))
    _photograph(folder, "p1.jpg", _image("PNG", (300, 200)))

    first = tmp_path / "first"
    build(folder, _settings(), first, today=REPRODUCIBLE_TODAY)

    copy = tmp_path / "copy"
    for name in reversed(_files(folder)):
        target = copy / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(folder / name, target)
    second = tmp_path / "second"
    env = dict(os.environ, PYTHONHASHSEED="12345")
    src = Path(builder.__file__).resolve().parents[1]
    subprocess.run(  # noqa: S603 -- the interpreter running this suite
        [sys.executable, "-c", _BUILD_IN_A_SUBPROCESS, str(src),
         str(Path(__file__).parent), str(copy), str(second)],
        check=True, env=env)
    assert _files(first) == _files(second)
    different = [name for name in _files(first)
                 if (first / name).read_bytes() != (second / name).read_bytes()]
    assert not different, f"these differ between two builds: {different}"


# ------------------------------------------------------------------ INV-7 ---


def test_content_is_the_stores_own_bytes(tmp_path):
    """INV-7: every file in content/ is byte-identical to the Store file at the
    same relative path, and nothing else is there."""
    folder = _store(tmp_path, pages={"index": "<p>home</p>\r\n<p>two</p>\r\n"})
    published = store.path_for(folder, "crlf", draft=False)
    published.parent.mkdir(exist_ok=True)
    published.write_bytes(b"Title: CRLF\r\nSlug: crlf\r\nDate: 2020-01-02 03:04:05\r\n"
                          b"Mood: unknown field\r\n\r\nOne\r\ntwo\r\n")
    comments = store.comments_path_for(folder, "crlf")
    comments.parent.mkdir(exist_ok=True)
    comments.write_bytes(b'[\r\n {"identifier": "1", "author": "A", "author_url": "",'
                         b' "date": "2020-01-02 03:04:05", "body": "x\\r\\ny",'
                         b' "parent": ""}\r\n]\r\n')
    store.write(folder, _entry("a-draft"), draft=True)
    store.write_template(folder, _entry("a-template"))
    store.write(folder, _entry("binned"), draft=False)
    store.move_to_bin(folder, store.path_for(folder, "binned", draft=False))
    _photograph(folder, "original.jpg", _image("JPEG"))

    into = tmp_path / "site"
    build(folder, _settings(), into)
    content = into / "content"
    expected = {
        "published/crlf.txt", "comments/crlf.json", "pages/index.html",
        "furniture/header.html", "furniture/navigation.html", "furniture/footer.html",
        "templates/a-template.txt",
    }
    assert set(_files(content)) == expected
    for name in expected:
        assert (content / name).read_bytes() == (folder / name).read_bytes(), name


# ------------------------------------------------------------------ INV-8 ---


def test_a_fixed_page_keeps_its_own_bytes(tmp_path):
    """INV-8: a fixed page's bytes outside its marker pairs are unchanged, and
    between them sits the filled furniture of §4.4."""
    home = ("<!DOCTYPE html><HTML>\r\n <body class=x>< p>unclosed\n"
            '    <!-- HEADER:START page="about" nonav -->\n    <!-- HEADER:END -->\n'
            "<p>after &amp; odd</P>\n")
    about = ("<html>\n"
             '  <!-- HEADER:START page="about" animate data-x="kept" -->\n'
             "  <!-- HEADER:END -->\n<main>About</main>\n"
             "  <!-- FOOTER:START -->\n  <!-- FOOTER:END -->\n</html>\n")
    plain = "<html><body>No markers {{UP}} here</body></html>\n"
    folder = _store(tmp_path, pages={"index": home, "about": about, "plain": plain})

    into = tmp_path / "site"
    build(folder, _settings(), into, today=REPRODUCIBLE_TODAY)

    # Bytes, not read_text: universal newlines would turn the fixture's CRLF into LF.
    built_home = (into / "index.html").read_bytes().decode("utf-8")
    start = '    <!-- HEADER:START page="about" nonav -->'
    end = "    <!-- HEADER:END -->"
    head, rest = built_home.split(start, 1)
    between, tail = rest.split(end, 1)
    assert head + start + "\n" + end + tail == home
    assert "<nav" not in built_home and "{{" not in built_home
    assert '<a class="logo reveal-load d1"' not in built_home
    assert '<a class="logo" href="index.html">' in between

    built_about = (into / "pages/about.html").read_bytes().decode("utf-8")
    assert built_about.startswith("<html>\n  <!-- HEADER:START page=\"about\" animate")
    assert built_about.endswith("  <!-- FOOTER:END -->\n</html>\n")
    assert "<main>About</main>" in built_about
    assert '<a class="logo reveal-load d1" href="../index.html">' in built_about
    assert 'class="line reveal-load d2 reveal-load d3"' in built_about
    assert ('<a href="../pages/about.html" data-nav="about" aria-current="page">About</a>'
            in built_about)
    assert built_about.count('aria-current="page"') == 1
    assert "the menu keeps this comment" in built_about
    assert f"&copy; {REPRODUCIBLE_TODAY.year} " in built_about
    assert 'href="../pages/privacy.html"' in built_about
    assert "the comment the build removes" not in built_about
    assert "the comment the build removes" not in built_home
    assert "{{" not in built_about

    assert (into / "pages/plain.html").read_bytes().decode("utf-8") == plain

    broken = _store(tmp_path / "broken", pages={
        "index": "<!-- HEADER:START -->\n<p>no end</p>\n"})
    with pytest.raises(BuildStopped, match="index"):
        build(broken, _settings(), tmp_path / "broken-site")
    orphan = _store(tmp_path / "orphan", pages={"index": "<p>x</p>\n<!-- FOOTER:END -->\n"})
    with pytest.raises(BuildStopped, match="index"):
        build(orphan, _settings(), tmp_path / "orphan-site")


def test_a_generated_page_carries_the_journal_furniture(tmp_path):
    """§4.4: a generated page is filled as a marker saying page="Journal"
    would be, at its own depth."""
    folder = _store(tmp_path)
    entry = _entry("deep", title="Deep")
    store.write(folder, entry, draft=False)
    store.write_identity(folder, store.Identity("A Journal"))
    into = tmp_path / "site"
    build(folder, _settings(), into)
    page = _entry_page(into, entry).read_text(encoding="utf-8")
    up = "../" * 5
    assert f'<a href="{up}blog/index.html" data-nav="Journal" aria-current="page">' in page
    assert f'<a class="logo" href="{up}index.html">' in page
    assert f'href="{up}assets/site.css"' in page and "?v=" not in page
    assert "<title>Deep — A Journal</title>" in page


def _filled_menu(navigation: str, page: str) -> str:
    furniture = builder._Furniture(header="{{NAVIGATION}}", navigation=navigation,
                                   footer="", year=2026, identity=store.Identity(""))
    return furniture.fill("HEADER", 0, page=page)


def test_a_journal_link_saved_without_its_marker_is_still_current():
    """PRESS-0298, § 4.4. Breaks when a menu saved before Pressless marked a
    journal link leaves the journal's pages marking no link current."""
    old = ('<nav><a href="{{UP}}index.html" data-nav="Home">Home</a> '
           '<a href="{{UP}}blog/index.html">Journal</a></nav>')
    assert ('<a href="blog/index.html" aria-current="page">Journal</a>'
            in _filled_menu(old, "Journal"))
    assert "aria-current" not in _filled_menu(old, "about")
    marked = ('<nav><a href="{{UP}}blog/index.html" data-nav="Old">Old</a> '
              '<a href="{{UP}}pages/j.html" data-nav="Journal">J</a></nav>')
    assert _filled_menu(marked, "Journal").count("aria-current") == 1
    assert 'data-nav="Journal" aria-current="page">J</a>' in _filled_menu(marked, "Journal")


# ------------------------------------------------------------------ INV-9 ---


def _exif_with_gps(orientation: int | None = None) -> bytes:
    exif = Image.Exif()
    if orientation is not None:
        exif[0x0112] = orientation
    gps = exif.get_ifd(0x8825)
    gps[1] = "S"
    gps[2] = (33.0, 55.0, 12.0)
    return exif.tobytes()


def test_web_copies_are_small_and_carry_nothing(tmp_path):
    """INV-9: a web copy exists for exactly the pictures unfiltered entries
    name; its format is the decoded one; a re-encoded copy fits LONGEST_SIDE
    and carries no EXIF, XMP or comment block."""
    folder = _store(tmp_path)
    xmp = (f'<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/'
           f'1999/02/22-rdf-syntax-ns#"><rdf:Description>{SENTINEL}</rdf:Description>'
           f"</rdf:RDF></x:xmpmeta>").encode()
    _photograph(folder, "large.jpg", _image("JPEG", (3200, 1600),
                                            exif=_exif_with_gps(6), xmp=xmp))
    _photograph(folder, "small.jpg", _image("JPEG", (40, 30), exif=_exif_with_gps(),
                                            comment=SENTINEL.encode()))
    _photograph(folder, "small.png", _image("PNG"))
    frames = [Image.new("RGB", (2400, 120), colour) for colour in ((255, 0, 0), (0, 0, 255))]
    out = io.BytesIO()
    frames[0].save(out, "GIF", save_all=True, append_images=frames[1:], duration=[70, 90],
                   loop=0, comment=SENTINEL.encode())
    _photograph(folder, "moving.gif", out.getvalue())
    _photograph(folder, "x.gif", _image("JPEG"))
    _photograph(folder, "unnamed.jpg", _image("JPEG"))
    _photograph(folder, "filtered-only.jpg", _image("JPEG"))
    body = "\n\n".join(f"{{photo: {name}}}" for name in
                       ("large.jpg", "small.jpg", "small.png", "moving.gif", "x.gif"))
    store.write(folder, _entry("pictures", body=body), draft=False)
    store.write(folder, _entry("again", body="{photo: small.png}"), draft=False)
    store.write(folder, _entry("prompted", body="{photo: filtered-only.jpg}",
                               tags=("dailyprompt-1",)), draft=False)
    # A block mark inside a quotation stays literal (PRESS-0004 §4.2).
    store.write(folder, _entry("quoted", body="> {photo: unnamed.jpg}"), draft=False)

    for name in ("large.jpg", "small.jpg", "moving.gif"):
        assert SENTINEL.encode() in store.photograph_path_for(folder, name).read_bytes(), (
            f"the fixture {name} does not carry the sentinel, so this test proves nothing")
    with Image.open(store.photograph_path_for(folder, "small.jpg")) as original:
        assert len(original.getexif()) > 0, "the fixture carries no EXIF to strip"

    into = tmp_path / "site"
    built = build(folder, _settings(), into)
    photographs = into / "photographs"
    assert sorted(p.name for p in photographs.iterdir()) == [
        "large.jpg", "moving.gif", "small.jpg", "small.png", "x.gif"]

    with Image.open(photographs / "large.jpg") as large:
        assert large.format == "JPEG"
        assert max(large.size) == LONGEST_SIDE
        assert large.size[1] > large.size[0], "the orientation tag was not applied"
        assert len(large.getexif()) == 0
    with Image.open(photographs / "small.jpg") as small:
        assert small.size == (40, 30), "a small picture was enlarged"
        assert len(small.getexif()) == 0
        assert "comment" not in small.info
    for name in ("large.jpg", "small.jpg", "moving.gif"):
        data = (photographs / name).read_bytes()
        assert SENTINEL.encode() not in data, name
        assert b"http://ns.adobe.com/xap/1.0/" not in data, name
    with Image.open(photographs / "small.png") as png:
        assert png.format == "PNG"
    with Image.open(photographs / "moving.gif") as gif:
        assert gif.format == "GIF"
        assert gif.n_frames == 2
        assert max(gif.size) <= LONGEST_SIDE
        assert "comment" not in gif.info
        durations = []
        for index in range(gif.n_frames):
            gif.seek(index)
            durations.append(gif.info.get("duration"))
        assert durations == [70, 90]
    with Image.open(photographs / "x.gif") as renamed:
        assert renamed.format == "JPEG"
    assert "photographs/small.png" in built.files

    _photograph(folder, "broken.jpg", b"this is not a picture")
    store.write(folder, _entry("broken", body="{photo: broken.jpg}"), draft=False)
    with pytest.raises(BuildStopped, match="broken.jpg"):
        build(folder, _settings(), into)

    store.move_to_bin(folder, store.path_for(folder, "broken", draft=False))
    _photograph(folder, "picture.bmp", _image("BMP"))
    store.write(folder, _entry("bitmap", body="{photo: picture.bmp}"), draft=False)
    with pytest.raises(BuildStopped, match="picture.bmp"):
        build(folder, _settings(), into)


def test_an_avif_web_copy_is_avif_upright_small_and_bare(tmp_path):
    """INV-9 for AVIF (PRESS-0274): re-encoded as AVIF, turned upright by its
    orientation tag, fitted to LONGEST_SIDE, carrying no EXIF or XMP."""
    folder = _store(tmp_path)
    xmp = f"<x:xmpmeta>{SENTINEL}</x:xmpmeta>".encode()
    _photograph(folder, "dusk.avif", _image("AVIF", (3200, 1600),
                                            exif=_exif_with_gps(6), xmp=xmp))
    assert SENTINEL.encode() in store.photograph_path_for(folder, "dusk.avif").read_bytes()
    store.write(folder, _entry("dusk", body="{photo: dusk.avif}"), draft=False)

    into = tmp_path / "site"
    build(folder, _settings(), into)
    copy = into / "photographs" / "dusk.avif"
    with Image.open(copy) as web:
        assert web.format == "AVIF"
        assert max(web.size) == LONGEST_SIDE
        assert web.size[1] > web.size[0], "the orientation tag was not applied"
        assert len(web.getexif()) == 0
    assert SENTINEL.encode() not in copy.read_bytes()


def test_a_preview_writes_no_web_copies(tmp_path):
    """§4.1: `photo_src` given, no web copy is written and its address is used
    as given."""
    folder = _store(tmp_path)
    _photograph(folder, "a.jpg", _image("JPEG"))
    entry = _entry("pictured", body="{photo: a.jpg}")
    store.write(folder, entry, draft=False)
    into = tmp_path / "preview"
    build(folder, _settings(), into, photo_src=lambda name: f"/preview/{name}")
    assert not (into / "photographs").exists()
    assert 'src="/preview/a.jpg"' in _entry_page(into, entry).read_text(encoding="utf-8")

    site = tmp_path / "site"
    build(folder, _settings(), site)
    assert 'src="../../../../../photographs/a.jpg"' in _entry_page(
        site, entry).read_text(encoding="utf-8")


# ----------------------------------------------------------------- INV-10 ---


def test_writing_renders_through_marks(tmp_path, monkeypatch):
    """INV-10: an entry body in a page is marks.render's output, and a comment
    body is marks.to_html's output over plain Text."""
    folder = _store(tmp_path)
    entry = _entry("rendered", body="*bold* words")
    store.write(folder, entry, draft=False)
    store.write_comments(folder, entry.slug, (_comment(body="*one* <b>\nline two\n\nnext"),))

    monkeypatch.setattr(marks, "render",
                        lambda body, photo_src, today=None, *, file_src=None: SENTINEL)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    page = _entry_page(into, entry).read_text(encoding="utf-8")
    assert SENTINEL in page
    assert "<em>bold</em>" not in page and "<strong>bold</strong>" not in page

    monkeypatch.undo()
    build(folder, _settings(), into)
    page = _entry_page(into, entry).read_text(encoding="utf-8")
    assert "<p>*one* &lt;b&gt;<br>\nline two</p>\n<p>next</p>" in page


# ----------------------------------------------------------------- INV-11 ---

_ALLOWED_IMPORTS = {
    "__future__",
    "contextlib", "dataclasses", "datetime", "fnmatch", "html", "io", "os", "pathlib", "re",
    "shutil", "sys", "tempfile", "threading",
    "ctypes",                               # PRESS-0491: free memory on Windows
    "concurrent", "concurrent.futures",   # PRESS-0460: web copies on several cores
    "urllib", "urllib.parse",               # percent-encoding an address -- never fetching
    "PIL", "PIL.Image", "PIL.ImageCms", "PIL.ImageOps", "PIL.ImageSequence",
    "pressless", "pressless.blocks", "pressless.marks", "pressless.settings", "pressless.store",
    "pressless.votes",                       # PRESS-0211 § 4.3: text alone, no disk or network
    "pressless.jpegxl",                      # PRESS-0275 § 4.1: runs the decoder, no network
    "pressless.safe_write",                  # PRESS-0365: a Windows retry, no network
    "pressless.os_reason",                   # PRESS-0401: an error's reason, imports nothing
    "pressless.words",                       # PRESS-0241 § 4.4: its own files, no network
    "pressless.progress",                    # PRESS-0464: a count, imports nothing
}


def _is_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def test_the_builder_imports_only_what_it_may():
    """INV-11: builder.py imports only what the allowlist names, compared by
    full dotted name, so `urllib.parse` is admitted and `urllib.request` is not."""
    tree = ast.parse(Path(builder.__file__).read_text(encoding="utf-8"))
    seen = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                seen.add(alias.name)
                assert alias.name in _ALLOWED_IMPORTS, alias.name
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "a relative import escapes the allowlist"
            seen.add(node.module)
            assert node.module in _ALLOWED_IMPORTS, node.module
            for alias in node.names:
                dotted = f"{node.module}.{alias.name}"
                if _is_module(dotted):
                    seen.add(dotted)
                    assert dotted in _ALLOWED_IMPORTS, dotted
    assert "PIL.Image" in seen and "pressless.marks" in seen, (
        f"the walk did not see the Builder's own imports: {sorted(seen)!r}")


# ----------------------------------------------------------------- INV-12 ---


def test_dates_do_not_depend_on_the_system(tmp_path):
    """INV-12: an entry dated 2024-03-05 shows `5 March 2024`, under the C
    locale, and builder.py holds no `%-` directive."""
    folder = _store(tmp_path)
    entry = _entry("dated", "2024-03-05 09:00:00")
    store.write(folder, entry, draft=False)
    saved = locale.setlocale(locale.LC_TIME)
    try:
        locale.setlocale(locale.LC_TIME, "C")
        into = tmp_path / "site"
        build(folder, _settings(), into)
    finally:
        locale.setlocale(locale.LC_TIME, saved)
    page = _entry_page(into, entry).read_text(encoding="utf-8")
    assert '<time datetime="2024-03-05">5 March 2024</time>' in page
    assert "<h1>5 March 2024</h1>" in page, "an untitled entry's heading is its date"
    assert "%-" not in Path(builder.__file__).read_text(encoding="utf-8")


# ----------------------------------------------------------------- INV-13 ---


def test_the_sitemap_lists_what_readers_find(tmp_path):
    """INV-13: sitemap.xml and robots.txt are §4.9's."""
    folder = _store(tmp_path, pages={"index": "<p>h</p>\n", "zeta": "<p>z</p>\n",
                                     "about": "<p>a</p>\n"})
    store.write(folder, _entry("older", "2019-02-03 00:00:00"), draft=False)
    store.write(folder, _entry("newer", "2020-11-12 00:00:00"), draft=False)
    store.write(folder, _entry("prompted", "2021-01-01 00:00:00",
                               tags=("dailyprompt-9",)), draft=False)
    into = tmp_path / "site"
    build(folder, _settings(site_address="https://example.org/"), into)

    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    root = ET.parse(into / "sitemap.xml").getroot()  # noqa: S314 -- a file this test built
    assert root.tag == "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset"
    rows = [(url.findtext("s:loc", None, ns), url.findtext("s:lastmod", None, ns))
            for url in root.findall("s:url", ns)]
    assert rows == [
        ("https://example.org/", None),
        ("https://example.org/pages/about.html", None),
        ("https://example.org/pages/zeta.html", None),
        ("https://example.org/blog/index.html", None),
        ("https://example.org/blog/archive/index.html", None),
        ("https://example.org/blog/2020/11/12/newer/index.html", "2020-11-12"),
        ("https://example.org/blog/2019/02/03/older/index.html", "2019-02-03"),
    ]
    assert (into / "robots.txt").read_text(encoding="utf-8") == (
        "# Everything here is meant to be found.\n"
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        "Sitemap: https://example.org/sitemap.xml\n"
    )


# ----------------------------------------------------------------- INV-16 ---


def _card_label(listing: str, entry: store.Entry) -> str:
    found = re.search(rf'<h2><a href="[^"]*/{entry.slug}/index.html">(.*?)</a></h2>', listing)
    assert found, f"no card for {entry.slug}"
    return found.group(1)


def test_a_picture_only_entry_is_described_by_its_captions(tmp_path):
    """INV-16: an entry whose words are only picture captions is described by
    those captions; an entry with words is described by its words alone."""
    folder = _store(tmp_path)
    two = _entry("two-pictures", "2020-05-09 00:00:00",
                 body="{photo: a.jpg | First caption}\n\n{photo: b.jpg | Second caption}")
    titled = _entry("titled-picture", "2020-05-08 00:00:00", title="Pictured",
                    body="{photo: c.jpg | Only caption}")
    worded = _entry("worded", "2020-05-07 00:00:00",
                    body="{photo: d.jpg | A caption}\n\nFew words.")
    bare = _entry("bare-picture", "2020-05-06 00:00:00", body="{photo: e.jpg}")
    for entry in (two, titled, worded, bare):
        store.write(folder, entry, draft=False)

    into = tmp_path / "preview"
    build(folder, _settings(), into, photo_src=lambda name: name)
    journal = (into / "blog/index.html").read_text(encoding="utf-8")
    assert _card_label(journal, two) == "First caption Second caption"
    assert '<p class="post-excerpt">Only caption</p>' in journal
    assert '<meta name="description" content="Only caption">' in _entry_page(
        into, titled).read_text(encoding="utf-8")
    assert _card_label(journal, worded) == "Few words."
    assert _card_label(journal, bare) == "6 May 2020"


def _lead(into: Path, address: str) -> str:
    page = (into / address / "index.html").read_text(encoding="utf-8")
    return re.search(r'<p class="lead">(.*?)</p>', page, re.S).group(1)


def test_a_listing_lead_is_its_count_alone(tmp_path):
    """INV-17: a listing's lead is §4.3's count sentence -- no fixed
    description, and `1 entry` where there is one."""
    one = tmp_path / "one"
    folder = _store(one)
    store.write(folder, _entry("only", "2020-05-09 00:00:00",
                               categories=("poetry",), tags=("sea",)), draft=False)
    build(folder, _settings(), one / "site", photo_src=lambda name: name)
    assert _lead(one / "site", "blog") == "1 entry, from May 2020 to May 2020."
    assert _lead(one / "site", "blog/category/poetry") == "1 entry in poetry."
    assert _lead(one / "site", "blog/tag/sea") == "1 entry tagged “sea”."
    assert _lead(one / "site", "blog/archive") == "All 1 entry, newest first."
    assert '<meta name="description" content="All 1 entry by year.">' in (
        one / "site/blog/archive/index.html").read_text(encoding="utf-8")

    two = tmp_path / "two"
    folder = _store(two)
    for slug, date in (("first", "2019-03-01 00:00:00"), ("second", "2020-05-09 00:00:00")):
        store.write(folder, _entry(slug, date, categories=("poetry",), tags=("sea",)),
                    draft=False)
    build(folder, _settings(), two / "site", photo_src=lambda name: name)
    assert _lead(two / "site", "blog") == "2 entries, from March 2019 to May 2020."
    assert _lead(two / "site", "blog/category/poetry") == "2 entries in poetry."
    assert _lead(two / "site", "blog/tag/sea") == "2 entries tagged “sea”."


# ------------------------------------------- PRESS-0012 INV-4 and INV-5 ---


def test_a_preview_is_the_page_build_writes(tmp_path):
    """PRESS-0012 INV-4: `preview` writes the bytes `build` writes at the same
    address for the same entry, so the preview is the Builder's page."""
    folder = _store(tmp_path)
    _photograph(folder, "a.jpg", _image("JPEG"))
    entry = _entry("coloured", title="Coloured", categories=("poetry",), tags=("sea",),
                   body="A {red: warm} line.\n{photo: a.jpg | Late light}")
    store.write(folder, entry, draft=False)
    store.write_comments(folder, entry.slug, (_comment(),))

    def src(name):
        return f"/originals/{name}"

    whole = tmp_path / "whole"
    build(folder, _settings(), whole, photo_src=src, change=entry)
    one = tmp_path / "one"
    relative = builder.preview(folder, _settings(), one, entry, photo_src=src)

    assert relative == f"blog/{entry.date:%Y/%m/%d}/{entry.slug}/index.html"
    written = (one / relative).read_bytes()
    assert written == (whole / relative).read_bytes()
    assert b"Lovely." in written and b"/originals/a.jpg" in written


def test_a_preview_writes_one_page(tmp_path):
    """PRESS-0012 INV-5: a preview writes one page and no web copy, and each
    preview replaces the last."""
    folder = _store(tmp_path)
    _photograph(folder, "a.jpg", _image("JPEG"))
    first = _entry("first", body="{photo: a.jpg}")
    second = _entry("second", date="2021-02-03 04:05:06", body="Other words.")
    store.write(folder, first, draft=False)
    store.write(folder, second, draft=True)
    into = tmp_path / "preview"

    builder.preview(folder, _settings(), into, first, photo_src=lambda name: name)
    relative = builder.preview(folder, _settings(), into, second,
                               photo_src=lambda name: name)

    assert _files(into) == [relative]
    assert not (into / "photographs").exists()


# ------------------------------------------- PRESS-0014 INV-8, 10 and 11 ---

_PAGES_WITH_MARKERS = {
    "index": "<html><body>\n<!-- HEADER:START nonav animate -->\n<!-- HEADER:END -->\n"
             "<p>Home</p>\n<!-- FOOTER:START -->\n<!-- FOOTER:END -->\n</body></html>\n",
    "about": "<html><body>\n  <!-- HEADER:START page=\"about\" -->\n  <!-- HEADER:END -->\n"
             "<p>About</p>\n<!-- FOOTER:START -->\n<!-- FOOTER:END -->\n</body></html>\n",
}


def test_a_waiting_copy_is_not_built(tmp_path):
    """PRESS-0014 INV-8: a waiting copy of a page or of the footer changes
    nothing the Builder writes, and content/ carries neither folder."""
    folder = _store(tmp_path, pages=_PAGES_WITH_MARKERS)
    store.write(folder, _entry("seaside"), draft=False)
    without = tmp_path / "without"
    build(folder, _settings(), without)

    store.write_html(folder, store.PAGES_FOLDER, "about", f"<p>{SENTINEL}</p>", waiting=True)
    store.write_html(folder, store.FURNITURE_FOLDER, "footer", f"<p>{SENTINEL}</p>",
                     waiting=True)
    assert (folder / "pages-waiting" / "about.html").is_file()
    assert (folder / "furniture-waiting" / "footer.html").is_file()
    with_them = tmp_path / "with"
    build(folder, _settings(), with_them)

    assert _digest(with_them) == _digest(without)
    assert not (with_them / "content" / "pages-waiting").exists()
    assert not (with_them / "content" / "furniture-waiting").exists()


def test_a_page_preview_is_the_page_build_writes(tmp_path):
    """PRESS-0014 INV-10: `preview_html` writes the bytes `build` writes for
    the same change, whichever page it shows."""
    folder = _store(tmp_path, pages=_PAGES_WITH_MARKERS)
    older = _entry("older", date="2019-01-02 03:04:05")
    tied = _entry("b-tied", date="2021-05-06 07:08:09")
    newest = _entry("a-tied", date="2021-05-06 07:08:09")
    prompt = _entry("prompted", date="2022-01-01 00:00:00", tags=("dailyprompt-1",))
    for entry in (older, tied, newest, prompt):
        store.write(folder, entry, draft=False)
    footer = builder.Html(store.FURNITURE_FOLDER, "footer",
                          f"<footer>{SENTINEL} {{{{YEAR}}}}</footer>\n")
    about = builder.Html(store.PAGES_FOLDER, "about",
                         _PAGES_WITH_MARKERS["about"].replace("About", SENTINEL))

    def src(name):
        return f"/originals/{name}"

    for change, show, expected in (
            (footer, "about", "pages/about.html"),
            (footer, "index", "index.html"),
            (footer, None, f"blog/{newest.date:%Y/%m/%d}/{newest.slug}/index.html"),
            (about, "about", "pages/about.html")):
        whole = tmp_path / "whole"
        build(folder, _settings(), whole, photo_src=src, change=change)
        one = tmp_path / "one"
        relative = builder.preview_html(folder, _settings(), one, change, show=show,
                                        photo_src=src)
        assert relative == expected, (change.name, show)
        written = (one / relative).read_bytes()
        assert written == (whole / relative).read_bytes(), (change.name, show)
        assert SENTINEL.encode("utf-8") in written, (change.name, show)

    with pytest.raises(BuildStopped):
        builder.preview_html(folder, _settings(), tmp_path / "one", footer, show="missing",
                             photo_src=src)
    empty = _store(tmp_path / "empty", pages=_PAGES_WITH_MARKERS)
    with pytest.raises(BuildStopped):
        builder.preview_html(empty, _settings(), tmp_path / "one", footer, show=None,
                             photo_src=src)


def test_a_page_preview_writes_one_page(tmp_path):
    """PRESS-0014 INV-11: a page preview writes one page, and each preview
    replaces the last."""
    folder = _store(tmp_path, pages=_PAGES_WITH_MARKERS)
    _photograph(folder, "a.jpg", _image("JPEG"))
    store.write(folder, _entry("pictured", body="{photo: a.jpg}"), draft=False)
    footer = builder.Html(store.FURNITURE_FOLDER, "footer", "<footer>Changed</footer>\n")
    into = tmp_path / "preview"

    builder.preview_html(folder, _settings(), into, footer, show="about",
                         photo_src=lambda name: name)
    relative = builder.preview_html(folder, _settings(), into, footer, show="index",
                                    photo_src=lambda name: name)

    assert relative == "index.html"
    assert _files(into) == [relative]


def test_a_linked_site_folder_keeps_building(tmp_path):
    """PRESS-0135 #11: a site folder that is a symlink -- one kept on another
    drive, say -- had the LINK renamed away on the first build, and every
    later build then failed on the leftover link, which rmtree will not
    remove, naming nothing he could act on. The link is followed to the real
    folder, which is replaced in place, so the link keeps working.

    A leftover old folder that is not a directory is removed as a file.

    Breaks when the swap renames the link itself, or rmtree meets a link.
    """
    folder = _store(tmp_path)
    store.write(folder, _entry("first"), draft=False)
    real = tmp_path / "elsewhere" / "site"
    real.parent.mkdir()
    link = tmp_path / "site"
    build(folder, _settings(), real)
    try:
        link.symlink_to(real, target_is_directory=True)
    except OSError as exc:   # Windows, for an account without the right to make links
        pytest.skip(f"this account cannot make a link: {exc}")
    for _ in range(3):
        build(folder, _settings(), link)
    assert link.is_symlink() and (link / "index.html").is_file()

    stray = tmp_path / "elsewhere" / "site.pressless-old"
    stray.symlink_to(tmp_path / "nowhere")
    build(folder, _settings(), link)
    assert not stray.is_symlink() and not stray.exists()


# ------------------------------------------------------------ PRESS-0162 ----


def test_a_marker_inside_a_pair_stops_the_build():
    """A pair inside a pair was swallowed into the outer span and replaced
    in silence, and a stray END inside a span was not refused -- markers that
    do not pair, which §6 stops the build for (review-code L3.3)."""
    nested = ("<!-- HEADER:START -->\n<!-- FOOTER:START -->\n<!-- FOOTER:END -->\n"
              "<!-- HEADER:END -->\n")
    stray = "<!-- HEADER:START -->\n<!-- FOOTER:END -->\n<!-- HEADER:END -->\n"
    for html in (nested, stray):
        with pytest.raises(BuildStopped, match="inside its HEADER pair"):
            furniture_spans("index", html)
    assert furniture_spans("index", "<!-- HEADER:START -->\n<!-- HEADER:END -->\n")


@pytest.mark.skipif(os.name == "nt", reason="chmod cannot make a file unreadable there")
def test_a_store_file_that_cannot_be_read_is_named_as_the_stores(tmp_path):
    """The copy into content/ read Store bytes directly, so an unreadable
    template was reported as the site folder failing (review-code L3.1)."""
    folder = _store(tmp_path)
    store.write(folder, _entry("words"), draft=False)
    template = store.write_template(folder, _entry("a-template"))
    template.chmod(0)
    try:
        if os.access(template, os.R_OK):
            pytest.skip("running with rights that read any file")
        with pytest.raises(store.StoreError, match="a-template"):
            build(folder, _settings(), tmp_path / "site", photo_src=lambda name: name)
    finally:
        template.chmod(0o600)


# -------------------------------------------------------------- PRESS-0182 ---
# docs/specs/PRESS-0182-published-address.md § 4.3: an old address holds a page
# that forwards to where the entry is now.


def test_a_forward_is_built_beside_its_entry(tmp_path):
    """INV-8: the forwarding page sits at the old address under the TARGET's
    date, refreshes at once to the sibling folder, links there by the page's
    own heading, and is in no listing or sitemap line.

    Breaks when the page goes under the build's date, or the sitemap lists
    the old address."""
    folder = _store(tmp_path)
    entry = _entry("seaside", "2019-05-06 07:08:09", title="By the <sea>")
    store.write(folder, entry, draft=False)
    store.write(folder, _entry("untitled-one", "2018-01-02 03:04:05"), draft=False)
    store.write_forwards(folder, {"old-seaside": "seaside", "gone-quiet": "untitled-one"})
    into = tmp_path / "site"
    built = build(folder, _settings(), into)

    page = into / "blog/2019/05/06/old-seaside/index.html"
    text = page.read_text(encoding="utf-8")
    assert '<meta http-equiv="refresh" content="0; url=../seaside/index.html">' in text
    assert ('<link rel="canonical" '
            'href="https://example.org/blog/2019/05/06/seaside/index.html">') in text
    assert '<a href="../seaside/index.html">By the &lt;sea&gt;</a>' in text
    assert "blog/2019/05/06/old-seaside/index.html" in built.files
    untitled = (into / "blog/2018/01/02/gone-quiet/index.html").read_text(encoding="utf-8")
    assert ">2 January 2018</a>" in untitled, untitled

    assert "old-seaside" not in (into / "sitemap.xml").read_text(encoding="utf-8")
    for listing in ("blog/index.html", "blog/archive/index.html"):
        assert "old-seaside" not in (into / listing).read_text(encoding="utf-8"), listing


def test_a_forward_to_nothing_is_not_built(tmp_path):
    """INV-9: no page for a forward whose target is a draft, missing, or
    filtered.

    Breaks when a forward links to a page that was never built."""
    folder = _store(tmp_path)
    store.write(folder, _entry("a-draft"), draft=True)
    store.write(folder, _entry("hidden", tags=("dailyprompt-1",)), draft=False)
    store.write(folder, _entry("kept"), draft=False)
    store.write_forwards(folder, {"to-draft": "a-draft", "to-nothing": "missing",
                                  "to-hidden": "hidden", "to-kept": "kept"})
    into = tmp_path / "site"
    build(folder, _settings(), into)
    forwards = {p.parent.name for p in (into / "blog/2020/01/02").glob("to-*/index.html")}
    assert forwards == {"to-kept"}


def test_an_entry_wins_over_a_forward_at_its_address(tmp_path):
    """INV-9: where the old address is itself a published entry, the entry's
    own page is built there and no forward overwrites it.

    Breaks when forwards are written after entry pages without the check."""
    folder = _store(tmp_path)
    store.write(folder, _entry("a", body="The real a."), draft=False)
    store.write(folder, _entry("b"), draft=False)
    store.write_forwards(folder, {"a": "b"})
    into = tmp_path / "site"
    build(folder, _settings(), into)
    text = (into / "blog/2020/01/02/a/index.html").read_text(encoding="utf-8")
    assert "The real a." in text and "http-equiv" not in text


def test_content_carries_the_forwards(tmp_path):
    """INV-10: content/forwards/forwards.json is the Store's file byte for
    byte, and absent where the Store has none.

    Breaks when the Builder re-serialises the mapping."""
    folder = _store(tmp_path)
    store.write(folder, _entry("b"), draft=False)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    assert not (into / "content/forwards").exists()

    target = store.forwards_path_for(folder)
    target.parent.mkdir()
    target.write_bytes(b'{"a":   "b"}\n')
    build(folder, _settings(), into)
    assert (into / "content/forwards/forwards.json").read_bytes() == b'{"a":   "b"}\n'


def test_a_renamed_page_forwards(tmp_path):
    """PRESS-0195 INV-12: a page at pages/<old>.html for a forward to a page
    the build writes, sending readers to the new name; none where the old name
    is itself a page or the new one is not; no sitemap line for it; and
    content/ carries the page forwards byte for byte.

    Breaks when a forward overwrites a real page, or links to nothing."""
    page = "<html><body>\n<p>{}</p>\n</body></html>\n"
    folder = _store(tmp_path, pages={"index": page.format("Home"),
                                     "live-shows": page.format("Shows"),
                                     "about": page.format("The real about")})
    store.write_page_forwards(folder, {"gigs": "live-shows", "about": "live-shows",
                                       "old": "missing"})
    into = tmp_path / "site"
    built = build(folder, _settings(), into)

    text = (into / "pages/gigs.html").read_text(encoding="utf-8")
    assert '<meta http-equiv="refresh" content="0; url=live-shows.html">' in text
    assert ('<link rel="canonical" '
            'href="https://example.org/pages/live-shows.html">') in text
    assert '<a href="live-shows.html">Live shows</a>' in text
    assert "pages/gigs.html" in built.files
    assert "The real about" in (into / "pages/about.html").read_text(encoding="utf-8")
    assert not (into / "pages/old.html").exists()
    assert "gigs" not in (into / "sitemap.xml").read_text(encoding="utf-8")
    assert ((into / "content/forwards/pages.json").read_bytes()
            == store.page_forwards_path_for(folder).read_bytes())


# ------------------------------------------------ PRESS-0123 INV-4, INV-5 ---


def test_a_value_mark_is_worked_out_once_per_build(tmp_path):
    """PRESS-0123 INV-4: one build shows one number. The entry page, its
    description, its card and a preview of it, given one `today`, all carry
    the worked-out text and none carries the mark. `today` is chosen so the
    real date gives a different count, so a path reading the clock fails."""
    folder = _store(tmp_path)
    entry = _entry("since", title="Since",
                   body="Going for {years_since: 2000-01-01} years.")
    store.write(folder, entry, draft=False)
    today = datetime(2001, 6, 1).date()

    into = tmp_path / "site"
    build(folder, _settings(), into, today=today)
    page = _entry_page(into, entry).read_text(encoding="utf-8")
    assert page.count("Going for 1 years.") >= 2, (
        f"the body and the page description both show the number: {page}")
    assert "&copy; 2001" in page, "the footer's year is today's year"
    card = (into / "blog" / "index.html").read_text(encoding="utf-8")
    assert "Going for 1 years." in card, f"the card's excerpt shows the number: {card}"
    for path in _html_files(into):
        assert "years_since" not in path.read_text(encoding="utf-8"), path

    one = tmp_path / "one"
    relative = builder.preview(folder, _settings(), one, entry,
                               photo_src=lambda name: name, today=today)
    shown = (one / relative).read_text(encoding="utf-8")
    assert "Going for 1 years." in shown and "&copy; 2001" in shown, shown


def test_an_entry_body_is_parsed_twice_per_build(tmp_path, monkeypatch):
    """PRESS-0462: an entry's page parses its body once for its photographs
    and description, and `marks.render` once more; its cards on the journal,
    category and tag lists reuse that page's text rather than parsing again."""
    folder = _store(tmp_path)
    for slug in ("one", "two"):
        store.write(folder, _entry(slug, title=slug.title(), body=f"Words of {slug}.",
                                   categories=("music", "life"), tags=("sea", "road")),
                    draft=False)
    store.write(folder, _entry("untitled", body="No title here.", categories=("music",),
                               tags=("sea",)), draft=False)
    parsed: list[str] = []
    real = marks.parse

    def counted(body):
        parsed.append(body)
        return real(body)

    monkeypatch.setattr(marks, "parse", counted)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    assert sorted(parsed) == sorted(2 * ["Words of one.", "Words of two.", "No title here."])
    card = (into / "blog" / "tag" / "sea" / "index.html").read_text(encoding="utf-8")
    assert "Words of one." in card and "No title here." in card, card


def test_a_value_mark_outside_an_entry_is_left_alone(tmp_path):
    """PRESS-0123 INV-5: a value mark in a fixed page or a furniture file
    stays as written."""
    folder = _store(tmp_path, pages={"index": "<p>{years_since: 2000-01-01}</p>\n"})
    store.write_html(folder, store.FURNITURE_FOLDER, "footer",
                     "<footer>{years_since: 2000-02-02}</footer>\n")
    entry = _entry("plain")
    store.write(folder, entry, draft=False)
    into = tmp_path / "site"
    build(folder, _settings(), into, today=datetime(2001, 6, 1).date())
    index = (into / "index.html").read_text(encoding="utf-8")
    assert "{years_since: 2000-01-01}" in index, index
    page = _entry_page(into, entry).read_text(encoding="utf-8")
    assert "{years_since: 2000-02-02}" in page, page


# PRESS-0214 INV-3, INV-4 (docs/specs/PRESS-0214-journal-switch.md § 4.2).


def _built(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()}


def test_a_site_with_its_journal_off_has_no_blog(tmp_path):
    """INV-3: off writes nothing under blog/ and no blog/ address in the
    sitemap; on builds as a Store with no options file does.

    Breaks when listings or archive still run, or the on case reads the
    file differently from its absence."""
    folder = _store(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    build(folder, _settings(), tmp_path / "absent", today=REPRODUCIBLE_TODAY)
    store.write_journal(folder, True)
    build(folder, _settings(), tmp_path / "on", today=REPRODUCIBLE_TODAY)
    store.write_journal(folder, False)
    build(folder, _settings(), tmp_path / "off", today=REPRODUCIBLE_TODAY)

    assert (tmp_path / "absent" / "blog" / "index.html").is_file()
    on = _built(tmp_path / "on")
    del on["content/options/options.json"]
    assert on == _built(tmp_path / "absent")
    assert not (tmp_path / "off" / "blog").exists()
    assert "/blog/" not in (tmp_path / "off" / "sitemap.xml").read_text(encoding="utf-8")
    assert (tmp_path / "off" / "index.html").is_file()


def test_off_keeps_entries_in_content(tmp_path):
    """INV-4. Breaks when entries are dropped from content/ while off."""
    folder = _store(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_journal(folder, False)
    into = tmp_path / "site"
    build(folder, _settings(), into, today=REPRODUCIBLE_TODAY)
    assert (into / "content" / "published" / "seaside.txt").is_file()
    assert (into / "content" / "options" / "options.json").is_file()


# PRESS-0126 INV-13 (docs/specs/PRESS-0126-starter-site.md § 4.6).


def test_the_style_code_replaces_the_assets_links(tmp_path):
    """INV-13. Breaks when look/style.css is written or linked for a Store
    without style code, or the assets links stay beside it."""
    folder = _store(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    build(folder, _settings(), tmp_path / "plain", today=REPRODUCIBLE_TODAY)
    store.write_style_code(folder, "body { color: black; }\n")
    build(folder, _settings(), tmp_path / "styled", today=REPRODUCIBLE_TODAY)

    def entry_page(root: Path) -> str:
        return next(root.glob("blog/*/*/*/seaside/index.html")).read_text(encoding="utf-8")

    plain, styled = entry_page(tmp_path / "plain"), entry_page(tmp_path / "styled")
    assert "assets/site.css" in plain and "look/style.css" not in plain
    assert not (tmp_path / "plain" / "look").exists()
    assert "look/style.css" in styled
    assert "assets/site.css" not in styled and "assets/blog.css" not in styled
    assert ((tmp_path / "styled" / "look" / "style.css").read_text(encoding="utf-8")
            == "body { color: black; }\n")


# PRESS-0276 INV-1, INV-2, INV-3 (docs/specs/PRESS-0276-imported-site-look.md
# §§ 4.1, 4.2). The addresses are written out rather than taken from builder.

OWN_HOME = ("<html><head>\n"
            "<link href='assets/site.css' rel=stylesheet>\n"
            '  <link rel="stylesheet" href="assets/blog.css">\n'
            '<link rel="stylesheet" href="assets/home.css">\n'
            '<link rel="stylesheet" href="assets/site.css?v=0123abcd">\n'
            "</head><body><p>home</p></body></html>\n")
OWN_ABOUT = ("<html><head>\n"
             '<link rel="stylesheet" href="../assets/site.css">\n'
             "</head><body><p>about</p></body></html>\n")
LATER = ("<html><head>\n"
         '<link rel="stylesheet" href="../look/style.css">\n'
         "</head><body><p>later</p></body></html>\n")


def _own_site(tmp_path: Path) -> Path:
    return _store(tmp_path, pages={"index": OWN_HOME, "about": OWN_ABOUT, "later": LATER})


def _stored(folder: Path) -> dict[str, str]:
    return {name: store.read_html(store.html_path_for(folder, store.PAGES_FOLDER, name))
            for name in ("index", "about", "later")}


def test_a_site_with_no_look_files_builds_its_pages_as_written(tmp_path):
    """INV-1. Breaks when the rewrite runs on a page whose links already
    match, or a page linking only one of the pair is given the other."""
    folder = _store(tmp_path, pages={"index": OWN_HOME, "about": OWN_ABOUT})
    into = tmp_path / "site"
    build(folder, _settings(), into, today=REPRODUCIBLE_TODAY)
    assert (into / "index.html").read_bytes().decode("utf-8") == OWN_HOME
    assert (into / "pages" / "about.html").read_bytes().decode("utf-8") == OWN_ABOUT
    assert not (into / "look").exists()


def test_a_fixed_pages_stylesheet_links_follow_the_sites_look(tmp_path):
    """INV-2. Breaks when the depth prefix is wrong, a later site-sheet link
    survives, another link is touched, or the rewrite writes to the Store."""
    folder = _own_site(tmp_path)
    before = _stored(folder)
    store.write_style_code(folder, "body { color: black; }\n")
    styled = tmp_path / "styled"
    build(folder, _settings(), styled, today=REPRODUCIBLE_TODAY)
    home = (styled / "index.html").read_text(encoding="utf-8")
    assert home == ("<html><head>\n"
                    '<link rel="stylesheet" href="look/style.css">\n'
                    '<link rel="stylesheet" href="assets/home.css">\n'
                    '<link rel="stylesheet" href="assets/site.css?v=0123abcd">\n'
                    "</head><body><p>home</p></body></html>\n")
    about = (styled / "pages" / "about.html").read_text(encoding="utf-8")
    assert '<link rel="stylesheet" href="../look/style.css">\n' in about
    assert "assets/" not in about
    later = (styled / "pages" / "later.html").read_text(encoding="utf-8")
    assert '<link rel="stylesheet" href="../look/style.css">\n' in later

    store.style_code_path(folder).unlink()
    plain = tmp_path / "plain"
    build(folder, _settings(), plain, today=REPRODUCIBLE_TODAY)
    later = (plain / "pages" / "later.html").read_text(encoding="utf-8")
    assert ('<link rel="stylesheet" href="../assets/site.css">\n'
            '<link rel="stylesheet" href="../assets/blog.css">\n') in later
    assert "look/" not in later
    assert _stored(folder) == before


def test_css_on_top_follows_the_sites_own_stylesheets(tmp_path):
    """INV-3. Breaks when stylesheets ignores extra.css, the build forgets to
    write it, or white space alone is linked."""
    folder = _own_site(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_look_file(folder, store.EXTRA_CSS_NAME, "h1 { color: red; }\n")
    into = tmp_path / "site"
    build(folder, _settings(), into, today=REPRODUCIBLE_TODAY)
    assert (into / "look" / "extra.css").read_text(encoding="utf-8") == "h1 { color: red; }\n"
    assert not (into / "look" / "style.css").exists()
    about = (into / "pages" / "about.html").read_text(encoding="utf-8")
    assert ('<link rel="stylesheet" href="../assets/site.css">\n'
            '<link rel="stylesheet" href="../look/extra.css">\n') in about
    entry = next(into.glob("blog/*/*/*/seaside/index.html")).read_text(encoding="utf-8")
    assert entry.index("assets/blog.css") < entry.index("look/extra.css")

    store.write_look_file(folder, store.EXTRA_CSS_NAME, "\n")
    blank = tmp_path / "blank"
    build(folder, _settings(), blank, today=REPRODUCIBLE_TODAY)
    assert not (blank / "look").exists()
    assert (blank / "pages" / "about.html").read_bytes().decode("utf-8") == OWN_ABOUT


def test_own_stylesheets_are_found_in_published_and_waiting_pages(tmp_path):
    """§ 4.1. Breaks when a page linking the assets pair is not seen."""
    folder = _store(tmp_path, pages={"index": "<p>home</p>\n"})
    assert not builder.own_stylesheets(folder)
    store.write_html(folder, store.PAGES_FOLDER, "about", OWN_ABOUT, waiting=True)
    assert builder.own_stylesheets(folder)


# PRESS-0199 INV-2, INV-3, INV-4 (docs/specs/PRESS-0199-counting-code.md § 4.2).

TAG = "googletagmanager.com/gtag/js"
HAND_TAG = '<script async src="https://www.googletagmanager.com/gtag/js?id=G-OLD1"></script>'


def _pages_outside_content(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8")
            for p in root.rglob("*.html") if p.relative_to(root).parts[0] != "content"}


def test_every_built_page_carries_the_counting_code(tmp_path):
    """INV-2. Breaks when an entry page, a listing or a fixed page lacks it, a
    forward or a content/ copy carries it, or a page whose header holds a tag
    gets a second."""
    folder = _store(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_forwards(folder, {"old-seaside": "seaside"})
    build(folder, _settings(measurement_id="G-ABC123"), tmp_path / "on")
    build(folder, _settings(), tmp_path / "off")
    forward = "blog/2020/01/02/old-seaside/index.html"

    on = _pages_outside_content(tmp_path / "on")
    assert forward in on and TAG not in on[forward]
    for name, text in on.items():
        if name != forward:
            assert text.count(TAG) == 1, name
            assert "?id=G-ABC123" in text, name
    content = [p for p in (tmp_path / "on" / "content").rglob("*") if p.is_file()]
    assert content and all(TAG.encode() not in p.read_bytes() for p in content)
    assert all(TAG not in text for text in _pages_outside_content(tmp_path / "off").values())

    store.write_html(folder, store.FURNITURE_FOLDER, "header", HAND_TAG + "\n" + HEADER)
    build(folder, _settings(measurement_id="G-ABC123"), tmp_path / "tagged")
    for name, text in _pages_outside_content(tmp_path / "tagged").items():
        if name != forward:
            assert text.count(TAG) == 1, name


def test_the_counting_code_finds_its_place(tmp_path):
    """INV-3. Breaks when the match is case-sensitive, or a hand-written tag
    is doubled."""
    pages = {
        "index": "<HTML><HEAD><title>x</title></HEAD><body>\n"
                 "<!-- HEADER:START -->\n<!-- HEADER:END -->\n</body></HTML>\n",
        "nohead": '<body class="x">\n<!-- HEADER:START -->\n<!-- HEADER:END -->\n'
                  "<p>Hi</p></body>\n",
        "tagged": f"<html><head>{HAND_TAG}</head><body>\n"
                  "<!-- HEADER:START -->\n<!-- HEADER:END -->\n</body></html>\n",
    }
    folder = _store(tmp_path, pages=pages)
    into = tmp_path / "site"
    build(folder, _settings(measurement_id="G-ABC123"), into)
    code = builder.counting_code("G-ABC123")
    assert code + "</HEAD>" in (into / "index.html").read_text(encoding="utf-8")
    assert '<body class="x">' + code in (into / "pages" / "nohead.html").read_text(
        encoding="utf-8")
    tagged = (into / "pages" / "tagged.html").read_text(encoding="utf-8")
    assert tagged.count(TAG) == 1 and "G-ABC123" not in tagged
    assert 'class="site"' in tagged


def test_a_preview_is_never_counted(tmp_path):
    """INV-4. Breaks when the preview build takes the publishing branch."""
    folder = _store(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    counted = _settings(measurement_id="G-ABC123")
    builder.preview(folder, counted, tmp_path / "one", _entry("seaside"),
                    photo_src=lambda name: name)
    index = store.read_html(store.html_path_for(folder, store.PAGES_FOLDER, "index"))
    builder.preview_html(folder, counted, tmp_path / "two",
                         builder.Html(store.PAGES_FOLDER, "index", index), show="index",
                         photo_src=lambda name: name)
    for root in (tmp_path / "one", tmp_path / "two"):
        assert all(TAG.encode() not in p.read_bytes() for p in root.rglob("*") if p.is_file())


# PRESS-0213 INV-5, INV-6 (docs/specs/PRESS-0213-site-identity.md § 4.4).


def test_the_identity_names_every_page(tmp_path):
    """INV-5: the title carries the Store's name, escaped, and the header's
    placeholders are filled, escaped, on an entry page and a fixed page.

    Breaks when the title reads Settings, or a placeholder is left or filled
    unescaped."""
    folder = _store(tmp_path)
    entry = _entry("deep", title="Deep")
    store.write(folder, entry, draft=False)
    build(folder, _settings(), tmp_path / "nameless", today=REPRODUCIBLE_TODAY)
    assert "<title>Deep</title>" in _entry_page(tmp_path / "nameless", entry).read_text(
        encoding="utf-8")

    store.write_html(folder, store.FURNITURE_FOLDER, "header",
                     HEADER.replace("{{NAVIGATION}}",
                                    "{{NAVIGATION}}<b>{{SITE_NAME}}</b><i>{{SITE_DESCRIPTION}}</i>"))
    store.write_identity(folder, store.Identity("A & B", 'Poems "here"'))
    into = tmp_path / "named"
    build(folder, _settings(), into, today=REPRODUCIBLE_TODAY)
    for page in (_entry_page(into, entry), into / "index.html"):
        text = page.read_text(encoding="utf-8")
        assert "<b>A &amp; B</b><i>Poems &quot;here&quot;</i>" in text, page
        assert "{{SITE_" not in text, page
    assert "<title>Deep — A &amp; B</title>" in _entry_page(into, entry).read_text(
        encoding="utf-8")


def test_content_carries_the_identity(tmp_path):
    """INV-6. Breaks when the identity file is left out of content/."""
    folder = _store(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    build(folder, _settings(), tmp_path / "without", today=REPRODUCIBLE_TODAY)
    assert not (tmp_path / "without" / "content" / "identity").exists()
    store.write_identity(folder, store.Identity("A"))
    build(folder, _settings(), tmp_path / "with", today=REPRODUCIBLE_TODAY)
    assert (tmp_path / "with" / "content" / "identity" / "identity.json").read_bytes() == \
        store.identity_path_for(folder).read_bytes()


def test_content_carries_the_look(tmp_path):
    """PRESS-0196 INV-11 (docs/specs/PRESS-0196-site-look.md § 4.7). Breaks
    when content/ leaves out one of the look's files."""
    folder = _store(tmp_path)
    store.write(folder, _entry("seaside"), draft=False)
    starter_look.save(folder, starter_look.defaults("meadow"), "h1 { color: red; }")
    build(folder, _settings(), tmp_path / "site", today=REPRODUCIBLE_TODAY)
    for name in (store.LOOK_CHOICES_NAME, store.EXTRA_CSS_NAME, store.STYLE_CODE_NAME):
        assert (tmp_path / "site" / "content" / store.LOOK_FOLDER / name).read_bytes() == \
            store.look_path_for(folder, name).read_bytes(), name


# PRESS-0215 INV-7 (docs/specs/PRESS-0215-blocks.md § 4.7).


def test_marks_never_reach_the_site(tmp_path):
    """INV-7: no section mark reaches a built page or a preview, and a page
    holding none is built as before. `content/` is the Store's own bytes,
    marks included. Breaks when `fixed_page` skips `unmarked` on one path."""
    folder = tmp_path / "data"
    folder.mkdir()
    starter.fill(folder, "A Site")
    adopted = ("<html><body>\n<!-- HEADER:START -->\n<!-- HEADER:END -->\n<main>\n"
               "  <p>Kept</p>\n  <aside>code</aside>\n</main>\n</body></html>\n")
    adopted = blocks.adopt(adopted, builder.furniture_spans("adopted", adopted))
    store.write_html(folder, store.PAGES_FOLDER, "adopted", adopted)
    plain = "<html><body><main><p>No area {{UP}}</p></main></body></html>\n"
    store.write_html(folder, store.PAGES_FOLDER, "plain", plain)
    assert "pressless:" in adopted

    into = tmp_path / "site"
    build(folder, _settings(), into)
    pages = [path for path in into.rglob("*")
             if path.is_file() and "content" not in path.relative_to(into).parts]
    assert {"index.html", "pages/about.html", "pages/adopted.html"} <= {
        path.relative_to(into).as_posix() for path in pages}
    for path in pages:
        assert b"pressless:" not in path.read_bytes(), path
    assert "<main>\n  <p>Kept</p>\n  <aside>code</aside>\n</main>" in (
        into / "pages/adopted.html").read_text(encoding="utf-8")
    assert (into / "pages/plain.html").read_bytes().decode("utf-8") == plain

    for show in ("index", "about", "adopted"):
        preview = tmp_path / f"preview-{show}"
        change = builder.Html(store.PAGES_FOLDER, show, store.read_html(
            store.html_path_for(folder, store.PAGES_FOLDER, show)))
        relative = builder.preview_html(folder, _settings(), preview, change, show=show,
                                        photo_src=lambda name: name)
        assert "pressless:" not in (preview / relative).read_text(encoding="utf-8"), show


# PRESS-0260 INV-6 and INV-7 (docs/specs/PRESS-0260-visual-editor.md § 5).

SECTIONED = ("<html><body>\n<!-- HEADER:START -->\n<!-- HEADER:END -->\n<main>"
             "<!-- pressless:page -->\n"
             "<!-- pressless:text --><p>Kept</p><!-- /pressless:text -->\n"
             "<!-- /pressless:page --></main>\n</body></html>\n")


def test_only_the_visual_preview_keeps_marks(tmp_path):
    """INV-6. Breaks when `marks=True` reaches `fixed_page` on a site build."""
    folder = _store(tmp_path, pages={"index": SECTIONED})
    change = builder.Html(store.PAGES_FOLDER, "index", SECTIONED)
    shown = {}
    for marked in (True, False):
        into = tmp_path / f"preview-{marked}"
        relative = builder.preview_html(folder, _settings(), into, change, show="index",
                                        photo_src=lambda name: name, marks=marked)
        shown[marked] = (into / relative).read_text(encoding="utf-8")
    for mark in ("<!-- pressless:page -->", "<!-- pressless:text -->",
                 "<!-- /pressless:text -->", "<!-- /pressless:page -->"):
        assert mark in shown[True], mark
    assert "pressless:" not in shown[False]
    into = tmp_path / "site"
    build(folder, _settings(), into)
    assert "pressless:" not in (into / "index.html").read_text(encoding="utf-8")


def test_a_page_picture_is_published(tmp_path):
    """INV-7, first half. Breaks when only entries' photographs are copied."""
    picture = ('<!-- pressless:picture --><img src="../photographs/my%20boat.jpg" '
               'alt="A boat"><!-- /pressless:picture -->')
    typed = ('<!-- pressless:picture --><img src="https://example.org/far.jpg" '
             'alt="Far"><!-- /pressless:picture -->')
    page = SECTIONED.replace("<!-- pressless:text -->", picture + typed
                             + "<!-- pressless:text -->")
    folder = _store(tmp_path, pages={"index": SECTIONED, "about": page})
    _photograph(folder, "my boat.jpg", _image("JPEG"))
    _photograph(folder, "unused.jpg", _image("JPEG"))
    into = tmp_path / "site"
    build(folder, _settings(), into)
    held = [name for name in _files(into) if name.startswith("photographs/")]
    assert held == ["photographs/my boat.jpg"], held


# ------------------------------------------------------------- PRESS-0216 ---
# docs/specs/PRESS-0216-furniture-visual.md § 5: the furniture's sections.

MARKED_HEADER = ('<header class="site"><!-- pressless:page -->\n'
                 "<!-- pressless:button --><p class=\"pressless-button\"><a href=\"{{UP}}"
                 'index.html">Home</a></p><!-- /pressless:button -->\n'
                 "<!-- /pressless:page --></header>\n")
MARKED_FOOTER = ("<footer><!-- pressless:page -->\n<!-- pressless:heading --><h2>Bye</h2>"
                 "<!-- /pressless:heading -->\n<!-- /pressless:page --></footer>\n")
BOTH_ENDS = SECTIONED.replace("</main>\n", "</main>\n<!-- FOOTER:START -->\n"
                              "<!-- FOOTER:END -->\n")


def _marked_store(tmp_path: Path) -> Path:
    folder = _store(tmp_path, pages={"index": BOTH_ENDS})
    store.write_html(folder, store.FURNITURE_FOLDER, "header", MARKED_HEADER)
    store.write_html(folder, store.FURNITURE_FOLDER, "footer", MARKED_FOOTER)
    return folder


def test_furniture_marks_are_never_published(tmp_path):
    """INV-3. Breaks when the header's or footer's text reaches a served page
    without blocks.unmarked."""
    folder = _marked_store(tmp_path)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    # content/ is the Store's own files, marks and all, for undo to fetch back.
    written = [name for name in _files(into) if not name.startswith("content/")
               and "pressless:" in (into / name).read_text(encoding="utf-8", errors="replace")]
    assert written == [], written
    assert "Bye</h2>" in (into / "index.html").read_text(encoding="utf-8")


def test_a_furniture_preview_keeps_its_own_marks_alone(tmp_path):
    """INV-4. Breaks when the shown page or the other furniture file keeps its
    marks in a furniture file's visual preview."""
    folder = _marked_store(tmp_path)
    change = builder.Html(store.FURNITURE_FOLDER, "header", MARKED_HEADER)
    into = tmp_path / "preview"
    relative = builder.preview_html(folder, _settings(), into, change, show="index",
                                    photo_src=lambda name: name, marks=True)
    shown = (into / relative).read_text(encoding="utf-8")
    assert "<!-- pressless:button -->" in shown
    assert "pressless:text" not in shown, "the shown page kept its marks"
    assert "pressless:heading" not in shown, "the footer kept its marks"


def test_a_furniture_picture_is_published(tmp_path):
    """INV-8. Breaks when only a page's own picture sections are read for the
    photographs a build copies."""
    picture = ('<!-- pressless:picture --><img src="{{UP}}photographs/my%20boat.jpg" '
               'alt="A boat"><!-- /pressless:picture -->\n')
    folder = _marked_store(tmp_path)
    store.write_html(folder, store.FURNITURE_FOLDER, "header",
                     MARKED_HEADER.replace("<!-- /pressless:page -->", picture
                                           + "<!-- /pressless:page -->"))
    _photograph(folder, "my boat.jpg", _image("JPEG"))
    into = tmp_path / "site"
    build(folder, _settings(), into)
    held = [name for name in _files(into) if name.startswith("photographs/")]
    assert held == ["photographs/my boat.jpg"], held


# ------------------------------------------- PRESS-0217: the pieces ---
#
# docs/specs/PRESS-0217-interactive-pieces.md § 5. A piece is written here as
# its frozen form, which tests/test_blocks.py holds to `section_html`.

PIECE_FORMS = Path(__file__).parent / "features" / "blocks" / "forms"
PIECES_TAG = re.compile(r'<script src="(?:\.\./)*look/pieces\.js" defer></script>')


def _sectioned(*forms: str) -> str:
    sections = "".join((PIECE_FORMS / f"{form}-1.html").read_text(encoding="utf-8")
                       for form in forms)
    return SECTIONED.replace("<!-- /pressless:page -->", sections + "<!-- /pressless:page -->")


def test_a_page_with_no_piece_is_unchanged(tmp_path):
    """INV-3. Breaks when pieces.js is linked on every page rather than only
    where a piece is present."""
    plain = {"index": SECTIONED, "about": _sectioned("text", "script")}
    alone = tmp_path / "alone"
    build(_store(tmp_path / "a", pages=plain), _settings(), alone)
    beside = tmp_path / "beside"
    build(_store(tmp_path / "b", pages={**plain, "shows": _sectioned("slideshow")}),
          _settings(), beside)
    for name in ("index.html", "pages/about.html"):
        assert (alone / name).read_bytes() == (beside / name).read_bytes(), name
        assert "pieces.js" not in (beside / name).read_text(encoding="utf-8"), name
    assert not (alone / "look" / "pieces.js").exists()
    shows = (beside / "pages" / "shows.html").read_text(encoding="utf-8")
    assert PIECES_TAG.search(shows) and '"../look/pieces.js"' in shows, shows
    # No head in this page, so the tag follows its body's start tag.
    assert shows.index("<body>") < shows.index("pieces.js") < shows.index("<main>"), shows
    assert (beside / "look" / "pieces.js").read_text(encoding="utf-8").strip()


def test_a_piece_in_the_footer_reaches_every_page(tmp_path):
    """§ 4.3: the furniture is part of every page, so a piece in the footer
    links pieces.js from each, the journal's pages too."""
    folder = _store(tmp_path, pages={"index": BOTH_ENDS})
    store.write_html(folder, store.FURNITURE_FOLDER, "footer", MARKED_FOOTER.replace(
        "<!-- /pressless:page -->", (PIECE_FORMS / "top-1.html").read_text(encoding="utf-8")
        + "<!-- /pressless:page -->"))
    store.write(folder, _entry("seaside"), draft=False)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    for name in ("index.html", "blog/index.html"):
        assert PIECES_TAG.search((into / name).read_text(encoding="utf-8")), name


def test_a_preview_never_carries_pieces_js(tmp_path):
    """INV-2's Builder half: a preview is never given pieces.js, so a preview
    page opened outside its frame runs no piece in the Face's origin."""
    folder = _store(tmp_path, pages={"index": _sectioned("slideshow", "top")})
    change = builder.Html(store.PAGES_FOLDER, "index", _sectioned("slideshow", "top"))
    into = tmp_path / "preview"
    for marked in (False, True):
        relative = builder.preview_html(folder, _settings(), into, change, show="index",
                                        photo_src=lambda name: name, marks=marked)
        assert "pieces.js" not in (into / relative).read_text(encoding="utf-8"), marked
        assert not (into / "look" / "pieces.js").exists(), marked


def test_a_user_script_is_published_verbatim(tmp_path):
    """INV-5. Breaks when the Builder escapes, rewrites or drops the user's code."""
    code = "if (a < b && c > \"d\") { x = '&amp;'; }\n  // é, and a tab:\t."
    try:
        piece = blocks.section_html(blocks.Section("script", {"code": code}))
    except blocks.SectionRefused:
        piece = ""
    page = SECTIONED.replace("<!-- /pressless:page -->", piece + "<!-- /pressless:page -->")
    into = tmp_path / "site"
    build(_store(tmp_path, pages={"index": page}), _settings(), into)
    published = (into / "index.html").read_text(encoding="utf-8")
    assert f"<script>{code}</script>" in published, published
    assert "pieces.js" not in published, "a script piece is not a ready-made piece"


def test_a_page_style_is_published_verbatim(tmp_path):
    """PRESS-0273: a style piece's CSS reaches the published page as written,
    and it is not a ready-made piece, so it links no pieces.js."""
    code = "main > p { color: red; }\n.a::before { content: \"<&amp;>\"; }"
    try:
        piece = blocks.section_html(blocks.Section("style", {"code": code}))
    except blocks.SectionRefused:
        piece = ""
    page = SECTIONED.replace("<!-- /pressless:page -->", piece + "<!-- /pressless:page -->")
    into = tmp_path / "site"
    build(_store(tmp_path, pages={"index": page}), _settings(), into)
    published = (into / "index.html").read_text(encoding="utf-8")
    assert f"<style>{code}</style>" in published, published
    assert "pieces.js" not in published, "a style piece is not a ready-made piece"


# ------------------------------------------------------- PRESS-0197 INV-6 ---


def _kept_file(folder: Path, name: str, data: bytes) -> None:
    target = store.file_path_for(folder, name)
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(data)


def test_named_files_are_published_byte_for_byte(tmp_path):
    """PRESS-0197 INV-6. Breaks when an unnamed file is published, a named
    one is altered, or a changed one is published.

    The page's download links into photographs/, which is not a picture
    section, so that photograph is not published. The header's download
    names a file by href, from the furniture."""
    music = ('<!-- pressless:music --><audio controls preload="metadata" '
             'src="../files/a.mp3"></audio><!-- /pressless:music -->')
    download = ('<!-- pressless:download --><p class="pressless-download">'
                '<a href="../photographs/p.jpg" download>A</a></p>'
                '<!-- /pressless:download -->')
    page = SECTIONED.replace("<!-- /pressless:page -->",
                             music + download + "<!-- /pressless:page -->")
    folder = _store(tmp_path, pages={"index": SECTIONED, "about": page})
    # The header names one too, by a download's href.
    store.write_html(folder, store.FURNITURE_FOLDER, "header", (
        '<header class="site"><!-- pressless:page -->\n<!-- pressless:download -->'
        '<p class="pressless-download"><a href="{{UP}}files/b.pdf" download>B</a></p>'
        "<!-- /pressless:download -->\n<!-- /pressless:page --></header>\n"))
    _kept_file(folder, "b.pdf", b"%PDF- made up")
    song = b"ID3 a made-up song"
    _kept_file(folder, "a.mp3", song)
    _kept_file(folder, "unused.pdf", b"%PDF- made up")
    _photograph(folder, "p.jpg", _image("JPEG"))
    into = tmp_path / "site"
    build(folder, _settings(), into)
    published = [name for name in _files(into)
                 if name.split("/")[0] in ("files", "photographs")]
    # PRESS-0210 § 4.13 reversed PRESS-0197 § 4.6's picture-only rule: a download
    # naming a held photograph publishes it, where its link used to reach nothing.
    assert published == ["files/a.mp3", "files/b.pdf", "photographs/p.jpg"], published
    assert (into / "files" / "a.mp3").read_bytes() == song

    _kept_file(folder, "a.mp3", b"%PDF- no longer music")
    with pytest.raises(BuildStopped, match="a.mp3"):
        build(folder, _settings(), into)
    assert (into / "files" / "a.mp3").read_bytes() == song, "a failed build changed the site"


# PRESS-0227 INV-3 to INV-7 (docs/specs/PRESS-0227-site-icon-and-picture.md § 4.3).

_ICON_LINKS = re.compile(r'<link rel="(?:icon|apple-touch-icon)"[^>]*href="([^"]*)"')


def _pictured(tmp_path: Path, *, icon: str = "", picture: str = "", pages=None) -> Path:
    """A Store with one published entry, so the journal's pages are built,
    and an identity choosing `icon` and `picture`."""
    folder = _store(tmp_path, pages=pages)
    store.write(folder, _entry("seaside"), draft=False)
    store.write_identity(folder, store.Identity("A", icon=icon, picture=picture))
    return folder


def test_the_icon_is_square_and_on_every_page(tmp_path):
    """INV-3. Breaks when the icon is not square, a page lacks the link, or
    `up` is wrong."""
    folder = _pictured(tmp_path, icon="wide.jpg")
    _photograph(folder, "wide.jpg", _image("JPEG", (300, 200)))
    into = tmp_path / "site"
    built = build(folder, _settings(), into)
    assert "site-icon.png" in built.files
    with Image.open(into / "site-icon.png") as icon:
        assert (icon.format, icon.size) == ("PNG", (180, 180))
    archive = (into / "blog/archive/index.html").read_text(encoding="utf-8")
    assert _ICON_LINKS.findall(archive) == ["../../site-icon.png"] * 2
    assert 'rel="apple-touch-icon"' in archive
    home = (into / "index.html").read_text(encoding="utf-8")
    assert _ICON_LINKS.findall(home) == ["site-icon.png"] * 2
    for page in _html_files(into):
        assert 'rel="icon"' in page.read_text(encoding="utf-8"), page

    # A CMYK JPEG has a mode PNG cannot hold.
    out = io.BytesIO()
    Image.new("CMYK", (300, 200), (0, 200, 200, 0)).save(out, "JPEG")
    _photograph(folder, "wide.jpg", out.getvalue())
    build(folder, _settings(), into)
    with Image.open(into / "site-icon.png") as icon:
        assert icon.size == (180, 180)


def test_the_sharing_picture_is_absolute_on_every_page(tmp_path):
    """INV-4. Breaks when the address is relative, doubled at the `/`, or a
    page lacks the tag."""
    folder = _pictured(tmp_path, picture="share.jpg",
                       pages={"index": "<p>home</p>\n", "about": "<p>a</p>\n"})
    _photograph(folder, "share.jpg", _image("JPEG"))
    store.write_forwards(folder, {"old-seaside": "seaside"})
    store.write_page_forwards(folder, {"old-about": "about"})
    into = tmp_path / "site"
    built = build(folder, _settings(site_address="https://example.org/"), into)
    assert "photographs/share.jpg" in built.files
    tag = '<meta property="og:image" content="https://example.org/photographs/share.jpg">'
    forwards = 0
    for page in _html_files(into):
        text = page.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in text:
            forwards += 1
            assert "og:image" not in text and "rel=\"icon\"" not in text, page
            continue
        assert text.count(tag) == 1, page
        assert '<meta name="twitter:card" content="summary_large_image">' in text, page
    assert forwards == 2


def test_a_page_keeps_its_own_icon_and_picture(tmp_path):
    """INV-5. Breaks when a second icon link or og:image is inserted, or the
    match is case-sensitive."""
    own = ('<html><head><LINK REL="shortcut icon" href="x.ico">\n'
           '<meta property="og:image" content="https://example.org/x.jpg">\n'
           "</head><body><p>Home</p></body></html>\n")
    folder = _pictured(tmp_path, icon="i.png", picture="share.jpg", pages={"index": own})
    _photograph(folder, "i.png", _image("PNG"))
    _photograph(folder, "share.jpg", _image("JPEG"))
    into = tmp_path / "site"
    build(folder, _settings(), into)
    home = (into / "index.html").read_text(encoding="utf-8")
    assert '<LINK REL="shortcut icon" href="x.ico">' in home
    assert "site-icon.png" not in home and "apple-touch-icon" not in home
    assert home.count("og:image") == 1 and "twitter:card" not in home
    entry = _entry_page(into, _entry("seaside")).read_text(encoding="utf-8")
    assert "site-icon.png" in entry and "og:image" in entry, "the other pages lost theirs"


def test_no_pictures_change_nothing(tmp_path):
    """INV-6. Breaks when any line is inserted with nothing chosen, or a
    preview carries one."""
    folder = tmp_path / "data"
    folder.mkdir()
    starter.fill(folder, "A Journal")
    into = tmp_path / "site"
    built = build(folder, _settings(), into)
    assert "site-icon.png" not in built.files
    for page in _html_files(into):
        text = page.read_text(encoding="utf-8")
        for line in ('rel="icon"', "og:image", "twitter:card"):
            assert line not in text, (page, line)

    shell = builder._Build(folder, _settings(), tmp_path / "unused", None, None,
                           REPRODUCIBLE_TODAY)
    shell.read_html()
    page = "<html><head><title>T</title></head><body></body></html>"
    assert shell.identified(page, 1) == page

    store.write_identity(folder, store.Identity("A Journal", icon="i.png", picture="i.png"))
    _photograph(folder, "i.png", _image("PNG"))
    preview = tmp_path / "preview"
    built = build(folder, _settings(), preview, photo_src=lambda name: name)
    assert "site-icon.png" not in built.files
    for page in _html_files(preview):
        text = page.read_text(encoding="utf-8")
        for line in ('rel="icon"', "og:image", "twitter:card"):
            assert line not in text, (page, line)


def test_a_missing_icon_stops_the_build(tmp_path):
    """INV-7. Breaks when the build goes on without the icon."""
    folder = _pictured(tmp_path, icon="gone.png")
    with pytest.raises(BuildStopped,
                       match="the photograph gone.png is not in the photographs folder"):
        build(folder, _settings(), tmp_path / "site")
    assert not (tmp_path / "site").exists()


# -- PRESS-0210: old addresses, what a build publishes, and more kept kinds --


def _plain_pages(*names: str) -> dict[str, str]:
    return {name: f"<html><body>\n<p>{name}</p>\n</body></html>\n" for name in names}


def test_an_old_address_forwards_to_its_page(tmp_path):
    """PRESS-0210 INV-4: a forward at each old path, its refresh relative to
    its own depth, and a second build into the same folder succeeds.

    Breaks when the link assumes depth 1, as page_forwards' does, or the
    Builder refuses its own forward as a file it did not make."""
    folder = _store(tmp_path, pages=_plain_pages("index", "about", "team"))
    store.write_address_forwards(folder, {"about.html": "about", "team/index.html": "team",
                                          "default.htm": "index"})
    into = tmp_path / "site"
    built = build(folder, _settings(), into)

    def refresh(path: str) -> str:
        return re.search(r'content="0; url=([^"]+)"',
                         (into / path).read_text(encoding="utf-8")).group(1)

    assert refresh("about.html") == "pages/about.html"
    assert refresh("team/index.html") == "../pages/team.html"
    assert refresh("default.htm") == "index.html"
    assert "about.html" in built.files
    assert "about.html" not in (into / "sitemap.xml").read_text(encoding="utf-8").replace(
        "pages/about.html", "")

    build(folder, _settings(), into)
    assert (into / "team/index.html").is_file()


def test_an_old_address_follows_the_page(tmp_path):
    """PRESS-0210 INV-5: a renamed target forwards to its new name, a removed
    one writes nothing, and a page whose own file is the key keeps it.

    Breaks when a forward links to nothing or overwrites a page."""
    folder = _store(tmp_path, pages=_plain_pages("index", "about-us"))
    store.write_page_forwards(folder, {"about": "about-us"})
    store.write_address_forwards(folder, {"about.html": "about", "gone.html": "gone",
                                          "pages/about-us.html": "index"})
    into = tmp_path / "site"
    build(folder, _settings(), into)

    assert "url=pages/about-us.html" in (into / "about.html").read_text(encoding="utf-8")
    assert not (into / "gone.html").exists()
    assert "<p>about-us</p>" in (into / "pages/about-us.html").read_text(encoding="utf-8")


def test_a_build_still_refuses_a_file_it_did_not_make(tmp_path):
    """PRESS-0210 § 4.10. Breaks when roots_produced admits anything but the
    forwards' own first segments."""
    folder = _store(tmp_path, pages=_plain_pages("index", "about"))
    store.write_address_forwards(folder, {"about.html": "about"})
    into = tmp_path / "site"
    build(folder, _settings(), into)
    (into / "mine.txt").write_text("his", encoding="utf-8")
    with pytest.raises(builder.SiteFolderUnusable):
        build(folder, _settings(), into)
    assert builder.roots_produced(folder) == (*ROOT_OUTPUT, "about.html")


def test_an_old_address_never_lands_in_a_folder_the_build_owns(tmp_path):
    """PRESS-0008 INV-4 and INV-7 over PRESS-0210 § 4.10: no forward at a
    path with a segment beginning with a dot, nor under a folder the build
    fills from the Store; and roots_produced admits neither.

    Breaks when address_forwards or roots_produced takes a key as the Store
    hands it over."""
    folder = _store(tmp_path, pages=_plain_pages("index", "about"))
    refused = (".well-known/about.html", "blog/.about.html", "content/about.html",
               "Look/about.html", "photographs/about.html", "files/about.html")
    store.write_address_forwards(folder, {**{old: "about" for old in refused},
                                          "old/about.html": "about"})
    into = tmp_path / "site"
    built = build(folder, _settings(), into)
    for old in refused:
        assert old not in built.files, old
        assert not (into / old).exists(), old
    assert "old/about.html" in built.files
    assert builder.roots_produced(folder) == (*ROOT_OUTPUT, "old")
    build(folder, _settings(), into)


def test_the_icon_carries_nothing_from_the_original(tmp_path):
    """PRESS-0227 § 4.3 beside PRESS-0008 INV-9: the icon is as bare as a
    web copy, so no colour profile or EXIF block reaches site-icon.png.

    Breaks when icon_copy saves the fitted picture with the original's info."""
    folder = _pictured(tmp_path, icon="wide.jpg")
    profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    _photograph(folder, "wide.jpg", _image("JPEG", (300, 200), exif=_exif_with_gps(),
                                           icc_profile=profile))
    into = tmp_path / "site"
    build(folder, _settings(), into)
    with Image.open(into / "site-icon.png") as icon:
        assert "icc_profile" not in icon.info and "exif" not in icon.info, icon.info


@pytest.mark.parametrize("failure", [ValueError("encoder"), OSError("encoder error -2")])
def test_a_picture_pillow_cannot_encode_stops_the_build_by_name(tmp_path, monkeypatch,
                                                                failure):
    """PRESS-0008 § 4.6: an encoder's failure names the photograph, never
    reaching the user as an unexplained error or as a site folder that cannot
    be written. Breaks when the save sits outside the picture's own handling."""
    folder = _pictured(tmp_path, icon="wide.png")
    _photograph(folder, "wide.png", _image("PNG", (300, 200)))
    store.write(folder, _entry("seaside", body="{photo: wide.png}"), draft=False)

    def refuse(self, fp, format=None, **params):
        raise failure

    monkeypatch.setattr(Image.Image, "save", refuse)
    with pytest.raises(BuildStopped, match="the photograph wide.png "):
        build(folder, _settings(), tmp_path / "site")
    store.write_identity(folder, store.Identity("A"))
    with pytest.raises(BuildStopped, match="the photograph wide.png "):
        build(folder, _settings(), tmp_path / "site")


def _small_png() -> bytes:
    held = io.BytesIO()
    Image.new("RGB", (2, 2), "red").save(held, "PNG")
    return held.getvalue()


def test_a_build_publishes_what_any_address_names(tmp_path):
    """PRESS-0210 § 4.13: a held photograph and file named by href, src, srcset,
    poster or url(), in a code section, the furniture or the style code, query
    and all, are published; one nothing names is not.

    Breaks when a build publishes only what a section's field names."""
    page = ('<html><head><title>t</title></head><body>\n<main>\n<div>'
            '<img src="photographs/in-src.png?v=2" srcset="photographs/in-srcset.png 2x">'
            '<video poster="photographs/in-poster.png"></video>'
            '<a href="files/in-href.pdf#page=2">pdf</a>'
            '<p style="background:url(\'photographs/in-style.png\')">x</p>'
            '</div>\n</main>\n</body></html>\n')
    folder = _store(tmp_path, pages={"index": page})
    store.write_html(folder, store.FURNITURE_FOLDER, "navigation",
                     '<nav><a href="{{UP}}files/in-nav.pdf">x</a></nav>')
    store.write_style_code(folder, "body{background:url(../photographs/in-css.png)}")
    names = ("in-src", "in-srcset", "in-poster", "in-style", "in-css", "unnamed")
    for name in names:
        target = store.photograph_path_for(folder, f"{name}.png")
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(_small_png())
    for name in ("in-href", "in-nav", "unused"):
        target = store.file_path_for(folder, f"{name}.pdf")
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(b"%PDF-1.4\n")

    into = tmp_path / "site"
    build(folder, _settings(), into)

    assert {p.name for p in (into / "photographs").iterdir()} == {
        f"{name}.png" for name in names[:-1]}
    assert {p.name for p in (into / "files").iterdir()} == {"in-href.pdf", "in-nav.pdf"}
    assert set(builder.files_named(folder)) == {"in-href.pdf", "in-nav.pdf"}


def test_a_file_the_waiting_look_names_stays_named(tmp_path):
    """PRESS-0196 § 4.4 (PRESS-0482): a file only the saved look waiting to be
    published names is still in use, so it is not offered for removal. Breaks
    when files_named reads the live look alone."""
    folder = _store(tmp_path, pages={})
    store.write_style_code(folder, "body{background:url(../files/waiting.pdf)}", waiting=True)
    target = store.file_path_for(folder, "waiting.pdf")
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(b"%PDF-1.4\n")
    assert builder.files_named(folder) == {
        "waiting.pdf": (builder.FileUser(store.LOOK_FOLDER, store.LOOK_FOLDER),)}


@pytest.mark.parametrize(("suffix", "opening"), [
    (".woff", b"wOFF"), (".woff2", b"wOF2"), (".ttf", b"\x00\x01\x00\x00"),
    (".ttf", b"true"), (".otf", b"OTTO"), (".ico", b"\x00\x00\x01\x00")])
def test_font_and_icon_kinds_are_checked_by_content(suffix, opening):
    """PRESS-0210 INV-21. Breaks when the suffix alone decides."""
    assert builder.file_allowed(f"a{suffix}", opening + b"rest")
    assert not builder.file_allowed(f"a{suffix}", b"plain text, not that kind")


# ------------------------------------------------------------- PRESS-0275 ---
# docs/specs/PRESS-0275-jpeg-xl-extra.md: JPEG XL through a stand-in decoder.


def _jxl_store(tmp_path, monkeypatch, body="{photo: seaside.jxl}", *, decoder=True,
               name="seaside.jxl", pages=None):
    import _jxl_standin as standin
    folder = _store(tmp_path, pages=pages)
    _photograph(folder, name, standin.CONTAINER)
    store.write(folder, _entry("seaside", body=body), draft=False)
    picture = standin.png(tmp_path / "decoded.png", size=(3000, 1500))
    if decoder:
        standin.installed(monkeypatch, tmp_path / "own", picture)
    else:
        monkeypatch.setenv("PRESSLESS_FOLDER", str(tmp_path / "own"))
    return folder


def test_jpeg_xl_publishes_as_webp(tmp_path, monkeypatch):
    """INV-5: the web copy is WebP at seaside.jxl.webp, shrunk and bare; no
    .jxl is published, and the page names the .webp."""
    folder = _jxl_store(tmp_path, monkeypatch)
    entry = store.read(store.path_for(folder, "seaside", draft=False))
    into = tmp_path / "site"
    build(folder, _settings(), into)
    held = [name for name in _files(into) if name.startswith("photographs/")]
    assert held == ["photographs/seaside.jxl.webp"], held
    with Image.open(into / "photographs" / "seaside.jxl.webp") as web:
        assert web.format == "WEBP"
        assert max(web.size) == LONGEST_SIDE
        assert len(web.getexif()) == 0
    page = _entry_page(into, entry).read_text(encoding="utf-8")
    assert "photographs/seaside.jxl.webp" in page
    assert "photographs/seaside.jxl\"" not in page


def test_jpeg_xl_without_the_extra_stops(tmp_path, monkeypatch):
    """INV-6, publish half: no decoder stops the build with its own
    sentence, never "could not be read"."""
    folder = _jxl_store(tmp_path, monkeypatch, decoder=False)
    with pytest.raises(BuildStopped, match="seaside.jxl") as stopped:
        build(folder, _settings(), tmp_path / "site")
    assert "JPEG XL support" in str(stopped.value)
    assert "could not be read" not in str(stopped.value)


def test_jpeg_xl_named_without_jxl_stops(tmp_path, monkeypatch):
    """§ 4.5: a JPEG XL original under another type's suffix is refused, so
    no WebP goes out as a .png."""
    folder = _jxl_store(tmp_path, monkeypatch, body="{photo: odd.png}", name="odd.png")
    with pytest.raises(BuildStopped, match="odd.png"):
        build(folder, _settings(), tmp_path / "site")


def test_a_png_named_jxl_stops(tmp_path, monkeypatch):
    """§ 4.5's other half: a .jxl name holding a PNG would publish PNG bytes
    as .jxl.webp."""
    folder = _jxl_store(tmp_path, monkeypatch, body="{photo: fake.jxl}", name="fake.jxl")
    _photograph(folder, "fake.jxl", _image("PNG"))
    with pytest.raises(BuildStopped, match="fake.jxl"):
        build(folder, _settings(), tmp_path / "site")


def test_a_web_name_taken_by_another_photograph_stops(tmp_path, monkeypatch):
    """§ 4.5: seaside.jxl.webp held as its own photograph clashes with the
    JPEG XL's web copy; both are named."""
    folder = _jxl_store(tmp_path, monkeypatch)
    _photograph(folder, "seaside.jxl.webp", _image("WEBP"))
    with pytest.raises(BuildStopped, match=r"seaside\.jxl\b.*seaside\.jxl\.webp"):
        build(folder, _settings(), tmp_path / "site")


def test_the_named_record_uses_the_web_name(tmp_path, monkeypatch):
    """§ 4.5: a build that writes no photographs records the .webp name."""
    folder = _jxl_store(tmp_path, monkeypatch, decoder=False)
    built = build(folder, _settings(), tmp_path / "site", photographs=False)
    assert "photographs/seaside.jxl.webp" in built.named


def test_a_page_naming_the_web_copy_publishes_it(tmp_path, monkeypatch):
    """§ 4.5: a page picture naming photographs/seaside.jxl.webp is read as
    the original seaside.jxl."""
    picture = ('<!-- pressless:picture --><img src="../photographs/seaside.jxl.webp" '
               'alt="Sea"><!-- /pressless:picture -->')
    page = SECTIONED.replace("<!-- pressless:text -->", picture + "<!-- pressless:text -->")
    folder = _jxl_store(tmp_path, monkeypatch, body="Words.",
                        pages={"index": SECTIONED, "about": page})
    into = tmp_path / "site"
    build(folder, _settings(), into)
    held = [name for name in _files(into) if name.startswith("photographs/")]
    assert held == ["photographs/seaside.jxl.webp"], held


def test_web_name():
    assert builder.web_name("seaside.jxl") == "seaside.jxl.webp"
    assert builder.web_name("Seaside.JXL") == "Seaside.JXL.webp"
    assert builder.web_name("seaside.jpg") == "seaside.jpg"
    assert builder.web_photograph("my sea.jxl") == "photographs/my%20sea.jxl.webp"


def test_jpeg_xl_reads_as_a_photograph_only_with_the_decoder(tmp_path, monkeypatch):
    """§ 4.5: photograph_format says JXL with the decoder, and raises
    NotInstalled without it, never None."""
    from pressless import jpegxl
    folder = _jxl_store(tmp_path, monkeypatch)
    original = store.photograph_path_for(folder, "seaside.jxl")
    assert builder.photograph_format(original) == "JXL"
    monkeypatch.setenv("PRESSLESS_FOLDER", str(tmp_path / "elsewhere"))
    with pytest.raises(jpegxl.NotInstalled):
        builder.photograph_format(original)


def test_changing_layout_changes_no_page(tmp_path):
    """PRESS-0359 INV-5 (docs/specs/PRESS-0359-layouts-and-colour-styles.md
    § 5): switching layout changes only the look's files. Breaks when a layout
    needs markup of its own, such as a class the Builder writes only for it."""
    built = {}
    for layout in starter_look.LAYOUTS:
        folder = tmp_path / layout / "data"
        folder.mkdir(parents=True)
        starter.fill(folder, "A Site", layout)
        into = tmp_path / layout / "site"
        build(folder, _settings(), into, today=REPRODUCIBLE_TODAY)
        built[layout] = _digest(into)
    pages = {name for name in built["sunrise"] if name.endswith(".html")}
    assert "index.html" in pages
    styles = set()
    for layout, files in built.items():
        assert {name for name in files if name.endswith(".html")} == pages, layout
        assert {name: digest for name, digest in files.items() if "look/" not in name} == {
            name: digest for name, digest in built["sunrise"].items() if "look/" not in name
        }, layout
        styles.add(files[f"{store.LOOK_FOLDER}/{store.STYLE_CODE_NAME}"])
    assert len(styles) == len(starter_look.LAYOUTS)


# ------------------------------------------------- review 2026-11-23 -------


def test_a_moving_picture_holds_one_frame_at_a_time(tmp_path, monkeypatch):
    """§4.6 step 4: every frame of a GIF is published, its timing kept. Each
    is shrunk as the saver takes it, so a long GIF does not hold every frame
    in full colour at once.

    Breaks when the frames are all shrunk before the save, or a timing or a
    frame is lost on the way."""
    count = 12
    frames = [Image.new("RGB", (60, 40), (20 * n, 40, 200 - 10 * n)) for n in range(count)]
    out = io.BytesIO()
    frames[0].save(out, "GIF", save_all=True, append_images=frames[1:],
                   duration=[50 + 10 * n for n in range(count)], loop=0)
    folder = _store(tmp_path)
    _photograph(folder, "moving.gif", out.getvalue())
    store.write(folder, _entry("seaside", body="{photo: moving.gif}"), draft=False)

    alive: list[weakref.ref] = []
    held: list[int] = []
    shrunk = builder._shrunk

    def counted(picture):
        alive.append(weakref.ref(picture))
        held.append(sum(1 for frame in alive if frame() is not None))
        return shrunk(picture)

    monkeypatch.setattr(builder, "_shrunk", counted)
    build(folder, _settings(), tmp_path / "site")

    assert len(held) == count and max(held) <= 3, held
    with Image.open(tmp_path / "site/photographs/moving.gif") as gif:
        assert gif.n_frames == count
        durations = []
        for number in range(count):
            gif.seek(number)
            durations.append(gif.info["duration"])
    assert durations == [50 + 10 * n for n in range(count)]


def test_words_naming_a_tag_do_not_stand_for_it(tmp_path):
    """PRESS-0199 § 4.2 and PRESS-0227 § 4.3: a page keeps its own counting
    code, icon or sharing picture, found as a tag. An entry whose words name
    `og:image` or Google's tag address, and a link whose `data-rel` says
    icon, are not one.

    Breaks when the test is a substring of the whole page."""
    folder = _store(tmp_path, pages={
        "index": '<html><head><link rel="stylesheet" href="x.css" data-rel="icon">'
                 "</head><body><p>Home</p></body></html>\n"})
    entry = _entry("about-tags", body="Set og:image, and load "
                   "https://www.googletagmanager.com/gtag/js for counting.")
    store.write(folder, entry, draft=False)
    store.write_identity(folder, store.Identity("A", icon="i.png", picture="share.jpg"))
    _photograph(folder, "i.png", _image("PNG"))
    _photograph(folder, "share.jpg", _image("JPEG"))
    into = tmp_path / "site"
    build(folder, _settings(measurement_id="G-ABC123"), into)

    page = _entry_page(into, entry).read_text(encoding="utf-8")
    assert '<meta property="og:image"' in page
    assert "?id=G-ABC123" in page
    assert "site-icon.png" in (into / "index.html").read_text(encoding="utf-8")


def test_a_card_shows_what_the_entry_page_shows(tmp_path):
    """§4.3: a card's excerpt is the entry's words as its page shows them.
    Its words are decoded to be cut, so a written `&amp;lt;` shows `&lt;` on
    both, never `<` on the card.

    Breaks when the decoded excerpt is escaped by Marks' text rule, which
    keeps a decoded `&lt;` as a reference."""
    folder = _store(tmp_path)
    titled = _entry("titled", "2020-05-09 00:00:00", title="Tags",
                    body="Writes &amp;lt;b&amp;gt; and A &amp; B.")
    untitled = _entry("untitled", "2020-05-08 00:00:00", body="Writes &amp;lt;i&amp;gt;.")
    for entry in (titled, untitled):
        store.write(folder, entry, draft=False)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    journal = (into / "blog/index.html").read_text(encoding="utf-8")
    assert ('<p class="post-excerpt">Writes &amp;lt;b&amp;gt; and A &amp; B.</p>'
            in journal), journal
    assert _card_label(journal, untitled) == "Writes &amp;lt;i&amp;gt;."
    assert "Writes &amp;lt;b&amp;gt;" in _entry_page(into, titled).read_text(encoding="utf-8")


def test_a_site_name_is_shown_as_typed(tmp_path):
    """§4.4: the placeholders are filled in one pass, so a site's name or
    description holding a placeholder's spelling shows it as typed.

    Breaks when one placeholder is filled into text another then fills."""
    folder = _store(tmp_path)
    store.write_html(folder, store.FURNITURE_FOLDER, "header",
                     HEADER.replace("{{NAVIGATION}}",
                                    "{{NAVIGATION}}<b>{{SITE_NAME}}</b><i>{{SITE_DESCRIPTION}}</i>"))
    store.write_identity(folder, store.Identity("Since {{YEAR}}", "{{SITE_NAME}} {{UP}}"))
    into = tmp_path / "site"
    build(folder, _settings(), into, today=REPRODUCIBLE_TODAY)
    home = (into / "index.html").read_text(encoding="utf-8")
    assert "<b>Since {{YEAR}}</b><i>{{SITE_NAME}} {{UP}}</i>" in home, home


def test_a_device_name_tag_is_refused_for_its_own_reason(tmp_path):
    """§4.3: a category or tag the Store's slug test refuses stops the build
    with the Store's reason, so a Windows device name is not told to use
    a-z, which it does.

    Breaks when the Builder words the reason itself."""
    folder = _store(tmp_path)
    store.write(folder, _entry("seaside", tags=("con",)), draft=False)
    with pytest.raises(BuildStopped, match="seaside.*'con'.*Windows reserves"):
        build(folder, _settings(), tmp_path / "site")
    store.write(folder, _entry("seaside", tags=("No",)), draft=False)
    with pytest.raises(BuildStopped, match="'No'.*a-z, 0-9, '-'"):
        build(folder, _settings(), tmp_path / "site")


# ------------------------------------------------------------- PRESS-0460 ---
# PRESS-0008 § 4.6 and § 13: web copies made on several threads, at most
# PHOTOGRAPH_WORKERS at once, each JPEG decoded at the scale it needs.


def _pictures_entry(folder: Path, names, slug="pictures", date="2020-01-02 03:04:05"):
    body = "\n\n".join(f"{{photo: {name}}}" for name in names)
    store.write(folder, _entry(slug, date, body=body), draft=False)


def _counting(monkeypatch, owner, attribute, *, wait=None, pause=0.0):
    """Wraps `owner.attribute`, returning the most calls seen at once. `wait`
    is called inside each, after `pause` seconds."""
    real = getattr(owner, attribute)
    lock = threading.Lock()
    running, most = [0], [0]

    def watched(*args, **kwargs):
        with lock:
            running[0] += 1
            most[0] = max(most[0], running[0])
        try:
            time.sleep(pause)
            if wait:
                wait()
            return real(*args, **kwargs)
        finally:
            with lock:
                running[0] -= 1

    monkeypatch.setattr(owner, attribute, watched)
    return most


def test_web_copies_are_made_side_by_side(tmp_path, monkeypatch):
    """§ 13: web copies are made PHOTOGRAPH_WORKERS at a time, never more.
    Breaks when they are made one after another, or the pool is unbounded."""
    monkeypatch.setattr(builder, "PHOTOGRAPH_WORKERS", 2)
    monkeypatch.setattr(builder, "free_memory", lambda: 100 * builder.WORKER_MEMORY)
    folder = _store(tmp_path)
    names = [f"p{k}.jpg" for k in range(6)]
    for name in names:
        _photograph(folder, name, _image("JPEG"))
    _pictures_entry(folder, names)
    together = threading.Barrier(2, timeout=5)   # broken unless two run at once
    most = _counting(monkeypatch, builder, "_write_web_copy", wait=together.wait)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    assert most[0] == 2
    assert sorted(p.name for p in (into / "photographs").iterdir()) == names


@pytest.mark.parametrize("later", [".hidden.jpg", "second.jpg"])
def test_a_web_copy_fails_as_a_serial_build_would(tmp_path, monkeypatch, later):
    """§ 4.6 steps 1 and 6: the build stops with the failure a one-at-a-time
    build meets first, the earliest-named photograph's, however long it
    takes and whatever fails after it."""
    folder = _store(tmp_path)
    for name in ("first.jpg", "second.jpg"):
        _photograph(folder, name, b"not a picture")
    _pictures_entry(folder, ["first.jpg"], "newer", "2021-01-01 00:00:00")
    _pictures_entry(folder, [later], "older", "2020-01-01 00:00:00")
    _counting(monkeypatch, builder, "_write_web_copy", pause=0.3)
    with pytest.raises(BuildStopped, match="first.jpg could not be read"):
        build(folder, _settings(), tmp_path / "site")
    assert not (tmp_path / "site").exists()


def test_a_large_jpeg_is_decoded_at_the_scale_it_needs(tmp_path, monkeypatch):
    """§ 13: a 6400 by 4800 JPEG is decoded at half scale, the smallest still
    covering LONGEST_SIDE, and still published at LONGEST_SIDE."""
    folder = _store(tmp_path)
    _photograph(folder, "camera.jpg", _image("JPEG", (6400, 4800)))
    _pictures_entry(folder, ["camera.jpg"])
    seen = []
    real = builder.ImageOps.exif_transpose

    def upright(picture, **kwargs):
        seen.append(picture.size)
        return real(picture, **kwargs)

    monkeypatch.setattr(builder.ImageOps, "exif_transpose", upright)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    assert seen == [(3200, 2400)]
    with Image.open(into / "photographs" / "camera.jpg") as web:
        assert web.size == (LONGEST_SIDE, 1200)


def test_the_jpeg_xl_decoder_runs_once_at_a_time(tmp_path, monkeypatch):
    """§ 13: two JPEG XL web copies never run the decoder together; it uses
    every core itself, and its memory limit is per run (PRESS-0275 § 4.4)."""
    import _jxl_standin as standin

    from pressless import jpegxl
    folder = _jxl_store(tmp_path, monkeypatch,
                        body="{photo: seaside.jxl}\n\n{photo: harbour.jxl}")
    _photograph(folder, "harbour.jxl", standin.CONTAINER)
    most = _counting(monkeypatch, jpegxl, "decode", pause=0.3)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    assert most[0] == 1
    assert sorted(p.name for p in (into / "photographs").iterdir()) == [
        "harbour.jxl.webp", "seaside.jxl.webp"]


# ------------------------------------------------------------- PRESS-0491 ---
# PRESS-0008 § 13: no more web copies at once than free memory holds.


@pytest.mark.parametrize(("free", "workers"), [
    (0, 1),                                             # no reading: one
    (builder.WORKER_MEMORY - 1, 1),                     # too little for one: still one
    (2 * builder.WORKER_MEMORY + 1, 2),
    (3 * builder.WORKER_MEMORY, 3),
    (100 * builder.WORKER_MEMORY, 4),                   # never past the ceiling
])
def test_the_workers_fit_free_memory(monkeypatch, free, workers):
    """§ 13: as many workers as free memory has WORKER_MEMORY for, at least
    one and at most PHOTOGRAPH_WORKERS."""
    monkeypatch.setattr(builder, "PHOTOGRAPH_WORKERS", 4)
    monkeypatch.setattr(builder, "free_memory", lambda: free)
    assert builder.photograph_workers() == workers


def test_a_worker_budgets_two_bitmaps_at_pillows_limit():
    """§ 13: each worker holds at most two full-size bitmaps (PRESS-0460), of
    at most four bytes a pixel, at Pillow's pixel limit."""
    assert builder.WORKER_MEMORY == 2 * 4 * Image.MAX_IMAGE_PIXELS


def test_a_build_makes_only_as_many_web_copies_as_memory_allows(tmp_path, monkeypatch):
    """§ 13: the build asks for the count when it starts. Breaks when the pool
    takes PHOTOGRAPH_WORKERS whatever memory is free."""
    monkeypatch.setattr(builder, "PHOTOGRAPH_WORKERS", 4)
    monkeypatch.setattr(builder, "free_memory", lambda: 2 * builder.WORKER_MEMORY)
    real, sizes = builder.ThreadPoolExecutor, []

    def pool(workers, **kwargs):
        sizes.append(workers)
        return real(workers, **kwargs)

    monkeypatch.setattr(builder, "ThreadPoolExecutor", pool)
    folder = _store(tmp_path)
    _photograph(folder, "seaside.jpg", _image("JPEG"))
    _pictures_entry(folder, ["seaside.jpg"])
    build(folder, _settings(), tmp_path / "site")
    assert sizes == [2]


@pytest.mark.parametrize("meminfo", [
    None,                                                # no file
    "MemTotal:       32000000 kB\n",                     # no MemAvailable line
    "MemAvailable:   lots kB\n",                         # not a number
    "MemAvailable:\n",                                   # no value
])
def test_free_memory_it_cannot_read_is_none(tmp_path, monkeypatch, meminfo):
    """§ 13: a reading that fails is 0, so one worker."""
    monkeypatch.setattr(builder.sys, "platform", "linux")
    path = tmp_path / "meminfo"
    if meminfo is not None:
        path.write_text(meminfo, encoding="ascii")
    monkeypatch.setattr(builder, "_MEMINFO", str(path))
    assert builder.free_memory() == 0


def test_free_memory_reads_memavailable(tmp_path, monkeypatch):
    """§ 13: on Linux, the kernel's MemAvailable, in bytes."""
    monkeypatch.setattr(builder.sys, "platform", "linux")
    path = tmp_path / "meminfo"
    path.write_text("MemTotal:       32000000 kB\nMemFree:  1000 kB\n"
                    "MemAvailable:   17000000 kB\n", encoding="ascii")
    monkeypatch.setattr(builder, "_MEMINFO", str(path))
    assert builder.free_memory() == 17000000 * 1024


@pytest.mark.skipif(sys.platform not in ("linux", "win32"), reason="Linux and Windows read it")
def test_free_memory_reads_this_computer():
    """§ 13: the real reading on Linux and Windows is some memory, and no
    more than a terabyte (a misread structure gives nonsense)."""
    assert 0 < builder.free_memory() < 2 ** 40


# ------------------------------------------------------------- PRESS-0485 ---
# PRESS-0275 § 4.4 step 5: the decoder's PAM read as an eight-bit picture,
# its colour profile beside it.


def _pam(path: Path, kind: str, top: int, samples: list[int], width: int, height: int) -> Path:
    depth = {"GRAYSCALE": 1, "GRAYSCALE_ALPHA": 2, "RGB": 3, "RGB_ALPHA": 4}[kind]
    wide = top > 255
    head = (f"P7\nWIDTH {width}\nHEIGHT {height}\nDEPTH {depth}\nMAXVAL {top}\n"
            f"TUPLTYPE {kind}\nENDHDR\n").encode("ascii")
    path.write_bytes(head + b"".join(v.to_bytes(2 if wide else 1, "big") for v in samples))
    return path


@pytest.mark.parametrize("kind, top, samples, mode, pixels", [
    ("RGB", 255, [10, 20, 30, 40, 50, 60], "RGB", [(10, 20, 30), (40, 50, 60)]),
    ("RGB_ALPHA", 65535, [0xFF01, 0x8000, 0x00FF, 0x7F7F] * 2, "RGBA", [(255, 128, 0, 127)] * 2),
    ("GRAYSCALE", 4095, [4095, 2049], "L", [255, 128]),
    ("GRAYSCALE_ALPHA", 3, [3, 1, 0, 2], "LA", [(255, 85), (0, 170)]),
])
def test_a_pam_of_any_depth_reads_as_eight_bits(tmp_path, kind, top, samples, mode, pixels):
    """PRESS-0485: the decoder writes the original's own depth; a 16-bit
    sample keeps its high byte, as a 16-bit PNG's does, and any other depth
    is scaled to 0-255. The file is gone once read."""
    decoded = _pam(tmp_path / "decoded.pam", kind, top, samples, 2, 1)
    picture = builder._from_pam(decoded, tmp_path / "none.icc")
    assert picture.mode == mode
    assert [picture.getpixel((x, 0)) for x in range(2)] == pixels
    assert "icc_profile" not in picture.info
    assert not decoded.exists()


@pytest.mark.parametrize("head", [
    b"P6\n2 1\n255\n", b"P7\nWIDTH 2\nHEIGHT 1\nDEPTH 3\nMAXVAL 255\nTUPLTYPE RGB\n",
    b"P7\nWIDTH 2\nHEIGHT 1\nDEPTH 3\nMAXVAL 255\nTUPLTYPE CMYK\nENDHDR\n",
    b"P7\nWIDTH 2\nHEIGHT 1\nDEPTH 3\nMAXVAL 0\nTUPLTYPE RGB\nENDHDR\n",
    b"P7\nWIDTH 9\nHEIGHT 9\nDEPTH 3\nMAXVAL 255\nTUPLTYPE RGB\nENDHDR\n",
], ids=["not-pam", "no-end", "unknown-kind", "no-depth", "cut-short"])
def test_a_pam_it_cannot_read_is_a_picture_error(tmp_path, head):
    """§ 4.4 step 4's sentence, through _PICTURE_ERRORS: a ValueError."""
    decoded = tmp_path / "decoded.pam"
    decoded.write_bytes(head + bytes(6))
    with pytest.raises(ValueError):
        builder._from_pam(decoded, tmp_path / "none.icc")


def test_a_grey_profile_is_dropped(tmp_path):
    """A WebP holds RGB, which a grey profile cannot describe."""
    grey = ImageCms.ImageCmsProfile(ImageCms.createProfile("LAB"))   # not RGB
    (tmp_path / "decoded.icc").write_bytes(grey.tobytes())
    decoded = _pam(tmp_path / "decoded.pam", "GRAYSCALE", 255, [1, 2], 2, 1)
    assert "icc_profile" not in builder._from_pam(decoded, tmp_path / "decoded.icc").info


def test_jpeg_xl_keeps_its_colour_profile_and_alpha(tmp_path, monkeypatch):
    """PRESS-0485: a PAM holds no profile; the one the decoder writes beside
    it reaches the web copy, and so does the alpha."""
    folder = _jxl_store(tmp_path, monkeypatch)
    profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    picture = Image.new("RGBA", (3000, 1500), (200, 40, 40, 255))
    picture.paste((0, 0, 255, 128), (1500, 0, 3000, 1500))
    picture.save(tmp_path / "decoded.png", icc_profile=profile)   # what the stand-in hands back
    into = tmp_path / "site"
    build(folder, _settings(), into)
    with Image.open(into / "photographs" / "seaside.jxl.webp") as web:
        assert web.mode == "RGBA"
        assert web.info.get("icc_profile") == profile
        assert web.getpixel((100, 400))[3] == 255
        assert abs(web.getpixel((1500, 400))[3] - 128) <= 2


def test_a_sitemap_address_in_another_alphabet_is_percent_encoded(tmp_path):
    """PRESS-0175: a sitemap's <loc> is a URI, so an own-letter address is
    percent-encoded there. Breaks when the slug is written raw."""
    folder = _store(tmp_path, pages={"index": "<p>h</p>\n", "о-нас": "<p>a</p>\n"})
    store.write(folder, _entry("привет", "2020-11-12 00:00:00"), draft=False)
    into = tmp_path / "site"
    build(folder, _settings(site_address="https://example.org/"), into)
    sitemap = (into / "sitemap.xml").read_text(encoding="utf-8")
    entry = "/blog/2020/11/12/%D0%BF%D1%80%D0%B8%D0%B2%D0%B5%D1%82/index.html"
    assert f"https://example.org{entry}" in sitemap
    assert "https://example.org/pages/%D0%BE-%D0%BD%D0%B0%D1%81.html" in sitemap
    assert sitemap.isascii()


# ------------------------------------------- PRESS-0483: kept-file links ----


def _kept_file(folder: Path, name: str, data: bytes) -> None:
    target = store.file_path_for(folder, name)
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(data)


def test_an_entry_links_a_kept_file(tmp_path):
    """PRESS-0483 INV-4: a published entry naming a kept file links it from
    its own page, and the build copies the file once. A file named only
    inside a quotation is copied too.

    Breaks when entry_page misses a file mark in a span or a quotation, or
    the address is unquoted or not relative."""
    song = b"ID3 a made-up song"
    folder = _store(tmp_path)
    _kept_file(folder, "My Song.mp3", song)
    _kept_file(folder, "quoted.pdf", b"%PDF- made up")
    first = _entry("first", body="Hear **{file: My Song.mp3}the song{/}** now.")
    store.write(folder, first, draft=False)
    store.write(folder, _entry("second", "2020-02-03 03:04:05",
                               body="Again {file: My Song.mp3}here{/}.\n\n"
                                    "> as {file: quoted.pdf}they said{/}"), draft=False)
    into = tmp_path / "site"

    built = build(folder, _settings(), into)

    page = _entry_page(into, first).read_text(encoding="utf-8")
    assert '<a href="../../../../../files/My%20Song.mp3">the song</a>' in page, page
    assert _files(into / "files") == ["My Song.mp3", "quoted.pdf"]
    assert (into / "files" / "My Song.mp3").read_bytes() == song
    assert (into / "files" / "quoted.pdf").read_bytes() == b"%PDF- made up"
    assert built.files.count("files/My Song.mp3") == 1, built.files


def test_a_missing_kept_file_stops_a_publish(tmp_path):
    """PRESS-0483 INV-5: a published entry naming a file the folder lacks
    stops the publish with a sentence naming the file, and the site folder
    is unchanged. Breaks when the page is written with a dead link, or the
    stop carries the operating system's reason."""
    folder = _store(tmp_path)
    store.write(folder, _entry("first"), draft=False)
    into = tmp_path / "site"
    build(folder, _settings(), into)
    before = _digest(into)

    store.write(folder, _entry("second", body="See {file: gone.pdf}this{/}."), draft=False)
    with pytest.raises(BuildStopped) as stopped:
        build(folder, _settings(), into)
    assert str(stopped.value) == "the file gone.pdf is not in the files folder", stopped.value
    assert _digest(into) == before
