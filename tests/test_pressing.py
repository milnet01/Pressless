# The running press and how it ended, known to Pressless itself (PRESS-0235).
#
# Each test names the invariant it holds, from
# docs/specs/PRESS-0235-press-status.md § 5. The words a page must carry are
# written out here rather than imported: shared, they would compare the module
# against itself.
#
# A publish is held mid-run by a transport that waits on an event at its first
# request, so a test can ask Pressless what it knows while the press runs.
from __future__ import annotations

import contextlib
import json
import re
import shutil
import subprocess
import threading
import urllib.parse
from collections.abc import Iterator
from pathlib import Path

import pytest
from _face_session import Browser
from test_page_editor import _folder
from test_publisher import _listing, _reads, _Transport, _writes
from test_setup import _answers, _GitHub, _saved, _setup_page, _Store

from pressless import (
    credentials,
    editor,
    editor_scripts,
    face,
    overview,
    page_editor,
    pressing,
    publishing,
    store,
    undo,
)
from pressless.face import Request

KEY = "not a real key for the press tests"
PUBLISHING = "Publishing… this can take a few minutes the first time."
PUBLISHED = "Published. Your site shows it within a few minutes."
NOT_PUBLISHED = "Not published. The reason is below."


class _Held(_Transport):
    """Waits at its first request until `release` is set, or raises `raises`."""

    def __init__(self, raises: BaseException | None = None) -> None:
        super().__init__(reads=_reads(_listing([])), writes=_writes())
        self.started, self.release = threading.Event(), threading.Event()
        self.raises = raises

    def request(self, method, url, body, headers):
        if not self.started.is_set():
            self.started.set()
            if self.raises is not None:
                raise self.raises
            assert self.release.wait(30), "the test never let the press go"
        return super().request(method, url, body, headers)


class _Quick(Browser):
    """One browser per Face, since the opening link is spent once. Every request
    must answer within a second, which INV-2, INV-3 and INV-5 ask of a press in
    flight, unless it says otherwise."""

    def __init__(self, served: face.Face) -> None:
        super().__init__(served, timeout=1)

    def request(self, method, path, form=None, *, timeout: float = 1, **more):
        self.timeout = timeout
        return super().request(method, path, form, **more)


class _Unforeseen(BaseException):
    """Past every route's `except Exception` (INV-4)."""


@pytest.fixture
def folder(tmp_path, monkeypatch) -> Path:
    monkeypatch.setattr(credentials, "read", lambda kind, folder, account: KEY)
    return _folder(tmp_path)


@contextlib.contextmanager
def _pressless(folder: Path, transport: _Transport) -> Iterator[_Quick]:
    served = face.serve(folder)
    try:
        editor.register(served, folder)
        overview.register(served, folder)
        publishing.register(served, folder, transport=transport)
        page_editor.register(served, folder, transport=transport)
        undo.register(served, folder, transport=transport)
        pressing.register(served)
        yield _Quick(served)
    finally:
        served.stop()


def _entry_form(folder: Path) -> dict[str, str]:
    path = store.path_for(folder, "seaside", draft=False)
    return {"slug": "seaside", "draft": "0", "base": editor.digest(path),
            "title": "Seaside", "categories": "", "tags": "", "body": "Words."}


def _page_form(folder: Path) -> dict[str, str]:
    path = store.html_path_for(folder, "pages", "about")
    return {"kind": "pages", "name": "about", "view": page_editor.CODE, "show": "",
            "waiting": "0", "base": editor.digest(path),
            "text": store.read_html(path)}


@contextlib.contextmanager
def _held_publish(browser: _Quick, folder: Path, transport: _Held) -> Iterator[None]:
    """A publish running in the background, held at its first upload request."""
    replies: list[tuple[int, str]] = []
    form = _entry_form(folder)

    def press() -> None:
        status, _, text = browser.request("POST", "/publish", form, timeout=30)
        replies.append((status, text))

    thread = threading.Thread(target=press)
    thread.start()
    try:
        assert transport.started.wait(10), "the publish never reached GitHub"
        yield
    finally:
        transport.release.set()
        thread.join(30)
    assert replies and replies[0][0] == 200, replies


