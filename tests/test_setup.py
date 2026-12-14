# Setup: the publishing key once, and the same page as Settings (PRESS-0021).
#
# Each test names the invariant it holds, from docs/specs/PRESS-0021-setup.md
# § 5. Words and names the page must carry are written out here rather than
# imported from setup.py: shared, they would compare the module against itself
# (the trap CLAUDE.md records for test_settings.py).
#
# Every server is started inside the test that uses it, never in a fixture, so
# a red run against a stub fails in the test body for the stub's reason. The
# credential store is always a recording double: Windows CI refuses the file
# store, and no test may touch the machine's real keyring (spec § 5).
from __future__ import annotations

import contextlib
import dataclasses
import inspect
import json
import re
import urllib.parse
from collections.abc import Iterator
from pathlib import Path

import pytest
from _face_session import Browser
from test_netlify import SITE as NETLIFY_SITE
from test_netlify_signin import PASS as NETLIFY_PASS
from test_netlify_signin import _Netlify, _return

from pressless import (
    builder,
    credentials,
    editor,
    face,
    face_style,
    github_setup,
    github_signin,
    look_screen,
    netlify,
    netlify_signin,
    overview,
    publisher,
    settings,
    setup,
    shortcuts,
    sites,
    starter,
    store,
    takein,
    undo,
    words,
)
from pressless import look as starter_look

KEY_NOUN = "your publishing key"
SENTINEL_KEY = "ghp_SENTINELkey0123456789abcdef"
LOG_NAME = "pressless.log"

# A repository holding files but no site: a root naming `content` or a front
# page is one setup takes in or refuses (PRESS-0218), which tests/test_takein.py
# holds. robots.txt is Builder output, so the untouchable list still drops one.
ROOT = ("CNAME", "assets", "robots.txt")
DERIVED = ("CNAME", "assets")

ADDRESS = "https://example.org"

ANSWERS = {
    "repository": "owner/owner.github.io",
    "site_name": "A Journal",
    "site_address": ADDRESS,
    "daily_prompt_filter": "",
    "key": SENTINEL_KEY,
}


class _GitHub:
    """A recording double for the Publisher's Transport, answering by URL.

    `refuse` maps a URL substring to the status that address answers with.
    Everything else answers as a public repository `owner/owner.github.io`
    whose root holds `root`, under the account `owner`. `pages` is "root"
    (on, serving the main branch's root), "elsewhere" (on, serving /docs) or
    "off"; switching it on makes it "root" (PRESS-0212 § 4.5).
    """

    def __init__(self, root: tuple[str, ...] = ROOT, refuse: dict[str, int] | None = None,
                 pages: str = "root"):
        self.root = root
        self.refuse = refuse or {}
        self.pages = pages
        self.calls: list[tuple[str, str, str]] = []

    def request(self, method: str, url: str, body: bytes | None,
                headers: dict[str, str]) -> tuple[int, dict[str, str], bytes]:
        self.calls.append((method, url, headers.get("Authorization", "")))
        for fragment, status in self.refuse.items():
            if fragment in url:
                return status, {}, b'{"message": "refused"}'
        path = url.removeprefix(publisher.API)
        if method == "GET" and path == "/users/owner":
            return 200, {}, b'{"login": "owner"}'
        if method == "GET" and path == "/repos/owner/owner.github.io":
            return 200, {}, b'{"default_branch": "main", "private": false}'
        if path == "/repos/owner/owner.github.io/pages":
            if method == "POST":
                self.pages = "root"
                return 201, {}, b"{}"
            if self.pages == "off":
                return 404, {}, b'{"message": "Not Found"}'
            source = {"branch": "main", "path": "/docs" if self.pages == "elsewhere" else "/"}
            return 200, {}, json.dumps({"html_url": ADDRESS, "build_type": "legacy",
                                        "source": source}).encode()
        if method == "PUT" and path.endswith("/contents/.nojekyll"):
            return 201, {}, b'{"commit": {"sha": "c1"}}'
        if url.endswith("/commits/HEAD"):
            return 200, {}, json.dumps({"sha": "abc123"}).encode()
        if "/git/trees/abc123" in url:
            tree = [{"path": name, "type": "blob"} for name in self.root]
            return 200, {}, json.dumps({"tree": tree}).encode()
        return 404, {}, b'{"message": "Not Found"}'

    def wait(self, seconds: float) -> None:
        return None

    def writes(self) -> list[tuple[str, str]]:
        return [(method, url.removeprefix(publisher.API))
                for method, url, _auth in self.calls if method != "GET"]


class _Store:
    """Recording doubles for credentials.choose, read and write."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, *, answers: str = "keyring",
                 saved_key: str = SENTINEL_KEY,
                 choose_raises: Exception | None = None,
                 read_raises: Exception | None = None,
                 write_raises: Exception | None = None) -> None:
        self.chosen = 0
        self.reads: list[tuple[str, str]] = []
        self.writes: list[tuple[str, str, str]] = []

        def choose() -> credentials.Choice:
            self.chosen += 1
            if choose_raises is not None:
                raise choose_raises
            return credentials.Choice(answers, f"{answers} double")

        def read(kind: str, folder: Path, account: str) -> str:
            self.reads.append((kind, account))
            if read_raises is not None:
                raise read_raises
            return saved_key

        def write(kind: str, folder: Path, account: str, secret: str) -> None:
            if write_raises is not None:
                raise write_raises
            self.writes.append((kind, account, secret))

        monkeypatch.setattr(credentials, "choose", choose)
        monkeypatch.setattr(credentials, "read", read)
        monkeypatch.setattr(credentials, "write", write)


class _Browser(Browser):
    def get(self, path: str = "/setup") -> tuple[int, str]:
        status, _, page = self.request("GET", path)
        return status, page

    def post(self, answers: dict[str, str], *, cookie: bool = True,
             origin: str | None = "own", path: str = "/setup") -> tuple[int, str]:
        status, _, page = self.request("POST", path, answers, cookie=cookie, origin=origin)
        return status, page


@contextlib.contextmanager
def _setup_page(folder: Path, github: _GitHub,
                places: shortcuts.Places | None = None,
                clock: _Clock | None = None, own: Path | None = None) -> Iterator[_Browser]:
    """With `clock`, the GitHub pass is registered too (PRESS-0231), over the
    same double. `own` is Pressless's own folder, where `folder` is one of
    its sites."""
    served = face.serve(folder)
    try:
        setup.register(served, folder, own=own, transport=github,
                       shortcut_places=lambda: places)
        if clock is not None:
            github_setup.register(served, folder, transport=github, clock=clock)
        yield _Browser(served)
    finally:
        served.stop()


def _answers(**changes: str) -> dict[str, str]:
    return {**ANSWERS, **changes}


# PRESS-0212: first run is a wizard. These walk it as a person would.

FIRST_RUN = {"account": "owner", "repository": "owner.github.io", "key": SENTINEL_KEY,
             "site_name": "A Journal", "site_description": "", "start": "", "look": "",
             "host": "github", "netlify_name": "sea-notes"}
STEP_FIELDS = {"welcome": (), "account": ("account",), "repository": ("repository",),
               "key": ("key",), "pages": (),
               "site": ("site_name", "site_description", "start", "look"),
               "signin": ("account",), "install": (),
               "host": ("host",), "netlify": (), "name": ("netlify_name",)}


def _step(page: str) -> str | None:
    """The wizard step a page shows, or None for a page that is no step."""
    found = re.search(r'name="step" value="([a-z]+)"', page)
    return found.group(1) if found else None


def _next(browser: _Browser, page: str, **changes: str) -> str:
    """Press Next on the step `page` shows, with FIRST_RUN's answers."""
    step = _step(page)
    assert step is not None, "not a wizard step"
    answers = {**FIRST_RUN, **changes}
    return browser.post({"step": step, "go": "next",
                         **{name: answers[name] for name in STEP_FIELDS[step]}})[1]


def _first_run(browser: _Browser, **changes: str) -> str:
    """Walk the wizard from where it stands until a step does not move on, or
    the wizard ends; the last page."""
    page = browser.get()[1]
    while _step(page) is not None:
        after = _next(browser, page, **changes)
        if _step(after) == _step(page):
            return after
        page = after
    return page


def _walk_to(browser: _Browser, step: str, **changes: str) -> str:
    """Walk the wizard to `step`'s page, from where it stands."""
    page = browser.get()[1]
    while _step(page) != step:
        assert _step(page) is not None, f"the wizard ended before {step}"
        after = _next(browser, page, **changes)
        assert _step(after) != _step(page), f"the wizard stayed on {_step(page)}"
        page = after
    return page


def _saved(folder: Path, **changes) -> settings.Settings:
    """Save a settings file in `folder`, as an earlier setup would have."""
    value = settings.Settings(
        site_folder=folder / "site",
        repository="owner/owner.github.io",
        site_address="https://example.org",
        daily_prompt_filter="",
        untouchable=DERIVED,
        credentials=settings.Credentials(store="keyring", github_account="github",
                                         google_account=None),
        analytics_property_id=None,
    )
    value = dataclasses.replace(value, **changes)
    settings.save(folder, value)
    return value


def _settings_file(folder: Path) -> Path:
    return folder / "settings.json"


def _offers_the_form(page: str) -> bool:
    return 'name="repository"' in page


def _hint_for(field: str, page: str) -> bool:
    """PRESS-0236: the hint opens in a box over the page, and the refused box
    is outlined, so nothing below it moves."""
    boxed = re.search(rf'<dialog class="message"[^>]*><div id="{field}-hint">', page)
    outlined = re.search(rf'name="{field}"[^>]*aria-invalid="true"', page)
    return boxed is not None and outlined is not None


def _key_inputs(page: str) -> list[str]:
    return re.findall(r"<input[^>]*name=\"key\"[^>]*>", page)


def _log(folder: Path) -> str:
    target = folder / LOG_NAME
    return target.read_text(encoding="utf-8") if target.exists() else ""


# --------------------------------------------------------------- INV-1 ----


def test_nothing_is_written_before_github_answers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-1, on Settings; the wizard's half is PRESS-0212 INV-6. Breaks when
    credentials.write moves ahead of root_entries, or the address check is
    dropped and the form reaches GitHub."""
    keyring = _Store(monkeypatch)
    _saved(tmp_path)
    before = _settings_file(tmp_path).read_bytes()

    github = _GitHub()
    with _setup_page(tmp_path, github) as browser:
        status, page = browser.post(_answers(site_address="ftp://example.org"))
    assert status == 200
    assert _offers_the_form(page) and _hint_for("site_address", page)
    assert github.calls == []

    github = _GitHub(refuse={"/commits/HEAD": 401})
    with _setup_page(tmp_path, github) as browser:
        status, page = browser.post(_answers())
    assert status == 200
    assert "GitHub would not accept your publishing key." in page
    assert github.calls, "the key never reached GitHub, so this proved nothing"

    github = _GitHub(refuse={"/commits/HEAD": 404})
    with _setup_page(tmp_path, github) as browser:
        status, page = browser.post(_answers())
    assert status == 200
    assert _offers_the_form(page) and _hint_for("repository", page)

    assert _settings_file(tmp_path).read_bytes() == before
    assert keyring.chosen == 0
    assert keyring.writes == []


# --------------------------------------------------------------- INV-2 ----


def test_the_settings_file_is_written_last(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-2. Breaks when save runs before the key is stored."""
    first = tmp_path / "choose-fails"
    first.mkdir()
    _Store(monkeypatch, choose_raises=credentials.CredentialError("locked"))
    with _setup_page(first, _GitHub()) as browser:
        _first_run(browser)
    assert not _settings_file(first).exists()

    second = tmp_path / "write-fails"
    second.mkdir()
    keyring = _Store(monkeypatch, write_raises=credentials.NoStore("none here"))
    with _setup_page(second, _GitHub()) as browser:
        _first_run(browser)
    assert keyring.chosen == 1, "the run never reached the store, so this proved nothing"
    assert not _settings_file(second).exists()

    third = tmp_path / "settings-write-fails"
    third.mkdir()
    _saved(third, untouchable=("OLD-ENTRY",))
    before = _settings_file(third).read_bytes()
    _Store(monkeypatch, write_raises=credentials.NoStore("none here"))
    with _setup_page(third, _GitHub()) as browser:
        browser.post(_answers(key="ghp_a-new-key"))
    assert _settings_file(third).read_bytes() == before


