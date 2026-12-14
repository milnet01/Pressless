"""Publishing to Netlify (docs/specs/PRESS-0354-netlify-publishing.md § 4.4
to § 4.6), the `netlify` host behind `hosts`.

A publish sends Netlify the whole site as a map of path to SHA1, and uploads
only the files Netlify says it lacks; the deploy goes live once the last of
them arrives. Each deploy carries `pressless-files.json`, its own file list,
because Undo needs an earlier deploy's files and Netlify cannot list them.
Undo restores the earlier deploy, which costs no credit.

Requests go through `publisher.Transport`, and failures are `publisher`'s
classes, so a definite failure and an unknown outcome are told apart as on
GitHub (PRESS-0013). The pass rides only on requests to Netlify's API.
"""
from __future__ import annotations

import hashlib
import json
import math
import urllib.parse
from datetime import UTC, datetime, timedelta
from pathlib import Path

from pressless import progress, publisher
from pressless.settings import Settings

API = "https://api.netlify.com/api/v1"
FILE_LIST = "pressless-files.json"
PACE_SECONDS = 0.2          # between any two requests
POLL_SECONDS = 2.0          # between two reads of a deploy's state
READY_WITHIN = 300.0        # how long a deploy may take to go live
COUNT_DAYS = 30             # the window the count covers (§ 4.5)
PER_PAGE = 100              # deploys asked for per page
DEPLOY_HOSTS = ".netlify.app"   # where an earlier deploy may be downloaded from
SENDING = "progress.sending.netlify"    # the gauge's words while a publish uploads


class UnsendablePath(publisher.Refused):
    """A built file's path Netlify's upload address cannot carry."""


class DeployFailed(publisher.Refused):
    """Netlify ended the deploy in `error`; its own reason is in the text."""


class PreviousGone(publisher.NoPreviousState):
    """Netlify no longer keeps the earlier deploy."""


class NameTaken(publisher.PublishError):
    """Another Netlify site already has the name."""


class SitePrivate(publisher.Refused):
    """A deploy's own address refused Pressless (401 or 403): Netlify keeps
    the site private, behind team login or a visitor password, and no API
    serves an earlier deploy's files past that (PRESS-0503)."""


# Netlify's own kind of each publisher failure. The Face words a failure by
# its exact class, so each says "Netlify" where publisher's says "GitHub",
# while every caller that catches publisher's class still catches it.


class Unexpected(publisher.PublishError):
    """Netlify answered in a way Pressless does not read."""


class Unreachable(publisher.Unreachable):
    """No answer from Netlify, before anything changed."""


class OutcomeUnknown(publisher.OutcomeUnknown):
    """A write to Netlify whose result is unknown."""


class NotAllowed(publisher.Refused):
    """Netlify refused the request (403)."""


class SignInAgain(publisher.SignInRefused):
    """Netlify refused the pass (401): sign in again (§ 4.3 step 5)."""


class RateLimited(publisher.RateLimited):
    """Netlify asked Pressless to slow down, and retrying did not clear it."""


class Missing(publisher.RemoteStateMissing):
    """Something asked of Netlify is not there."""


class NoEarlier(publisher.NoPreviousState):
    """Netlify holds no earlier version Pressless can put back."""


def _now() -> datetime:
    """Read at call time, so a test can fix the clock."""
    return datetime.now(UTC)


