# Setup takes in a Pressless site already in a GitHub repository (PRESS-0218).
#
# Each test names the invariant it holds, from
# docs/specs/PRESS-0218-take-in-github-site.md § 5. INV-10 lives in
# tests/test_publisher.py, beside fetch_previous's own tests.
#
# GitHub is a recording double that keeps what is published to it and serves
# it back, so the site a take-in reads is what a publish wrote rather than a
# hand copy (§ 7). It answers the setup doubles' other requests as
# tests/test_setup.py's do. Words the pages must carry are written out here,
# for the reason tests/test_setup.py gives.
from __future__ import annotations

import ast
import base64
import dataclasses
import hashlib
import io
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

import pytest
from PIL import Image
from test_publisher import _blob_hash
from test_publishing import _settings
from test_setup import (
    _app,
    _next,
    _SignInGitHub,
    _step,
    _Store,
    _walk,
    _walk_to,
)
from test_setup import (
    _setup_page as _setup,
)

import pressless_import
from pressless import (
    builder,
    files,
    photographs,
    publisher,
    publishing,
    settings,
    setup,
    starter,
    store,
    takein,
    undo,
    words,
)

KEY = "a-plain-test-key-for-take-in"
REPOSITORY = "/repos/owner/owner.github.io/"
FIRST_REFRESH = "ghr_plain-first"
SEED = {"CNAME": b"example.org\n"}
ALWAYS_SAID = ("Your drafts", "full-size photographs", "Daily Prompt filter")


class _Repository(_SignInGitHub):
    """GitHub, holding one repository, owner/owner.github.io, as commits.

    A publish's blob, tree, commit and reference writes are kept, and the
    reads answer from what is kept: the head, a commit, a tree by commit or
    tree sha, recursive or not, and a blob. A sha it does not hold is a 404.
    `commit_files` puts a commit holding exactly `files` on top of the head,
    as another computer's publish would. Everything else -- Pages, the
    sign-in, the repository's own record -- is tests/test_setup.py's double.
    """

    def __init__(self, files: dict[str, bytes] | None = None, **kwargs) -> None:
        super().__init__(taken="full", **kwargs)
        self.blobs: dict[str, bytes] = {}
        self.trees: dict[str, dict[str, str]] = {}
        self.commits: dict[str, tuple[str, str]] = {}   # sha -> (tree, parent)
        self.head = ""
        if files is not None:
            self.commit_files(files)

    def commit_files(self, files: dict[str, bytes]) -> str:
        tree = self._tree({path: self._blob(data) for path, data in files.items()})
        self.head = self._commit(tree, self.head)
        return self.head

    def holds(self, commit: str = "") -> dict[str, bytes]:
        """Every file at `commit`, or at the head."""
        tree = self.trees[self.commits[commit or self.head][0]]
        return {path: self.blobs[sha] for path, sha in tree.items()}

    def _blob(self, data: bytes) -> str:
        sha = _blob_hash(data)
        self.blobs[sha] = data
        return sha

    def _tree(self, paths: dict[str, str]) -> str:
        sha = hashlib.sha1(json.dumps(sorted(paths.items())).encode(),
                           usedforsecurity=False).hexdigest()
        self.trees[sha] = dict(paths)
        return sha

    def _commit(self, tree: str, parent: str) -> str:
        sha = hashlib.sha1(f"{tree} {parent} {len(self.commits)}".encode(),
                           usedforsecurity=False).hexdigest()
        self.commits[sha] = (tree, parent)
        return sha

    def request(self, method, url, body, headers):
        path = url.removeprefix(publisher.API)
        if not path.startswith(REPOSITORY) or path.startswith(REPOSITORY + "pages"):
            return super().request(method, url, body, headers)
        self.calls.append((method, url, headers.get("Authorization", "")))
        rest, _, query = path.removeprefix(REPOSITORY).partition("?")
        sent = json.loads(body) if body else {}
        if method == "GET" and rest.startswith("commits/"):
            sha = rest.removeprefix("commits/")
            sha = self.head if sha in ("HEAD", "main") else sha
            if not sha:
                return 409, {}, b'{"message": "Git Repository is empty."}'
            if sha not in self.commits:
                return 404, {}, b'{"message": "Not Found"}'
            tree, parent = self.commits[sha]
            return _json({"sha": sha, "parents": [{"sha": parent}] if parent else [],
                          "commit": {"tree": {"sha": tree}}})
        if method == "GET" and rest.startswith("git/trees/"):
            sha = rest.removeprefix("git/trees/")
            sha = self.commits[sha][0] if sha in self.commits else sha
            if sha not in self.trees:
                return 404, {}, b'{"message": "Not Found"}'
            return _json({"sha": sha, "truncated": False,
                          "tree": _listing(self.trees[sha], "recursive=1" in query)})
        if method == "GET" and rest.startswith("git/blobs/"):
            data = self.blobs.get(rest.removeprefix("git/blobs/"))
            if data is None:
                return 404, {}, b'{"message": "Not Found"}'
            return _json({"content": base64.b64encode(data).decode("ascii"),
                          "encoding": "base64"})
        if method == "PUT" and rest.startswith("contents/"):
            self.commit_files({**self.holds(), rest.removeprefix("contents/"):
                               base64.b64decode(sent.get("content", ""))})
            return 201, {}, b"{}"
        if method == "POST" and rest == "git/blobs":
            return 201, {}, json.dumps(
                {"sha": self._blob(base64.b64decode(sent["content"]))}).encode()
        if method == "POST" and rest == "git/trees":
            paths = dict(self.trees[sent["base_tree"]])
            for entry in sent["tree"]:
                if entry["sha"] is None:
                    paths.pop(entry["path"], None)
                else:
                    paths[entry["path"]] = entry["sha"]
            return 201, {}, json.dumps({"sha": self._tree(paths)}).encode()
        if method == "POST" and rest == "git/commits":
            sha = self._commit(sent["tree"], sent["parents"][0])
            return 201, {}, json.dumps({"sha": sha}).encode()
        if method == "PATCH" and rest == "git/refs/heads/main":
            if self.commits[sent["sha"]][1] != self.head:
                return 422, {}, b'{"message": "Update is not a fast forward"}'
            self.head = sent["sha"]
            return _json({"object": {"sha": self.head}})
        return 404, {}, b'{"message": "Not Found"}'

    def repository_writes(self) -> list[tuple[str, str]]:
        """Every non-GET request naming the repository (INV-1)."""
        return [(method, path) for method, path in self.writes()
                if path.startswith(REPOSITORY.rstrip("/"))]


