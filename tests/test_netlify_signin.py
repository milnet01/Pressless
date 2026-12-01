# Signing in to Netlify (docs/specs/PRESS-0354-netlify-publishing.md § 4.3).
#
# Netlify is `FakeNetlify` from tests/test_netlify.py, answering /user too,
# and the credential store a recording double: nothing reaches Netlify or
# the machine's keyring. The return listener is real, on a port the system
# chooses (tests/conftest.py), and the browser's return is a POST to it. The
# pass is a plain sentinel word, so the push gate's scanner leaves it alone.
from __future__ import annotations

import contextlib
import dataclasses
import json
import socket
import time
import urllib.request
from collections.abc import Iterator
from pathlib import Path

import pytest
from _face_session import Browser
from test_netlify import SITE, FakeNetlify, _build

from pressless import (
    credentials,
    face,
    netlify,
    netlify_setup,
    netlify_signin,
    publisher,
    settings,
)

PASS = "plain-netlify-pass-sentinel"  # noqa: S105 -- a sentinel, not a secret
PAGE = netlify_setup.PAGE


class _Netlify(FakeNetlify):
    """FakeNetlify answering /user for the one pass it knows; `user_status`
    makes it answer otherwise."""

    user_status = 200

    def request(self, method, url, body, headers):
        if url == f"{netlify.API}/user":
            self.requests.append((method, url, body))
            if headers.get("Authorization") != f"Bearer {PASS}":
                return 401, {}, b'{"message": "Access Denied"}'
            if self.user_status != 200:
                return self.user_status, {}, b'{"message": "made up trouble"}'
            return 200, {}, json.dumps({"full_name": "A Made Up Person"}).encode()
        return super().request(method, url, body, headers)


class _Store:
    """credentials.read and write as a recording double."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.held: dict[str, str] = {}
        monkeypatch.setattr(credentials, "read",
                            lambda kind, folder, account: self.held[account])
        monkeypatch.setattr(credentials, "write",
                            lambda kind, folder, account, secret:
                            self.held.__setitem__(account, secret))


@pytest.fixture(autouse=True)
def _registered(monkeypatch):
    monkeypatch.setattr(netlify_signin, "CLIENT_ID", "a-made-up-client")


@pytest.fixture
def made(monkeypatch) -> list[netlify_signin.Waiting]:
    """Every listener a sign-in opens, so a test can reach its port."""
    held: list[netlify_signin.Waiting] = []
    real = netlify_signin.Waiting

    def making(**kwargs):
        held.append(real(**kwargs))
        return held[-1]
    monkeypatch.setattr(netlify_signin, "Waiting", making)
    yield held
    for waiting in held:
        waiting.close()


@contextlib.contextmanager
def _served(folder: Path, fake: FakeNetlify) -> Iterator[Browser]:
    served = face.serve(folder)
    try:
        netlify_setup.register(served, folder, transport=fake)
        yield Browser(served)
    finally:
        served.stop()


def _saved(folder: Path) -> None:
    settings.save(folder, settings.Settings(
        site_folder=folder / "site", repository="owner/owner.github.io",
        site_address="https://example.org", daily_prompt_filter="", untouchable=(),
        credentials=settings.Credentials(store="keyring", github_account="github",
                                         google_account=None),
        analytics_property_id=None))


def _return(waiting: netlify_signin.Waiting, **fields: str) -> tuple[int, str]:
    """What the return page's script sends the listener."""
    host, port = waiting.address
    request = urllib.request.Request(
        f"http://{host}:{port}{netlify_signin.RETURN_PATH}", method="POST",
        data=json.dumps(fields).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=5) as answered:  # noqa: S310 -- http to the test listener
        return answered.status, answered.read().decode()


def _bound(address: tuple[str, int]) -> bool:
    with contextlib.closing(socket.socket()) as probe:
        probe.settimeout(1)
        return probe.connect_ex(address) == 0


def _closes(waiting: netlify_signin.Waiting) -> bool:
    for _ in range(50):
        if not waiting.listening():
            return True
        time.sleep(0.05)
    return False


# ------------------------------------------------------------------ INV-2 ---


def test_a_wrong_state_stores_nothing(tmp_path, monkeypatch, made):
    """INV-2. The pass is valid and /user answers 200, so only the state
    comparison can refuse it. Breaks when the listener stores the first pass
    it is sent."""
    _saved(tmp_path)
    keyring = _Store(monkeypatch)
    with _served(tmp_path, _Netlify()) as browser:
        status, _, page = browser.request("POST", PAGE)
        assert status == 200 and "app.netlify.com/authorize" in page, page
        waiting = made[-1]
        assert waiting.state in page

        _, said = _return(waiting, state="a-state-never-sent", access_token=PASS)
        assert json.loads(said) == {"ok": False}
        _, _, page = browser.request("POST", PAGE)
        assert keyring.held == {}
        assert waiting.listening()
        assert "has not sent Pressless your sign-in" in page

        _return(waiting, state=waiting.state, access_token=PASS)
        _, _, page = browser.request("POST", PAGE)
        assert "Signed in to Netlify as A Made Up Person" in page, page
        assert keyring.held == {"netlify": PASS}
        assert settings.load(tmp_path).credentials.netlify_account == "netlify"