# --------------------------------------------------------------- INV-3 ----


def test_the_list_is_the_root_minus_what_the_builder_makes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """INV-3. Breaks when the comparison is exact, uses str.lower, or reads a
    copy of ROOT_OUTPUT."""
    root = ("Index.html", "content", "CNAME", "assets", ".nojekyll")
    assert setup.untouchable(root) == (".nojekyll", "CNAME", "assets")

    monkeypatch.setattr(builder, "ROOT_OUTPUT", ("straße", "extra"))
    assert setup.untouchable(("STRASSE", "extra", "CNAME")) == ("CNAME",)


# --------------------------------------------------------------- INV-4 ----


def test_an_unreadable_settings_file_is_left_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-4. Breaks when every SettingsError from load is treated as NotSetUp,
    or none is."""
    keyring = _Store(monkeypatch)

    refused = tmp_path / "refused"
    refused.mkdir()
    _saved(refused, repository="ownername")
    before = _settings_file(refused).read_bytes()
    github = _GitHub()
    with _setup_page(refused, github) as browser:
        _, shown = browser.get()
        browser.post(_answers())
        browser.post({"step": "welcome", "go": "next"})
    assert not _offers_the_form(shown) and _step(shown) is None
    assert _settings_file(refused).read_bytes() == before
    assert github.calls == []
    assert keyring.chosen == 0 and keyring.writes == []

    carried = tmp_path / "carried"
    carried.mkdir()
    _saved(carried, site_folder=Path("site"))
    with _setup_page(carried, _GitHub()) as browser:
        _, shown = browser.get()
    assert _step(shown) == "welcome"


# --------------------------------------------------------------- INV-5 ----


def test_setup_works_on_an_empty_install(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-5. Breaks when setup calls into the Store for anything but whether
    it holds a site and the identity it writes, with the starter box
    unticked. PRESS-0126 § 4.4 lets setup read the first, to offer the starter
    site; PRESS-0213 § 4.6 has it check and write the second, and PRESS-0227
    § 4.2 read it first, to keep the pictures a carried Store names. PRESS-0210
    § 4.10 has the untouchable list read the old addresses a build forwards."""
    touched: list[str] = []

    def refuse(name: str):
        def refused(*args, **kwargs):
            touched.append(name)
            raise AssertionError(f"setup called store.{name}")
        return refused

    for name, function in inspect.getmembers(store, inspect.isfunction):
        if (not name.startswith("_") and function.__module__ == store.__name__
                and name not in ("holds_a_site", "identity_problem", "write_identity",
                                 "identity_path_for", "read_identity",
                                 "read_address_forwards", "address_forwards_path_for")):
            monkeypatch.setattr(store, name, refuse(name))
    _Store(monkeypatch)

    with _setup_page(tmp_path, _GitHub()) as browser:
        _, shown = browser.get()
        _first_run(browser)
    assert _step(shown) == "welcome"
    assert touched == []
    assert settings.load(tmp_path).repository == "owner/owner.github.io"


# --------------------------------------------------------------- INV-6 ----


def test_the_key_is_never_shown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> None:
    """INV-6. Breaks when the re-rendered form fills the key box, or the done
    page echoes it."""
    cases = [
        ("success", _GitHub(), {}),
        ("refused site name", _GitHub(), {"site_name": " "}),
        ("refused key", _GitHub(refuse={"/commits/HEAD": 401}), {}),
    ]
    for label, github, changes in cases:
        folder = tmp_path / label.replace(" ", "-")
        folder.mkdir()
        _Store(monkeypatch)
        pages = []
        with _setup_page(folder, github) as browser:
            page = browser.get()[1]
            while _step(page) is not None:
                pages.append(page)
                after = _next(browser, page, **changes)
                if _step(after) == _step(page):
                    pages.append(after)
                    break
                page = after
            else:
                pages.append(page)
        captured = capfd.readouterr()
        for shown in pages:
            assert SENTINEL_KEY not in shown, label
            for box in _key_inputs(shown):
                assert "value=" not in box, label
        assert SENTINEL_KEY not in _log(folder), label
        assert SENTINEL_KEY not in captured.out + captured.err, label
    assert _settings_file(tmp_path / "success").exists(), "the success case did not succeed"


# --------------------------------------------------------------- INV-7 ----


def test_settings_never_asks_for_a_store_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-7. Breaks when Settings calls choose."""
    _saved(tmp_path, credentials=settings.Credentials(
        store="file", github_account="github", google_account=None))
    keyring = _Store(monkeypatch, answers="keyring")
    with _setup_page(tmp_path, _GitHub()) as browser:
        browser.post(_answers(key="ghp_a-new-key"))
    assert keyring.chosen == 0
    assert keyring.writes == [("file", "github", "ghp_a-new-key")]


# --------------------------------------------------------------- INV-8 ----


def test_an_empty_key_box_keeps_the_saved_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-8. Breaks when the empty string is stored as the key, or first run
    accepts one."""
    settings_path = tmp_path / "settings-page"
    settings_path.mkdir()
    _saved(settings_path)
    keyring = _Store(monkeypatch, saved_key="ghp_the-saved-key")
    github = _GitHub()
    with _setup_page(settings_path, github) as browser:
        browser.post(_answers(key=""))
    assert keyring.writes == []
    assert keyring.reads == [("keyring", "github")]
    assert github.calls and all(auth == "Bearer ghp_the-saved-key" for _, _, auth in github.calls)

    first_run = tmp_path / "first-run"
    first_run.mkdir()
    keyring = _Store(monkeypatch)
    github = _GitHub()
    with _setup_page(first_run, github) as browser:
        page = _first_run(browser, key="")
    assert _step(page) == "key" and _hint_for("key", page)
    assert all(auth == "" for _, _, auth in github.calls) and keyring.writes == []
    assert not _settings_file(first_run).exists()


# --------------------------------------------------------------- INV-9 ----