class Netlify:
    name = "netlify"

    def plan(self, saved: Settings, folder: Path, key: str,
             transport: publisher.Transport | None, *,
             named: frozenset[str] = frozenset()) -> publisher.Plan:
        """§ 4.4: the reads `publish` makes and its comparison, and no write.
        A `named` path counts by presence alone (PRESS-0345)."""
        built = _built(folder, saved.untouchable)
        live = _live_files(_Session(transport, key), saved.netlify_site)
        local = {**_sent_map(built, live, saved.untouchable), **dict.fromkeys(named)}
        return publisher.Plan(*_compare(local, live, saved.untouchable))

    def publish(self, saved: Settings, folder: Path, key: str, message: str,
                transport: publisher.Transport | None) -> publisher.Outcome:
        """§ 4.4 steps 1 to 7. `message` is GitHub's; Netlify keeps none."""
        built = _built(folder, saved.untouchable)
        session = _Session(transport, key, waits_for_reset=SENDING)
        site = saved.netlify_site
        live = _live_files(session, site)
        sent = _sent_map(built, live, saved.untouchable)
        listed = _file_list(sent)
        full = {**sent, FILE_LIST: _sha1(listed)}
        if full == live:
            return publisher.Outcome("", (), ())        # PRESS-0009 INV-4's rule
        uploaded, removed = _compare(sent, live, saved.untouchable)

        deploy = session.json("POST", f"{API}/sites/{site}/deploys", unknown=True,
                              payload={"files": {"/" + p: s for p, s in full.items()},
                                       "async": True})
        deploy_id = _field(deploy, "id", "the deploy")
        try:
            deploy = _wait_for(session, deploy_id, {"prepared", "ready"}, deploy)
        except DeployFailed:
            raise
        except publisher.PublishError as exc:
            # Until Netlify says which files it lacks, the POST may have been
            # the last write.
            raise _unknown(exc) from None
        required = list(dict.fromkeys(deploy.get("required") or []))
        _upload(session, deploy_id, required, full, built, listed)
        try:
            _wait_for(session, deploy_id, {"ready"}, None)
        except DeployFailed:
            raise
        except publisher.PublishError as exc:
            raise _unknown(exc) from None
        return publisher.Outcome(deploy_id, uploaded, removed)

    def remote_paths(self, saved: Settings, key: str,
                     transport: publisher.Transport | None) -> tuple[str, ...]:
        live = _live_files(_Session(transport, key), saved.netlify_site)
        return tuple(sorted(path for path in live if path != FILE_LIST))

    def fetch_previous(self, saved: Settings, key: str, into: Path, prefix: str,
                       transport: publisher.Transport | None) -> publisher.Fetched:
        """§ 4.6 steps 1 to 3: the deploy before the live one, by publish
        time, and the files of it under `prefix`, written into `into` once
        every one has arrived."""
        session = _Session(transport, key, waits_for_reset="progress.downloading")
        site = saved.netlify_site
        shown = session.json("GET", f"{API}/sites/{site}")
        live = (shown.get("published_deploy") or {}).get("id")
        earlier = [deploy for deploy in _ready_deploys(session, site)
                   if deploy.get("id") != live and deploy.get("published_at")]
        if not earlier:
            raise NoEarlier("Netlify holds no earlier version of the site")
        previous = max(earlier, key=lambda deploy: _when(deploy["published_at"]))
        previous_id = _field(previous, "id", "the earlier deploy")
        base = _deploy_address(previous)
        listing = session.download(f"{base}/{FILE_LIST}")
        if listing is None:
            try:
                session.json("GET", f"{API}/deploys/{previous_id}")
            except Missing:
                raise PreviousGone("Netlify no longer keeps the earlier version") from None
            raise NoEarlier(
                "the earlier version on Netlify was not published by Pressless")
        files = _read_list(listing)
        wanted = sorted(path for path in files
                        if not prefix or path.startswith(prefix.rstrip("/") + "/"))
        into = Path(into)
        fetched = {}
        for index, path in enumerate(wanted):
            progress.count("progress.downloading", index, len(wanted))
            data = session.download(f"{base}/{urllib.parse.quote(path)}")
            if data is None or _sha1(data) != files[path]:
                raise Missing(
                    f"{path} of the earlier version on Netlify could not be read")
            target = into / path
            if not publisher._within_folder(target, into):
                raise publisher.UnfetchablePath(f"{path} would land outside the fetch area")
            fetched[target] = data
        try:
            for target, data in fetched.items():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
        except OSError as exc:
            raise publisher.FetchNotWritten(
                f"the earlier version could not be written: {exc.strerror}") from None
        return publisher.Fetched(previous_id, tuple(wanted))

    def step_back(self, saved: Settings, key: str, fetched: publisher.Fetched,
                  transport: publisher.Transport | None) -> publisher.Outcome:
        """§ 4.6 step 5: put the fetched deploy back live."""
        _Session(transport, key).json(
            "POST", f"{API}/sites/{saved.netlify_site}/deploys/{fetched.commit}/restore",
            unknown=True)
        return publisher.Outcome(fetched.commit, (), ())

    def recent_publishes(self, saved: Settings, key: str,
                         transport: publisher.Transport | None) -> int:
        """§ 4.5: this site's ready production deploys made in the last 30
        days."""
        since = _now() - timedelta(days=COUNT_DAYS)
        return sum(1 for deploy in _ready_deploys(_Session(transport, key), saved.netlify_site,
                                                  since=since)
                   if _when(deploy.get("created_at")) >= since)

    def kept_private(self, saved: Settings, key: str,
                     transport: publisher.Transport | None) -> bool:
        """PRESS-0503: whether Netlify shows visitors a sign-in or password
        page in place of the site, by team login or a visitor password."""
        shown = _Session(transport, key).json("GET", f"{API}/sites/{saved.netlify_site}")
        return isinstance(shown, dict) and (shown.get("sso_login") is True
                                            or shown.get("has_password") is True)


