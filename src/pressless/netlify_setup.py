"""Signing in to Netlify from the Face (PRESS-0354 § 4.3), at `/setup/netlify`,
and the sign-in step first-run setup and the move page share.

Talking to Netlify is `netlify_signin`'s; this module holds a sign-in under
way and stores the pass it brings, because only the Face reaches Credentials
(`docs/design.md` rule 10). The pass is held in memory from the return
until Netlify has answered for it, then stored under this site's own name.
"""
from __future__ import annotations

import dataclasses
import html
import re
import threading
import time
from collections.abc import Callable
from pathlib import Path

from pressless import credentials, netlify, netlify_signin, publisher, settings, sites, wizard
from pressless.face import Face, Reply, Request, loaded_settings, message_box
from pressless.words import say

PAGE = "/setup/netlify"
# Netlify's rule for a site's name, which is its address's first label.
_NAME = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")


@dataclasses.dataclass(frozen=True)
class Signed:
    """A sign-in finished and stored."""
    name: str       # the person's name on Netlify, for the page
    account: str    # the name the pass is filed under


class SignIn:
    """One sign-in under way. Each `press` is one press of Next: the first
    opens the return listener and shows the link; later ones look for the
    pass. The listener is never held across two sign-ins."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._lock = threading.Lock()
        self._clock = clock
        self._waiting: netlify_signin.Waiting | None = None

    def press(self, store: str, folder: Path,
              transport: publisher.Transport | None) -> str | Signed:
        """Signed once the pass is checked and stored; until then, what to
        tell the person. PortTaken, and Netlify's own failures, are raised."""
        with self._lock:
            if self._waiting is None:
                self._waiting = netlify_signin.Waiting(clock=self._clock)
                return say("netlify_setup.open_it")
            try:
                token = self._waiting.take()
            except netlify_signin.NotFinished:
                self._waiting = None
                return say("netlify_setup.not_finished")
            if token is None:
                return say("netlify_setup.not_heard")
            self._waiting = None
        name = netlify_signin.user(token, transport)    # only a working pass is stored
        account = sites.account("netlify", folder)
        credentials.write(store, Path(folder), account, token)
        return Signed(name, account)

    def shown(self) -> str:
        """The link to Netlify while a sign-in waits, in a place kept for it
        from the start, so Next does not move (PRESS-0236)."""
        with self._lock:
            waiting = self._waiting
        if waiting is None or not waiting.listening():
            return '<div class="sign-in-slot"></div>'
        e = html.escape
        return ('<div class="sign-in-slot"><p>'
                f'<a href="{e(waiting.link(), quote=True)}" target="_blank" rel="noopener">'
                f'{say("netlify_setup.open_link")}</a></p></div>')

    def stop(self) -> None:
        with self._lock:
            waiting, self._waiting = self._waiting, None
        if waiting is not None:
            waiting.close()


def token(folder: Path, store: str, account: str) -> str:
    """What to send Netlify: the stored pass, which does not expire."""
    return credentials.read(store, Path(folder), account)


def how() -> str:
    steps = "".join(f"<li>{say(key)}</li>" for key in (
        "netlify_setup.how.1", "netlify_setup.how.2", "netlify_setup.how.3"))
    return f"<p>{say('netlify_setup.how')}</p><ol>{steps}</ol>"


def register(face: Face, folder: Path, *, transport: publisher.Transport | None = None,
             clock: Callable[[], float] = time.monotonic) -> None:
    """Add `/setup/netlify` to `face`."""
    again = SignIn(clock)
    face.add_page("GET", PAGE, lambda request: _page(face, folder, transport, again, request))
    face.add_page("POST", PAGE, lambda request: _page(face, folder, transport, again, request))
    face.at_stop(again.stop)