def test_settings_keeps_what_it_does_not_ask(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-9. Breaks when Settings builds the candidate from first-run
    defaults, which erases PRESS-0122's fields."""
    kept = settings.Credentials(store="file", github_account="publishing-key",
                                google_account="analytics")
    _saved(tmp_path, credentials=kept, analytics_property_id="123456789")
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        browser.post(_answers(key=""))
    loaded = settings.load(tmp_path)
    assert loaded.credentials == kept
    assert loaded.analytics_property_id == "123456789"


# -------------------------------------------------------------- INV-10 ----


def test_first_run_saves_a_file_that_loads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-10. Breaks when a value departs from § 4.5, save writes what load
    refuses, or the placeholder store is saved instead of Choice.store."""
    for answered in ("keyring", "file"):
        folder = tmp_path / answered
        folder.mkdir()
        _Store(monkeypatch, answers=answered)
        with _setup_page(folder, _GitHub()) as browser:
            _first_run(browser)
        assert settings.load(folder) == settings.Settings(
            site_folder=folder / "site",
            repository="owner/owner.github.io",
            site_address=ADDRESS,
            daily_prompt_filter="",
            untouchable=DERIVED,
            credentials=settings.Credentials(store=answered, github_account="github",
                                             google_account=None),
            analytics_property_id=None,
        ), answered
        assert store.read_identity(folder) == store.Identity("A Journal"), answered


# -------------------------------------------------------------- INV-12 ----


def test_a_malformed_key_is_refused_before_any_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-12. Breaks when the key check is dropped.

    A line break and a space are the spec's two cases, and both are
    whitespace. A control character and a non-ASCII letter are not, so they
    are what show the printable and ASCII halves of § 4.4's rule held."""
    for malformed in ("ghp_abc\ndef", "ghp_abc def", "ghp_abc\x00def", "ghp_abcédef"):
        folder = tmp_path / str(abs(hash(malformed)))
        folder.mkdir()
        _Store(monkeypatch)
        github = _GitHub()
        with _setup_page(folder, github) as browser:
            page = _first_run(browser, key=malformed)
        assert all(auth == "" for _, _, auth in github.calls), repr(malformed)
        assert _step(page) == "key" and _hint_for("key", page), repr(malformed)


# -------------------------------------------------------------- INV-13 ----


def test_a_credential_failure_names_the_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-13. Breaks when the failure escapes to the page catch, which names
    the Face's fallback noun instead."""
    first_run = tmp_path / "no-store"
    first_run.mkdir()
    _Store(monkeypatch, choose_raises=credentials.NoStore("none here"))
    with _setup_page(first_run, _GitHub()) as browser:
        page = _first_run(browser)
    assert KEY_NOUN in page
    assert "Setup cannot finish on this computer." in page

    settings_path = tmp_path / "not-stored"
    settings_path.mkdir()
    _saved(settings_path)
    _Store(monkeypatch, read_raises=credentials.NotStored("nothing here"))
    with _setup_page(settings_path, _GitHub()) as browser:
        _, page = browser.post(_answers(key=""))
    assert KEY_NOUN in page


# -------------------------------------------------------------- INV-14 ----


def test_setup_sits_behind_the_faces_boundary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """INV-14, on Settings; the wizard's is PRESS-0212 INV-12. Breaks when
    setup serves its own handler or never registers on the Face."""
    _Store(monkeypatch)
    _saved(tmp_path)
    store.write_identity(tmp_path, store.Identity("Before"))
    with _setup_page(tmp_path, _GitHub()) as browser:
        assert browser.post(_answers(key=""), cookie=False)[0] == 403
        assert browser.post(_answers(key=""), origin="http://pressless.example")[0] == 403
        assert store.read_identity(tmp_path).name == "Before"
        assert browser.post(_answers(key=""))[0] == 200
    assert store.read_identity(tmp_path).name == "A Journal"


# -------------------------------------------------------------- INV-15 ----


def test_the_filter_is_the_answer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """INV-15. Breaks when first run writes a default filter, or Settings
    carries the saved filter forward in place of the answer."""
    first_run = tmp_path / "first-run"
    first_run.mkdir()
    _Store(monkeypatch)
    with _setup_page(first_run, _GitHub()) as browser:
        _first_run(browser)
    assert settings.load(first_run).daily_prompt_filter == ""

    settings_path = tmp_path / "settings-page"
    settings_path.mkdir()
    _saved(settings_path, daily_prompt_filter="dailyprompt-*")
    with _setup_page(settings_path, _GitHub()) as browser:
        _, shown = browser.get("/setup/journal")
        assert 'value="dailyprompt-*"' in shown
        browser.post(_answers(key="", daily_prompt_filter="x-*"))
        assert settings.load(settings_path).daily_prompt_filter == "x-*"
        browser.post(_answers(key="", daily_prompt_filter=""))
    assert settings.load(settings_path).daily_prompt_filter == ""


# ------------------------------------------- PRESS-0127 INV-9: empty repo ----


class _EmptyGitHub(_GitHub):
    """A repository with no commits: GitHub answers the head read 409 with
    "Git Repository is empty." (measured 2026-09-18, PRESS-0127 § 2)."""

    def request(self, method: str, url: str, body: bytes | None,
                headers: dict[str, str]) -> tuple[int, dict[str, str], bytes]:
        if "/commits/" in url:
            self.calls.append((method, url, headers.get("Authorization", "")))
            return 409, {}, b'{"message": "Git Repository is empty."}'
        return super().request(method, url, body, headers)


def test_setup_finishes_against_an_empty_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """PRESS-0127 INV-9, which PRESS-0212 leaves to Settings. Breaks when
    root_entries raises on the empty answer, or Settings starts the
    repository itself."""
    _Store(monkeypatch)
    _saved(tmp_path)
    github = _EmptyGitHub()

    with _setup_page(tmp_path, github) as browser:
        status, page = browser.post(_answers(key=""))

    assert status == 200
    assert "Setup is done." in page
    assert settings.load(tmp_path).untouchable == ()
    assert github.calls, "setup never asked GitHub, so this proved nothing"
    assert github.writes() == []


# PRESS-0126 INV-6, INV-7, INV-8, INV-14 (docs/specs/PRESS-0126-starter-site.md
# § 4.4). The marker's name is written out rather than imported.


def _store_files(folder: Path) -> dict[str, bytes]:
    """Every file in a subfolder of `folder`: the Store, not settings, the log
    or the wizard's progress (PRESS-0212 § 4.2)."""
    return {p.relative_to(folder).as_posix(): p.read_bytes()
            for p in folder.rglob("*") if p.is_file() and p.parent != folder
            and p.relative_to(folder).parts[0] != "wizards"}


def test_the_starter_is_offered_only_on_an_empty_store(tmp_path, monkeypatch):
    """INV-6. Breaks when the box shows over an imported Store, or a forged
    post fills over one."""
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        empty = _walk_to(browser, "site")
    store.write_html(tmp_path, store.PAGES_FOLDER, "index", "<p>mine</p>\n")
    before = _store_files(tmp_path)
    with _setup_page(tmp_path, _GitHub()) as browser:
        held = browser.get()[1]
        _first_run(browser, start="starter")
    assert 'name="start"' in empty
    assert _step(held) == "site" and 'name="start"' not in held
    after = _store_files(tmp_path)
    after.pop("identity/identity.json")          # PRESS-0213: the site step writes it
    assert after == before
    assert not (tmp_path / "starter-unpublished").exists()


def test_the_chosen_look_is_the_one_filled(tmp_path, monkeypatch):
    """PRESS-0239: the site step offers every look, and the one chosen is
    the one the starter is filled with. Breaks when the choice is dropped on
    the way to the fill."""
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        site = _walk_to(browser, "site")
        _first_run(browser, start="starter", look="meadow")
    for look in starter.LOOKS:
        assert f'name="look" value="{look}"' in site, look
    expected = tmp_path / "expected"
    expected.mkdir()
    starter.fill(expected, "A Journal", "meadow")
    assert store.read_style_code(tmp_path) == store.read_style_code(expected)


def test_a_failed_fill_saves_nothing(tmp_path, monkeypatch):
    """INV-7. Breaks when the fill runs after the save."""
    _Store(monkeypatch)

    def refuse(folder, site_name, look="", *, code="en"):
        raise store.StoreError("the disk is full")

    monkeypatch.setattr(starter, "fill", refuse)
    with _setup_page(tmp_path, _GitHub()) as browser:
        page = _first_run(browser, start="starter")
    assert _step(page) == "site"
    assert not _settings_file(tmp_path).exists()


def test_an_unticked_box_fills_nothing(tmp_path, monkeypatch):
    """INV-8, and the ticked case beside it. Breaks when the fill ignores the box."""
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        _first_run(browser)
    assert not store.holds_a_site(tmp_path)
    assert settings.load(tmp_path).repository == "owner/owner.github.io"

    ticked = tmp_path / "ticked"
    ticked.mkdir()
    with _setup_page(ticked, _GitHub()) as browser:
        done = _first_run(browser, start="starter")
    assert store.holds_a_site(ticked)
    assert store.journal_on(ticked) is False
    assert (ticked / "starter-unpublished").exists()
    assert "starter site" in done


def test_the_look_is_builder_output():
    """INV-14. Breaks when "look" is not in ROOT_OUTPUT."""
    assert setup.untouchable(("look", "CNAME")) == ("CNAME",)


def test_files_is_builder_output():
    """PRESS-0197 INV-7. Breaks when "files" is not in ROOT_OUTPUT, a kept
    entry the root still holds is dropped, or one it no longer holds is kept."""
    assert setup.untouchable(("files", "CNAME")) == ("CNAME",)
    assert setup.untouchable(("files", "CNAME"), kept=("files",)) == ("CNAME", "files")
    assert setup.untouchable(("CNAME",), kept=("files",)) == ("CNAME",)


# PRESS-0199 INV-7, INV-8 (docs/specs/PRESS-0199-counting-code.md §§ 4.4, 4.5).


def test_switching_counting_on_adds_privacy_once(tmp_path, monkeypatch):
    """INV-7. Breaks when the link is inserted on every save, the user's
    Privacy page is replaced, or an empty Store is written to."""
    _Store(monkeypatch)
    site = tmp_path / "site-held"
    site.mkdir()
    _saved(site)
    starter.fill(site, "A Journal")
    with _setup_page(site, _GitHub()) as browser:
        browser.post(_answers(measurement_id="G-ABC123", key=""))
        browser.post(_answers(measurement_id="G-ABC123", key=""))
    assert settings.load(site).measurement_id == "G-ABC123"
    assert store.html_path_for(site, store.PAGES_FOLDER, "privacy").is_file()
    footer = store.read_html(store.html_path_for(site, store.FURNITURE_FOLDER, "footer"))
    assert footer.count("pages/privacy.html") == 1

    mine = tmp_path / "mine"
    mine.mkdir()
    _saved(mine)
    starter.fill(mine, "A Journal")
    store.write_html(mine, store.PAGES_FOLDER, "privacy", "<p>my own</p>\n")
    with _setup_page(mine, _GitHub()) as browser:
        browser.post(_answers(measurement_id="G-ABC123", key=""))
        first = store.read_html(store.html_path_for(mine, store.PAGES_FOLDER, "privacy"))
        browser.post(_answers(measurement_id="G-ABC123", key=""))
    # PRESS-0211 § 4.5: his page is kept, and gains the words it lacks, once.
    assert first.startswith("<p>my own</p>\n") and "Google Analytics" in first
    assert store.read_html(store.html_path_for(mine, store.PAGES_FOLDER, "privacy")) == first

    empty = tmp_path / "empty"
    empty.mkdir()
    _saved(empty)
    with _setup_page(empty, _GitHub()) as browser:
        browser.post(_answers(measurement_id="G-ABC123", key=""))
    assert settings.load(empty).measurement_id == "G-ABC123"
    assert not store.holds_a_site(empty)


def test_a_malformed_measurement_id_is_a_refused_answer(tmp_path, monkeypatch):
    """INV-8. Breaks when a malformed id reaches settings.save."""
    _Store(monkeypatch)
    _saved(tmp_path)
    before = _settings_file(tmp_path).read_bytes()
    with _setup_page(tmp_path, _GitHub()) as browser:
        _, page = browser.post(_answers(measurement_id="UA-1234", key=""))
    assert _hint_for("measurement_id", page)
    assert _settings_file(tmp_path).read_bytes() == before


# ------------------------------------------------------------ PRESS-0183 ----
# The menu entry and the desktop icon, offered once setup is done and kept in
# Settings. The shortcuts themselves are tests/test_shortcuts.py's.

SHORTCUTS = "/setup/shortcuts"


def _places(tmp_path: Path) -> shortcuts.Places:
    program = tmp_path / "apps" / "Pressless.AppImage"
    program.parent.mkdir(parents=True)
    program.write_bytes(b"not really an AppImage")
    (tmp_path / "Desktop").mkdir()
    return shortcuts.Places(
        windows=False, menu=tmp_path / "menu" / "pressless.desktop",
        desktop=tmp_path / "Desktop" / "pressless.desktop", program=program,
        working=program.parent, icon=None, icon_copy=tmp_path / "icon.png")


def _boxes(page: str) -> dict[str, bool]:
    """Each shortcut box on the page, and whether it is ticked."""
    return {name: "checked" in tag for tag, name in
            re.findall(r'(<input type="checkbox" name="(menu|desktop)"[^>]*>)', page)}


def test_first_run_offers_both_shortcuts_ticked(tmp_path, monkeypatch):
    """Breaks when the done page leaves the offer out, or offers it unticked."""
    _Store(monkeypatch)
    where = _places(tmp_path / "places")
    with _setup_page(tmp_path, _GitHub(), where) as browser:
        done = _first_run(browser)
    assert "Setup is done." in done
    assert _boxes(done) == {"menu": True, "desktop": True}
    assert f'action="{SHORTCUTS}"' in done
    assert shortcuts.present(where) == (False, False)   # offered, never assumed


def test_a_refused_answer_offers_no_shortcuts(tmp_path, monkeypatch):
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub(), _places(tmp_path / "places")) as browser:
        page = _first_run(browser, site_name=" ")
    assert _hint_for("site_name", page)
    assert _boxes(page) == {}


def test_settings_shows_the_shortcuts_as_they_are(tmp_path, monkeypatch):
    _Store(monkeypatch)
    _saved(tmp_path)
    where = _places(tmp_path / "places")
    shortcuts.apply(where, menu=True, desktop=False)
    with _setup_page(tmp_path, _GitHub(), where) as browser:
        _, page = browser.get("/setup/computer")
    assert _boxes(page) == {"menu": True, "desktop": False}


def test_every_settings_box_has_help_beside_it(tmp_path, monkeypatch):
    """PRESS-0228: each box on Settings has a "?" that opens a dialog of its
    own and never submits the form; the key's help is the wizard's steps.
    Walks every section screen that holds a form."""
    _Store(monkeypatch)
    _saved(tmp_path)
    every: list[str] = []
    with _setup_page(tmp_path, _GitHub()) as browser:
        for section in ("site", "address", "connection", "visitors", "journal"):
            _, page = browser.get(f"/setup/{section}")
            boxes = re.findall(
                r'<(?:input type="(?:text|password|hidden)"|select) name="([^"]+)"', page)
            assert boxes, f"{section} has no boxes"
            for name in boxes:
                assert re.search(
                    rf'<button type="button" class="help" data-help="{name}-help"',
                    page), f"{name} has no help button"
                assert f'<dialog id="{name}-help"' in page, f"{name} has no help dialog"
            assert page.count('class="help"') == len(boxes)
            every += boxes
            if section == "connection":
                assert setup._new_key() in page
    assert "key" in every and "repository" in every
    assert setup._new_key() in setup._show_key({}, None)


def test_the_key_steps_ask_for_administration(tmp_path, monkeypatch):
    """PRESS-0230: GitHub switches Pages on only for a key with Administration
    write, so the wizard's key step, Settings' help and the refusal name it."""
    assert "<b>Administration</b>" in setup._show_key({}, None)
    assert "<b>Administration</b>" in setup._settings_help("key")
    assert "Administration" in words.say("setup.hint.no_pages_write")


def test_setup_links_the_sites_address(tmp_path):
    """PRESS-0232. Breaks when the last step or the done page names the
    site's address without linking it, or links an address that is not
    http or https."""
    link = ('<a href="https://example.org" target="_blank" rel="noopener">'
            "https://example.org</a>")
    assert link in setup._show_site(tmp_path, {"site_address": "https://example.org"}, None)
    assert link in setup._done(_saved(tmp_path), None)
    shown = setup._show_site(tmp_path, {"site_address": "javascript:alert(1)"}, None)
    assert "<a href" not in shown.split("</p>", 1)[0]