# ------------------------------------------------------------------ INV-3 ---


def test_listener_lives_only_while_waiting():
    """INV-3. Breaks when it binds 0.0.0.0, or a port is still bound after
    the pass is taken or the wait runs out."""
    waiting = netlify_signin.Waiting()
    address = waiting.address
    assert address[0] == "127.0.0.1"
    assert _bound(address)
    assert waiting.take() is None
    _return(waiting, state=waiting.state, access_token=PASS)
    assert waiting.take() == PASS
    assert _closes(waiting)
    assert not _bound(address)

    now = [0.0]
    ending = netlify_signin.Waiting(clock=lambda: now[0])
    address = ending.address
    assert ending.listening()
    now[0] = netlify_signin.WAIT_SECONDS + 1
    assert _closes(ending)
    assert not _bound(address)
    with pytest.raises(netlify_signin.NotFinished):
        ending.take()


def test_a_declined_sign_in_is_not_finished(tmp_path, monkeypatch, made):
    """§ 6: declining on Netlify says sign-in was not finished, stores
    nothing, and the next Next starts again."""
    _saved(tmp_path)
    keyring = _Store(monkeypatch)
    with _served(tmp_path, _Netlify()) as browser:
        browser.request("POST", PAGE)
        _return(made[-1], state=made[-1].state, error="access_denied")
        _, _, page = browser.request("POST", PAGE)
        assert "Sign-in was not finished" in page
        _, _, page = browser.request("POST", PAGE)
        assert len(made) == 2 and made[-1].listening()
    assert keyring.held == {}


def test_a_taken_port_is_said(tmp_path, monkeypatch, made):
    """§ 6: another program on the port is said, and nothing is stored."""
    _saved(tmp_path)
    keyring = _Store(monkeypatch)
    with contextlib.closing(socket.socket()) as holder:
        holder.bind(("127.0.0.1", 0))
        holder.listen()
        monkeypatch.setattr(netlify_signin, "RETURN_PORT", holder.getsockname()[1])
        with _served(tmp_path, _Netlify()) as browser:
            _, _, page = browser.request("POST", PAGE)
    assert "Another program is using the port" in page
    assert keyring.held == {}


# ------------------------------------------------------------------ INV-4 ---


def test_the_pass_is_never_written(tmp_path, monkeypatch, made):
    """INV-4: no Netlify pass reaches a page, the log, any file Pressless
    writes, a request body, or an exception's text. Breaks when any of those
    holds the sentinel."""
    _saved(tmp_path)
    keyring = _Store(monkeypatch)
    pages: list[str] = []
    fake = _Netlify()
    with _served(tmp_path, fake) as browser:
        pages.append(browser.request("GET", PAGE)[2])
        pages.append(browser.request("POST", PAGE)[2])
        host, port = made[-1].address
        with urllib.request.urlopen(
                f"http://{host}:{port}{netlify_signin.RETURN_PATH}", timeout=5) as shown:
            pages.append(shown.read().decode())
        _return(made[-1], state=made[-1].state, access_token=PASS)
        pages.append(browser.request("POST", PAGE)[2])
        pages.append(browser.request("GET", PAGE)[2])
        assert keyring.held == {"netlify": PASS}

        # Netlify refusing, or failing, while the pass is in hand.
        fake.user_status = 500
        browser.request("POST", PAGE)
        _return(made[-1], state=made[-1].state, access_token=PASS)
        pages.append(browser.request("POST", PAGE)[2])
    assert all(PASS not in page for page in pages)

    raised: list[BaseException] = []
    for status in (401, 500):
        fake.user_status = status
        with pytest.raises(publisher.PublishError) as failed:
            netlify_signin.user(PASS if status == 500 else "another pass", fake)
        raised.append(failed.value)

    saved = settings.load(tmp_path)
    on_netlify = dataclasses.replace(saved, host="netlify", netlify_site=SITE,
                                     credentials=dataclasses.replace(
                                         saved.credentials, netlify_account="netlify"))
    _build(on_netlify.site_folder, {"index.html": b"<p>sea</p>"})
    netlify.Netlify().publish(on_netlify, on_netlify.site_folder, PASS, "", fake)
    fake.fail = lambda method, url, _: (500, {"message": "made up"}) if method == "PUT" else None
    _build(on_netlify.site_folder, {"index.html": b"<p>changed</p>"})
    with pytest.raises(publisher.PublishError) as failed:
        netlify.Netlify().publish(on_netlify, on_netlify.site_folder, PASS, "", fake)
    raised.append(failed.value)

    assert all(PASS.encode() not in (body or b"") for _, _, body in fake.requests)
    assert all(PASS not in str(exc) and PASS not in repr(exc.args) for exc in raised)
    written = [path for path in tmp_path.rglob("*")
               if path.is_file() and PASS.encode() in path.read_bytes()]
    assert written == []
