"""Moving a GitHub site to Netlify, at `/move/netlify`
(docs/specs/PRESS-0354-netlify-publishing.md § 4.8).

Four steps: what moving means, signing in to Netlify, naming the site there,
and the move itself, which publishes the built site to Netlify and only then
switches Settings over. Nothing is ever written to GitHub: the GitHub copy
stays live and unchanged until the person removes it.
"""
from __future__ import annotations

import dataclasses
import html
import urllib.parse
from pathlib import Path

from pressless import (
    builder,
    credentials,
    github_setup,
    hosts,
    netlify_setup,
    netlify_signin,
    publisher,
    publishing,
    settings,
    wizard,
)
from pressless.face import Face, Request, loaded_settings, message_box, render_notices
from pressless.words import say

ADDRESS = "/move/netlify"
GITHUB_ONLY = (".nojekyll", "CNAME")      # GitHub's own files, never copied
GITHUB_ADDRESSES = ".github.io"


def custom_address(saved: settings.Settings) -> bool:
    """Whether the site's address is the person's own rather than GitHub's."""
    host = urllib.parse.urlsplit(saved.site_address).hostname or ""
    return not host.endswith(GITHUB_ADDRESSES)


def register(face: Face, folder: Path, *,
             transport: publisher.Transport | None = None) -> None:
    moving = _wizard(face, Path(folder), transport)
    face.add_page("GET", ADDRESS, lambda request: _page(face, folder, moving, request))
    face.add_page("POST", ADDRESS, lambda request: _page(face, folder, moving, request))


def _page(face: Face, folder: Path, moving: wizard.Wizard, request: Request) -> str:
    saved, shown = loaded_settings(face, folder)
    back = f'<p class="nav"><a href="/setup/connection">{say("face.settings")}</a></p>'
    if saved is None:
        return shown + f"<p>{say('setup.first')}</p>"
    if not netlify_signin.available():
        return shown + back + f"<p>{say('netlify_setup.unavailable')}</p>"
    if saved.host != "github":
        return shown + back + f"<p>{say('move.already')}</p>"
    return shown + back + moving.page(face, request)


def _wizard(face: Face, folder: Path, transport: publisher.Transport | None) -> wizard.Wizard:

    def show_explain(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
        saved = settings.load(folder)
        e = html.escape
        said = (f"<p>{say('move.explain')}</p><p>{say('move.limit')}</p>"
                f"<p>{say('move.github_stays')}</p>")
        try:
            left = _left_on_github(folder, saved, transport)
        except (publisher.PublishError, *credentials.FAILURES) as exc:
            said += message_box("failure", face.fail(exc, publishing=False))
        else:
            if left:
                said += (f"<p>{say('move.left')}</p><ul>"
                         + "".join(f"<li>{e(path)}</li>" for path in left) + "</ul>")
        if custom_address(saved):
            said += f"<p>{say('move.dns_changes')}</p>"
        return said

    def check_explain(answers: wizard.Answers):
        return {**answers, "store": settings.load(folder).credentials.store}

    def show_move(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
        return f"<p>{say('move.ready')}</p>"

    def check_move(answers: wizard.Answers):
        saved = settings.load(folder)
        moved = dataclasses.replace(
            saved, host="netlify", netlify_site=answers.get("netlify_site") or None,
            site_address=(saved.site_address if custom_address(saved)
                          else answers.get("site_address", "")),
            credentials=dataclasses.replace(
                saved.credentials, netlify_account=answers.get("netlify_account") or None))
        notices: list = []
        try:
            settings.check(moved)
            key = netlify_setup.token(folder, moved.credentials.store,
                                      moved.credentials.netlify_account or "")
            publishing.publish(folder, moved, key, entry=None, capture=face.capture,
                               notices=notices, transport=transport)
            settings.save(folder, moved)       # only once Netlify says the deploy is ready
        except Exception as exc:  # noqa: BLE001 -- any stop leaves Settings as they were
            return wizard.Stop(render_notices(notices) + face.fail(
                exc, publishing=True, secret=say("failure.secret.netlify_sign_in")))
        address = html.escape(moved.site_address, quote=True)
        link = f'<a href="{address}">{address}</a>'
        return wizard.Done(
            render_notices(notices)
            + f"<h1>{say('move.done')}</h1>"
            f"<p>{say('move.done.address', link=link)}</p>"
            f"<p>{say('move.done.github')}</p>"
            + (f"<p>{say('move.done.dns')}</p>" if custom_address(saved) else "")
            + f'<p><a href="/">{say("setup.onward")}</a></p>')

    return wizard.Wizard("move-netlify", (
        wizard.Step("explain", "move.title", (), show_explain, check_explain),
        *netlify_setup.steps(face, folder, transport),
        wizard.Step("move", "move.step.move", (), show_move, check_move),
    ), folder, ADDRESS)


def _left_on_github(folder: Path, saved: settings.Settings,
                    transport: publisher.Transport | None) -> tuple[str, ...]:
    """§ 4.8 step 1: the files in the GitHub repository Pressless did not
    make, which stay there. GitHub's own two are not named: Netlify needs
    neither."""
    key = github_setup.token(folder, saved.credentials.store, saved.credentials.github_account)
    made = {name.casefold() for name in builder.roots_produced(folder)}
    return tuple(path for path in hosts.for_site(saved).remote_paths(saved, key, transport)
                 if path.split("/")[0].casefold() not in made and path not in GITHUB_ONLY)