def test_a_finished_setup_says_how_to_publish_the_starter(tmp_path, monkeypatch):
    """The done page leads on to Your site and says how the starter site first
    reaches the web; Your site says so too, until the first publish."""
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        done = _first_run(browser, start="starter")
    assert "Setup is done." in done and starter.unpublished(tmp_path)
    assert '<a href="/">Go to your site</a>' in done
    assert "<b>Press to site</b>" in done

    served = face.serve(tmp_path)
    try:
        setup.register(served, tmp_path, transport=_GitHub())
        editor.register(served, tmp_path)
        overview.register(served, tmp_path)
        browser = Browser(served)
        assert 'id="starter-unpublished"' in browser.request("GET", "/")[2]
        starter.mark_published(tmp_path)
        assert 'id="starter-unpublished"' not in browser.request("GET", "/")[2]
    finally:
        served.stop()


def test_a_development_run_offers_no_shortcuts(tmp_path, monkeypatch):
    _Store(monkeypatch)
    _saved(tmp_path)
    with _setup_page(tmp_path, _GitHub()) as browser:
        _, page = browser.get()
        status, said = browser.post({"menu": "on"}, path=SHORTCUTS)
    assert _boxes(page) == {}
    assert status == 200 and "file you downloaded" in said


def test_saving_the_boxes_makes_and_removes_the_shortcuts(tmp_path, monkeypatch):
    """Breaks when the ticks are not read, or removal is not offered."""
    _Store(monkeypatch)
    _saved(tmp_path)
    where = _places(tmp_path / "places")
    with _setup_page(tmp_path, _GitHub(), where) as browser:
        _, made = browser.post({"menu": "on", "desktop": "on"}, path=SHORTCUTS)
        assert shortcuts.present(where) == (True, True)
        _, again = browser.post({"menu": "on", "desktop": "on"}, path=SHORTCUTS)
        _, removed = browser.post({}, path=SHORTCUTS)
    assert "right-click it" in made          # how to pin it, since nothing pins for him
    assert "icon on your desktop" in made
    assert "Nothing needed changing" in again
    assert shortcuts.present(where) == (False, False)
    assert "no longer in your app menu" in removed
    assert "gone from your desktop" in removed


def test_a_shortcut_failure_is_the_faces_sentence(tmp_path, monkeypatch):
    _Store(monkeypatch)
    _saved(tmp_path)
    where = _places(tmp_path / "places")
    where.menu.parent.parent.mkdir(parents=True, exist_ok=True)
    where.menu.parent.write_text("a file where the menu folder goes", encoding="utf-8")
    with _setup_page(tmp_path, _GitHub(), where) as browser:
        _, page = browser.post({"menu": "on"}, path=SHORTCUTS)
    assert "could not change its shortcut" in page
    assert str(tmp_path) not in page


def test_the_shortcut_page_sits_behind_the_faces_boundary(tmp_path, monkeypatch):
    _Store(monkeypatch)
    _saved(tmp_path)
    where = _places(tmp_path / "places")
    with _setup_page(tmp_path, _GitHub(), where) as browser:
        assert browser.post({"menu": "on"}, cookie=False, path=SHORTCUTS)[0] == 403
        assert browser.post({"menu": "on"}, origin="http://pressless.example",
                            path=SHORTCUTS)[0] == 403
    assert shortcuts.present(where) == (False, False)


# ------------------------------------------------------------ PRESS-0212 ----
# The setup wizard (docs/specs/PRESS-0212-setup-wizard.md § 5). The pattern's
# own invariants, INV-1 to INV-4, are tests/test_wizard.py's.


def _progress(folder: Path) -> Path:
    return folder / "wizards" / "setup.json"


def test_the_key_never_reaches_the_progress_file(tmp_path, monkeypatch):
    """INV-5. Breaks when the wizard writes every posted field, or a step
    stores the key in its answers."""
    keyring = _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        page = _walk_to(browser, "pages")
    assert keyring.writes == [("keyring", "github", SENTINEL_KEY)], "no key was taken"
    held = _progress(tmp_path).read_text(encoding="utf-8")
    assert SENTINEL_KEY not in held
    assert "key" not in json.loads(held)["answers"]
    assert SENTINEL_KEY not in page


def test_the_key_is_stored_once_github_answers(tmp_path, monkeypatch):
    """INV-6. Breaks when write moves ahead of root_entries or pages, or the
    save sequence keeps step 3 or 4 of PRESS-0021 § 4.6."""
    keyring = _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        page = _first_run(browser, key="ghp_abc def")
    assert _step(page) == "key"
    with _setup_page(tmp_path, _GitHub(refuse={"/commits/HEAD": 401})) as browser:
        page = _first_run(browser)
    assert "GitHub would not accept your publishing key." in page
    with _setup_page(tmp_path, _GitHub(refuse={"/pages": 403})) as browser:
        page = _first_run(browser)
    assert _step(page) == "key" and _hint_for("key", page)
    assert keyring.chosen == 0 and keyring.writes == []

    with _setup_page(tmp_path, _GitHub()) as browser:
        done = _first_run(browser)
    assert "Setup is done." in done
    assert keyring.chosen == 1
    assert keyring.writes == [("keyring", "github", SENTINEL_KEY)]

    again = tmp_path / "back-to-the-key"
    again.mkdir()
    keyring = _Store(monkeypatch)
    with _setup_page(again, _GitHub()) as browser:
        pages = _walk_to(browser, "pages")
        key = browser.post({"step": _step(pages), "go": "back"})[1]
        assert _step(key) == "key" and "Leave the box empty" in key
        pages = _next(browser, key, key="")
        key = browser.post({"step": _step(pages), "go": "back"})[1]
        _first_run(browser, key="ghp_a-second-key")
    assert keyring.chosen == 1
    assert keyring.writes == [("keyring", "github", SENTINEL_KEY),
                              ("keyring", "github", "ghp_a-second-key")]
    assert _settings_file(again).exists()


def test_settings_are_written_last_by_the_wizard(tmp_path, monkeypatch):
    """INV-7. Breaks when any earlier step saves a partial Settings."""
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        page = browser.get()[1]
        while _step(page) != "site":
            assert not _settings_file(tmp_path).exists(), _step(page)
            page = _next(browser, page)

        def refuse(folder, value):
            raise settings.SettingsError("the disk is full")

        monkeypatch.setattr(settings, "save", refuse)
        page = _next(browser, page)
    assert _step(page) == "site"
    assert not _settings_file(tmp_path).exists()


def test_a_failed_save_over_a_carried_file_stays_on_site(tmp_path, monkeypatch):
    """INV-7 over a settings file carried from another machine, whose
    site_folder is refused, so first run starts with a file already there.
    Breaks when the wizard tells a failed save from a finished one by whether
    a settings file exists."""
    _saved(tmp_path)
    carried = json.loads(_settings_file(tmp_path).read_text(encoding="utf-8"))
    carried["site_folder"] = "site"            # not absolute here
    _settings_file(tmp_path).write_text(json.dumps(carried), encoding="utf-8")
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        page = _walk_to(browser, "site")

        def refuse(folder, value):
            raise settings.SettingsError("the disk is full")

        monkeypatch.setattr(settings, "save", refuse)
        page = _next(browser, page)
    assert _step(page) == "site", page
    assert "the disk is full" in page


def test_pages_is_left_as_github_has_it(tmp_path, monkeypatch):
    """INV-8. Breaks when the step always POSTs, overwrites an existing Pages
    source, or accepts a site served from somewhere Pressless does not publish."""
    _Store(monkeypatch)
    for state, moved, writes in (
        ("root", True, []),
        ("off", True, [("PUT", "/repos/owner/owner.github.io/contents/.nojekyll"),
                       ("POST", "/repos/owner/owner.github.io/pages")]),
        ("elsewhere", False, []),
    ):
        folder = tmp_path / state
        folder.mkdir()
        github = _GitHub(pages=state)
        with _setup_page(folder, github) as browser:
            pages = _walk_to(browser, "pages")
            after = _next(browser, pages)
        assert (_step(after) == "site") is moved, state
        assert github.writes() == writes, state
        if moved:
            assert ADDRESS in after, state
        else:
            # PRESS-0229: sent elsewhere, never told to re-point a live site.
            assert "choose a different, new repository" in after, state
            assert "Deploy from a branch" not in after, state


def test_setup_writes_only_what_pages_needs(tmp_path, monkeypatch):
    """INV-9. Breaks when a step writes another file, a branch or a setting,
    or sends the switch before the empty repository has its first commit."""
    _Store(monkeypatch)
    nojekyll = ("PUT", "/repos/owner/owner.github.io/contents/.nojekyll")
    switch = ("POST", "/repos/owner/owner.github.io/pages")
    for label, github, writes in (
        ("held", _GitHub(pages="off"), [nojekyll, switch]),
        ("empty", _EmptyGitHub(pages="off"), [nojekyll, switch]),
        ("served-as-is", _GitHub(root=(*ROOT, ".nojekyll"), pages="off"), [switch]),
        ("already-on", _GitHub(), []),
    ):
        folder = tmp_path / label
        folder.mkdir()
        with _setup_page(folder, github) as browser:
            done = _first_run(browser)
        assert "Setup is done." in done, label
        assert github.writes() == writes, label


def test_a_finished_setup_shows_settings(tmp_path, monkeypatch):
    """INV-11. Breaks when Done leaves the file, or /setup checks the progress
    file before settings.load."""
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        _first_run(browser)
        _, shown = browser.get()
        assert "<h1>Settings</h1>" in shown
        for section in ("site", "address", "connection", "visitors", "journal",
                        "computer"):
            assert f'href="/setup/{section}"' in shown, section
            assert browser.get(f"/setup/{section}")[0] == 200, section
        assert 'href="/assistant/setup"' in shown
    assert not _progress(tmp_path).exists()


def test_the_wizard_sits_behind_the_faces_boundary(tmp_path, monkeypatch):
    """INV-12. Breaks when the wizard is served by its own handler."""
    _Store(monkeypatch)
    step = {"step": "welcome", "go": "next"}
    with _setup_page(tmp_path, _GitHub()) as browser:
        assert browser.post(step, cookie=False)[0] == 403
        assert browser.post(step, origin="http://pressless.example")[0] == 403
        assert not _progress(tmp_path).exists()
        status, page = browser.post(step)
    assert status == 200 and _step(page) == "account"
    assert _progress(tmp_path).exists()


# ------------------------------------------------------ PRESS-0213 INV-4 ----
# docs/specs/PRESS-0213-site-identity.md § 4.3, § 4.6.


def _with_old_name(folder: Path, name: str = "Old", **raw) -> None:
    """A settings file as a Pressless from before PRESS-0213 left it."""
    _saved(folder)
    target = _settings_file(folder)
    data = json.loads(target.read_text(encoding="utf-8"))
    data.update(site_name=name, **raw)
    target.write_text(json.dumps(data), encoding="utf-8")


def _carried(folder: Path) -> dict:
    return json.loads(_settings_file(folder).read_text(encoding="utf-8"))