def _json(payload: dict) -> tuple[int, dict, bytes]:
    return 200, {}, json.dumps(payload).encode("utf-8")


def _listing(paths: dict[str, str], recursive: bool) -> list[dict]:
    if recursive:
        return [{"path": path, "type": "blob", "sha": sha} for path, sha in sorted(paths.items())]
    top = sorted({path.split("/")[0] for path in paths})
    return [{"path": name, "type": "blob" if name in paths else "tree"} for name in top]


def _picture(fmt: str, colour: str) -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (40, 30), colour).save(out, fmt)
    return out.getvalue()


ICON = "face.png"
PHOTOGRAPH = "seaside.jpg"
KEPT = "notes.txt"


def _published(tmp_path: Path, *, icon: bool = True) -> tuple[_Repository, Path]:
    """§ 7's fixture: a Store built from the starter, with a published entry
    and its comments, a forwards file, a photograph, a kept file and an icon,
    published into the double. The Store's folder comes back too."""
    folder = tmp_path / "published-from"
    folder.mkdir()
    starter.fill(folder, "A Journal")
    store.write_journal(folder, True)
    photographs.add(folder, PHOTOGRAPH, _picture("JPEG", "teal"))
    photographs.add(folder, ICON, _picture("PNG", "orange"))
    files.add(folder, KEPT, b"Plain words to keep.\n")
    index = store.html_path_for(folder, store.PAGES_FOLDER, "index")
    store.write_html(folder, store.PAGES_FOLDER, "index", store.read_html(index).replace(
        "<!-- pressless:page -->\n", "<!-- pressless:page -->\n<!-- pressless:download -->"
        f'<p class="pressless-download"><a href="files/{KEPT}" download>Notes</a></p>'
        '<!-- /pressless:download -->\n', 1))
    store.write(folder, store.Entry(
        slug="hello", title="Hello", date=datetime(2014, 11, 9, 21, 32), categories=(),
        tags=(), body=f"Words.\n\n{{photo: {PHOTOGRAPH} | The sea}}\n", extra=()),
        draft=False)
    store.write_comments(folder, "hello", (store.Comment(
        identifier="1", author="A reader", author_url="", date=datetime(2015, 3, 1, 9, 0),
        body="Lovely.", parent=""),))
    store.write_forwards(folder, {"old-hello": "hello"})
    store.write_identity(folder, store.Identity(
        "A Journal", "Words and pictures", icon=ICON if icon else ""))
    github = _Repository(SEED)
    publishing.publish(folder, _settings(folder), KEY, entry=None, transport=github)
    return github, folder


def _take_in(folder: Path, github: _Repository) -> takein.TakenIn:
    found = takein.look(folder, _settings(folder), KEY, transport=github)
    return takein.take_in(folder, _settings(folder), KEY, found.commit, transport=github)