def create_site(name: str, key: str, transport: publisher.Transport | None = None) -> dict:
    """§ 4.4: a new Netlify site serving files as built, answered with at
    least its `id` and `ssl_url`, with team login switched off, as the site
    exists to be public. Raises NameTaken where the name is another site's."""
    session = _Session(transport, key)
    status, made = session.call(
        "POST", f"{API}/sites", passing={422},
        payload={"name": name, "processing_settings": {"html": {"pretty_urls": False}}})
    if status == 422:
        if "subdomain" in made.decode("utf-8", "replace"):
            raise NameTaken(f"the name {name} is taken on Netlify")
        raise Unexpected(f"Netlify refused the name {name}")
    site = _parse(made)
    _field(site, "id", "the new site")
    _field(site, "ssl_url", "the new site's address")
    try:
        session.json("PATCH", f"{API}/sites/{site['id']}", payload={"sso_login": False})
    except publisher.PublishError:
        pass    # the site is made; the publish preview names it private (PRESS-0503)
    return site


def site(saved: Settings, key: str, transport: publisher.Transport | None = None) -> dict:
    """The Netlify site as Netlify describes it: its `name` among the rest."""
    shown = _Session(transport, key).json("GET", f"{API}/sites/{saved.netlify_site}")
    _field(shown, "name", "the site's name")
    return shown


def change_site(saved: Settings, key: str, fields: dict,
                transport: publisher.Transport | None = None) -> None:
    """§ 4.9: set `fields` on the Netlify site, such as its custom domain."""
    _Session(transport, key).json("PATCH", f"{API}/sites/{saved.netlify_site}",
                                  payload=fields)


# --------------------------------------------------------------- publishing --


def _built(folder: Path, untouchable: tuple[str, ...]) -> dict[str, publisher._Local]:
    """Every built file and its plain SHA1. A path Netlify's upload address
    cannot carry refuses the publish here, before any request (§ 4.4 step 3)."""
    built = publisher._local_files(publisher._site_folder(Path(folder)), untouchable,
                                   blob=False)
    for path in sorted(built):
        if any(mark in path for mark in "#?") or any(
                ord(char) < 32 or ord(char) == 127 for char in path):
            raise UnsendablePath(
                f"{path} holds a #, a ? or a control character, which Netlify "
                f"cannot be sent; rename the file and publish again")
    built.pop(FILE_LIST, None)   # Pressless writes its own
    return built


def _sent_map(built: dict[str, publisher._Local], live: dict[str, str],
              untouchable: tuple[str, ...]) -> dict[str, str]:
    """§ 4.4 step 4, less the file list: every built file, and every live file
    the untouchable list keeps, at its live SHA1."""
    kept = {path: sha for path, sha in live.items()
            if path != FILE_LIST and publisher._is_protected(path, untouchable)}
    return {**kept, **{path: local.sha for path, local in built.items()}}


def _file_list(sent: dict[str, str]) -> bytes:
    """`pressless-files.json`: its bytes depend only on the map."""
    return json.dumps({"format": 1, "files": {"/" + p: s for p, s in sent.items()}},
                      sort_keys=True, separators=(",", ":")).encode("utf-8")