def test_the_name_is_carried_across_once(tmp_path, monkeypatch):
    """INV-4. Breaks when the key is retired before the identity is written,
    an existing identity is overwritten, or a moved name is reported as not
    moved."""
    fresh = tmp_path / "fresh"
    fresh.mkdir()
    _with_old_name(fresh)
    assert setup.carry_name_across(fresh) is None
    assert store.read_identity(fresh) == store.Identity("Old")
    assert "site_name" not in _carried(fresh)
    assert setup.carry_name_across(fresh) is None          # nothing left to move

    renamed = tmp_path / "renamed"
    renamed.mkdir()
    _with_old_name(renamed)
    store.write_identity(renamed, store.Identity("New"))
    assert setup.carry_name_across(renamed) is None
    assert store.read_identity(renamed) == store.Identity("New")
    assert "site_name" not in _carried(renamed)

    carried_elsewhere = tmp_path / "carried"
    carried_elsewhere.mkdir()
    _with_old_name(carried_elsewhere, site_folder="site")
    assert setup.carry_name_across(carried_elsewhere) is None
    assert store.read_identity(carried_elsewhere) == store.Identity("Old")
    assert _carried(carried_elsewhere)["site_name"] == "Old"

    stuck = tmp_path / "stuck"
    stuck.mkdir()
    _with_old_name(stuck)
    before = _settings_file(stuck).read_bytes()

    def refuse(folder, identity):
        raise store.StoreError("identity.json could not be written: the disk is full")

    monkeypatch.setattr(store, "write_identity", refuse)
    said = setup.carry_name_across(stuck)
    assert said is not None and "the disk is full" in said
    assert _settings_file(stuck).read_bytes() == before


def test_a_moved_folder_takes_its_site_folder_along(tmp_path):
    """PRESS-0133's 0.8.0 run: the program and its folder moved, and the first
    press built into the old place. Breaks when startup leaves a site folder
    outside Pressless's own folder."""
    old = tmp_path / "old"
    moved = tmp_path / "moved"
    moved.mkdir()
    _saved(moved, site_folder=old / "site")
    setup.follow_the_folder(moved)
    assert settings.load(moved).site_folder == moved / "site"

    before = _settings_file(moved).read_bytes()
    setup.follow_the_folder(moved)                        # already in place
    assert _settings_file(moved).read_bytes() == before

    empty = tmp_path / "empty"
    empty.mkdir()
    setup.follow_the_folder(empty)                        # not set up: nothing
    assert not _settings_file(empty).exists()


# ------------------------------------------------- PRESS-0213 INV-8, INV-9 ----


def test_the_site_step_saves_the_identity(tmp_path, monkeypatch):
    """INV-8. Breaks when the identity is written into Settings, after the
    settings file, or past a refused answer."""
    for label, changes, hint in (("no name", {"site_name": " "}, "site_name"),
                                 ("two lines", {"site_description": "a\nb"},
                                  "site_description")):
        folder = tmp_path / label.replace(" ", "-")
        folder.mkdir()
        _Store(monkeypatch)
        with _setup_page(folder, _GitHub()) as browser:
            page = _first_run(browser, **changes)
        assert _step(page) == "site" and _hint_for(hint, page), label
        assert store.read_identity(folder) is None, label
        assert not _settings_file(folder).exists(), label

    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        _first_run(browser, site_description="Poems, mostly.")
    assert store.read_identity(tmp_path) == store.Identity("A Journal", "Poems, mostly.")
    assert "site_name" not in _carried(tmp_path)


def test_settings_page_edits_the_identity(tmp_path, monkeypatch):
    """INV-9. Breaks when the page reads or writes the name anywhere but the
    Store."""
    _saved(tmp_path)
    store.write_identity(tmp_path, store.Identity("Shown Name", "Shown words."))
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        page = browser.get("/setup/site")[1]
        assert 'value="Shown Name"' in page and 'value="Shown words."' in page
        browser.post(_answers(key="", site_name="Renamed", site_description="New words."))
    assert store.read_identity(tmp_path) == store.Identity("Renamed", "New words.")
    assert "site_name" not in _carried(tmp_path)


# --------------------------------------------- PRESS-0231: GitHub sign-in ----
# docs/specs/PRESS-0231-github-sign-in.md § 5. GitHub's sign-in endpoints
# answer through the same recording double, at github.com rather than
# api.github.com. Secrets are plain words, so the push gate's secret scanner
# does not mistake them.

APP = "pressless-app"
DEVICE_CODE = "plain-device-code"
USER_CODE = "WDJB-MJHT"
FIRST_ACCESS = "ghu_plain-first-access"
FIRST_REFRESH = "ghr_plain-first-refresh"
REACHED = "/user/installations/7/repositories"


class _Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


class _SignInGitHub(_GitHub):
    """_GitHub, with GitHub's sign-in endpoints and the GitHub App's requests.

    `polls` answers each poll of a device code in turn, its last repeating:
    an `error` code, or "tokens". `selection` is the installation's
    repository_selection, or None where the app is not installed. `taken` is
    what already holds the repository's name: None, "empty" or "full"; a
    repository Pressless makes is empty. `lose_create` makes the first create
    succeed on GitHub and lose its answer. `refuse_refresh` refuses every
    renewal of the pass. `reached` is whether a `selected` installation lists
    owner/owner.github.io, as it does once the person has added it there.
    `sites` names the account's repositories GitHub Pages serves, which the
    installation lists as well (PRESS-0290).
    """

    def __init__(self, *, polls: tuple[str, ...] = ("tokens",),
                 selection: str | None = "selected", taken: str | None = None,
                 lose_create: bool = False, refuse_refresh: bool = False,
                 reached: bool = True, sites: tuple[str, ...] = (), **kwargs) -> None:
        super().__init__(**kwargs)
        self.sites = sites
        self.polls = list(polls)
        self.selection = selection
        self.reached = reached
        self.taken = taken
        self.lose_create = lose_create
        self.refuse_refresh = refuse_refresh

    def request(self, method: str, url: str, body: bytes | None,
                headers: dict[str, str]) -> tuple[int, dict[str, str], bytes]:
        path = url.removeprefix(publisher.API)
        if url.startswith("https://github.com/"):
            self.calls.append((method, url, headers.get("Authorization", "")))
            return 200, {}, json.dumps(self._signing_in(url, body)).encode()
        if method == "GET" and path == "/user":
            self.calls.append((method, url, headers.get("Authorization", "")))
            return 200, {}, b'{"login": "owner"}'
        if method == "GET" and path.startswith(REACHED):
            self.calls.append((method, url, headers.get("Authorization", "")))
            listed = [{"full_name": "owner/owner.github.io"}] if self.reached else []
            listed += [{"full_name": f"owner/{name}", "name": name, "has_pages": True,
                        "private": False, "owner": {"login": "owner"}}
                       for name in self.sites]
            return 200, {}, json.dumps({"total_count": len(listed),
                                        "repositories": listed}).encode()
        if method == "GET" and path.startswith("/user/installations"):
            self.calls.append((method, url, headers.get("Authorization", "")))
            found = [] if self.selection is None else [
                {"id": 7, "app_slug": APP, "account": {"login": "owner"},
                 "repository_selection": self.selection}]
            return 200, {}, json.dumps({"total_count": len(found),
                                        "installations": found}).encode()
        if method == "POST" and path == "/user/repos":
            self.calls.append((method, url, headers.get("Authorization", "")))
            if self.taken is not None:
                return 422, {}, b'{"message": "Repository creation failed."}'
            self.taken = "empty"
            if self.lose_create:
                self.lose_create = False
                raise OSError("the answer was lost")
            return 201, {}, b'{"full_name": "owner/owner.github.io"}'
        if method == "GET" and path == "/repos/owner/owner.github.io":
            self.calls.append((method, url, headers.get("Authorization", "")))
            return 200, {}, b'{"id": 99, "default_branch": "main", "private": false}'
        if self.taken == "empty" and "/commits/" in url:
            self.calls.append((method, url, headers.get("Authorization", "")))
            return 409, {}, b'{"message": "Git Repository is empty."}'
        return super().request(method, url, body, headers)

    def _signing_in(self, url: str, body: bytes | None) -> dict:
        form = urllib.parse.parse_qs((body or b"").decode())
        if url.endswith("/login/device/code"):
            return {"device_code": DEVICE_CODE, "user_code": USER_CODE,
                    "verification_uri": "https://github.com/login/device",
                    "expires_in": 900, "interval": 5}
        if form.get("grant_type") == ["refresh_token"]:
            if self.refuse_refresh:
                return {"error": "bad_refresh_token",
                        "error_description": f"{form['refresh_token'][0]} is spent"}
            return {"access_token": "ghu_plain-renewed", "refresh_token": "ghr_plain-renewed",
                    "expires_in": 28800}
        answer = self.polls.pop(0) if len(self.polls) > 1 else self.polls[0]
        if answer != "tokens":
            return {"error": answer, "error_description": f"about {DEVICE_CODE}"}
        return {"access_token": FIRST_ACCESS, "refresh_token": FIRST_REFRESH,
                "expires_in": 28800}

    def sent_to(self, ending: str) -> int:
        return sum(1 for _m, url, _a in self.calls if url.endswith(ending))


def _app(monkeypatch: pytest.MonkeyPatch) -> None:
    """A copy of Pressless carrying a registered GitHub App."""
    monkeypatch.setattr(github_signin, "CLIENT_ID", "Iv1.plain-client")
    monkeypatch.setattr(github_signin, "APP_SLUG", APP)


def _walk(browser: _Browser, until: str | None = None) -> tuple[list[str], str]:
    """Press Next from where the wizard stands, a second time on signin (the
    first press fetches the code), until `until`'s page or a step that does
    not move on. The steps passed, and the last page."""
    page = browser.get()[1]
    seen: list[str] = []
    while (step := _step(page)) is not None and step != until:
        seen.append(step)
        after = _next(browser, page)
        if step == "signin" and _step(after) == step:
            after = _next(browser, after)
        if _step(after) == step:
            return seen, after
        page = after
    return seen, page


def test_the_sign_in_secrets_stay_out_of_sight(tmp_path, monkeypatch):
    """INV-3. Breaks when a failure's text carries GitHub's answer, or the
    wizard writes the held code into the answers."""
    _app(monkeypatch)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    clock = _Clock()
    shown: list[str] = []
    with _setup_page(tmp_path, _SignInGitHub(refuse_refresh=True), clock=clock) as browser:
        page = _walk_to(browser, "signin")
        shown.append(page)
        coded = _next(browser, page)
        shown.append(coded)
        assert _step(coded) == "signin" and USER_CODE in coded
        install = _next(browser, coded)
        shown.append(install)
        assert _step(install) == "install"
        clock.now += 9 * 3600       # the pass is spent, and GitHub will not renew it
        lapsed = _next(browser, install)
        shown.append(lapsed)
    assert _step(lapsed) == "install" and "GitHub has signed Pressless out." in lapsed
    held = _progress(tmp_path).read_text(encoding="utf-8")
    for secret in (DEVICE_CODE, FIRST_ACCESS, FIRST_REFRESH):
        assert all(secret not in page for page in shown), secret
        assert secret not in _log(tmp_path), secret
        assert secret not in held, secret


def test_signing_in_stores_only_what_github_issued(tmp_path, monkeypatch):
    """INV-4. Breaks when a pending answer stores something, or the step
    advances on it."""
    _app(monkeypatch)
    keyring = _Store(monkeypatch, saved_key=FIRST_REFRESH)
    github = _SignInGitHub(polls=("authorization_pending", "expired_token",
                                  "access_denied", "tokens"))
    with _setup_page(tmp_path, github, clock=_Clock()) as browser:
        page = _walk_to(browser, "signin")
        said = {}
        for press in ("a code", "pending", "expired", "declined", "a new code"):
            page = _next(browser, page)
            said[press] = page
            assert _step(page) == "signin", press
            assert keyring.writes == [] and keyring.chosen == 0, press
        page = _next(browser, page)
    assert "GitHub has not heard from you yet." in said["pending"]
    assert "cancelled on GitHub" in said["declined"]
    assert _step(page) == "install"
    assert keyring.chosen == 1
    assert keyring.writes == [("keyring", "github", FIRST_REFRESH)]