def _held(folder: Path) -> dict[str, bytes]:
    """Every file in a folder § 4.3 writes into, by relative path."""
    return {p.relative_to(folder).as_posix(): p.read_bytes()
            for p in folder.rglob("*") if p.is_file() and p.parent != folder
            and p.relative_to(folder).parts[0] not in ("wizards", "bin", "fetch", "import")}


def _empty_store(tmp_path: Path, name: str = "taken") -> Path:
    folder = tmp_path / name
    folder.mkdir()
    return folder


# ----------------------------------------------------------------- INV-4 ---


def test_a_published_site_comes_back_whole(tmp_path):
    """INV-4. Breaks when a kind `_read` or the reconcile knows is skipped, or
    the take-in reads a second copy of `_read` that drifts."""
    github, _ = _published(tmp_path)
    folder = _empty_store(tmp_path)
    taken = _take_in(folder, github)
    held = github.holds()

    content = {path.removeprefix("content/"): data for path, data in held.items()
               if path.startswith("content/")}
    kinds = {path.split("/")[0] for path in content}
    assert {store.PUBLISHED_FOLDER, store.COMMENTS_FOLDER, store.PAGES_FOLDER,
            store.FURNITURE_FOLDER, store.FORWARDS_FOLDER, store.IDENTITY_FOLDER,
            store.LOOK_FOLDER} <= kinds, f"the fixture published only {sorted(kinds)}"
    identity_file = f"{store.IDENTITY_FOLDER}/{store.IDENTITY_FILE}"
    for path, data in content.items():
        if path != identity_file:
            assert (folder / path).read_bytes() == data, path
    published = store.read_identity(folder)
    assert published == store.Identity("A Journal", "Words and pictures",
                                       icon=builder.SITE_ICON)

    web_copies = {path.removeprefix("photographs/"): data for path, data in held.items()
                  if path.startswith("photographs/")}
    assert web_copies, "the fixture published no photograph"
    assert set(store.list_photographs(folder)) == {*web_copies, builder.SITE_ICON}
    for name, data in web_copies.items():
        assert store.photograph_path_for(folder, name).read_bytes() == data, name
    assert (store.photograph_path_for(folder, builder.SITE_ICON).read_bytes()
            == held[builder.SITE_ICON])

    kept = {path.removeprefix("files/"): data for path, data in held.items()
            if path.startswith("files/")}
    assert kept == {KEPT: b"Plain words to keep.\n"}
    assert {name: store.file_path_for(folder, name).read_bytes()
            for name in store.list_files(folder)} == kept

    assert taken.found.entries == 1 and taken.found.comments == 1
    assert taken.found.photographs == len(web_copies) and taken.found.files == 1
    assert taken.found.made_here and taken.found.left == ()


# ----------------------------------------------------------------- INV-8 ---


def test_the_icon_comes_back(tmp_path):
    """INV-8. Breaks when the identity keeps the old icon name, whose original
    is not in the repository, and the build stops."""
    github, _ = _published(tmp_path)
    assert f"photographs/{ICON}" not in github.holds(), "the original reached GitHub"
    folder = _empty_store(tmp_path)
    _take_in(folder, github)
    assert store.read_identity(folder).icon == builder.SITE_ICON
    site = tmp_path / "site"
    builder.build(folder, _settings(folder), site)
    assert (site / builder.SITE_ICON).is_file()


def test_an_icon_the_repository_lacks_is_dropped(tmp_path):
    """§ 4.3 step 3: an identity naming an icon over a repository holding no
    site-icon.png keeps no icon name, so the next build does not stop."""
    github, _ = _published(tmp_path)
    held = github.holds()
    del held[builder.SITE_ICON]
    github.commit_files(held)
    folder = _empty_store(tmp_path)
    _take_in(folder, github)
    assert store.read_identity(folder).icon == ""
    assert builder.SITE_ICON not in store.list_photographs(folder)
    builder.build(folder, _settings(folder), tmp_path / "site")


# ----------------------------------------------------------------- INV-3 ---


def test_a_take_in_needs_an_empty_store(tmp_path):
    """INV-3. Breaks when the check is dropped, or tested after the first
    write."""
    github, _ = _published(tmp_path)
    folder = _empty_store(tmp_path)
    store.write(folder, store.Entry(
        slug="mine", title="Mine", date=datetime(2020, 1, 1), categories=(), tags=(),
        body="His own.", extra=()), draft=True)
    found = takein.look(folder, _settings(folder), KEY, transport=github)
    before = _held(folder)
    with pytest.raises(takein.TakeInStopped):
        takein.take_in(folder, _settings(folder), KEY, found.commit, transport=github)
    assert _held(folder) == before