def _press(browser: _Quick) -> dict:
    status, _, text = browser.request("GET", "/press")
    assert status == 200, text
    return json.loads(text)


def _line(page: str) -> str:
    """The press row's status line."""
    return page.split('id="publish-status"', 1)[1].split("</p>", 1)[0]


# ------------------------------------------------------------------ INV-1 ---


def test_one_press_at_a_time():
    assert pressing.start(pressing.PUBLISH) is True
    assert pressing.start(pressing.PUBLISH) is False
    assert pressing.start(pressing.UNDO) is False
    pressing.end(pressing.Outcome("Done."))
    assert pressing.start(pressing.UNDO) is True


def test_the_usage_report_reads_whether_a_press_succeeded(monkeypatch):
    """PRESS-0262 § 4.4, PRESS-0326. Breaks when pressing.run judges a press by
    its outcome's words, so new success words count as a failure."""
    reported = []
    monkeypatch.setattr(pressing.usage, "report",
                        lambda name, **values: reported.append((name, values)))
    pressing.run(pressing.PUBLISH, None, lambda told: told(
        pressing.Outcome("Published, in words written later.", done=True)))
    pressing.run(pressing.UNDO, None, lambda told: told(
        pressing.Outcome(pressing.say("script.press.undone"))))
    pressing.forget()
    assert reported == [("press", {"kind": "publish", "ended": "done"}),
                        ("press", {"kind": "undo", "ended": "failed"})]


# ------------------------------------------------------------------ INV-2 ---


def test_the_press_is_known_while_it_runs(folder):
    transport = _Held()
    with _pressless(folder, transport) as browser:
        with _held_publish(browser, folder, transport):
            assert _press(browser) == {"running": True, "kind": "publish",
                                      "said": PUBLISHING, "failure": None}
        assert _press(browser)["running"] is False
        assert _press(browser)["said"] == PUBLISHED


# ------------------------------------------------------------------ INV-3 ---


def test_a_second_press_is_refused(folder):
    transport = _Held()
    with _pressless(folder, transport) as browser:
        with _held_publish(browser, folder, transport):
            for path, form in (("/publish", _entry_form(folder)),
                               ("/page/publish", _page_form(folder)),
                               # PRESS-0195 § 4.4: Remove and Rename are presses.
                               ("/page/remove", {"kind": "pages", "name": "about"}),
                               ("/page/rename", {"kind": "pages", "name": "about",
                                                 "to": "Our story"}),
                               ("/undo", {})):
                status, _, text = browser.request("POST", path, form)
                assert status == 200, (path, text)
                reply = json.loads(text)
                assert reply["busy"] is True and reply["said"] == PUBLISHING, (path, reply)
                assert reply.get("published", reply.get("undone")) is False, (path, reply)
                assert reply["failure"] is None, (path, reply)
            # The held press waits before its first request is recorded, so any
            # request here came from a refused press.
            assert transport.requests == [], transport.requests
            assert _press(browser)["running"] is True


def test_a_refused_publish_keeps_the_page_on_its_file(folder):
    transport = _Held()
    with _pressless(folder, transport) as browser:
        with _held_publish(browser, folder, transport):
            form = _entry_form(folder)
            reply = json.loads(browser.request("POST", "/publish", form)[2])
            assert (reply["slug"], reply["draft"], reply["base"]) == (
                "seaside", False, form["base"])
            page = _page_form(folder)
            reply = json.loads(browser.request("POST", "/page/publish", page)[2])
            assert (reply["waiting"], reply["base"]) == (False, page["base"])


# ------------------------------------------------------------------ INV-4 ---