def test_the_account_signed_in_is_the_one_named(tmp_path, monkeypatch):
    """INV-14. Breaks when a sign-in to another account is kept, the name is
    not checked before GitHub is asked, or its case is held against him."""
    _app(monkeypatch)
    keyring = _Store(monkeypatch, saved_key=FIRST_REFRESH)
    github = _SignInGitHub()
    with _setup_page(tmp_path, github, clock=_Clock()) as browser:
        page = _walk_to(browser, "signin")
        unnamed = _next(browser, page, account="")
        assert _step(unnamed) == "signin" and _hint_for("account", unnamed)
        assert github.sent_to("/login/device/code") == 0
        coded = _next(browser, unnamed, account="someone-else")
        other = _next(browser, coded, account="someone-else")
        assert _step(other) == "signin" and _hint_for("account", other)
        assert "owner" in other and "someone-else" in other
        assert keyring.writes == []
        coded = _next(browser, other, account="Owner")
        install = _next(browser, coded, account="Owner")
    assert _step(install) == "install"
    assert keyring.writes == [("keyring", "github", FIRST_REFRESH)]
    assert '"account": "owner"' in _progress(tmp_path).read_text(encoding="utf-8")


def test_an_expired_code_is_replaced(tmp_path, monkeypatch):
    """INV-5. Breaks when the step polls a dead code and shows GitHub's error."""
    _app(monkeypatch)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    github = _SignInGitHub(polls=("expired_token",))
    clock = _Clock()
    with _setup_page(tmp_path, github, clock=clock) as browser:
        page = _next(browser, _walk_to(browser, "signin"))
        clock.now += 901
        page = _next(browser, page)
    assert _step(page) == "signin" and USER_CODE in page
    assert github.sent_to("/login/device/code") == 2
    assert github.sent_to("/login/oauth/access_token") == 0


def test_a_taken_name_is_left_alone(tmp_path, monkeypatch):
    """INV-6. Breaks when the step writes to an existing repository, a
    `.nojekyll` or a first file. One holding files goes on to pages, marked
    `existing` (PRESS-0218 § 4.5); one that is not Public is refused."""
    _app(monkeypatch)
    for public in (True, False):
        folder = tmp_path / ("public" if public else "private")
        folder.mkdir()
        _Store(monkeypatch, saved_key=FIRST_REFRESH)
        github = _SignInGitHub(taken="full")
        with monkeypatch.context() as patched, _setup_page(folder, github,
                                                           clock=_Clock()) as browser:
            if not public:
                patched.setattr(publisher, "public_repository", lambda *args: False)
            _, page = _walk(browser, until="repository")
            assert _step(page) == "repository" and 'value="owner.github.io"' in page
            after = _next(browser, page)
        if public:
            assert _step(after) == "pages", after
            assert '"existing": "yes"' in _progress(folder).read_text(encoding="utf-8")
        else:
            assert _step(after) == "repository" and _hint_for("repository", after)
            assert "already exists" in after
        assert [write for write in github.writes() if write[1].startswith("/")] == [
            ("POST", "/user/repos")], public


def test_a_second_press_finds_the_first_repository(tmp_path, monkeypatch):
    """INV-7. Breaks when the 422 is always a Hint, so a dropped answer strands
    the person."""
    _app(monkeypatch)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    github = _SignInGitHub(lose_create=True)
    with _setup_page(tmp_path, github, clock=_Clock()) as browser:
        _, page = _walk(browser, until="repository")
        lost = _next(browser, page)
        assert _step(lost) == "repository" and "Pressless could not reach GitHub." in lost
        assert github.sent_to("/user/repos") == 1
        after = _next(browser, lost)
    assert _step(after) == "pages"
    assert github.sent_to("/user/repos") == 2


def test_the_new_repository_is_reached(tmp_path, monkeypatch):
    """INV-8. Breaks when the repository step moves on while the app cannot
    reach the new repository, so the pages step meets a 404."""
    _app(monkeypatch)
    listed = {}
    for selection, chosen in (("selected", True), ("all", False)):
        folder = tmp_path / selection
        folder.mkdir()
        _Store(monkeypatch, saved_key=FIRST_REFRESH)
        github = _SignInGitHub(selection=selection, pages="off")
        with _setup_page(folder, github, clock=_Clock()) as browser:
            _, done = _walk(browser)
        assert "Setup is done." in done, selection
        listed[selection] = github.sent_to(f"{REACHED}?per_page=100&page=1")
        # Where the app reaches every repository, the done page says how to narrow it.
        assert ("Only select repositories" in done) is not chosen, selection
    # The repository list is read for the sites step either way; only a
    # selected installation reads it again to check the new one is reached.
    assert listed["selected"] == listed["all"] + 1, listed

    folder = tmp_path / "unreached"
    folder.mkdir()
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    github = _SignInGitHub(reached=False, pages="off")
    with _setup_page(folder, github, clock=_Clock()) as browser:
        _, page = _walk(browser, until="repository")
        held = _next(browser, page)
        assert _step(held) == "repository"
        assert "Select repositories" in held and "owner.github.io" in held
        github.reached = True       # the person adds it on GitHub's page
        after = _next(browser, held)
    assert _step(after) == "pages"
    assert all(method != "PUT" for method, _url, _auth in github.calls)


def test_signed_in_setup_writes_only_what_it_needs(tmp_path, monkeypatch):
    """INV-9. Breaks when a step writes another file, setting or repository."""
    _app(monkeypatch)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    github = _SignInGitHub(pages="off")
    with _setup_page(tmp_path, github, clock=_Clock()) as browser:
        _, done = _walk(browser)
    assert "Setup is done." in done
    assert [write for write in github.writes() if write[1].startswith("/")] == [
        ("POST", "/user/repos"),
        ("PUT", "/repos/owner/owner.github.io/contents/.nojekyll"),
        ("POST", "/repos/owner/owner.github.io/pages"),
    ]
    assert all(url.startswith("https://github.com/login/")
               for method, url in github.writes() if not url.startswith("/"))
    assert all(method != "DELETE" for method, _url, _auth in github.calls)


def test_the_steps_follow_the_registration(tmp_path, monkeypatch):
    """INV-10. Breaks when a development copy offers a sign-in GitHub will
    refuse, or a registered one still asks for a key."""
    _Store(monkeypatch)
    folder = tmp_path / "unregistered"
    folder.mkdir()
    with _setup_page(folder, _GitHub(pages="off")) as browser:
        seen, done = _walk(browser)
    assert seen == ["welcome", "account", "repository", "key", "pages", "site"]
    assert "Setup is done." in done

    _app(monkeypatch)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    folder = tmp_path / "registered"
    folder.mkdir()
    with _setup_page(folder, _SignInGitHub(pages="off"), clock=_Clock()) as browser:
        seen, done = _walk(browser)
    assert seen == ["welcome", "signin", "install", "repository", "pages", "site"]
    assert "Setup is done." in done


# PRESS-0347: a second site continues with the first one's sign-in.

def _second_site(own: Path, **first) -> Path:
    """Pressless's own folder with site-1 set up, and site-2 empty: the
    folder its wizard runs in."""
    first_site = own / sites.SITES_FOLDER / "site-1"
    first_site.mkdir(parents=True)
    _saved(first_site, **first)
    second = own / sites.SITES_FOLDER / "site-2"
    second.mkdir(parents=True)
    return second


def test_a_second_site_continues_with_the_first_sites_sign_in(tmp_path, monkeypatch):
    """Breaks when the second site signs in to GitHub all over again, keeps
    a copy of the sign-in GitHub retires at its next renewal, or is offered
    a hand-made key."""
    _app(monkeypatch)
    keyring = _Store(monkeypatch, saved_key=FIRST_REFRESH)
    second = _second_site(tmp_path)
    github = _SignInGitHub(pages="off")
    with _setup_page(second, github, clock=_Clock(), own=tmp_path) as browser:
        page = _walk_to(browser, "signin")
        assert re.search(r'name="reuse" value="github" checked>', page)
        assert "Continue as owner" in page and 'name="reuse" value=""' in page
        install = browser.post({"step": "signin", "go": "next", "account": "",
                                "reuse": "github"})[1]
        assert _step(install) == "install"
        seen, done = _walk(browser)
    assert "Setup is done." in done
    assert github.sent_to("/login/device/code") == 0
    # The renewal is stored under the first site's name, and nothing under
    # the second's.
    assert {account for _kind, account, _secret in keyring.writes} == {"github"}
    assert settings.load(second).credentials.github_account == "github"


def test_only_a_sign_in_in_the_keyring_is_offered(tmp_path, monkeypatch):
    """Breaks when a hand-made key, or a sign-in kept in another site's own
    file, is offered: the new site could not reach the file."""
    _app(monkeypatch)
    for kept, saved_key in (("keyring", SENTINEL_KEY), ("file", FIRST_REFRESH)):
        _Store(monkeypatch, saved_key=saved_key)
        own = tmp_path / kept
        second = _second_site(own, credentials=settings.Credentials(
            store=kept, github_account="github", google_account=None))
        with _setup_page(second, _SignInGitHub(), clock=_Clock(), own=own) as browser:
            page = _walk_to(browser, "signin")
        assert 'type="radio" name="reuse"' not in page, kept


def test_signing_in_as_someone_else_files_the_sign_in_as_this_sites(tmp_path, monkeypatch):
    """Breaks when the choice to sign in afresh is overridden by the offer,
    or the new sign-in replaces the first site's."""
    _app(monkeypatch)
    keyring = _Store(monkeypatch, saved_key=FIRST_REFRESH)
    second = _second_site(tmp_path)
    github = _SignInGitHub()
    with _setup_page(second, github, clock=_Clock(), own=tmp_path) as browser:
        _walk_to(browser, "signin")
        afresh = {"step": "signin", "go": "next", "account": "owner", "reuse": ""}
        coded = browser.post(afresh)[1]
        assert _step(coded) == "signin" and USER_CODE in coded
        assert re.search(r'name="reuse" value="" checked>', coded)
        install = browser.post(afresh)[1]
    assert _step(install) == "install"
    assert keyring.writes == [("keyring", "github-site-2", FIRST_REFRESH)]


def test_a_typed_key_never_replaces_another_sites_sign_in(tmp_path, monkeypatch):
    """A site that continued with the first site's sign-in, then given a
    hand-made key in Settings, files that key under its own name and says
    so in its settings. Breaks when the key replaces the shared entry, so the
    first site's sign-in is gone for good."""
    keyring = _Store(monkeypatch)
    second = _second_site(tmp_path)
    _saved(second)                                   # names site-1's "github"
    store.write_identity(second, store.Identity("A Journal"))
    with _setup_page(second, _GitHub(), own=tmp_path) as browser:
        status, page = browser.post({"repository": "owner/owner.github.io",
                                     "key": SENTINEL_KEY}, path="/setup/connection")
    assert status == 200 and "Saved." in page, page
    assert keyring.writes == [("keyring", "github-site-2", SENTINEL_KEY)]
    assert settings.load(second).credentials.github_account == "github-site-2"


def test_signing_in_again_sits_behind_the_faces_boundary(tmp_path, monkeypatch):
    """INV-13. Breaks when the page is served by its own handler."""
    _app(monkeypatch)
    _saved(tmp_path)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    github = _SignInGitHub()
    with _setup_page(tmp_path, github, clock=_Clock()) as browser:
        assert browser.post({}, cookie=False, path="/setup/github")[0] == 403
        assert browser.post({}, origin="http://pressless.example", path="/setup/github")[0] == 403
        assert github.calls == []
        status, page = browser.post({}, path="/setup/github")
    assert status == 200 and USER_CODE in page


