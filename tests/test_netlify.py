# Publishing to Netlify (docs/specs/PRESS-0354-netlify-publishing.md § 4.4,
# § 4.5). Nothing here talks to Netlify: `FakeNetlify` holds a site, its
# deploys and their files, and answers as the live check of 2026-12-01 saw
# Netlify answer. Fixtures are sentinel words, never real writing.
from __future__ import annotations

import hashlib
import json
import urllib.parse
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from pressless import face, netlify, progress, publisher, settings

SITE = "site-1"
API = netlify.API
DROP = "drop"       # what a failure hook returns for "no answer"
NOW = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


def sha1(data: bytes) -> str:
    return hashlib.sha1(data, usedforsecurity=False).hexdigest()


def _stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%S.000Z")


class FakeNetlify:
    """A recording double for publisher.Transport, standing in for Netlify's
    API and for the deploys' own addresses.

    `requests` records (method, url, body) in call order. `fail` is asked
    before each request is answered, with (method, url, fake); it returns
    None to answer as usual, DROP for no answer, or (status, body).
    `restore_updates` is whether a restore moves the restored deploy's
    `published_at`, as Netlify was seen to (§ 15). `ends_in_error` makes the
    next deploy end `error`."""

    def __init__(self, *, restore_updates: bool = True) -> None:
        self.blobs: dict[str, bytes] = {}
        self.deploys: dict[str, dict] = {}
        self.live: str | None = None
        self.requests: list[tuple[str, str, bytes | None]] = []
        self.waits: list[float] = []
        self.fail: Callable | None = None
        self.restore_updates = restore_updates
        self.ends_in_error = False
        self.clock = NOW - timedelta(days=1)
        self.taken: set[str] = set()
        self.site_fields: dict = {}     # what GET /sites/{id} adds, PATCH changes

    # -- seeding ---------------------------------------------------------

    def seed(self, files: dict[str, bytes], *, created: datetime | None = None,
             state: str = "ready", publish: bool = True) -> str:
        """A deploy Pressless did not make, holding `files`."""
        for data in files.values():
            self.blobs[sha1(data)] = data
        deploy = self._new({"/" + path: sha1(data) for path, data in files.items()})
        deploy["state"] = state
        if created is not None:
            deploy["created_at"] = _stamp(created)
        if publish and state == "ready":
            self._go_live(deploy)
        return deploy["id"]

    def live_files(self) -> dict[str, str]:
        return dict(self.deploys[self.live]["files"]) if self.live else {}

    def writes(self) -> list[tuple[str, str, bytes | None]]:
        return [request for request in self.requests if request[0] != "GET"]

    def puts(self) -> list[bytes]:
        return [body for method, _, body in self.requests if method == "PUT"]

    def all_uploaded(self) -> bool:
        return any(d["state"] == "uploaded" for d in self.deploys.values())

    # -- the protocol ----------------------------------------------------

    def wait(self, seconds: float) -> None:
        self.waits.append(seconds)

    def request(self, method: str, url: str, body: bytes | None,
                headers: dict[str, str]) -> tuple[int, dict[str, str], bytes]:
        self.requests.append((method, url, body))
        if self.fail is not None:
            told = self.fail(method, url, self)
            if told == DROP:
                raise OSError("no answer")
            if told is not None:
                return told[0], {}, json.dumps(told[1]).encode()
        status, answer = self._answer(method, url, body)
        data = answer if isinstance(answer, bytes) else json.dumps(answer).encode()
        return status, {}, data

    def _answer(self, method: str, url: str, body: bytes | None):
        parts = urllib.parse.urlsplit(url)
        if parts.hostname and parts.hostname.endswith("--sea.netlify.app"):
            return self._download(parts)
        if not url.startswith(API):
            return 404, {"message": "not here"}
        path = parts.path[len(urllib.parse.urlsplit(API).path):]
        query = dict(urllib.parse.parse_qsl(parts.query))
        pieces = path.strip("/").split("/")
        if method == "POST" and pieces == ["sites"]:
            return self._create(json.loads(body))
        if pieces[:2] == ["sites", SITE]:
            rest = pieces[2:]
            if method == "GET" and rest == []:
                return 200, self._site()
            if method == "PATCH" and rest == []:
                self.site_fields.update(json.loads(body))
                return 200, self._site()
            if method == "GET" and rest == ["files"]:
                return 200, [{"id": p, "path": p, "sha": s}
                             for p, s in sorted(self.live_files().items())]
            if method == "POST" and rest == ["deploys"]:
                return 200, self._deploy(json.loads(body))
            if method == "GET" and rest == ["deploys"]:
                return 200, self._list(query)
            if method == "POST" and len(rest) == 3 and rest[2] == "restore":
                return self._restore(rest[1])
        if pieces[0] == "deploys" and pieces[1] in self.deploys:
            deploy = self.deploys[pieces[1]]
            if method == "GET" and len(pieces) == 2:
                return 200, self._poll(deploy)
            if method == "PUT" and pieces[2] == "files":
                return self._upload(deploy, body)
        return 404, {"message": "Not Found"}

    # -- Netlify's behaviour ---------------------------------------------

    def _site(self) -> dict:
        live = self.deploys.get(self.live) if self.live else None
        return {"id": SITE, "name": "sea", "ssl_url": "https://sea.netlify.app",
                "published_deploy": self._public(live) if live else None,
                **self.site_fields}

    def _new(self, files: dict[str, str]) -> dict:
        self.clock += timedelta(minutes=1)
        number = len(self.deploys) + 1
        deploy = {"id": f"d{number}", "state": "preparing", "files": files,
                  "required": sorted({s for s in files.values() if s not in self.blobs}),
                  "created_at": _stamp(self.clock), "published_at": None,
                  "context": "production",
                  "deploy_ssl_url": f"https://d{number}--sea.netlify.app",
                  "uploaded": set()}
        self.deploys[deploy["id"]] = deploy
        return deploy

    def _public(self, deploy: dict) -> dict:
        return {key: value for key, value in deploy.items()
                if key not in ("files", "uploaded")}

    def _deploy(self, sent: dict) -> dict:
        assert sent.get("async") is True
        return self._public(self._new(sent["files"]))

    def _poll(self, deploy: dict) -> dict:
        if deploy["state"] == "preparing":
            deploy["state"] = "prepared"
        elif deploy["state"] in ("prepared", "uploaded") and \
                deploy["uploaded"] >= set(deploy["required"]):
            if self.ends_in_error:
                deploy["state"], deploy["error_message"] = "error", "a made up refusal"
            else:
                deploy["state"] = "ready"
                self._go_live(deploy)
        return self._public(deploy)

    def _upload(self, deploy: dict, body: bytes):
        digest = sha1(body)
        assert digest in deploy["required"], "uploaded a file Netlify did not ask for"
        self.blobs[digest] = body
        deploy["uploaded"].add(digest)
        if deploy["uploaded"] >= set(deploy["required"]):
            deploy["state"] = "uploaded"
        return 200, {"id": "x"}

    def _go_live(self, deploy: dict) -> None:
        self.clock += timedelta(minutes=1)
        deploy["published_at"] = _stamp(self.clock)
        self.live = deploy["id"]

    def _list(self, query: dict) -> list[dict]:
        held = sorted(self.deploys.values(), key=lambda d: d["created_at"], reverse=True)
        if query.get("state"):
            held = [d for d in held if d["state"] == query["state"]]
        if query.get("production") == "true":
            held = [d for d in held if d["context"] == "production"]
        page, per = int(query.get("page", 1)), int(query.get("per_page", 100))
        return [self._public(d) for d in held[(page - 1) * per:page * per]]

    def _restore(self, deploy_id: str):
        deploy = self.deploys.get(deploy_id)
        if deploy is None:
            return 404, {"message": "Not Found"}
        if self.restore_updates:
            self._go_live(deploy)
        else:
            self.live = deploy_id
        return 200, self._public(deploy)

    def _download(self, parts: urllib.parse.SplitResult):
        number = parts.hostname.split("--")[0]
        deploy = self.deploys.get(number)
        path = urllib.parse.unquote(parts.path)
        if deploy is None or path not in deploy["files"]:
            return 404, b"Not Found"
        return 200, self.blobs[deploy["files"][path]]

    def _create(self, sent: dict):
        if sent["name"] in self.taken:
            return 422, {"code": 422, "message": "Validation failed",
                         "errors": {"subdomain": ["must be unique"]}}
        self.taken.add(sent["name"])
        return 201, {"id": SITE, "name": sent["name"],
                     "ssl_url": f"https://{sent['name']}.netlify.app"}