def test_a_site_that_arrives_during_the_fetch_stops_the_take_in(tmp_path, monkeypatch):
    """INV-3. Breaks when the empty-Store check is not asked again after the
    fetch, which holds no lock, so a site saved meanwhile is written over.
    The look's copy is forgotten, so the take-in fetches."""
    github, _ = _published(tmp_path)
    folder = _empty_store(tmp_path)
    found = takein.look(folder, _settings(folder), KEY, transport=github)
    takein.forget_look(folder)
    fetched = publisher.fetch_state

    def fetch_then_a_site_arrives(*args, **kwargs):
        answer = fetched(*args, **kwargs)
        store.write(folder, store.Entry(
            slug="mine", title="Mine", date=datetime(2020, 1, 1), categories=(), tags=(),
            body="His own.", extra=()), draft=True)
        return answer

    monkeypatch.setattr(publisher, "fetch_state", fetch_then_a_site_arrives)
    with pytest.raises(takein.TakeInStopped):
        takein.take_in(folder, _settings(folder), KEY, found.commit, transport=github)
    assert set(_held(folder)) == {"drafts/mine.txt"}, _held(folder)


# ---------------------------------------------------------------- INV-11 ---


def _before_identities(tmp_path: Path) -> _Repository:
    """A site published before PRESS-0213: its identity file taken out."""
    github, _ = _published(tmp_path, icon=False)
    held = github.holds()
    del held[f"content/{store.IDENTITY_FOLDER}/{store.IDENTITY_FILE}"]
    github.commit_files(held)
    return github


def test_a_site_from_before_identities_comes_in(tmp_path, monkeypatch):
    """INV-11. Breaks when `made_here` reads the identity alone."""
    github = _before_identities(tmp_path)
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    with _setup(folder, github) as browser:
        page = _walk_to(browser, "site")
        done = _next(browser, page)
    assert _step(done) is None and settings.path_for(folder).exists(), done
    assert store.list_slugs(folder, draft=False) == ("hello",)
    assert store.read_identity(folder) is None


# ----------------------------------------------------------------- INV-2 ---


# INV-2 is narrowed by PRESS-0210 INV-14, whose test keeps its name, below.


# ----------------------------------------------------------------- INV-5 ---


def test_looking_writes_nothing(tmp_path, monkeypatch):
    """INV-5. Breaks when `look` fills the Store, or the site step's body
    does."""
    github, _ = _published(tmp_path)
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    with _setup(folder, github) as browser:
        before = _held(folder)
        page = _walk_to(browser, "site")
        assert "A Journal" in page
        assert _held(folder) == before
        browser.get()                             # shown again
        assert _held(folder) == before


def test_the_site_step_shows_the_state_the_pages_step_read(tmp_path, monkeypatch):
    """PRESS-0461, § 4.2: a commit names one state, so the site step, shown
    and shown again, does not download what the pages step read. Breaks when
    `look` fetches a commit it has just read."""
    github, _ = _published(tmp_path)
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    published = len(github.calls)       # the fixture's own publish reads the tree too
    with _setup(folder, github) as browser:
        page = _walk_to(browser, "site")
        assert "A Journal" in page
        assert "A Journal" in browser.get()[1]
    listings = [url for _method, url, _key in github.calls[published:]
                if "/git/trees/" in url and "recursive=1" in url]
    assert len(listings) == 1, listings


# ----------------------------------------------------------------- INV-6 ---


def test_the_state_shown_is_the_state_taken(tmp_path, monkeypatch):
    """INV-6. Breaks when `take_in` calls `fetch_state` with no commit."""
    github, _ = _published(tmp_path)
    shown = github.holds()
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    with _setup(folder, github) as browser:
        page = _walk_to(browser, "site")
        moved = dict(shown)
        moved["content/published/later.txt"] = moved["content/published/hello.txt"].replace(
            b"Slug: hello", b"Slug: later")
        github.commit_files(moved)
        done = _next(browser, page)
    assert _step(done) is None and settings.path_for(folder).exists(), done
    assert store.list_slugs(folder, draft=False) == ("hello",)


def test_finish_takes_in_the_state_the_pages_step_read(tmp_path, monkeypatch):
    """PRESS-0489, § 4.3: Finish writes the copy the pages step fetched, and
    the copy is gone once the take-in lands. Breaks when `take_in` fetches a
    commit `look` holds, or leaves the held copy behind."""
    github, _ = _published(tmp_path)
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    with _setup(folder, github) as browser:
        page = _walk_to(browser, "site")
        github.calls.clear()
        done = _next(browser, page)
    assert _step(done) is None and settings.path_for(folder).exists(), done
    assert not [url for _method, url, _key in github.calls
                if "/git/blobs/" in url or "recursive=1" in url], github.calls
    assert store.list_slugs(folder, draft=False) == ("hello",)
    assert not any((folder / pressless_import.IMPORT_FOLDER).glob("looked*"))


# ----------------------------------------------------------------- INV-7 ---