def test_the_welcome_step_says_pressless_is_independent(tmp_path, monkeypatch):
    """PRESS-0278. Breaks when the first screen of setup, shown before
    anything is published, drops the line saying who does not stand behind
    Pressless."""
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        _, welcome = browser.get()
    assert _step(welcome) == "welcome"
    assert words.say("about.independent") in welcome


# ------------------------------------------------------ PRESS-0227 INV-8 ----
# docs/specs/PRESS-0227-site-icon-and-picture.md § 4.2.


def test_settings_choose_the_icon_and_picture(tmp_path, monkeypatch):
    """INV-8. Breaks when a save drops a picture, keeps a removed one, or
    writes on a refused name."""
    shown = {"site_name": "Shown Name", "site_description": "Shown words."}
    _saved(tmp_path)
    store.write_identity(tmp_path, store.Identity("Shown Name", "Shown words."))
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        browser.post(_answers(key="", site_icon="a.png", site_picture="b.jpg", **shown))
        assert store.read_identity(tmp_path) == store.Identity(
            "Shown Name", "Shown words.", "a.png", "b.jpg")
        page = browser.get("/setup/site")[1]
        assert re.search(r'<input type="hidden" name="site_icon" value="a.png"', page)
        assert "/originals/a.png" in page and "/originals/b.jpg" in page

        browser.post(_answers(key="", site_icon="", site_picture="b.jpg", **shown))
        assert store.read_identity(tmp_path) == store.Identity(
            "Shown Name", "Shown words.", "", "b.jpg")

        identity_before = store.identity_path_for(tmp_path).read_bytes()
        settings_before = _settings_file(tmp_path).read_bytes()
        page = browser.post(_answers(key="", site_icon=".a.png", site_picture="b.jpg",
                                     site_address="https://example.org/changed", **shown))[1]
        assert _hint_for("site_icon", page)
        assert "Choose the picture again, or remove it." in page
        assert store.identity_path_for(tmp_path).read_bytes() == identity_before
        assert _settings_file(tmp_path).read_bytes() == settings_before

    carried = tmp_path / "carried"
    carried.mkdir()
    store.write_identity(carried, store.Identity("Old", icon="a.png", picture="b.jpg"))
    _Store(monkeypatch)
    with _setup_page(carried, _GitHub()) as browser:
        _first_run(browser)
    assert store.read_identity(carried) == store.Identity("A Journal", "", "a.png", "b.jpg")


def test_a_new_computer_is_pointed_at_its_site_file(tmp_path):
    """PRESS-0221: on a new computer, setup's first screen says a site saved
    on the old one opens on the Sites screen. Breaks when the way in is lost."""
    with _setup_page(tmp_path, _GitHub()) as browser:
        page = browser.get()[1]
    assert _step(page) == "welcome"
    assert 'href="/sites"' in page and "Open a site file" in page


# ------------------------------------------------------------- PRESS-0340 ---


@pytest.mark.parametrize("show", [
    setup._show_install,
    lambda answers, hint: setup._show_new_repository(answers, hint, ()),
    # PRESS-0290: with the account's sites listed, and with the list failed.
    lambda answers, hint: setup._show_new_repository(answers, hint, ("poems",)),
    lambda answers, hint: setup._show_new_repository(answers, hint, None),
    setup._show_pages,
], ids=("install", "repository", "repository-listed", "repository-unlisted", "pages"))
def test_github_words_sit_behind_whats_happening(show):
    """PRESS-0340: a step says in plain words what happens, and GitHub's own
    terms wait behind a What's happening box. Words in bold are GitHub's
    buttons and labels, which the steps must name. Breaks when a step leads
    with repository, GitHub Pages or .nojekyll again, or drops the box."""
    page = show({"account": "owner"}, None)
    box = re.search(r'<dialog id="[a-z-]+-happening".*?</dialog>', page, re.S)
    assert box, "no What's happening box"
    said = re.sub(r"<b>.*?</b>|<[^>]+>", " ", page.replace(box.group(0), ""))
    for term in ("repositor", "GitHub Pages", ".nojekyll", "Pressless App"):
        assert term.casefold() not in said.casefold(), term
    assert re.search("repositor|GitHub Pages|Pressless App", box.group(0))


# PRESS-0290: the repository step lists the account's sites on GitHub.

def test_the_repository_step_offers_the_accounts_sites(tmp_path, monkeypatch):
    """Breaks when the step lists a site another site here already holds,
    ticks an existing site for him, or a site picked from the list is not
    the one the pages step reads."""
    _app(monkeypatch)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    second = _second_site(tmp_path, repository="owner/held")
    github = _SignInGitHub(taken="full", sites=("poems", "owner.github.io", "held"))
    with _setup_page(second, github, clock=_Clock(), own=tmp_path) as browser:
        _walk_to(browser, "signin")
        browser.post({"step": "signin", "go": "next", "account": "", "reuse": "github"})
        _, page = _walk(browser, until="repository")
        assert _step(page) == "repository"
        offered = re.findall(r'name="pick" value="([^"]*)"( checked)?', page)
        assert offered == [("owner.github.io", ""), ("poems", ""), ("", " checked")]
        after = browser.post({"step": "repository", "go": "next",
                              "repository": "typed-but-hidden",
                              "pick": "owner.github.io"})[1]
    assert _step(after) == "pages", after
    held = json.loads(_progress(second).read_text(encoding="utf-8"))["answers"]
    assert held["repository"] == "owner.github.io" and held["existing"] == "yes"
    assert [write for write in github.writes() if write[1].startswith("/")] == [
        ("POST", "/user/repos")]


def test_the_repository_step_says_when_it_cannot_list(tmp_path, monkeypatch):
    """Breaks when a failed listing hides the box, or says nothing."""
    _app(monkeypatch)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)

    def unreachable(*args):
        raise publisher.Unreachable("no answer from GitHub")

    monkeypatch.setattr(github_signin, "sites", unreachable)
    with _setup_page(tmp_path, _SignInGitHub(), clock=_Clock()) as browser:
        _, page = _walk(browser, until="repository")
    assert "could not list the sites" in page
    assert 'name="repository"' in page and 'type="radio" name="pick"' not in page


def test_an_account_with_no_sites_sees_the_step_as_before(tmp_path, monkeypatch):
    """Breaks when an empty list shows an empty choice."""
    _app(monkeypatch)
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    with _setup_page(tmp_path, _SignInGitHub(), clock=_Clock()) as browser:
        _, page = _walk(browser, until="repository")
    assert 'type="radio" name="pick"' not in page and "could not list" not in page
    assert 'value="owner.github.io"' in page


# ------------------------------------------- PRESS-0353 INV-6 and INV-7 ----

# Each section's answers, as a save from it changes them.
_CHANGED = {
    "site": {"site_name": "Changed Name", "site_description": "Changed words.",
             "site_icon": "a.png", "site_picture": "b.jpg"},
    "address": {"site_address": "https://example.org/changed"},
    "connection": {"repository": "owner/owner.github.io", "key": SENTINEL_KEY},
    "visitors": {"measurement_id": "G-CHANGED1"},
    "journal": {"daily_prompt_filter": "dailyprompt-*"},
}
_ALL_FIELDS = {field for answers in _CHANGED.values() for field in answers}


def _held(folder: Path) -> tuple[dict[str, str], dict]:
    """Every answer Settings shows, and the rest of the settings file."""
    saved = settings.load(folder)
    rest = dataclasses.asdict(saved)
    for name in ("repository", "site_address", "daily_prompt_filter", "measurement_id"):
        rest.pop(name)
    return setup._values_from(folder, saved), rest


def test_a_section_saves_only_its_fields(tmp_path, monkeypatch):
    """PRESS-0353 INV-6. Every field holds a value; each section is saved in
    turn with its own answers changed and forged values for every other
    section's. Breaks when a section builds its settings from the request
    alone, or accepts a field it does not hold."""
    _saved(tmp_path, measurement_id="G-FIRST01", daily_prompt_filter="first-*")
    store.write_identity(tmp_path, store.Identity("First Name", "First words.",
                                                  "first.png", "first.jpg"))
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        for section, changed in _CHANGED.items():
            before, rest = _held(tmp_path)
            forged = {field: "forged" for field in _ALL_FIELDS - set(changed)}
            status, page = browser.post({**forged, **changed}, path=f"/setup/{section}")
            assert status == 200, section
            assert "Saved." in page, section
            after, rest_after = _held(tmp_path)
            expected = {**before, **{field: value for field, value in changed.items()
                                     if field != "key"}}
            assert after == expected, section
            assert rest_after == rest, section


def test_a_section_save_is_checked(tmp_path, monkeypatch):
    """PRESS-0353 INV-7. A repository GitHub cannot find, saved from the
    GitHub section, is refused with the sentence the one-page form gives, and
    nothing is written. Breaks when a section writes the settings file
    without setup._save_sequence."""
    keyring = _Store(monkeypatch)
    _saved(tmp_path)
    store.write_identity(tmp_path, store.Identity("A Journal"))
    before = _settings_file(tmp_path).read_bytes()
    refused = words.say("setup.hint.no_such_repository")
    with _setup_page(tmp_path, _GitHub(refuse={"/commits/HEAD": 404})) as browser:
        whole = browser.post(_answers())[1]
        status, page = browser.post({"repository": "owner/owner.github.io",
                                     "key": SENTINEL_KEY}, path="/setup/connection")
    assert refused in whole
    assert status == 200 and refused in page and _hint_for("repository", page)
    assert 'action="/setup/connection"' in page
    assert _settings_file(tmp_path).read_bytes() == before
    assert keyring.writes == []


def test_a_section_names_a_refusal_it_does_not_show(tmp_path, monkeypatch):
    """PRESS-0353 § 6: a section's save refused for an answer another section
    holds says which section, and writes nothing. Breaks when the refusal is
    only on a box this screen does not show."""
    _saved(tmp_path)      # no identity file, so the name is empty
    before = _settings_file(tmp_path).read_bytes()
    _Store(monkeypatch)
    github = _GitHub()
    with _setup_page(tmp_path, github) as browser:
        page = browser.post({"site_address": "https://example.org/changed"},
                            path="/setup/address")[1]
    assert 'Not saved. First change this in <a href="/setup/site">' in page
    assert github.calls == []
    assert _settings_file(tmp_path).read_bytes() == before


def test_a_section_names_a_repository_github_cannot_find(tmp_path, monkeypatch):
    """PRESS-0353 § 6, for the refusal that comes back from GitHub: the
    saved repository has gone, and the Address section is saved. Breaks when
    the hint lands on the repository box, which only Connection shows."""
    _saved(tmp_path)
    store.write_identity(tmp_path, store.Identity("A Journal"))
    before = _settings_file(tmp_path).read_bytes()
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub(refuse={"/commits/HEAD": 404})) as browser:
        page = browser.post({"site_address": "https://example.org/changed"},
                            path="/setup/address")[1]
    assert 'Not saved. First change this in <a href="/setup/connection">' in page
    assert _settings_file(tmp_path).read_bytes() == before


# --------------------------------------------------------------- PRESS-0359 ---
# docs/specs/PRESS-0359-layouts-and-colour-styles.md § 5.

_DRAWN = ("band", "paper", "foot", "link", "line")


def _drawings(markup: str, field: str, shape: str | None) -> dict[str, dict[str, str]]:
    """Each radio's value and the custom properties on the drawing after it."""
    found = {}
    for value, kind, props in re.findall(
            rf'name="{field}" value="([a-z]+)"[^>]*> <span class="mini mini-([a-z]+)" '
            r'style="([^"]*)"', markup):
        assert kind == (shape or value), (value, kind)
        found[value] = dict(re.findall(r"--([a-z]+): ?(#[0-9a-f]{6})", props))
    return found


