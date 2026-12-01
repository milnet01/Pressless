# Moving a GitHub site to Netlify (docs/specs/PRESS-0354-netlify-publishing.md
# § 4.8). GitHub is test_publisher's recording double and Netlify is
# FakeNetlify, behind one transport that records every request, so a write
# to GitHub would show. The credential store is a recording double.
from __future__ import annotations

import contextlib
import dataclasses
from collections.abc import Iterator
from pathlib import Path

import pytest
from _face_session import Browser
from test_netlify import SITE
from test_netlify_signin import PASS, _Netlify, _return
from test_publisher import _listing, _reads, _Transport, _writes
from test_publishing import _entry, _folder

from pressless import (
    credentials,
    face,
    netlify_move,
    netlify_signin,
    publisher,
    settings,
    store,
)

ADDRESS = netlify_move.ADDRESS
GITHUB_KEY = "plain-github-key-sentinel"   # noqa: S105 -- a sentinel, not a secret


class _Both(_Netlify):
    """GitHub's API answered by test_publisher's double, everything else by
    FakeNetlify; every request recorded here."""

    def __init__(self, on_github: tuple[str, ...]) -> None:
        super().__init__()
        self.github = _Transport(reads=_reads(_listing([(path, "0" * 40)
                                                        for path in on_github])),
                                 writes=_writes())

    def request(self, method, url, body, headers):
        if url.startswith(publisher.API):
            self.requests.append((method, url, body))
            return self.github.request(method, url, body, headers)
        return super().request(method, url, body, headers)

    def to_github(self) -> list[tuple[str, str]]:
        return [(method, url) for method, url, _ in self.requests
                if url.startswith(publisher.API)]


@pytest.fixture(autouse=True)
def _registered(monkeypatch):
    monkeypatch.setattr(netlify_signin, "CLIENT_ID", "a-made-up-client")


@pytest.fixture
def made(monkeypatch) -> Iterator[list[netlify_signin.Waiting]]:
    held: list[netlify_signin.Waiting] = []
    real = netlify_signin.Waiting
    monkeypatch.setattr(netlify_signin, "Waiting",
                        lambda **kwargs: held.append(real(**kwargs)) or held[-1])
    yield held
    for waiting in held:
        waiting.close()


@pytest.fixture
def keyring(monkeypatch) -> dict[str, str]:
    held = {"github": GITHUB_KEY}
    monkeypatch.setattr(credentials, "read", lambda kind, folder, account: held[account])
    monkeypatch.setattr(credentials, "write",
                        lambda kind, folder, account, secret: held.__setitem__(account, secret))
    return held


@contextlib.contextmanager
def _served(folder: Path, fake: _Both) -> Iterator[Browser]:
    served = face.serve(folder)
    try:
        netlify_move.register(served, folder, transport=fake)
        yield Browser(served)
    finally:
        served.stop()


def _github_site(tmp_path: Path) -> Path:
    folder = _folder(tmp_path)
    held = settings.load(folder)
    settings.save(folder, dataclasses.replace(held, site_address="https://owner.github.io"))
    store.write(folder, _entry("seaside"), draft=False)
    return folder


def _to_the_move(browser: Browser, made: list[netlify_signin.Waiting]) -> str:
    """Walk the move to its last step; that step's page."""
    _, _, page = browser.request("GET", ADDRESS)
    assert 'value="explain"' in page, page
    browser.request("POST", ADDRESS, {"step": "explain", "go": "next"})
    browser.request("POST", ADDRESS, {"step": "netlify", "go": "next"})
    _return(made[-1], state=made[-1].state, access_token=PASS)
    _, _, page = browser.request("POST", ADDRESS, {"step": "netlify", "go": "next"})
    assert 'value="name"' in page, page
    _, _, page = browser.request("POST", ADDRESS, {"step": "name", "go": "next",
                                                   "netlify_name": "sea-notes"})
    assert 'value="move"' in page, page
    return page


# ----------------------------------------------------------------- INV-15 ---


def test_a_move_never_writes_to_github(tmp_path, made, keyring):
    """INV-15. Breaks when a non-GET reaches api.github.com, or Settings
    switch before the deploy is ready."""
    folder = _github_site(tmp_path)
    fake = _Both(on_github=("index.html", "README.md", ".nojekyll", "CNAME"))
    with _served(folder, fake) as browser:
        _, _, page = browser.request("GET", ADDRESS)
        assert "<li>README.md</li>" in page
        assert "<li>.nojekyll</li>" not in page and "<li>index.html</li>" not in page
        _to_the_move(browser, made)
        assert settings.load(folder).host == "github"
        _, _, done = browser.request("POST", ADDRESS, {"step": "move", "go": "next"})
    assert "Your site is on Netlify." in done, done
    assert [method for method, _ in fake.to_github() if method != "GET"] == []
    moved = settings.load(folder)
    assert (moved.host, moved.netlify_site) == ("netlify", SITE)
    assert moved.repository == "owner/owner.github.io"
    assert moved.site_address == "https://sea-notes.netlify.app"
    assert moved.credentials.netlify_account == "netlify"
    assert keyring["netlify"] == PASS
    assert fake.live is not None


def test_a_failed_move_leaves_settings(tmp_path, made, keyring):
    """INV-15. Breaks when Settings change after a deploy ending `error`."""
    folder = _github_site(tmp_path)
    before = settings.path_for(folder).read_bytes()
    fake = _Both(on_github=("index.html",))
    fake.ends_in_error = True
    with _served(folder, fake) as browser:
        _to_the_move(browser, made)
        _, _, page = browser.request("POST", ADDRESS, {"step": "move", "go": "next"})
    assert "Netlify refused the publish." in page, page
    assert settings.path_for(folder).read_bytes() == before
    assert [method for method, _ in fake.to_github() if method != "GET"] == []