def test_a_failed_take_in_leaves_nothing(tmp_path, monkeypatch):
    """INV-7. Breaks when a write records no reversal, or a placed photograph
    is left behind."""
    github, _ = _published(tmp_path)
    keep = photographs.keep
    for failing in ("photograph", "settings"):
        folder = _empty_store(tmp_path, failing)
        _Store(monkeypatch)
        kept: list[str] = []

        # The fixture's photographs are the web copy and the icon, so the
        # second photograph placed is the last.
        def last_fails(path_for, data, named, kept=kept, failing=failing):
            photograph = path_for("x").parent.name == store.PHOTOGRAPHS_FOLDER
            if photograph and failing == "photograph" and len(kept) == 1:
                raise store.StoreError("the disk refused the last photograph")
            name = keep(path_for, data, named)
            if photograph:
                kept.append(name)
            return name

        def save_fails(*args, **kwargs):
            raise settings.SettingsError("the settings file could not be written")

        with monkeypatch.context() as patched, _setup(folder, github) as browser:
            page = _walk_to(browser, "site")
            before = _held(folder)
            patched.setattr(photographs, "keep", last_fails)
            if failing == "settings":
                patched.setattr(settings, "save", save_fails)
            after = _next(browser, page)
        assert _step(after) == "site", failing
        assert len(kept) == (1 if failing == "photograph" else 2), failing
        assert _held(folder) == before, failing
        assert not settings.path_for(folder).exists(), failing


# ----------------------------------------------------------------- INV-9 ---


def test_the_screen_says_what_stays_behind(tmp_path, monkeypatch):
    """INV-9. Breaks when a refused name is dropped without being listed."""
    github, _ = _published(tmp_path)
    left = ("photographs/old/beach.jpg", "files/old/notes.pdf",
            "content/posts/hello.md", "content/published/notes.md")
    github.commit_files({**github.holds(), **{path: b"left" for path in left}})
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    with _setup(folder, github) as browser:
        page = _walk_to(browser, "site")
    found = takein.look(_empty_store(tmp_path, "looked"), _settings(folder), KEY,
                        transport=github)
    assert sorted(found.left) == sorted(left)
    for path in left:
        assert path in page, path
    for said in ALWAYS_SAID:
        assert said in page, said


# Every Settings field, by who fills it after a take-in: setup itself, or the
# person, in Settings. The second kind the site step must name, and where the
# Builder reads one, say that the next publish leaves it off the site.
MADE_BY_SETUP = {"site_folder", "repository", "site_address", "untouchable", "credentials",
                 "host", "netlify_site"}     # PRESS-0354: a take-in is a GitHub site's
SET_AGAIN = {"daily_prompt_filter": "Daily Prompt filter",
             "analytics_property_id": "Analytics property",
             "measurement_id": "measurement id",
             "votes": "Like and Dislike buttons",
             "youtube_channel": "YouTube channel"}


def test_every_setting_left_behind_is_named():
    """INV-9's settings half. Breaks when a Settings field is added and the
    take-in screen does not say it must be set again -- found by hand on
    2026-11-03, when a publish after a take-in dropped the Like and Dislike
    buttons with no word of warning."""
    fields = {field.name for field in dataclasses.fields(settings.Settings)}
    assert fields == MADE_BY_SETUP | set(SET_AGAIN), (
        "a new Settings field: add it to MADE_BY_SETUP or SET_AGAIN")
    said = words.say("setup.takein.never.settings")
    for name in SET_AGAIN.values():
        assert name in said, name
    assert "next publish" in said


# ----------------------------------------------------------------- INV-1 ---


def test_a_take_in_writes_nothing_to_github(tmp_path, monkeypatch):
    """INV-1. Breaks when any step adopts the repository by writing to it -- a
    `.nojekyll`, a starter, a publish."""
    from test_setup import _Clock
    github, _ = _published(tmp_path)
    github.calls.clear()                          # the fixture's own publish
    folder = _empty_store(tmp_path, "setup")
    _app(monkeypatch)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    with _setup(folder, github, clock=_Clock()) as browser:
        seen, done = _walk(browser)
    assert seen[-3:] == ["repository", "pages", "site"], seen
    assert _step(done) is None and settings.path_for(folder).exists(), done
    assert store.list_slugs(folder, draft=False) == ("hello",)
    assert github.repository_writes() == []
    assert [write for write in github.writes() if write[1].startswith("/")] == [
        ("POST", "/user/repos")]


# ---------------------------------------------------------------- INV-12 ---