def test_every_drawing_wears_its_palettes_colours():
    """PRESS-0359 INV-8. Breaks when a drawing keeps a copied hex, so a
    palette change leaves it stale."""
    layouts = _drawings(setup.look_choices("layout", "sunrise"), "layout", None)
    assert list(layouts) == list(starter_look.LAYOUTS)
    for layout, drawn in layouts.items():
        own = starter_look.palette(starter_look.OWN_STYLE[layout], False)
        assert drawn == {name: own[name] for name in _DRAWN}, layout
    offered = look_screen._style_choices(starter_look.defaults("sunrise"))
    styles = _drawings(offered, "style", "style")
    assert list(styles) == list(starter_look.STYLES)
    for style, drawn in styles.items():
        own = starter_look.palette(style, False)
        assert drawn == {name: own[name] for name in _DRAWN}, style
    rules = re.findall(r"(\.mini[^{}]*)\{([^}]*)\}", face_style.STYLE)
    assert rules, "the Face draws no layout"
    for selector, body in rules:
        assert "#" not in body, selector


# ------------------------------------------------------------ PRESS-0447 ----

class _AnotherScreenSaves(_GitHub):
    """While the save sequence asks GitHub for the root, another screen saves
    the settings file: Google's sign-in, and the address section in a second
    tab."""

    def __init__(self, folder: Path) -> None:
        super().__init__()
        self.folder = folder

    def request(self, method, url, body, headers):
        if "/git/trees/abc123" in url:
            now = settings.load(self.folder)
            settings.save(self.folder, dataclasses.replace(
                now, site_address="https://example.org/elsewhere",
                analytics_property_id="123456789",
                credentials=dataclasses.replace(now.credentials,
                                                google_account="google")))
        return super().request(method, url, body, headers)


def test_a_save_keeps_what_another_screen_saved_meanwhile(tmp_path, monkeypatch):
    """PRESS-0021 § 4.9: a Settings save never touches google_account or
    analytics_property_id, nor another section's field. Breaks when the save
    writes back the settings it loaded before GitHub's round trips."""
    _saved(tmp_path)
    store.write_identity(tmp_path, store.Identity("A Journal"))
    _Store(monkeypatch)
    with _setup_page(tmp_path, _AnotherScreenSaves(tmp_path)) as browser:
        status, page = browser.post({"daily_prompt_filter": "dailyprompt-*"},
                                    path="/setup/journal")
    assert status == 200 and "Saved." in page
    after = settings.load(tmp_path)
    assert after.daily_prompt_filter == "dailyprompt-*"
    assert after.credentials.google_account == "google"
    assert after.analytics_property_id == "123456789"
    assert after.site_address == "https://example.org/elsewhere"

    # The one-page form owns the address, and still none of the rest.
    _saved(tmp_path)
    with _setup_page(tmp_path, _AnotherScreenSaves(tmp_path)) as browser:
        status, page = browser.post(_answers(key=""))
    assert status == 200
    after = settings.load(tmp_path)
    assert after.site_address == ADDRESS
    assert after.credentials.google_account == "google"
    assert after.analytics_property_id == "123456789"


def test_a_section_sends_a_carried_file_to_first_run(tmp_path, monkeypatch):
    """§ 4.2: a settings file refused for its site_folder came from another
    machine, and /setup treats it as first run. Breaks when a section shows
    a failure for it instead."""
    _saved(tmp_path)
    raw = json.loads(_settings_file(tmp_path).read_text(encoding="utf-8"))
    raw["site_folder"] = "not-absolute"
    _settings_file(tmp_path).write_text(json.dumps(raw), encoding="utf-8")
    _Store(monkeypatch)
    with _setup_page(tmp_path, _GitHub()) as browser:
        status, _, _page = browser.request("GET", "/setup/journal")
        first = browser.get()[1]
    assert status == 303
    assert _step(first) is not None, "/setup is not first run for a carried file"


@pytest.mark.parametrize("raised", [OSError(28, "No space left on device"),
                                    undo.FetchAreaInUse("held open")],
                         ids=["os-error", "fetch-area-in-use"])
@pytest.mark.parametrize("way", ["take_in_commit", "bring_in_commit"])
def test_a_failed_carry_in_is_the_faces_sentence(tmp_path, monkeypatch, raised, way):
    """A take-in or bring-in that cannot empty its fetch area fails through
    Face.fail, as every other failure there does. Breaks when the branch does
    not catch it, and it escapes as something unexpected."""
    def refuse(*args, **kwargs):
        raise raised

    monkeypatch.setattr(takein, "take_in", refuse)
    monkeypatch.setattr(takein, "bring_folder", refuse)
    served = face.serve(tmp_path)
    try:
        filled = setup._fill(served, tmp_path, _saved(tmp_path), None, SENTINEL_KEY, _GitHub(),
                             starter_ticked=False, look="", take_over=False,
                             **{"take_in_commit": "", "bring_in_commit": "", way: "abc123"})
    finally:
        served.stop()
    assert filled.failure is not None
    assert filled.taken is None and filled.brought is None


def test_a_new_site_keeps_the_screens_language(tmp_path, monkeypatch):
    """PRESS-0241 § 4.4: a site set up while the screens speak another
    language records it, and the starter is filled in it. Breaks when the
    language is dropped on the way to the identity or the fill."""
    _Store(monkeypatch)
    monkeypatch.setattr(words, "in_use", lambda: "fr")
    codes: list[str] = []
    real_fill = starter.fill

    def recording_fill(folder, site_name, look="", *, code="en"):
        codes.append(code)
        return real_fill(folder, site_name, look, code=code)

    monkeypatch.setattr(starter, "fill", recording_fill)
    with _setup_page(tmp_path, _GitHub()) as browser:
        _first_run(browser, start="starter")
    assert codes == ["fr"]
    assert store.read_identity(tmp_path).language == "fr"


# ---------------------------------------------------------- PRESS-0354 INV-16 ---


def test_wizard_steps_with_and_without_netlify(tmp_path, monkeypatch):
    """PRESS-0354 INV-16: without a registered Netlify app, the steps are
    PRESS-0231 INV-10's; with one, `host` follows welcome, GitHub's path is
    otherwise today's, and Netlify's is welcome, host, netlify, name, site.
    Breaks when either list differs."""
    _Store(monkeypatch)
    for name in ("without", "github", "netlify"):
        (tmp_path / name).mkdir()
    with _setup_page(tmp_path / "without", _GitHub(pages="off")) as browser:
        seen, _ = _walk(browser)
    assert seen == ["welcome", "account", "repository", "key", "pages", "site"]

    monkeypatch.setattr(netlify_signin, "CLIENT_ID", "a-made-up-client")
    with _setup_page(tmp_path / "github", _GitHub(pages="off")) as browser:
        seen, done = _walk(browser)
    assert seen == ["welcome", "host", "account", "repository", "key", "pages", "site"]
    assert "Setup is done." in done

    _Store(monkeypatch, saved_key=NETLIFY_PASS)
    waiting: list[netlify_signin.Waiting] = []
    real = netlify_signin.Waiting
    monkeypatch.setattr(netlify_signin, "Waiting",
                        lambda **kwargs: waiting.append(real(**kwargs)) or waiting[-1])
    fake = _Netlify()
    folder = tmp_path / "netlify"
    with _setup_page(folder, fake) as browser:
        page, seen, pages = browser.get()[1], [], {}
        while (step := _step(page)) is not None:
            seen.append(step)
            pages[step] = page
            after = _next(browser, page, host="netlify")
            if step == "netlify" and _step(after) == step:
                _return(waiting[-1], state=waiting[-1].state, access_token=NETLIFY_PASS)
                after = _next(browser, after, host="netlify")
            assert _step(after) != step, after
            page = after
    assert seen == ["welcome", "host", "netlify", "name", "site"]
    assert "Setup is done." in page, page
    # PRESS-0503: before the host is chosen, and on Netlify's path, no step
    # speaks as if the site were GitHub's.
    assert words.say("setup.welcome.hosts") in pages["welcome"]
    assert words.say("setup.welcome") not in pages["welcome"]
    assert words.say("setup.site.finish.netlify") in pages["site"]
    assert words.say("setup.site.finish") not in pages["site"]
    assert "Your Netlify sign-in is kept in" in page and "Your GitHub sign-in" not in page
    saved = settings.load(folder)
    assert (saved.host, saved.netlify_site, saved.repository) == ("netlify", NETLIFY_SITE, "")
    assert saved.credentials.netlify_account == sites.account("netlify", folder)
    assert saved.site_address == "https://sea-notes.netlify.app"
    assert all(url.startswith(netlify.API) for _, url, _ in fake.requests)


def test_the_github_account_is_asked_for_on_githubs_path(tmp_path, monkeypatch):
    """PRESS-0503: where Netlify is offered, the welcome step names both
    hosts and asks for no GitHub account; GitHub's sign-in step asks for it.
    Breaks when the welcome says a GitHub account is needed before the host
    is chosen."""
    _app(monkeypatch)
    monkeypatch.setattr(netlify_signin, "CLIENT_ID", "a-made-up-client")
    _Store(monkeypatch, saved_key=FIRST_REFRESH)
    with _setup_page(tmp_path, _SignInGitHub(pages="off"), clock=_Clock()) as browser:
        welcome = browser.get()[1]
        signin = _walk_to(browser, "signin")
    assert _step(welcome) == "welcome"
    assert words.say("setup.account.need") not in welcome
    assert words.say("setup.welcome.hosts") in welcome
    assert words.say("setup.account.need") in signin


def test_a_netlify_sites_settings_name_netlify_not_github(tmp_path, monkeypatch):
    """PRESS-0354: a Netlify site's Settings name its host Netlify, and ask
    for no GitHub repository or key, which it has none of. Breaks when the
    connection section is GitHub's whatever the host."""
    monkeypatch.setattr(netlify_signin, "CLIENT_ID", "a-made-up-client")
    _saved(tmp_path, host="netlify", repository="", netlify_site=NETLIFY_SITE,
           credentials=settings.Credentials(store="keyring", github_account="github",
                                            google_account=None, netlify_account="netlify"))
    store.write_identity(tmp_path, store.Identity("A Journal"))
    with _setup_page(tmp_path, _GitHub()) as browser:
        overview = browser.get("/setup")[1]
        section = browser.get("/setup/connection")[1]
        address = browser.get("/setup/address")[1]
    netlify_name = words.say("setup.section.connection.netlify")
    assert f">{netlify_name}</a></h2>" in overview
    assert f">{words.say('setup.section.connection')}</a></h2>" not in overview
    assert f"<h1>{netlify_name}</h1>" in section
    assert 'name="repository"' not in section and 'name="key"' not in section
    assert words.say("setup.netlify_again") in section
    # PRESS-0503: a Netlify site's save checks no repository.
    assert f">{words.say('setup.save.netlify')}</button>" in address
    assert words.say("setup.save") not in address


@pytest.mark.parametrize("host, signed_in, held", [
    ("github", False, "setup.done.kept_key.file"),
    ("github", True, "setup.done.kept_sign_in.file"),
    ("netlify", True, "setup.done.kept_sign_in.netlify.file"),
])
def test_a_secret_kept_in_a_file_is_said_in_one_sentence(host, signed_in, held):
    """The done page says a file holds the key or sign-in in a whole sentence.
    Breaks when the store's own name is set into a sentence: the file store's
    name is "file", which read "Your Netlify sign-in is kept in file"."""
    from test_builder import _settings

    final = dataclasses.replace(_settings(), host=host)
    page = setup._done(final, credentials.Choice("file", "file"), signed_in=signed_in)
    assert words.say(held) in page
    assert "kept in file" not in page