# --------------------------------------------------------------- fixtures --


def _saved(tmp_path: Path, untouchable: tuple[str, ...] = ("keep",)) -> settings.Settings:
    return settings.Settings(
        site_folder=tmp_path / "site", repository="", site_address="https://sea.netlify.app",
        daily_prompt_filter="", untouchable=untouchable,
        credentials=settings.Credentials(store="file", github_account="github",
                                         google_account=None, netlify_account="netlify"),
        analytics_property_id=None, host="netlify", netlify_site=SITE)


def _build(folder: Path, files: dict[str, bytes]) -> Path:
    """Replace the site folder's files with `files`, as a build does."""
    if folder.exists():
        for path in sorted(folder.rglob("*"), reverse=True):
            path.unlink() if path.is_file() else path.rmdir()
    for name, data in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(data)
    return folder


@pytest.fixture(autouse=True)
def _clock(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(netlify, "_now", lambda: NOW)


HOST = netlify.Netlify()


def _publish(saved: settings.Settings, fake: FakeNetlify) -> publisher.Outcome:
    return HOST.publish(saved, saved.site_folder, "a made up pass", "unused", fake)


# ------------------------------------------------------------------ INV-5 ---


def test_nothing_changed_sends_no_write(tmp_path: Path) -> None:
    """INV-5. Breaks when a POST /deploys is sent for an unchanged site."""
    saved = _saved(tmp_path)
    fake = FakeNetlify()
    _build(saved.site_folder, {"index.html": b"<p>sea</p>", "a.css": b"p{}"})
    first = _publish(saved, fake)
    assert first.uploaded == ("a.css", "index.html")
    fake.requests.clear()
    again = _publish(saved, fake)
    assert fake.writes() == []
    assert (again.uploaded, again.removed) == ((), ())


# ------------------------------------------------------------------ INV-6 ---


def test_the_map_and_uploads(tmp_path: Path) -> None:
    """INV-6. Breaks when the untouchable file is dropped or uploaded, the
    stale file stays, or the shared SHA is sent twice."""
    saved = _saved(tmp_path)
    fake = FakeNetlify()
    fake.seed({"keep/mine.txt": b"left alone", "old.html": b"<p>stale</p>",
               "index.html": b"<p>before</p>"})
    _build(saved.site_folder, {"index.html": b"<p>twin</p>", "copy.html": b"<p>twin</p>"})
    outcome = _publish(saved, fake)

    posted = json.loads(next(body for method, url, body in fake.requests
                             if method == "POST" and url.endswith("/deploys")))["files"]
    listed = json.dumps({"format": 1, "files": {
        "/copy.html": sha1(b"<p>twin</p>"), "/index.html": sha1(b"<p>twin</p>"),
        "/keep/mine.txt": sha1(b"left alone")}}, sort_keys=True,
        separators=(",", ":")).encode()
    assert posted == {"/copy.html": sha1(b"<p>twin</p>"), "/index.html": sha1(b"<p>twin</p>"),
                      "/keep/mine.txt": sha1(b"left alone"),
                      "/pressless-files.json": sha1(listed)}
    assert sorted(fake.puts()) == sorted([b"<p>twin</p>", listed])
    assert (outcome.uploaded, outcome.removed) == (("copy.html", "index.html"), ("old.html",))
    assert fake.live_files() == posted


# ------------------------------------------------------------------ INV-7 ---


def test_failure_before_last_upload_is_definite(tmp_path: Path) -> None:
    """INV-7: a dropped upload that is not the last, and a deploy ending
    `error`, are definite failures. Breaks when either is OutcomeUnknown."""
    saved = _saved(tmp_path)
    fake = FakeNetlify()
    _build(saved.site_folder, {"a.html": b"<p>a</p>", "b.html": b"<p>b</p>"})
    fake.fail = lambda method, url, _: DROP if method == "PUT" else None
    with pytest.raises(publisher.PublishError) as stopped:
        _publish(saved, fake)
    assert not isinstance(stopped.value, publisher.OutcomeUnknown)
    assert fake.live is None

    fake.fail, fake.ends_in_error = None, True
    with pytest.raises(netlify.DeployFailed) as refused:
        _publish(saved, fake)
    assert "a made up refusal" in str(refused.value)
    assert fake.live is None


def test_failure_after_last_upload_is_unknown(tmp_path: Path) -> None:
    """INV-7: no answer to the last upload, or to a poll after it, is
    OutcomeUnknown. Breaks when either reads as definite."""
    saved = _saved(tmp_path)
    _build(saved.site_folder, {"a.html": b"<p>a</p>"})

    fake = FakeNetlify()
    puts = []

    def last_put(method, url, _):
        if method == "PUT":
            puts.append(url)
            return DROP if len(puts) == 2 else None   # a.html, then the list
        return None
    fake.fail = last_put
    with pytest.raises(publisher.OutcomeUnknown):
        _publish(saved, fake)

    fake = FakeNetlify()
    fake.fail = lambda method, url, f: (DROP if method == "GET" and "/deploys/" in url
                                        and f.all_uploaded() else None)
    with pytest.raises(publisher.OutcomeUnknown):
        _publish(saved, fake)


def test_failure_with_nothing_required_is_unknown(tmp_path: Path) -> None:
    """INV-7: where Netlify holds every file, the POST is the last write, so
    no answer to it, or to a poll after it, is OutcomeUnknown."""
    saved = _saved(tmp_path)
    fake = FakeNetlify()
    one, two = {"a.html": b"<p>one</p>"}, {"a.html": b"<p>two</p>"}
    for files in (one, two):
        _build(saved.site_folder, files)
        _publish(saved, fake)
    _build(saved.site_folder, one)
    sent = len(fake.puts())

    fake.fail = lambda method, url, _: DROP if method == "POST" else None
    with pytest.raises(publisher.OutcomeUnknown):
        _publish(saved, fake)

    fake.fail = lambda method, url, _: DROP if method == "GET" and "/deploys/" in url else None
    with pytest.raises(publisher.OutcomeUnknown):
        _publish(saved, fake)
    assert len(fake.puts()) == sent, "Netlify held every file, so nothing is uploaded"


# ------------------------------------------------------------------ INV-8 ---


def test_a_file_changed_mid_publish_is_refused(tmp_path: Path) -> None:
    """INV-8. Breaks when the changed bytes are uploaded, or a later upload
    is sent."""
    saved = _saved(tmp_path)
    fake = FakeNetlify()
    _build(saved.site_folder, {"a.html": b"<p>a</p>", "b.html": b"<p>b</p>"})

    def change(method, url, _):
        if method == "POST":
            (saved.site_folder / "a.html").write_bytes(b"<p>changed</p>")
        return None
    fake.fail = change
    with pytest.raises(publisher.PublishError) as refused:
        _publish(saved, fake)
    assert not isinstance(refused.value, publisher.OutcomeUnknown)
    assert "a.html" in str(refused.value)
    assert b"<p>changed</p>" not in fake.puts()
    # Netlify asks in its own order: every upload before a.html's turn, none after.
    asked = fake.deploys["d1"]["required"]
    assert len(fake.puts()) == asked.index(sha1(b"<p>a</p>"))


# ------------------------------------------------------------------ INV-9 ---


@pytest.mark.parametrize("name", ["a#b.html", "a?b.html", "a\x01b.html"])
def test_unsendable_paths_are_refused(tmp_path: Path, name: str) -> None:
    """INV-9. Breaks when a request is sent first, or the sentence omits the
    path."""
    saved = _saved(tmp_path)
    try:
        _build(saved.site_folder, {"index.html": b"<p>i</p>", name: b"<p>odd</p>"})
    except OSError:
        pytest.skip(f"this system's disk cannot hold {name!r}")
    fake = FakeNetlify()
    with pytest.raises(netlify.UnsendablePath) as refused:
        _publish(saved, fake)
    assert name in str(refused.value)
    assert fake.requests == []


# ----------------------------------------------------------------- INV-10 ---


def test_plan_writes_nothing_and_agrees(tmp_path: Path) -> None:
    """INV-10. Breaks when plan sends any non-GET, or plan and publish
    disagree."""
    saved = _saved(tmp_path)
    fake = FakeNetlify()
    fake.seed({"keep/mine.txt": b"left alone", "old.html": b"<p>stale</p>",
               "same.html": b"<p>same</p>"})
    _build(saved.site_folder, {"same.html": b"<p>same</p>", "new.html": b"<p>new</p>"})
    planned = HOST.plan(saved, saved.site_folder, "a made up pass", fake)
    assert fake.writes() == []
    outcome = _publish(saved, fake)
    assert (planned.uploaded, planned.removed) == (outcome.uploaded, outcome.removed)
    assert (planned.uploaded, planned.removed) == (("new.html",), ("old.html",))

    named = HOST.plan(saved, saved.site_folder, "a made up pass", fake,
                      named=frozenset({"photo.jpg", "same.html"}))
    assert named.uploaded == ("photo.jpg",) and named.removed == ()


# ----------------------------------------------------------------- INV-11 ---


def test_the_count(tmp_path: Path) -> None:
    """INV-11: only ready production deploys made in the last 30 days count.
    Breaks when the `error` deploy or the 31-day-old one is counted."""
    fake = FakeNetlify()
    for days in (1, 10, 29):
        fake.seed({"a.html": b"%d" % days}, created=NOW - timedelta(days=days))
    fake.seed({"a.html": b"old"}, created=NOW - timedelta(days=31))
    fake.seed({"a.html": b"bad"}, created=NOW - timedelta(days=2), state="error")
    assert HOST.recent_publishes(_saved(tmp_path), "a made up pass", fake) == 3


# ----------------------------------------------------------------- INV-19 ---


def test_create_site(tmp_path: Path) -> None:
    """INV-19. Breaks when the body lacks pretty_urls: false, or a taken name
    shows as any other failure."""
    fake = FakeNetlify()
    made = netlify.create_site("sea-notes", "a made up pass", fake)
    assert made["id"] == SITE
    sent = json.loads(next(body for method, _, body in fake.requests if method == "POST"))
    assert sent == {"name": "sea-notes",
                    "processing_settings": {"html": {"pretty_urls": False}}}
    with pytest.raises(netlify.NameTaken):
        netlify.create_site("sea-notes", "a made up pass", fake)
    fake.fail = lambda *_: (422, {"errors": {"name": ["is too long"]}})
    with pytest.raises(publisher.PublishError) as other:
        netlify.create_site("x" * 70, "a made up pass", fake)
    assert not isinstance(other.value, netlify.NameTaken)


# ---------------------------------------------------------------- PRESS-0503 ---


def test_a_new_site_has_team_login_switched_off() -> None:
    """PRESS-0503: create_site switches Netlify's team login off on the site
    it made, which exists to be public; a refused switch still answers the
    site. Breaks when no PATCH follows the POST, or its failure loses the
    site."""
    fake = FakeNetlify()
    fake.site_fields["sso_login"] = True        # the account keeps every site behind it
    made = netlify.create_site("sea-notes", "a made up pass", fake)
    assert made["id"] == SITE
    method, url, body = fake.writes()[-1]
    assert (method, url, json.loads(body)) == ("PATCH", f"{API}/sites/{SITE}",
                                               {"sso_login": False})
    assert fake.site_fields["sso_login"] is False

    fake = FakeNetlify()
    fake.fail = lambda method, url, _: (403, {"message": "no"}) if method == "PATCH" else None
    assert netlify.create_site("sea-notes", "a made up pass", fake)["id"] == SITE


@pytest.mark.parametrize(("fields", "private"), [
    ({}, False), ({"sso_login": False, "has_password": False}, False),
    ({"sso_login": True}, True), ({"has_password": True}, True)])
def test_a_private_site_is_told_apart(tmp_path: Path, fields: dict, private: bool) -> None:
    """PRESS-0503: a site behind team login or a visitor password is private,
    read with one GET. Breaks when either is missed, or a public site reads
    as private."""
    fake = FakeNetlify()
    fake.site_fields.update(fields)
    assert HOST.kept_private(_saved(tmp_path), "a made up pass", fake) is private
    assert [(method, url) for method, url, _ in fake.requests] == [
        ("GET", f"{API}/sites/{SITE}")]


def test_the_gauge_names_netlify(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """PRESS-0503: publishing to Netlify reports its own words, and a wait
    names no host. Breaks when the gauge says GitHub on a Netlify publish."""
    saved = _saved(tmp_path)
    said: list[str] = []
    monkeypatch.setattr(netlify.progress, "count", lambda key, *_: said.append(key))
    _build(saved.site_folder, {"a.html": b"<p>a</p>"})
    _publish(saved, FakeNetlify())
    assert "progress.sending.netlify" in said and "progress.sending" not in said
    shown = face.progress_said(progress.Counted("progress.sending.netlify", 1, 2,
                                                seconds_left=61))["said"]
    assert "Netlify" in shown and "GitHub" not in shown


def test_a_rejected_pass_asks_to_sign_in_again(tmp_path: Path) -> None:
    """§ 4.3 step 5: a 401 is SignInRefused, and nothing more is sent."""
    saved = _saved(tmp_path)
    _build(saved.site_folder, {"a.html": b"<p>a</p>"})
    fake = FakeNetlify()
    fake.fail = lambda *_: (401, {"message": "Access Denied"})
    with pytest.raises(publisher.SignInRefused):
        _publish(saved, fake)
    assert len(fake.requests) == 1


def test_the_pass_goes_only_to_the_api(tmp_path: Path) -> None:
    """INV-4's request half: the pass rides only on requests to Netlify's API,
    never in a body and never to a deploy's own address."""
    saved = _saved(tmp_path)
    _build(saved.site_folder, {"a.html": b"<p>a</p>"})
    seen = []

    class Watching(FakeNetlify):
        def request(self, method, url, body, headers):
            seen.append((url, body, headers))
            return super().request(method, url, body, headers)
    fake = Watching()
    _publish(saved, fake)
    for url, body, headers in seen:
        assert b"a made up pass" not in (body or b"")
        carried = headers.get("Authorization") == "Bearer a made up pass"
        assert carried == url.startswith(API), url