def test_an_unforeseen_failure_ends_the_press(folder):
    transport = _Held(raises=_Unforeseen())
    with _pressless(folder, transport) as browser:
        body = urllib.parse.urlencode(_entry_form(folder)).encode("utf-8")
        with pytest.raises(_Unforeseen):
            publishing._publish(browser.served, folder, Request("POST", "/publish", {}, body),
                                transport)
        assert _press(browser) == {"running": False, "kind": None, "said": NOT_PUBLISHED,
                                  "failure": None}


# ------------------------------------------------------------------ INV-5 ---


def test_an_editor_opened_mid_press_holds(folder):
    transport = _Held()
    with _pressless(folder, transport) as browser:
        with _held_publish(browser, folder, transport):
            for path in ("/edit?slug=seaside", "/page?kind=pages&name=about"):
                status, _, page = browser.request("GET", path)
                assert status == 200, (path, page)
                assert 'class="press-status"' in page, path
                assert f">{PUBLISHING}</p>" in page, path
                assert 'data-press="hold"' in page, path


# ------------------------------------------------------------------ INV-6 ---


def test_the_outcome_shows_until_a_save(folder):
    transport = _Held()
    with _pressless(folder, transport) as browser:
        with _held_publish(browser, folder, transport):
            pass
        # The press has ended, so no request here is bound by the second a press
        # in flight must answer within: a slow Windows runner once took longer.
        for path in ("/edit?slug=seaside", "/page?kind=pages&name=about"):
            status, _, page = browser.request("GET", path, timeout=10)
            assert status == 200, (path, page)
            assert _line(page).endswith(f">{PUBLISHED}"), (path, _line(page))
        status, _, text = browser.request("POST", "/page/save", _page_form(folder), timeout=10)
        assert status == 200, text
        for path in ("/edit?slug=seaside", "/page?kind=pages&name=about"):
            line = _line(browser.request("GET", path, timeout=10)[2])
            assert PUBLISHED not in line, (path, line)
        assert _line(browser.request("GET", "/page?kind=pages&name=about", timeout=10)[2]
                     ).endswith(">Changes not published yet"), "the page's standing words"


# ------------------------------------------------------------------ INV-7 ---


def test_every_page_asks_about_the_press():
    assert pressing.start(pressing.PUBLISH)
    held = pressing.holding()
    assert held is not None
    for name, script in (("entry", editor._EDITOR_SCRIPT), ("page", page_editor._PAGE_SCRIPT),
                         ("undo", editor_scripts.UNDO_SCRIPT), ("holding", held)):
        assert 'fetch("/press")' in script, name
        assert "Keep this page open." not in script, name


# ------------------------------------------------------------------ INV-8 ---


REASON = "The reason this press failed."


def _failed() -> None:
    """A publish that ended in a failure, as the record holds it."""
    assert pressing.start(pressing.PUBLISH)
    pressing.end(pressing.Outcome(NOT_PUBLISHED, f"<p>{REASON}</p>"))


def test_ok_and_other_changes_forget_the_outcome(folder, monkeypatch, tmp_path):
    """PRESS-0246, PRESS-0251: a failed press's box reopened on every page,
    even after OK, after the journal was switched on and after Settings was
    saved. Each of those now forgets it, as a save does."""
    with _pressless(folder, _Held()) as browser:
        for forgetting in (("POST", "/press/forget"), ("POST", "/journal")):
            _failed()
            assert REASON in browser.request("GET", "/")[2], forgetting
            status, _, text = browser.request(*forgetting)
            assert status in (204, 303), (forgetting, status, text)
            assert REASON not in browser.request("GET", "/")[2], forgetting

        _failed()
        for path in ("/", "/edit?slug=seaside", "/page?kind=pages&name=about"):
            page = browser.request("GET", path)[2]
            marked = re.findall(r'<dialog class="message"[^>]*><div id="([\w-]+)">'
                                r'(?:(?!</dialog>).)*?</div><p>'
                                r'<button type="button" data-close data-forget>',
                                page, re.DOTALL)
            assert marked == ["failure"], (path, marked)
            assert len(re.findall(r"<button[^>]*data-forget", page)) == 1, path
            assert 'fetch("/press/forget"' in page, path

    settings_folder = tmp_path / "settings-page"
    settings_folder.mkdir()
    _saved(settings_folder)
    _Store(monkeypatch)
    _failed()
    with _setup_page(settings_folder, _GitHub()) as browser:
        status, page = browser.post(_answers(key=""))
    assert status == 200, page
    assert pressing.state()["failure"] is None, "a Settings save keeps the outcome"