def _page(face: Face, folder: Path, transport: publisher.Transport | None, again: SignIn,
          request: Request) -> str | Reply:
    """§ 4.3: signing in to Netlify on its own, with the saved store."""
    saved, shown = loaded_settings(face, folder)
    shown += f"<h1>{say('netlify_setup.title')}</h1>"
    back = f'<p><a href="/setup">{say("setup.back")}</a></p>'
    if saved is None:
        return shown + f"<p>{say('setup.first')}</p>"
    if not netlify_signin.available():
        return shown + f"<p>{say('netlify_setup.unavailable')}</p>" + back
    above = ""
    if request.method == "POST":
        try:
            pressed = again.press(saved.credentials.store, folder, transport)
            if isinstance(pressed, Signed):
                filed = dataclasses.replace(saved, credentials=dataclasses.replace(
                    saved.credentials, netlify_account=pressed.account))
                if filed != saved:
                    settings.save(folder, filed)
                return shown + message_box("step-hint", html.escape(
                    say("netlify_setup.signed_in", name=pressed.name))) + back
            above = message_box("step-hint", html.escape(pressed))
        except (publisher.PublishError, settings.SettingsError) as exc:
            above = message_box("failure", face.fail(exc, publishing=False))
        except (*credentials.FAILURES, OSError) as exc:
            above = message_box("failure", face.fail(
                exc, publishing=False, secret=say("failure.secret.netlify_sign_in")))
    return (shown + above + how() + again.shown()
            + f'<form method="post" action="{PAGE}">'
              f'<p><button type="submit">{say("wizard.next")}</button></p></form>' + back)


def steps(face: Face, folder: Path, transport: publisher.Transport | None, *,
          when: Callable[[wizard.Answers], bool] | None = None) -> tuple[wizard.Step, ...]:
    """§ 4.7's `netlify` and `name` steps, which first-run setup and the move
    page (§ 4.8) share. They leave in the answers the store, the account the
    pass is filed under, and the new site's id and address; a site made at an
    earlier press is reused, never made twice."""
    sign_in = SignIn()
    face.at_stop(sign_in.stop)

    def failed(exc: Exception) -> wizard.Stop:
        if isinstance(exc, publisher.PublishError):
            return wizard.Stop(face.fail(exc, publishing=False))
        return wizard.Stop(face.fail(exc, publishing=False,
                                     secret=say("failure.secret.netlify_sign_in")))

    def check_netlify(answers: wizard.Answers):
        kept = dict(answers)
        try:
            if not kept.get("store"):
                choice = credentials.choose()
                kept.update(store=choice.store, store_name=choice.name)
            pressed = sign_in.press(kept["store"], folder, transport)
        except (publisher.PublishError, *credentials.FAILURES) as exc:
            return failed(exc)
        if isinstance(pressed, str):
            return wizard.Hint("", pressed)
        return {**kept, "netlify_account": pressed.account, "netlify_user": pressed.name}

    def check_name(answers: wizard.Answers):
        name = answers.get("netlify_name", "").lower()
        if not _NAME.fullmatch(name):
            return wizard.Hint("netlify_name", say("setup.hint.netlify_name"))
        if answers.get("netlify_site") and answers.get("netlify_made") == name:
            return answers
        try:
            key = token(folder, answers.get("store", ""), answers.get("netlify_account", ""))
            made = netlify.create_site(name, key, transport)
        except netlify.NameTaken:
            return wizard.Hint("netlify_name", say("setup.hint.netlify_taken"))
        except (publisher.PublishError, *credentials.FAILURES) as exc:
            return failed(exc)
        return {**answers, "netlify_name": name, "netlify_made": name,
                "netlify_site": made["id"], "site_address": made["ssl_url"].rstrip("/")}

    def show_netlify(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
        return how() + sign_in.shown()

    return (wizard.Step("netlify", "netlify_setup.title", (), show_netlify, check_netlify,
                        when=when),
            wizard.Step("name", "setup.step.netlify_name", ("netlify_name",), _show_name,
                        check_name, when=when))


def _show_name(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
    """The Netlify site's name, proposed from the person's name on Netlify."""
    if "netlify_name" not in answers:
        proposed = re.sub(r"[^a-z0-9]+", "-", answers.get("netlify_user", "").lower())
        answers = {**answers, "netlify_name": proposed.strip("-")[:63].strip("-")}
    return (f"<p>{say('setup.netlify_name.explain')}</p>"
            + wizard.field("netlify_name", say("setup.netlify_name.label"), answers, hint))