def test_only_a_take_in_deletes_a_photograph(tmp_path):
    """INV-12. Breaks when another module deletes a photograph through it."""
    # Both packages: pressless_import writes photographs too.
    source = Path(takein.__file__).parent.parent
    callers = set()
    for path in (*(source / "pressless").rglob("*.py"),
                 *(source / "pressless_import").rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Attribute) and node.attr == "unplace_photograph":
                callers.add(path.name)
            if isinstance(node, ast.Name) and node.id == "unplace_photograph":
                callers.add(path.name)
    assert callers == {"takein.py"}
    folder = _empty_store(tmp_path)
    name = photographs.add(folder, PHOTOGRAPH, _picture("JPEG", "teal"))
    with pytest.raises(store.StoreError):
        store.move_to_bin(folder, store.photograph_path_for(folder, name))
    store.unplace_photograph(folder, name)
    assert store.list_photographs(folder) == ()


def test_found_counts_what_came_across(tmp_path):
    """§ 4.2's counts, which the site step and the done page show."""
    github, published = _published(tmp_path)
    found = takein.look(_empty_store(tmp_path), _settings(published), KEY, transport=github)
    assert dataclasses.replace(found, commit="", left=()) == takein.Found(
        commit="", made_here=True, entries=1,
        pages=len(store.list_html(published, store.PAGES_FOLDER)), comments=1,
        photographs=1, files=1, identity=store.read_identity(published), left=())


# --------------------------------------------- a site Pressless did not make ---
# PRESS-0210 § 4.11, from docs/specs/PRESS-0210-folder-of-pages.md § 5.


TOOL_REFUSED = "what a tool builds a site from"
_INDEX = (b'<html><head><title>Plain Site</title><link rel="stylesheet" href="style.css">'
          b'</head><body><a href="about.html">About</a><a href="downloads/tool.exe">Tool</a>'
          b'<a href="sitemap.xml">Map</a><img src="images/pic.png" alt=""></body></html>')
PLAIN = {
    "CNAME": b"example.org\n",
    "README.md": b"# Mine\n",
    "google123.html": b"google-site-verification: google123.html",
    "index.html": _INDEX,
    "about.html": b"<html><head><title>About</title></head><body><p>About</p></body></html>",
    "team/index.html": b"<html><head><title>T</title></head><body><p>Team</p></body></html>",
    "sitemap.xml": b"<urlset/>",
    "downloads/tool.exe": b"MZ",
    "style.css": b"body { color: red; }",
}


def _plain_repository(**kwargs) -> _Repository:
    return _Repository({**PLAIN, "images/pic.png": _picture("PNG", "teal"),
                        "images/old.exe": b"MZ"}, **kwargs)


def _finished(tmp_path: Path, monkeypatch, github: _Repository) -> Path:
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    with _setup(folder, github) as browser:
        done = _next(browser, _walk_to(browser, "site"))
    assert _step(done) is None and settings.path_for(folder).exists(), done
    return folder


def test_a_plain_site_goes_on_and_writes_nothing_to_github(tmp_path, monkeypatch):
    """INV-13. Breaks when a step adopts the repository by writing to it."""
    from test_setup import _Clock
    github = _plain_repository(pages="off")
    github.calls.clear()
    folder = _empty_store(tmp_path, "setup")
    _app(monkeypatch)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    with _setup(folder, github, clock=_Clock()) as browser:
        seen, done = _walk(browser)
    assert seen[-3:] == ["repository", "pages", "site"], seen
    assert _step(done) is None and settings.path_for(folder).exists(), done
    assert github.repository_writes() == [
        ("PUT", f"{REPOSITORY}contents/.nojekyll"), ("POST", f"{REPOSITORY}pages")]
    assert set(store.list_html(folder, store.PAGES_FOLDER)) == {"index", "about", "team"}
    assert "Plain Site" in done or store.read_identity(folder).name == "Plain Site"


@pytest.mark.parametrize(("files", "goes_on"), [
    ({**SEED, "content/posts/hello.md": b"---\ntitle: Hello\n---\nWords.\n",
      "content/published/hello.md": b"Not a Store file.\n"}, False),
    ({**SEED, "_config.yml": b"title: Mine\n", "index.md": b"# Home\n"}, False),
    ({**SEED, "index.html": b"---\nlayout: home\n---\n<p>Home</p>"}, False),
    ({**SEED, ".nojekyll": b"", "index.html": b"---\nlayout: home\n---\n<p>Home</p>"}, True),
    ({**SEED, "README.md": b"# A new one\n"}, True),
])
def test_a_site_made_elsewhere_is_refused(tmp_path, monkeypatch, files, goes_on):
    """INV-14, which narrows PRESS-0218 INV-2. Breaks when `built_by_a_tool` reads
    only `_config.yml`, or ignores `.nojekyll`, or `made_here` tests for a
    `content/` folder alone."""
    github = _Repository(files, pages="off")
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    with _setup(folder, github) as browser:
        page = _walk_to(browser, "pages")
        after = _next(browser, page)
    if goes_on:
        assert _step(after) == "site", after
    else:
        assert _step(after) == "pages" and TOOL_REFUSED in after, after
        assert github.repository_writes() == []
        assert github.pages == "off"