# ------------------------------------------------------------ decision 5 ---

# The asker runs in a browser; Node runs it against a stand-in line and button,
# with a fetch that never reaches Pressless and a clock that does not wait.
_NODE = shutil.which("node")
_ASKER_HARNESS = """const window = globalThis;
const line = {textContent: "", dataset: {}};
const button = {disabled: false};
const document = {
  getElementById: (id) => (id === "publish-status" ? line : null),
  querySelectorAll: () => [button],
  querySelector: () => null,
};
let asked = 0;
const fetch = () => { asked += 1; return Promise.reject(new TypeError("Failed to fetch")); };
const setTimeout = (run) => { if (asked > 1000) process.exit(3); run(); };
const say = (key) => "<" + key + ">";
%s
(async () => {
  await window.presslessPress.ask();
  process.stdout.write(JSON.stringify({said: line.textContent, disabled: button.disabled}));
})();
"""


@pytest.mark.skipif(_NODE is None, reason="needs node to run the page's script")
def test_a_page_stops_asking_once_pressless_has_gone(tmp_path):
    """Decision 5: no page asks forever. Breaks when a page whose Pressless has
    stopped asks every two seconds for ever, with its buttons off and nothing
    said."""
    harness = tmp_path / "asker.js"
    harness.write_text(_ASKER_HARNESS % pressing.SCRIPT, encoding="utf-8")
    run = subprocess.run([_NODE, str(harness)], capture_output=True,  # noqa: S603
                         check=False, timeout=30)
    assert run.returncode == 0, "the page was still asking after a thousand tries"
    assert json.loads(run.stdout) == {"said": "<script.press.unreachable>", "disabled": False}


_PLAN_HARNESS = """const window = globalThis;
const say = (key) => key;
const sayCount = (amount, one) => one;
const element = (tag) => {
  const node = {tag, children: [], dataset: {}, classList: {add: () => {}},
    append: (...nodes) => node.children.push(...nodes), addEventListener: () => {},
    focus: () => {}, close: () => {}, remove: () => {},
    showModal: () => { throw new Error("InvalidStateError"); }};
  return node;
};
const document = {createElement: element, body: {append: () => {}}};
%s
window.presslessPlan({pages: [], added: 1, removed: 0}).then(
  (answer) => process.stdout.write(JSON.stringify(answer)),
  () => process.stdout.write(JSON.stringify("rejected")));
"""


@pytest.mark.skipif(_NODE is None, reason="needs node to run the page's script")
def test_a_plan_box_that_cannot_open_answers_not_yet(tmp_path):
    """PRESS-0345 § 4.4: presslessPlan answers false for a box that cannot
    open, as its comment promises. Breaks when showModal's throw rejects the
    promise, which the press reads as a dropped connection."""
    plan = pressing.SCRIPT[pressing.SCRIPT.index("window.presslessPlan ="):]
    harness = tmp_path / "plan.js"
    harness.write_text(_PLAN_HARNESS % plan, encoding="utf-8")
    run = subprocess.run([_NODE, str(harness)], capture_output=True,  # noqa: S603
                         check=True, timeout=30)
    assert json.loads(run.stdout) is False

