"""Signing in to Netlify (docs/specs/PRESS-0354-netlify-publishing.md § 4.3).

Netlify's sign-in is the implicit flow: the browser comes back to a
registered address with the pass in the address's fragment. The Face's port
changes at each start, so a listener on RETURN_PORT, bound to 127.0.0.1,
waits for that one return while a sign-in is under way. Its page reads the
fragment, clears it, and hands the pass back with the `state` it was sent
out with; any other state is refused. The listener closes once it has the
pass, or after WAIT_SECONDS.

The pass is held in memory from then until `user` has checked it and the
Face has stored it. No pass reaches a page, the log or a message.
"""
from __future__ import annotations

import hmac
import html
import http.server
import json
import secrets
import threading
import time
import urllib.parse
from collections.abc import Callable

from pressless import netlify
from pressless.publisher import PublishError, Transport
from pressless.words import say

CLIENT_ID = "8pyVfZks3b5HnLWZd5pR7NUS5BNiF4W4UOBUFHU3jf8"   # not a secret
RETURN_PORT = 47613
RETURN_PATH = "/netlify/back"
AUTHORIZE_URL = "https://app.netlify.com/authorize"
WAIT_SECONDS = 600.0
_MOST = 4096        # the most a return may send


class PortTaken(PublishError):
    """Another program holds RETURN_PORT."""


class NotFinished(PublishError):
    """Netlify did not hand a pass back: declined, or the wait ran out."""


def available() -> bool:
    """Whether this copy of Pressless carries a registered Netlify app."""
    return bool(CLIENT_ID)


def redirect_uri() -> str:
    return f"http://127.0.0.1:{RETURN_PORT}{RETURN_PATH}"


def user(token: str, transport: Transport | None = None) -> str:
    """§ 4.3 step 4: the signed-in person's name, which only a working pass
    answers. A refused pass is SignInRefused."""
    answer = netlify._Session(transport, token).json("GET", f"{netlify.API}/user")
    name = answer.get("full_name") or answer.get("email") if isinstance(answer, dict) else None
    return name if isinstance(name, str) and name else "Netlify"


class Waiting:
    """One sign-in waiting for its return. Made by the press that starts it;
    raises PortTaken where the port is another program's."""

    def __init__(self, *, clock: Callable[[], float] = time.monotonic) -> None:
        self.state = secrets.token_urlsafe(32)
        self._clock = clock
        self._ends = clock() + WAIT_SECONDS
        self._lock = threading.Lock()
        self._pass: str | None = None
        self._declined = False
        self._closing = False
        try:
            self._server = _Listener(("127.0.0.1", RETURN_PORT), _Return)
        except OSError:
            raise PortTaken(f"port {RETURN_PORT} is in use by another program") from None
        self._server.waiting = self
        self._thread = threading.Thread(target=self._serve, name="netlify-return",
                                        daemon=True)
        self._thread.start()

    @property
    def address(self) -> tuple[str, int]:
        return self._server.server_address[:2]

    def link(self) -> str:
        """Where the person signs in (§ 4.3 step 1)."""
        return AUTHORIZE_URL + "?" + urllib.parse.urlencode({
            "client_id": CLIENT_ID, "response_type": "token",
            "redirect_uri": redirect_uri(), "state": self.state})

    def listening(self) -> bool:
        return self._thread.is_alive()

    def take(self) -> str | None:
        """The pass once it has come back, handed over once; None while the
        wait goes on. NotFinished where it was declined or ran out."""
        with self._lock:
            token, self._pass = self._pass, None
            declined = self._declined
        if token is not None:
            self.close()
            return token
        if declined or not self.listening():
            raise NotFinished("Netlify did not hand back a pass")
        return None

    def close(self) -> None:
        self._closing = True
        if threading.current_thread() is not self._thread:
            self._thread.join()

    def offer(self, state: str, token: str, error: str) -> bool:
        """A return's answer. Taken only where `state` is the one sent out
        (INV-2); anything else is ignored and the wait goes on."""
        if not hmac.compare_digest(state.encode(), self.state.encode()):
            return False
        with self._lock:
            if self._closing:
                return False
            if error or not token:
                self._declined = True
            else:
                self._pass = token
        self._closing = True
        return not error and bool(token)

    def _serve(self) -> None:
        try:
            while not self._closing and self._clock() < self._ends:
                self._server.handle_request()
        finally:
            self._server.server_close()


class _Listener(http.server.HTTPServer):
    timeout = 0.2           # how often the loop looks at the clock
    waiting: Waiting

    def handle_error(self, request, client_address) -> None:
        pass                # nothing a stranger sends is logged


class _Return(http.server.BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:   # noqa: A002 -- the base's name
        pass                # no request line reaches a log

    def do_GET(self) -> None:
        if urllib.parse.urlsplit(self.path).path != RETURN_PATH:
            return self._send(404, b"", "text/plain")
        self._send(200, _return_page().encode("utf-8"), "text/html; charset=utf-8")

    def do_POST(self) -> None:
        if self.path != RETURN_PATH:
            return self._send(404, b"", "text/plain")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = _MOST + 1
        if not 0 < length <= _MOST:
            return self._send(400, b"", "text/plain")
        try:
            sent = json.loads(self.rfile.read(length))
        except (ValueError, RecursionError):
            sent = None
        if not isinstance(sent, dict):
            return self._send(400, b"", "text/plain")
        fields = [sent.get(name) if isinstance(sent.get(name), str) else ""
                  for name in ("state", "access_token", "error")]
        taken = self.server.waiting.offer(*fields)
        self._send(200, json.dumps({"ok": taken}).encode(), "application/json")

    def _send(self, status: int, body: bytes, kind: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)


def _return_page() -> str:
    """§ 4.3 step 2: read the fragment, clear it, hand it back."""
    done = json.dumps(say("netlify_setup.back.done"))
    not_done = json.dumps(say("netlify_setup.back.not_done"))
    return (
        '<!doctype html><meta charset="utf-8"><title>Pressless</title>'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<p id="said">{html.escape(say("netlify_setup.back.working"))}</p>'
        "<script>"
        "const got = new URLSearchParams(location.hash.slice(1));"
        "const said = document.getElementById('said');"
        "history.replaceState(null, '', location.pathname);"
        "fetch(location.pathname, {method: 'POST', headers: {'Content-Type': 'application/json'},"
        " body: JSON.stringify({access_token: got.get('access_token') || '',"
        " state: got.get('state') || '', error: got.get('error') || ''})})"
        ".then(r => r.json())"
        f".then(j => {{ said.textContent = j.ok ? {done} : {not_done}; }})"
        f".catch(() => {{ said.textContent = {not_done}; }});"
        "</script>")