def test_the_screen_says_what_a_publish_will_change(tmp_path, monkeypatch):
    """INV-15. Breaks when a `left` path is dropped without being named, or the
    step's body writes to the Store."""
    github = _plain_repository()
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    with _setup(folder, github) as browser:
        before = _held(folder)
        page = _walk_to(browser, "site")
        assert _held(folder) == before
        browser.get()
        assert _held(folder) == before
    for path in ("CNAME", "README.md", "google123.html", "sitemap.xml", "downloads/tool.exe",
                 "images/old.exe"):
        assert path in page, path
    for changed in ("about.html", "team", "index.html", "images", "style.css"):
        assert changed in page, changed
    assert "history" in page and "Nothing on GitHub changes" in page
    assert "index.html links to sitemap.xml" in page, page
    assert "links to downloads/tool.exe" not in page, "that one stays on GitHub"


def test_what_was_not_carried_stays_untouchable(tmp_path, monkeypatch):
    """INV-16. Breaks when the list is `untouchable(entries)` unchanged, so
    `about.html` keeps its old page for good."""
    github = _plain_repository()
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    with _setup(folder, github) as browser:
        page = _walk_to(browser, "site")
        assert re.search(r"sitemap\.xml", page)
        done = _next(browser, page)
    assert _step(done) is None, done
    assert "came in" in done and "report.txt" not in done.split("came in")[0]
    final = settings.load(folder)
    kept = {entry.rstrip("/") for entry in final.untouchable}
    assert {"CNAME", "README.md", "google123.html", "downloads"} <= kept, kept
    assert not kept & {"about.html", "images", "team", "style.css", "sitemap.xml", "index.html"}
    assert (folder / "import" / "report.txt").is_file()

    publishing.publish(folder, final, KEY, entry=None, transport=github)
    held = github.holds()
    assert held["CNAME"] == PLAIN["CNAME"] and held["README.md"] == PLAIN["README.md"]
    assert held["downloads/tool.exe"] == b"MZ"
    assert b'url=pages/about.html' in held["about.html"]
    assert b'url=../pages/team.html' in held["team/index.html"]
    assert "images/pic.png" not in held and "photographs/pic.png" in held
    assert "images/old.exe" not in held, "the screen named it as going"
    assert "style.css" not in held and b"color: red" in held["look/style.css"]


def test_a_brought_in_site_comes_back_with_its_forwards(tmp_path, monkeypatch):
    """INV-12. Breaks when `_Build.content` lacks the file, so a take-in on
    another computer forgets every old address."""
    github = _plain_repository()
    folder = _finished(tmp_path, monkeypatch, github)
    forwards = store.read_address_forwards(folder)
    assert forwards["about.html"] == "about"
    publishing.publish(folder, settings.load(folder), KEY, entry=None, transport=github)

    other = _empty_store(tmp_path, "other")
    found = takein.look(other, _settings(other), KEY, transport=github)
    assert found.made_here
    takein.take_in(other, _settings(other), KEY, found.commit, transport=github)
    assert store.read_address_forwards(other) == forwards
    entries = publisher.root_entries(_settings(other), KEY, github)
    assert "about.html" in entries
    listed = {entry.rstrip("/") for entry in setup.untouchable(entries, (), other)}
    assert not listed & {"about.html", "team"}, listed
    assert "CNAME" in listed


def test_finish_again_saves_without_a_second_bring(tmp_path, monkeypatch):
    """INV-17: failing the save once, and in a second run stopping at the moves
    and calling pressless_import.finish: the next press sends no fetch, and
    Settings saves. Breaks when a second press is stopped by store.holds_a_site."""
    for failing in ("save", "moves"):
        github = _plain_repository()
        folder = _empty_store(tmp_path, failing)
        _Store(monkeypatch)
        with _setup(folder, github) as browser:
            page = _walk_to(browser, "site")

            def save_fails(*args, **kwargs):
                raise settings.SettingsError("the settings file could not be written")

            def moves_stop(at, real=pressless_import.finish):
                # Once the moves have begun; `recover`, asking first, finds none.
                return "the moves stopped" if (
                    at / "import" / "moving").exists() else real(at)

            with monkeypatch.context() as patched:
                if failing == "save":
                    patched.setattr(settings, "save", save_fails)
                else:
                    patched.setattr("pressless_import._bring.finish", moves_stop)
                after = _next(browser, page)
            assert _step(after) == "site", failing
            assert not settings.path_for(folder).exists(), failing
            if failing == "moves":
                assert pressless_import.finish(folder) is None
            assert store.holds_a_site(folder), failing

            github.calls.clear()
            done = _next(browser, after)
        assert _step(done) is None and settings.path_for(folder).exists(), (failing, done)
        assert not [url for _method, url, _auth in github.calls if "git/blobs/" in url], failing
        assert set(store.list_html(folder, store.PAGES_FOLDER)) == {"index", "about", "team"}