def _compare(local: dict[str, str | None], live: dict[str, str],
             untouchable: tuple[str, ...]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """`uploaded`: a path the live site lacks, or holds at another SHA1 (a
    None SHA1 counts by presence). `removed`: a live path not in the map.
    Neither names the file list."""
    uploaded = sorted(path for path, sha in local.items()
                      if path not in live or (sha is not None and live[path] != sha))
    removed = sorted(path for path in live if path not in local and path != FILE_LIST
                     and not publisher._is_protected(path, untouchable))
    return tuple(uploaded), tuple(removed)


def _live_files(session: _Session, site: str | None) -> dict[str, str]:
    """§ 4.4 step 2: the live deploy's paths and SHA1s."""
    listing = session.json("GET", f"{API}/sites/{site}/files")
    if not isinstance(listing, list):
        raise Unexpected("Netlify's list of the site's files is not readable")
    return {entry["path"].lstrip("/"): entry["sha"] for entry in listing
            if isinstance(entry, dict) and isinstance(entry.get("path"), str)
            and isinstance(entry.get("sha"), str)}


def _upload(session: _Session, deploy_id: str, required: list[str], full: dict[str, str],
            built: dict[str, publisher._Local], listed: bytes) -> None:
    """§ 4.4 step 6: each required SHA1 once, from the first path carrying
    it, each file hashed again first. Only the last upload's loss leaves the
    outcome unknown: nothing goes live before it arrives."""
    first: dict[str, str] = {}
    for path in sorted(full):
        first.setdefault(full[path], path)
    for index, sha in enumerate(required):
        progress.count(SENDING, index, len(required))
        path = first.get(sha)
        if path is None or (path != FILE_LIST and path not in built):
            raise Unexpected("Netlify asked for a file Pressless did not send")
        if path == FILE_LIST:
            data = listed
        else:
            try:
                data = built[path].path.read_bytes()
            except OSError as exc:
                raise publisher._unreadable(path, exc) from exc
            if _sha1(data) != sha:
                raise publisher._changed(path)
        session.call("PUT", f"{API}/deploys/{deploy_id}/files/{urllib.parse.quote(path)}",
                     data=data, unknown=index == len(required) - 1)
    progress.count(SENDING, len(required), len(required))


def _wait_for(session: _Session, deploy_id: str, wanted: set[str],
              answered: dict | None) -> dict:
    """Read the deploy until its state is one of `wanted`, for at most
    READY_WITHIN. `error` is DeployFailed, with Netlify's reason."""
    waited = 0.0
    deploy = answered
    while True:
        if deploy is None:
            deploy = session.json("GET", f"{API}/deploys/{deploy_id}")
        state = deploy.get("state")
        if state in wanted:
            return deploy
        if state == "error":
            reason = deploy.get("error_message") or "no reason given"
            raise DeployFailed(f"Netlify refused the publish: {reason}")
        if waited >= READY_WITHIN:
            raise Unexpected(
                f"Netlify had not finished the publish after {READY_WITHIN:.0f}s")
        session.pause(POLL_SECONDS)
        waited += POLL_SECONDS
        deploy = None


def _unknown(exc: publisher.PublishError) -> publisher.OutcomeUnknown:
    return OutcomeUnknown(f"after the last write to Netlify, {exc}")


# --------------------------------------------------------------------- undo --


def _ready_deploys(session: _Session, site: str | None, *,
                   since: datetime | None = None) -> list[dict]:
    """The site's ready production deploys, newest first, every page; with
    `since`, it stops at the first page reaching past it."""
    held: list[dict] = []
    for page in range(1, 1000):
        shown = session.json(
            "GET", f"{API}/sites/{site}/deploys?production=true&state=ready"
                   f"&page={page}&per_page={PER_PAGE}")
        if not isinstance(shown, list):
            raise Unexpected("Netlify's list of deploys is not readable")
        held.extend(deploy for deploy in shown if isinstance(deploy, dict))
        if len(shown) < PER_PAGE or (since is not None and shown and isinstance(
                shown[-1], dict) and _when(shown[-1].get("created_at")) < since):
            break
    return held


def _deploy_address(deploy: dict) -> str:
    """§ 4.6 step 3: the deploy's own address, which must be Netlify's."""
    address = deploy.get("deploy_ssl_url")
    parts = urllib.parse.urlsplit(address if isinstance(address, str) else "")
    if parts.scheme != "https" or not (parts.hostname or "").endswith(DEPLOY_HOSTS) \
            or parts.path.strip("/") or parts.query:
        raise Missing(
            "the earlier version on Netlify is not at a Netlify address")
    return f"https://{parts.hostname}"


def _read_list(data: bytes) -> dict[str, str]:
    """A deploy's `pressless-files.json`, as paths without their leading
    slash."""
    try:
        held = json.loads(data)
    except (ValueError, RecursionError):
        held = None
    files = held.get("files") if isinstance(held, dict) and held.get("format") == 1 else None
    if not isinstance(files, dict) or not all(
            isinstance(p, str) and isinstance(s, str) for p, s in files.items()):
        raise NoEarlier(
            "the earlier version on Netlify carries no list Pressless can read")
    return {path.lstrip("/"): sha for path, sha in files.items()}


# ------------------------------------------------------------------ requests --


class _Session:
    """One call's requests to Netlify, paced, with `publisher`'s rules for a
    rate limit. Holds the pass for the call and never puts it in a message;
    it is sent only to API."""

    def __init__(self, transport: publisher.Transport | None, key: str, *,
                 waits_for_reset: str = "") -> None:
        self._client = transport or publisher._Urllib()
        self._key = key
        self._sent = False
        self._waits_for_reset = waits_for_reset
        self._waiting = progress.waiter()

    def pause(self, seconds: float) -> None:
        self._client.wait(seconds)

    def json(self, method: str, url: str, *, payload: dict | None = None,
             unknown: bool = False):
        _, data = self.call(method, url, payload=payload, unknown=unknown)
        try:
            return _parse(data)
        except publisher.PublishError:
            if unknown:
                raise OutcomeUnknown(
                    f"Netlify's answer to {method} {_where(url)} is not readable") from None
            raise

    def download(self, url: str) -> bytes | None:
        """A file from a deploy's own address; None where it answers 404."""
        status, data = self.call("GET", url, passing={404})
        return None if status == 404 else data

    def call(self, method: str, url: str, *, payload: dict | None = None,
             data: bytes | None = None, unknown: bool = False,
             passing: frozenset[int] | set[int] = frozenset()) -> tuple[int, bytes]:
        """Send one request and answer (status, body) for a 2xx or a status
        in `passing`. Anything else raises. With `unknown`, a write that went
        unanswered, or answered in a way that does not say whether it was
        applied, is OutcomeUnknown."""
        headers = {"User-Agent": "Pressless"}
        if url.startswith(API + "/"):
            headers["Authorization"] = f"Bearer {self._key}"
        body = data
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        elif data is not None:
            headers["Content-Type"] = "application/octet-stream"
        where = f"{method} {_where(url)}"
        attempts, reset_waited = 0, False
        while True:
            if self._sent:
                self._client.wait(PACE_SECONDS)
            self._sent = True
            try:
                status, answered_headers, answer = self._client.request(
                    method, url, body, headers)
            except OSError as exc:
                failure = OutcomeUnknown if unknown else Unreachable
                raise failure(f"no answer from Netlify for {where} "
                              f"({type(exc).__name__})") from None
            hint = publisher._retry_hint(status, answered_headers, answer)
            if hint is not None:
                if (hint.reset and self._waits_for_reset and not reset_waited
                        and publisher.MAX_WAIT_SECONDS < hint.seconds
                        <= publisher.MAX_RESET_WAIT_SECONDS):
                    reset_waited = True
                    self._wait_for_reset(hint.seconds)
                    continue
                attempts += 1
                if hint.seconds > publisher.MAX_WAIT_SECONDS or attempts > publisher.MAX_RETRIES:
                    raise RateLimited(f"Netlify asked us to wait on {where}")
                self._client.wait(min(hint.seconds * publisher.RETRY_BACKOFF ** (attempts - 1),
                                      publisher.MAX_WAIT_SECONDS))
                continue
            if 200 <= status < 300 or status in passing:
                return status, answer
            if unknown and status >= 500:
                raise OutcomeUnknown(
                    f"Netlify answered {status} to {where}, so whether it was applied "
                    f"is unknown")
            raise _failure(status, where, api=url.startswith(API + "/"))

    def _wait_for_reset(self, seconds: float) -> None:
        """A spent allowance, counted down where the progress record shows
        it, as on GitHub (PRESS-0471)."""
        left = seconds
        try:
            while left > 0:
                self._waiting(math.ceil(left), self._waits_for_reset)
                step = min(publisher.COUNTDOWN_SECONDS, left)
                self._client.wait(step)
                left -= step
        finally:
            self._waiting(None, self._waits_for_reset)


def _failure(status: int, where: str, *, api: bool) -> publisher.PublishError:
    """The typed failure for a status. From the API, a 401 is a pass to sign
    in again for (§ 4.3 step 5); from a deploy's own address, which the pass
    never reaches, a 401 or 403 is a private site (PRESS-0503)."""
    if not api and status in (401, 403):
        return SitePrivate(f"Netlify keeps the site private: {where} answered {status}")
    if status == 401:
        return SignInAgain(f"Netlify refused the sign-in for {where}")
    if status == 403:
        return NotAllowed(f"Netlify refused {where}")
    if status == 404:
        return Missing(f"Netlify has nothing at {where}")
    return Unexpected(f"Netlify answered {status} for {where}")


def _where(url: str) -> str:
    """A request's address for a message: its path, without the query."""
    parts = urllib.parse.urlsplit(url)
    return f"{parts.hostname}{parts.path}"


def _parse(data: bytes):
    try:
        return json.loads(data or b"{}")
    except (ValueError, RecursionError):
        raise Unexpected("Netlify's answer is not valid JSON") from None


def _field(mapping, key: str, what: str) -> str:
    value = mapping.get(key) if isinstance(mapping, dict) else None
    if not isinstance(value, str) or not value:
        raise Unexpected(f"Netlify's answer does not name {what}")
    return value


def _sha1(data: bytes) -> str:
    return hashlib.sha1(data, usedforsecurity=False).hexdigest()


def _when(stamp: object) -> datetime:
    """Netlify's time stamp; one that cannot be read is the distant past."""
    try:
        return datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
    except ValueError:
        return datetime.min.replace(tzinfo=UTC)