def test_another_repository_after_a_bring_is_a_stop(tmp_path, monkeypatch):
    """§ 6: back, and another state: the Store holds a site, and nothing is mixed."""
    github = _plain_repository()
    folder = _empty_store(tmp_path, "setup")
    pressless_import.bring_in_folder(_written(tmp_path / "other", {"index.html": b"<p>A</p>"}),
                                     folder, commit="a-commit-from-elsewhere")
    found, commit = takein.look_folder(folder, _settings(folder), KEY, transport=github)
    assert found.pages
    with pytest.raises(pressless_import.ImportStopped):
        takein.bring_folder(folder, _settings(folder), KEY, commit, transport=github)
    assert store.list_html(folder, store.PAGES_FOLDER) == ("index",)


def test_the_state_shown_is_the_state_brought_in(tmp_path, monkeypatch):
    """§ 4.11: what is written is what was shown, though GitHub moved on, and a
    held folder gone is fetched again at that commit."""
    github = _plain_repository()
    folder = _empty_store(tmp_path, "setup")
    _Store(monkeypatch)
    with _setup(folder, github) as browser:
        page = _walk_to(browser, "site")
        github.commit_files({**github.holds(), "later.html": b"<p>Later</p>"})
        shutil.rmtree(folder / "import" / "folder")
        done = _next(browser, page)
    assert _step(done) is None, done
    assert "later" not in store.list_html(folder, store.PAGES_FOLDER)
    assert "about" in store.list_html(folder, store.PAGES_FOLDER)


def _written(folder: Path, files: dict[str, bytes]) -> Path:
    for path, data in files.items():
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_bytes(data)
    return folder


# ------------------------------------------------- a folder held open (Windows) ---


def test_a_fetch_area_held_open_after_a_look_never_replaces_its_answer(tmp_path, monkeypatch):
    """Windows: a file another program holds in the fetch area survives the
    closing empty. Breaks when that empty's FetchAreaInUse escapes, so a look
    that worked reads as failed; the next fetch empties the area again."""
    github, _ = _published(tmp_path)
    folder = _empty_store(tmp_path, "looked")
    real = undo.empty_fetch
    calls: list[Path] = []

    def held_open(fetch: Path) -> None:
        calls.append(fetch)
        if len(calls) > 1:
            raise undo.FetchAreaInUse("held open")
        real(fetch)

    monkeypatch.setattr(undo, "empty_fetch", held_open)
    found = takein.look(folder, _settings(folder), KEY, transport=github)
    assert found.made_here and len(calls) == 2


def test_a_held_folder_that_cannot_be_emptied_is_never_read_again(tmp_path, monkeypatch):
    """Windows: a file held open in import/folder/ survives being forgotten.
    Breaks when the next look fetches on top of it, so a page from the
    repository read before is brought in with the new one."""
    github = _plain_repository()
    folder = _empty_store(tmp_path, "setup")
    stale = folder / pressless_import.IMPORT_FOLDER / pressless_import.FOLDER / "old.html"
    stale.parent.mkdir(parents=True)
    stale.write_text("<p>Old</p>", encoding="utf-8")
    monkeypatch.setattr(shutil, "rmtree", lambda path, ignore_errors=False: None)
    with pytest.raises(undo.FetchAreaInUse):
        takein.look_folder(folder, _settings(folder), KEY, transport=github)


def test_a_kept_look_that_cannot_be_emptied_is_never_taken_in(tmp_path, monkeypatch):
    """PRESS-0489, Windows: a file held open in import/looked/ survives being
    forgotten. Breaks when the next look keeps its copy on top of it, or
    `take_in` reads it, so a file from the state read before comes in."""
    github, _ = _published(tmp_path)
    folder = _empty_store(tmp_path)
    stale = folder / pressless_import.IMPORT_FOLDER / "looked" / "content" / "published"
    stale.mkdir(parents=True)
    (stale / "old.txt").write_text("Title: Old\nSlug: old\n\nOld.", encoding="utf-8")
    real = shutil.rmtree

    def held_open(path, ignore_errors=False):
        if Path(path).name != "looked":
            real(path, ignore_errors=ignore_errors)

    monkeypatch.setattr(shutil, "rmtree", held_open)
    found = takein.look(folder, _settings(folder), KEY, transport=github)
    assert not (folder / pressless_import.IMPORT_FOLDER / "looked.json").exists()
    github.calls.clear()
    takein.take_in(folder, _settings(folder), KEY, found.commit, transport=github)
    assert [url for _method, url, _key in github.calls if "/git/blobs/" in url]
    assert store.list_slugs(folder, draft=False) == ("hello",)
