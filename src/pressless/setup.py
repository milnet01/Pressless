"""Setup (PRESS-0021): the publishing key once, and the same page as Settings.

The contract is docs/specs/PRESS-0021-setup.md. One page at `/setup`: with no
settings file it is first-run setup, and afterwards the same page is Settings.
It checks the answers, asks GitHub what sits at the repository root, stores
the key, derives the untouchable list, and saves Settings last (§ 4.6).

It lives in the Face because only the Face knows what order things happen in
and only the Face reaches Credentials (`docs/design.md` rules 1 and 10). Its
Store work is the site's identity and whether the folder holds a site yet
(PRESS-0213, PRESS-0227), the starter site (PRESS-0126), and carrying in a
site from GitHub: a take-in (PRESS-0218), or a bring-in of plain pages
through Import's folder steps (PRESS-0210), with a takeover where the pages
came from the live site (PRESS-0333).
"""

from __future__ import annotations

import dataclasses
import html
import re
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path

import pressless_import
from pressless import (
    assistant,
    builder,
    credentials,
    domain,
    editor,
    github_setup,
    github_signin,
    google_setup,
    google_signin,
    import_report,
    look,
    netlify_move,
    netlify_setup,
    netlify_signin,
    photographs,
    pressing,
    publisher,
    publishing,
    restarting,
    settings,
    shortcuts,
    sites,
    starter,
    store,
    takein,
    takeover,
    undo,
    usage,
    votes,
    wizard,
    words,
)
from pressless.face import Face, Reply, Request, message_box, render_notices
from pressless.store import StoreError
from pressless.words import say

SITE_FOLDER = "site"                  # inside Pressless's own folder

# The answers a refused SettingsError can name; any other key is a failure.
_ANSWERED = ("repository", "site_address", "measurement_id")
# The answers that are settings fields of the same name; the rest are the Store's.
_SETTINGS_ANSWERS = ("repository", "site_address", "daily_prompt_filter", "measurement_id")
_FIELDS = ("repository", "site_name", "site_description", "site_icon", "site_picture",
           "site_language", "site_address", "daily_prompt_filter", "measurement_id")
# PRESS-0213 § 4.6: the answers the Store keeps, by the field each is given in;
# the two pictures are PRESS-0227 § 4.2's, the language PRESS-0241 § 4.4's.
_IDENTITY_FIELDS = {"name": "site_name", "description": "site_description",
                    "icon": "site_icon", "picture": "site_picture",
                    "language": "site_language"}

_HINTS = {          # the words key for each refused answer
    "repository": "setup.hint.repository",
    "site_name": "setup.hint.site_name",
    "site_description": "setup.hint.site_description",
    "site_icon": "setup.hint.site_icon",                # PRESS-0227 § 4.2
    "site_picture": "setup.hint.site_picture",
    "site_language": "setup.hint.site_language",       # PRESS-0241 § 4.4
    "site_address": "setup.hint.site_address",
    "measurement_id": "setup.hint.measurement_id",     # PRESS-0199 § 4.4
}


def _new_repository(account: str) -> str:
    """How to make the repository, for the wizard's step and Settings' help.
    `account` is already escaped."""
    return (f"<ol><li>{say('setup.new_repository.1')}</li>"
            f"<li>{say('setup.new_repository.2', account=account)}</li>"
            f"<li>{say('setup.new_repository.3')}</li>"
            f"<li>{say('setup.new_repository.4')}</li></ol>")


def _new_key() -> str:
    """How to make the publishing key, for the wizard's step and Settings' help."""
    steps = "".join(f"<li>{say(key)}</li>" for key in (
        "setup.new_key.1", "setup.new_key.2", "setup.new_key.3", "setup.new_key.4",
        "setup.new_key.5", "setup.new_key.6"))
    return f"<ol>{steps}</ol>"


# The help paragraphs of the boxes whose help is paragraphs alone.
_HELP_PARAGRAPHS = {
    "site_name": ("setup.help.site_name",),
    "site_description": ("setup.help.site_description",),
    "site_icon": ("setup.help.site_icon",),
    "site_picture": ("setup.help.site_picture",),
    "site_language": ("setup.help.site_language",),
    "site_address": ("setup.help.site_address", "setup.help.site_address.named"),
    "daily_prompt_filter": ("setup.help.daily_prompt_filter",
                            "setup.help.daily_prompt_filter.empty"),
}


def _settings_help(name: str) -> str:
    """Settings' "?" beside each box (PRESS-0228): where the answer comes from."""
    if name == "repository":
        return (f"<p>{say('setup.help.repository')}</p>"
                f"<p>{say('setup.help.repository.new')}</p>" + _new_repository("your-name"))
    if name == "measurement_id":
        steps = "".join(f"<li>{say(key)}</li>" for key in (
            "setup.help.measurement_id.1", "setup.help.measurement_id.2",
            "setup.help.measurement_id.3", "setup.help.measurement_id.4"))
        return f"<p>{say('setup.help.measurement_id')}</p><ol>{steps}</ol>"
    if name == "key":
        return f"<p>{say('setup.help.key')}</p>" + _new_key()
    return "".join(f"<p>{say(key)}</p>" for key in _HELP_PARAGRAPHS[name])



SHORTCUTS = "/setup/shortcuts"        # PRESS-0183
IMPORT = "/import"                    # PRESS-0125: the Import wizard, one of the three starts
IMPORT_A_FOLDER = f"{IMPORT}/folder"  # PRESS-0210: a folder of web pages, beside it
# PRESS-0218 § 4.5: a root entry saying the repository holds a site -- the
# Store's own folder, or what the starter's first publish refuses to replace.
_HOLDS_A_SITE = frozenset({"content", *publishing.A_SITE})


def import_offer() -> str:
    """PRESS-0125 § 4.1's offer, with the folder wizard's beside it (PRESS-0210
    § 4.2): on the list page, and on setup's done page."""
    return (f'<p id="import-offer">{say("import.offer", link=IMPORT)} '
            f'{say("import.offer.folder", link=IMPORT_A_FOLDER)}</p>')


def untouchable(root: Iterable[str], kept: Iterable[str] = (),
                folder: Path | None = None) -> tuple[str, ...]:
    """The root entries the Builder does not produce, compared with casefold
    on both sides (§ 4.7, PRESS-0009 § 4.4), and each entry of `kept` the root
    still holds, so a folder kept before the Builder took its name stays kept
    (PRESS-0197 § 4.7). ROOT_OUTPUT is read at call time, never copied. With
    `folder`, the Store's old-address forwards count as produced (PRESS-0210
    § 4.10)."""
    made = builder.ROOT_OUTPUT if folder is None else builder.roots_produced(folder)
    produced = {name.casefold() for name in made}
    keep = {settings.root_key(name) for name in kept}
    return tuple(sorted(e for e in root if settings.root_key(e) not in produced - keep))


def register(face: Face, folder: Path, *,
             own: Path | None = None,
             transport: publisher.Transport | None = None,
             shortcut_places: Callable[[], shortcuts.Places | None] = shortcuts.places,
             ) -> None:
    """Add `GET /setup`, `POST /setup` and `POST /setup/shortcuts` to `face`.
    `folder` is the open site's folder, and `own` Pressless's own, where the
    usage-report answer is kept (PRESS-0223 § 4.4); `folder` where none is
    named. `shortcut_places` says where this copy's shortcuts go (PRESS-0183).
    On first run `/setup` is the setup wizard (PRESS-0212)."""
    folder = Path(folder)
    own = Path(own) if own is not None else folder
    first_run = _first_run_wizard(face, folder, transport, shortcut_places, own)

    def page(request: Request) -> str:
        return _setup(face, folder, request, transport, shortcut_places, first_run)

    def change(request: Request) -> str:
        return _shortcuts(face, shortcut_places(), request)

    face.add_piece("site-notices", lambda: _unpublished_starter(folder))
    face.add_piece("site-notices", lambda: _takeover_owed(folder))
    face.add_unseen(lambda: starter.unpublished(folder))
    face.add_page("GET", "/setup", page)
    face.add_page("POST", "/setup", page)
    face.add_page("POST", SHORTCUTS, change)
    # PRESS-0353 § 4.5: each section of Settings is a screen of its own.
    for name in _SECTION_FIELDS:
        def section(request: Request, name: str = name) -> str | Reply:
            return _section(face, folder, request, name, transport, shortcut_places)
        face.add_page("GET", f"/setup/{name}", section)
        face.add_page("POST", f"/setup/{name}", section)


def _unpublished_starter(folder: Path) -> str:
    """Above the list until the starter site is first published."""
    if not starter.unpublished(folder):
        return ""
    return (f'<p id="starter-unpublished">{say("setup.starter.unpublished")} '
            f'{say("setup.starter.publish")}</p>')


def _takeover_owed(folder: Path) -> str:
    """Above the list until the first publish has switched the site (PRESS-0333 § 4.3)."""
    if not takeover.owed(folder):
        return ""
    return (f'<p id="takeover-owed">{say("setup.takeover.owed")} '
            f'<a href="{publishing.TAKEOVER_ADDRESS}">{say("publishing.takeover")}</a></p>')


def _setup(face: Face, folder: Path, request: Request,
           transport: publisher.Transport | None,
           shortcut_places: Callable[[], shortcuts.Places | None],
           first_run: wizard.Wizard) -> str:
    # § 4.2, as PRESS-0212 § 4.3 changes it: which page he sees.
    refused: settings.SettingsError | None = None
    saved: settings.Settings | None = None
    with face.capture() as notices:
        try:
            saved = settings.load(folder)
        except settings.NotSetUp:
            pass
        except settings.SettingsError as exc:
            # A site_folder refusal is a file carried from another machine,
            # and is first run. Anything else is never written over.
            if exc.key != "site_folder":
                refused = exc

    if refused is not None:
        return render_notices(notices) + face.fail(refused, publishing=False)
    # PRESS-0126 § 4.4: the starter site is offered on a Store holding no site.
    try:
        offer = starter.offered(folder)
    except StoreError as exc:
        return render_notices(notices) + face.fail(exc, publishing=False)
    if saved is None:
        return render_notices(notices) + first_run.page(face, request)
    if request.method != "POST":
        return render_notices(notices) + _sections(saved.host)
    return render_notices(notices) + _submit(face, folder, saved,
                                             _read_answers(request), transport, offer)


def _submit(face: Face, folder: Path, saved: settings.Settings,
            answers: dict[str, str], transport: publisher.Transport | None,
            offer: bool, section: str | None = None) -> str:
    """Settings: check the answers, then the save sequence. With `section`,
    a refusal shows that section again, and a save says so there."""
    # PRESS-0126 § 4.4: None where the starter is not offered, else whether
    # its box is ticked -- `_form`'s `start`.
    start = (answers["start"] == "starter") if offer else None
    typed_key = answers["key"]
    values = {name: answers[name] for name in _FIELDS}
    hints: dict[str, str] = {}

    # § 4.4: the key. An empty box keeps the saved one.
    if typed_key and _malformed(typed_key):
        hints["key"] = say("setup.hint.key_malformed")

    # § 4.4: the rest, against the rules the next launch reads them with.
    candidate = _candidate(folder, saved, values)
    try:
        settings.check(candidate)
    except settings.SettingsError as exc:
        if exc.key not in _ANSWERED:
            return face.fail(exc, publishing=False)
        hints[exc.key] = say(_HINTS[exc.key])
    identity = _identity(values)
    refused_identity = _identity_hint(identity)
    if refused_identity is not None:
        hints[refused_identity] = say(_HINTS[refused_identity])
    if hints:
        return _elsewhere(hints, section) + _form(
            values, hints, google_on=_google_on(saved), start=start, look=answers["look"],
            signed_in=_signed_in(folder, saved), section=section, host=saved.host)

    # § 4.6 step 1: the key in hand, or the pass a sign-in buys (PRESS-0231).
    key = typed_key
    if not key and saved.host == "github":   # a Netlify site's save asks GitHub nothing
        try:
            key = github_setup.token(folder, saved.credentials.store,
                                     saved.credentials.github_account)
        except credentials.FAILURES as exc:
            return _credential_failure(face, exc)
        except publisher.PublishError as exc:
            return face.fail(exc, publishing=False)

    done = _save_sequence(face, folder, candidate, identity, key, transport,
                          typed_key=typed_key, starter_ticked=answers["start"] == "starter",
                          look=answers["look"], choice=None, where=None,
                          kept=saved.untouchable, owned=_owned(section),
                          after=None if section is None else (
                              lambda final: _section_saved(folder, final, section)))
    if isinstance(done, publisher.RemoteStateMissing):
        missing = {"repository": say("setup.hint.no_such_repository")}
        return _elsewhere(missing, section) + _form(
            values, missing, google_on=_google_on(saved), start=start, look=answers["look"],
            signed_in=_signed_in(folder, saved), section=section, host=saved.host)
    return done.page if isinstance(done, _Saved) else done


def _malformed(key: str) -> bool:
    """PRESS-0021 § 4.4's shape rule for a typed key."""
    return not (key.isascii() and key.isprintable() and not any(c.isspace() for c in key))


@dataclasses.dataclass(frozen=True)
class _Saved:
    """A save sequence that reached the save: the page saying so. Every
    other answer is a failure's page, or a RemoteStateMissing to word."""

    page: str


def _save_sequence(face: Face, folder: Path, candidate: settings.Settings,
                   identity: store.Identity | None, key: str,
                   transport: publisher.Transport | None, *, typed_key: str,
                   starter_ticked: bool, choice: credentials.Choice | None,
                   look: str = "",
                   where: shortcuts.Places | None, signed_in: bool = False,
                   narrow: str = "", kept: tuple[str, ...] = (),
                   take_in_commit: str = "", bring_in_commit: str = "",
                   take_over: bool = False,
                   after: Callable[[settings.Settings], str] | None = None,
                   owned: tuple[str, ...] | None = None,
                   ) -> _Saved | str | publisher.RemoteStateMissing:
    """PRESS-0021 § 4.6 from step 2: ask GitHub, store a typed key, fill the
    starter where ticked, in the look chosen (PRESS-0239), write the identity
    (PRESS-0213 § 4.6), save, and say it is done. `candidate` already
    carries the store; nothing here chooses one. A repository GitHub cannot
    find inside comes back for the caller to word, and a save that happened
    comes back as `_Saved`.

    With `take_in_commit`, the site at that commit is taken in where the
    starter would be filled, and the identity is the one it wrote
    (PRESS-0218 § 4.5); `identity` is then None. `bring_in_commit` does the same
    for a repository of plain pages (PRESS-0210 § 4.11). With `take_over`, those pages
    came from the live site, and the takeover is owed before the save (PRESS-0333 § 4.3).

    `owned` names the settings fields a Settings save writes; every other one
    is taken from the file as it stands at the save (`_onto_saved_now`). None
    is first run's, whose save writes the whole file."""
    # Step 2: ask GitHub. A site set up on Netlify was just made, empty
    # (PRESS-0354 § 4.7).
    try:
        entries = (() if candidate.host == "netlify"
                   else publisher.root_entries(candidate, key, transport))
    except publisher.RemoteStateMissing as exc:
        # root_entries reads commits/HEAD first, and a 404 there is this type,
        # never RepositoryMissing (§ 4.6 step 2).
        return exc
    except publisher.PublishError as exc:
        return face.fail(exc, publishing=False)

    # Step 4: store the key, only when he typed one. It goes under this
    # site's own name, never over a sign-in another site shares (PRESS-0347).
    if typed_key:
        candidate = github_setup.own_name(candidate, folder)
        try:
            credentials.write(candidate.credentials.store, folder,
                              candidate.credentials.github_account, typed_key)
        except credentials.FAILURES as exc:
            return _credential_failure(face, exc)

    # PRESS-0126 § 4.4: the fill and the identity, both before the save, so
    # a failure leaves first run where it was.
    fill = _fill(face, folder, candidate, identity, key, transport,
                 starter_ticked=starter_ticked, look=look, take_in_commit=take_in_commit,
                 bring_in_commit=bring_in_commit, take_over=take_over)
    if fill.failure is not None:
        return render_notices(fill.notices) + fill.failure
    taken, brought = fill.taken, fill.brought

    # Step 3, choosing the store, is first run's: on the wizard's key step
    # (PRESS-0212 § 4.4), or for a sign-in in `check_signin` and `continue_as`
    # (PRESS-0231). Step 5: save, last, with step 2's list (§ 4.7).
    kept_there = untouchable(entries, kept, folder)
    if brought is not None:
        kept_there = _without_roots(kept_there, brought.roots)
    final = dataclasses.replace(candidate, untouchable=kept_there)
    with face.capture() as notices:
        try:
            final = _onto_saved_now(folder, final, owned)
            settings.save(folder, final)
        except (settings.SettingsError, settings.NotSetUp) as exc:
            failed = face.fail(exc, publishing=False)
        else:
            failed = None
            pressing.forget()  # PRESS-0235 decision 6
    if failed is not None:
        # Only a take-in is undone. A bring-in stays, and the next Finish
        # answers from it without a fetch (PRESS-0210 INV-17), marking any
        # takeover again; a starter and an identity stay, and the next press
        # saves over them.
        if taken is not None:
            # PRESS-0218 INV-7: the Store empty again, so Finish can be pressed
            # again; a failure reversing is said in place of the save's.
            with face.capture() as reversing:
                try:
                    taken.reverse()
                except StoreError as exc:
                    failed = face.fail(exc, publishing=False)
            notices += reversing
        return render_notices(fill.notices) + render_notices(notices) + failed
    privacy, privacy_failure = update_privacy(face, folder, final)
    try:
        empty = not store.holds_a_site(folder)
    except StoreError:
        empty = False
    report = _brought_report(face, folder, brought) if brought is not None else ""
    if take_over:
        report += f"<p>{say('setup.done.take_over')}</p>"
    # PRESS-0353 § 4.5: a section's save shows that section again.
    said = (after(final) if after is not None else
            _done(final, choice, fill.starter, signed_in=signed_in, narrow=narrow, empty=empty,
                  taken=taken.found if taken is not None else None, brought=report))
    return _Saved(render_notices(fill.notices) + render_notices(notices) + privacy_failure + said
                  + privacy
                  # First run offers both shortcuts ticked; Settings' computer
                  # section shows them as they are.
                  + (_shortcut_form(where, (True, True)) if where else ""))


def _owned(section: str | None) -> tuple[str, ...]:
    """PRESS-0021 § 4.9: the settings fields a Settings save writes, from the
    answers its section holds (all of them for the one-page form, None). A
    typed key makes `credentials` its own: its store and GitHub account only.
    The site folder and the untouchable list are every save's."""
    held = _FIELDS + ("key",) if section is None else _SECTION_FIELDS[section]
    return (tuple(name for name in held if name in _SETTINGS_ANSWERS)
            + (("credentials",) if "key" in held else ()))


# The markers first run's pages step leaves in the answers, saying what Finish
# carries in (`_carried_in`). Read by `check_site`, `show_site` and
# `show_bring_in`, and passed to `_fill`.
_CARRY_MARKERS = ("take_in_commit", "bring_in_commit", "take_over")


def _carried_in(folder: Path, reading: settings.Settings, key: str,
                shown: publisher.Pages, transport: publisher.Transport | None,
                ) -> dict[str, str] | wizard.Hint:
    """What first run carries in from the repository, as `_CARRY_MARKERS`, read
    before anything is written. One of:

    - `bring_in_commit` with `take_over` "yes": plain pages from the live site
      an Actions build, or a workflow pushing to another branch, serves
      (PRESS-0333 § 4.3, PRESS-0336).
    - `take_in_commit`: a root holding a site Pressless made (PRESS-0218 § 4.5).
    - `bring_in_commit`: a root of plain pages (PRESS-0210 § 4.11).
    - none: nothing to carry in, so the starter is offered.

    A Hint where the pages cannot be used: Pages serving a folder nothing can
    take over (PRESS-0229 gives no advice to re-point it, which would take the
    site offline), or pages a tool builds from."""
    if shown.on and not shown.serves_root:
        can_take_over = (shown.built_elsewhere and shown.address
                         and takeover.build_files(folder, reading, key, shown, transport))
        if not can_take_over:
            return wizard.Hint("", say("setup.hint.elsewhere"))
        plain, commit = takein.look_site(folder, reading, key, shown.address,
                                         transport=transport)
        if plain.built_by_a_tool or "index.html" not in plain.pages:
            takein.forget_folder(folder)
            return wizard.Hint("", say("setup.hint.site_unreadable"))
        return {"bring_in_commit": commit, "take_over": "yes"}
    entries = publisher.root_entries(reading, key, transport)
    if not any(settings.root_key(entry) in _HOLDS_A_SITE for entry in entries):
        return {}
    found = takein.look(folder, reading, key, transport=transport)
    if found.made_here:
        return {"take_in_commit": found.commit}
    plain, commit = takein.look_folder(folder, reading, key, transport=transport)
    if plain.built_by_a_tool or "index.html" not in plain.pages:
        takein.forget_folder(folder)
        return wizard.Hint("", say("setup.hint.made_elsewhere"))
    return {"bring_in_commit": commit}


def _onto_saved_now(folder: Path, final: settings.Settings,
                    owned: tuple[str, ...] | None) -> settings.Settings:
    """`final`'s own fields over the settings file as it stands now.

    The request loaded the file before GitHub's round trips, and another
    screen -- Google, YouTube, Votes, or another section in a second tab --
    may have saved since. Writing that early load back would undo it
    (PRESS-0021 § 4.9). With `owned` None, `final` is the whole file."""
    if owned is None:
        return final
    now = settings.load(folder)
    taken = {name: getattr(final, name)
             for name in ("site_folder", "untouchable", *owned) if name != "credentials"}
    if "credentials" in owned:
        taken["credentials"] = dataclasses.replace(
            now.credentials, store=final.credentials.store,
            github_account=final.credentials.github_account)
    return dataclasses.replace(now, **taken)


@dataclasses.dataclass(frozen=True)
class _Filled:
    """What `_fill` did: the notices it gathered, and either a failure's page
    or what it put in the Store."""

    notices: list[str]
    failure: str | None = None
    starter: bool = False
    taken: takein.TakenIn | None = None
    brought: pressless_import.Brought | None = None


def _fill(face: Face, folder: Path, candidate: settings.Settings,
          identity: store.Identity | None, key: str,
          transport: publisher.Transport | None, *, starter_ticked: bool, look: str,
          take_in_commit: str, bring_in_commit: str, take_over: bool) -> _Filled:
    """The Store's part of `_save_sequence`, one of three ways. A bring-in
    (PRESS-0210 § 4.11), marking the takeover where the pages came from the
    live site (PRESS-0333 § 4.3); or a take-in (PRESS-0218 § 4.5); or the
    starter where ticked and still offered, then the identity (PRESS-0126
    § 4.4). A bring-in and a take-in capture their own Store calls and never
    the fetch."""
    notices: list[str] = []
    if bring_in_commit:
        try:
            brought = takein.bring_folder(folder, candidate, key, bring_in_commit,
                                          capture=face.capture, notices=notices,
                                          transport=transport,
                                          address=candidate.site_address if take_over else "")
            if take_over:
                shown = publisher.pages(candidate.repository, key, transport)
                takeover.mark(folder, takeover.build_files(folder, candidate, key, shown,
                                                           transport))
        except publisher.RemoteStateMissing as exc:
            face.fail(exc, publishing=False)            # noted in the log
            return _Filled(notices, message_box(f"<p>{say('setup.takein.moved')}</p>"))
        except (pressless_import.ImportStopped, StoreError, publisher.PublishError,
                undo.FetchAreaInUse, OSError) as exc:
            return _Filled(notices, face.fail(exc, publishing=False))
        return _Filled(notices, brought=brought)
    if take_in_commit:
        try:
            taken = takein.take_in(folder, candidate, key, take_in_commit,
                                   capture=face.capture, notices=notices,
                                   transport=transport)
        except publisher.RemoteStateMissing as exc:
            face.fail(exc, publishing=False)            # noted in the log
            return _Filled(notices, message_box(f"<p>{say('setup.takein.moved')}</p>"))
        except (takein.TakeInStopped, StoreError, publisher.PublishError,
                undo.FetchAreaInUse, OSError) as exc:
            # Emptying the fetch area can leave a file Windows holds open, or
            # fail outright, as a bring-in's can.
            return _Filled(notices, face.fail(exc, publishing=False))
        return _Filled(notices, taken=taken)
    filled = False
    with face.capture() as captured:
        try:
            if starter_ticked and starter.offered(folder):
                starter.fill(folder, identity.name, look,
                             code=identity.language or "en")
                filled = True
            store.write_identity(folder, identity)
        except StoreError as exc:
            failure: str | None = face.fail(exc, publishing=False)
        else:
            failure = None
    return _Filled(captured, failure, starter=filled)


def update_privacy(face: Face, folder: Path, final: settings.Settings) -> tuple[str, str]:
    """PRESS-0199 § 4.5 and PRESS-0211 § 4.5: after a save holding a measurement
    id or a votes project, the Privacy page and its footer link where absent,
    and any words the page lacks. Returns what to say, and a failure fragment;
    the settings are saved either way, and the next save retries."""
    if final.measurement_id is None and final.votes is None:
        return "", ""
    with face.capture() as notices:
        try:
            page, link = starter.add_privacy(folder, starter.privacy_name(folder),
                                             **starter.disclosures(final))
        except StoreError as exc:
            return "", render_notices(notices) + (
                f"<p>{say('setup.privacy.failed')}</p>" + face.fail(exc, publishing=False))
    said = []
    if page:
        said.append(f"<p>{say('setup.privacy.page')}</p>")
    if link:
        said.append(f"<p>{say('setup.privacy.link')}</p>")
    return render_notices(notices) + "".join(said), ""


def _candidate(folder: Path, saved: settings.Settings | None,
               values: dict[str, str]) -> settings.Settings:
    """§ 4.5. First run's store is a placeholder, replaced before saving."""
    if saved is None:
        kept = settings.Credentials(store="keyring",
                                    github_account=sites.account("github", folder),
                                    google_account=None)
        property_id = None
    else:
        kept = saved.credentials
        property_id = saved.analytics_property_id
    return settings.Settings(
        site_folder=folder / SITE_FOLDER,
        repository=values["repository"],
        site_address=values["site_address"],
        daily_prompt_filter=values["daily_prompt_filter"],
        untouchable=(),
        credentials=kept,
        analytics_property_id=property_id,
        measurement_id=values["measurement_id"] or None,   # PRESS-0199 § 4.4
        votes=None if saved is None else saved.votes,      # PRESS-0211 § 4.1
        youtube_channel=None if saved is None else saved.youtube_channel,   # PRESS-0081 § 4.1
        host="github" if saved is None else saved.host,                     # PRESS-0354 § 4.1
        netlify_site=None if saved is None else saved.netlify_site,
    )


def _read_answers(request: Request) -> dict[str, str]:
    parsed = request.form(blanks=True)
    return {name: (parsed.get(name) or [""])[0].strip()
            for name in (*_FIELDS, "key", "start", "look")}


def _values_from(folder: Path, saved: settings.Settings) -> dict[str, str]:
    """The Settings page's answers: the identity from the Store (PRESS-0213
    § 4.6), empty where it holds none, and the rest from Settings."""
    identity = store.read_identity(folder) or store.Identity("")
    held = {field: getattr(identity, key) for key, field in _IDENTITY_FIELDS.items()}
    return {name: held[name] if name in held else getattr(saved, name) or ""
            for name in _FIELDS}


def _identity(values: dict[str, str]) -> store.Identity:
    held = {key: values[field] for key, field in _IDENTITY_FIELDS.items()}
    return store.Identity(**{**held, "language": recorded_language(held["language"])})


def recorded_language(code: str) -> str:
    """What an identity records for `code`: English is never recorded, so a
    site in English keeps the identity an older Pressless wrote
    (PRESS-0241 § 4.4)."""
    return "" if code == "en" else code


def _identity_hint(identity: store.Identity) -> str | None:
    """The field a refused identity names, or None."""
    problem = store.identity_problem(identity)
    return None if problem is None else _IDENTITY_FIELDS[problem]


def carry_name_across(folder: Path) -> str | None:
    """PRESS-0213 § 4.3: move the name an older Pressless kept in Settings into
    the Store, once. Returns a sentence to print where it could not be moved."""
    name = settings.retired_site_name(folder)
    if name is None:
        return None
    try:
        if store.read_identity(folder) is None:
            store.write_identity(folder, store.Identity(name))
    except StoreError as exc:
        return say("setup.name_not_moved", reason=str(exc))
    try:
        settings.save(folder, settings.load(folder), retire=("site_name",))
    except settings.SettingsError:
        pass        # the identity is written; a later launch retires the key
    return None


def follow_the_folder(folder: Path) -> None:
    """§ 4.5: the site folder is always `folder / SITE_FOLDER`, and the folder
    moves with the program. Point a saved one back inside it at startup, so a
    moved copy does not build into the old place (PRESS-0133)."""
    try:
        saved = settings.load(folder)
    except (settings.NotSetUp, settings.SettingsError):
        return
    here = folder / SITE_FOLDER
    if saved.site_folder != here:
        try:
            settings.save(folder, dataclasses.replace(saved, site_folder=here))
        except (OSError, settings.SettingsError):
            pass        # the press names the folder it cannot use


def _netlify_link(host: str) -> str:
    """PRESS-0354 § 4.8: a GitHub site may move to Netlify, and a Netlify
    site signs in to Netlify again, where this copy carries the app."""
    if not netlify_signin.available():
        return ""
    if host == "netlify":
        return f'<p><a href="{netlify_setup.PAGE}">{say("setup.netlify_again")}</a></p>'
    return f'<p><a href="{netlify_move.ADDRESS}">{say("setup.move_netlify")}</a></p>'


def _credential_failure(face: Face, failure: Exception,
                        noun: str = "failure.secret.publishing_key") -> str:
    fragment = face.fail(failure, publishing=False, secret=say(noun))
    if isinstance(failure, credentials.NoStore):
        return f"<p>{say('setup.cannot_finish')}</p>" + fragment
    return fragment


def _form(values: dict[str, str], hints: dict[str, str], *,
          google_on: bool = False, start: bool | None = None, look: str = "",
          signed_in: bool = False, section: str | None = None, host: str = "github") -> str:
    """The Settings form: one section's (PRESS-0353 § 4.5), or with `section`
    None every field at once, which POST /setup still takes. `start` is None
    where the starter site is not offered, else whether its box is ticked
    (PRESS-0126 § 4.4), and `look` the look chosen for it (PRESS-0239).
    `signed_in` says the stored secret is a GitHub sign-in (PRESS-0231 § 4.4)."""
    def field(name: str, label: str, kind: str = "text") -> str:
        hint = wizard.Hint(name, hints[name]) if name in hints else None
        return wizard.field(name, label, values, hint, kind, _settings_help(name))

    def shown(name: str) -> bool:
        return section is None or section == name

    # In the one-page form's order, each section's boxes where it is shown. A
    # box added here goes in its section's _SECTION_FIELDS too, or a section
    # save drops its answer.
    held = ""
    github = host == "github"   # a Netlify site has no repository or key to ask for
    if shown("connection") and github:
        held += field("repository", say("setup.field.repository"))
    if shown("site"):
        held += (field("site_name", say("setup.field.site_name"))
                 + field("site_description", say("setup.field.site_description"))
                 + _picture_row("site_icon", say("setup.field.site_icon"), values, hints)
                 + _picture_row("site_picture", say("setup.field.site_picture"), values, hints)
                 + _language_row(values, hints))
    if shown("address"):
        held += field("site_address", say("setup.field.site_address"))
    if shown("journal"):
        held += field("daily_prompt_filter", say("setup.field.daily_prompt_filter"))
    if shown("visitors"):
        held += field("measurement_id", say("setup.field.measurement_id"))
    if shown("site"):
        held += _starter_box(start, look)
    if shown("connection") and github:
        held += ((f'<p id="signed-in">{say("setup.signed_in")}</p>' if signed_in else "")
                 + f"<p>{say('setup.key_kept')}</p>"
                 + field("key", say("setup.field.key"), "password"))
    links = (
        (_netlify_link(host) if shown("connection") else "")
        + (f'<p><a href="{domain.ADDRESS}">{say("domain.settings_link")}</a></p>'
         if shown("address") else "")
        + (_google_link(google_on) if shown("visitors") else "")
        + (f'<p><a href="{votes.ADDRESS}">{say("votes_setup.settings_link")}</a></p>'
           if shown("journal") else "")
        + (f'<p><a href="{settings.YOUTUBE_ADDRESS}/setup">{say("youtube.settings_link")}</a></p>'
           if shown("visitors") else ""))
    heading = say("face.settings") if section is None else say(_titled(section, host)[0])
    back = ("" if section is None else
            f'<p class="nav"><a href="/setup">{say("face.settings")}</a></p>')
    action = "/setup" if section is None else f"/setup/{section}"
    form = (f'<form method="post" action="{action}">' + held
            # A Netlify site's save asks no repository anything (PRESS-0503).
            + f'<p><button type="submit">{say("setup.save" if github else "setup.save.netlify")}'
              '</button></p></form>'
            if held else "")
    return (
        back + f"<h1>{heading}</h1>" + form
        + links + (f"<script>{_PICTURE_SCRIPT}</script>" if shown("site") else "")
    )


# PRESS-0353 § 4.5: each section of Settings, by its address, and the answers
# it holds; the AI helper's section is its own screen, at assistant.SETUP.
# `_form` draws each section's boxes by name, so the two change together.
_SECTION_FIELDS = {
    "site": ("site_name", "site_description", "site_icon", "site_picture", "site_language",
             "start", "look"),
    "address": ("site_address",),
    "connection": ("repository", "key"),
    "visitors": ("measurement_id",),
    "journal": ("daily_prompt_filter",),
    "computer": (),
}
# Each section's name and the line saying what it holds, in the list's order.
_SECTIONS = {
    "site": ("setup.section.site", "setup.section.site.holds"),
    "address": ("setup.section.address", "setup.section.address.holds"),
    "connection": ("setup.section.connection", "setup.section.connection.holds"),
    "visitors": ("setup.section.visitors", "setup.section.visitors.holds"),
    "journal": ("setup.section.journal", "setup.section.journal.holds"),
    "assistant": ("setup.section.assistant", "setup.section.assistant.holds"),
    "computer": ("setup.section.computer", "setup.section.computer.holds"),
}


def _titled(name: str, host: str) -> tuple[str, str]:
    """A section's name and holds-line keys; a Netlify site's connection is Netlify's."""
    if name == "connection" and host == "netlify":
        return "setup.section.connection.netlify", "setup.section.connection.holds.netlify"
    return _SECTIONS[name]


def _sections(host: str) -> str:
    """Settings, once setup is done: a line for each section, saying what it holds."""
    cards = "".join(
        f'<section class="card tile"><h2><a href="'
        f'{assistant.SETUP if name == "assistant" else "/setup/" + name}">{say(title)}</a>'
        f"</h2><p>{say(holds)}</p></section>"
        for name in _SECTIONS for title, holds in [_titled(name, host)])
    return f'<h1>{say("face.settings")}</h1><div class="tiles sections">{cards}</div>'


def _section(face: Face, folder: Path, request: Request, name: str,
             transport: publisher.Transport | None,
             shortcut_places: Callable[[], shortcuts.Places | None]) -> str | Reply:
    """PRESS-0353 § 4.5: one section of Settings. Its save starts from the
    saved settings and takes from the request only the answers it holds, so
    a field it does not hold can be neither blanked nor forged."""
    with face.capture() as notices:
        try:
            saved = settings.load(folder)
            offer = starter.offered(folder)
            values = _values_from(folder, saved)
        except settings.NotSetUp:
            return Reply(b"", "text/plain; charset=utf-8", status=303, location="/setup")
        except settings.SettingsError as exc:
            # A site_folder refusal is a file carried from another machine,
            # which /setup treats as first run (§ 4.2).
            if exc.key == "site_folder":
                return Reply(b"", "text/plain; charset=utf-8", status=303, location="/setup")
            return render_notices(notices) + face.fail(exc, publishing=False)
        except StoreError as exc:
            return render_notices(notices) + face.fail(exc, publishing=False)
    if name == "computer":
        where = shortcut_places()   # PRESS-0183: the shortcuts as they are now
        return (render_notices(notices)
                + f'<p class="nav"><a href="/setup">{say("face.settings")}</a></p>'
                + f"<h1>{say(_SECTIONS['computer'][0])}</h1>"
                + (_shortcut_form(where, shortcuts.present(where)) if where else "")
                + restarting.link()
                # PRESS-0353 § 4.6: what the machine's parts add here.
                + "".join(face.pieces("computer")))
    if request.method != "POST":
        return render_notices(notices) + _form(
            values, {}, google_on=_google_on(saved), start=False if offer else None,
            signed_in=_signed_in(folder, saved), section=name, host=saved.host)
    posted = _read_answers(request)
    answers = {**values, "key": "", "start": "", "look": ""}
    answers.update({field: posted[field] for field in _SECTION_FIELDS[name]})
    return render_notices(notices) + _submit(face, folder, saved, answers, transport, offer,
                                             section=name)


def _elsewhere(hints: dict[str, str], section: str | None) -> str:
    """A refused answer this section does not show, with the section that
    shows it, so a save is never refused for a reason nobody can see."""
    if section is None:
        return ""
    lines = "".join(
        f"<p>{say('setup.section.elsewhere', section=link, hint=html.escape(hint))}</p>"
        for field, hint in hints.items() if field not in _SECTION_FIELDS[section]
        for name, held in _SECTION_FIELDS.items() if field in held
        for link in [f'<a href="/setup/{name}">{say(_SECTIONS[name][0])}</a>'])
    return message_box("elsewhere", lines) if lines else ""


def _section_saved(folder: Path, final: settings.Settings, name: str) -> str:
    """The section again, as saved, under a line saying so."""
    return (message_box("section-saved", f"<p>{say('setup.section.saved')}</p>")
            + _form(_values_from(folder, final), {}, google_on=_google_on(final),
                    signed_in=_signed_in(folder, final), section=name, host=final.host))


def _language_row(values: dict[str, str], hints: dict[str, str]) -> str:
    """PRESS-0241 § 4.4: the site's language, each named in its own words. A
    code this Pressless does not know, from a newer one, is offered as
    written, so a save keeps it (§ 6)."""
    name, label = "site_language", say("setup.field.site_language")
    chosen = values.get(name) or "en"
    codes = (*words.LANGUAGES, *(() if chosen in words.LANGUAGES else (chosen,)))
    options = "".join(
        f'<option value="{html.escape(code, quote=True)}" lang="{html.escape(code, quote=True)}"'
        f'{" selected" if code == chosen else ""}>{html.escape(words.name(code))}</option>'
        for code in codes)
    refused = name in hints
    shown = message_box(f"{name}-hint", html.escape(hints[name]), focus=name) if refused else ""
    invalid = f' aria-invalid="true" aria-describedby="{name}-hint"' if refused else ""
    button, dialog = wizard.help_parts(name, label, _settings_help(name))
    return (f'<p><label>{html.escape(label)} <select name="{name}"{invalid}>{options}</select>'
            f"</label>{button}</p>{dialog}{shown}")


def _picture_row(name: str, label: str, values: dict[str, str], hints: dict[str, str]) -> str:
    """PRESS-0227 § 4.2: a picture chosen by uploading a photograph, held by
    name in a hidden input, with Remove beside it. The shown picture keeps its
    place when there is none, so nothing below it moves."""
    e = html.escape
    chosen = values.get(name, "")
    refused = name in hints
    invalid = f' aria-invalid="true" aria-describedby="{name}-hint"' if refused else ""
    shown = f' src="{e(editor.photo_src(chosen), quote=True)}"' if chosen else " hidden"
    button, dialog = wizard.help_parts(name, label, _settings_help(name))
    return (f'<div class="picture-row" data-picture="{name}" '
            f'data-originals="{e(editor.photo_src(""), quote=True)}">'
            f'<p><span id="{name}-label">{e(label)}</span>{button}</p>'
            f'<input type="hidden" name="{name}" value="{e(chosen, quote=True)}"{invalid}>'
            f'<span class="picture-shown"><img alt=""{shown}></span>'
            f'<label class="picture-choose">{say("setup.picture.choose")} '
            f'<input type="file" accept="{photographs.ACCEPT}" '
            f'aria-describedby="{name}-label"></label> '
            f'<button type="button" data-remove>{say("setup.picture.remove")}</button>'
            f"</div>{dialog}"
            + message_box(f"{name}-said")
            + (message_box(f"{name}-hint", e(hints[name])) if refused else ""))


# PRESS-0227 § 4.2: the upload goes where the page editor's panel sends one.
_PICTURE_SCRIPT = r"""
for (const row of document.querySelectorAll("[data-picture]")) {
  const name = row.dataset.picture;
  const kept = row.querySelector(`input[name="${name}"]`);
  const shown = row.querySelector(".picture-shown img");
  const chooser = row.querySelector("input[type=file]");
  const said = document.getElementById(name + "-said");
  chooser.addEventListener("change", async () => {
    const file = chooser.files[0];
    if (!file) return;
    said.innerHTML = "";
    const answer = await fetch("/photograph?name=" + encodeURIComponent(file.name),
                               {method: "POST", body: file});
    const reply = await answer.text();
    chooser.value = "";
    if (answer.status !== 200) { said.innerHTML = reply; return; }
    kept.value = JSON.parse(reply).name;
    shown.src = row.dataset.originals + encodeURIComponent(kept.value);
    shown.hidden = false;
  });
  row.querySelector("button[data-remove]").addEventListener("click", () => {
    kept.value = "";
    shown.removeAttribute("src");
    shown.hidden = true;
  });
}
"""


def _signed_in(folder: Path, saved: settings.Settings) -> bool:
    """Whether the stored GitHub secret is a sign-in. Only a copy that can
    sign in reads it; one that cannot read it says nothing."""
    if not github_signin.available():
        return False
    try:
        secret = credentials.read(saved.credentials.store, folder,
                                  saved.credentials.github_account)
    except credentials.FAILURES:
        return False
    return github_setup.signed_in(secret)


# PRESS-0239: each look's name and the kind of site it suits, as words keys.
_LOOK_WORDS = {"sunrise": ("setup.look.sunrise", "setup.look.sunrise.about"),
               "meadow": ("setup.look.meadow", "setup.look.meadow.about"),
               "harbour": ("setup.look.harbour", "setup.look.harbour.about"),
               "studio": ("setup.look.studio", "setup.look.studio.about"),
               "market": ("setup.look.market", "setup.look.market.about"),
               "stage": ("setup.look.stage", "setup.look.stage.about"),
               "commons": ("setup.look.commons", "setup.look.commons.about"),
               "letter": ("setup.look.letter", "setup.look.letter.about")}

# PRESS-0359 § 4.3: the colours a drawing paints, which face's .mini rules
# read by these names.
_DRAWN = ("band", "paper", "foot", "link", "line")


def grid_choice(field: str, value: str, checked: bool, shape: str, style: str,
                name: str, about: str, attrs: str = "") -> str:
    """One cell of a grid of small drawings: a radio, a drawing of `shape` in
    `style`'s light colours, and under it the name and what it suits. Every
    cell keeps one size, so marking one moves nothing (PRESS-0359 § 4.3).
    `attrs` is more of the radio's attributes, already escaped."""
    colours = look.palette(style, False)
    painted = "; ".join(f"--{colour}: {colours[colour]}" for colour in _DRAWN)
    return (f'<label class="look"><input type="radio" name="{field}" value="{value}"{attrs}'
            + (" checked" if checked else "")
            + f'> <span class="mini mini-{shape}" style="{painted}" aria-hidden="true">'
            "<span></span><span></span><span></span></span>"
            f"<span><b>{name}</b> {about}</span></label>")


def look_choices(field: str, chosen: str) -> str:
    """A grid of the layouts, each drawn in its own style; the Look screen
    offers its layouts the same way (PRESS-0196 § 4.4). A look Pressless does
    not have chooses the first."""
    chosen = chosen if chosen in starter.LOOKS else starter.LOOKS[0]
    return '<div class="look-grid">' + "".join(
        grid_choice(field, name, name == chosen, name, look.OWN_STYLE[name],
                    say(_LOOK_WORDS[name][0]), say(_LOOK_WORDS[name][1]))
        for name in starter.LOOKS) + "</div>"


def _starter_box(start: bool | None, look: str = "") -> str:
    """The starter's box, and beneath it a choice of look."""
    if start is None:
        return ""
    return ('<p><label><input type="checkbox" name="start" value="starter"'
            + (" checked" if start else "")
            + f"> {say('setup.starter.box')}</label></p>"
              f"<p>{say('setup.starter.box.empty')}</p>"
              f'<fieldset class="looks"><legend>{say("setup.starter.look")}</legend>'
            + look_choices("look", look) + "</fieldset>")


def _without_roots(entries: Iterable[str], roots: Iterable[str]) -> tuple[str, ...]:
    """PRESS-0210 § 4.11's list: what a site's own files came from is the
    Builder's to replace, compared with casefold, as `untouchable` compares."""
    carried = {root.casefold() for root in roots}
    return tuple(entry for entry in entries if settings.root_key(entry) not in carried)


def _brought_report(face: Face, folder: Path, brought: pressless_import.Brought) -> str:
    """The Report, for the done page, and kept as an Import's is (§ 4.12)."""
    said = import_report.lines(brought.report)
    try:
        import_report.keep(folder / pressless_import.IMPORT_FOLDER, said)
    except OSError as exc:
        face.fail(exc, publishing=False)    # logged; the page still shows it
    return f"<p>{say('setup.done.brought')}</p>" + import_report.rows(said)


def _done(final: settings.Settings, choice: credentials.Choice | None,
          filled: bool = False, *, signed_in: bool = False, narrow: str = "",
          empty: bool = False, taken: takein.Found | None = None, brought: str = "") -> str:
    e = html.escape
    kept = "".join(f"<li>{e(name)}</li>" for name in final.untouchable)
    left_alone = (
        f"<p>{say('setup.done.left_alone')}</p><ul>{kept}</ul>"
        if kept else f"<p>{say('setup.done.nothing_left_alone')}</p>"
    )
    stored = ""
    if choice is not None:
        # A file store gets a whole sentence: its own name is "file".
        held, in_file = "setup.done.kept_key", "setup.done.kept_key.file"
        if signed_in and final.host == "netlify":
            held, in_file = ("setup.done.kept_sign_in.netlify",
                             "setup.done.kept_sign_in.netlify.file")
        elif signed_in:
            held, in_file = "setup.done.kept_sign_in", "setup.done.kept_sign_in.file"
        stored = (f"<p>{say(in_file)}</p>" if choice.store == "file"
                  else f"<p>{say(held, store=e(choice.name))}</p>")
    started = (f"<p>{say('setup.done.starter')}</p><p>{say('setup.starter.publish')}</p>"
               if filled else "")
    # PRESS-0125 § 4.1: where the starter was not filled and the Store holds
    # no site, Import is offered.
    if not filled and empty:
        started = import_offer()
    if taken is not None:
        started = f"<p>{say('setup.done.taken_in')}</p>" + _counts(taken)
    if brought:
        started = brought
    return (f"<h1>{say('setup.done')}</h1>"
            + f"<p>{say('setup.done.address', link=_site_link(final.site_address))}</p>"
            + started + left_alone + stored + narrow
            + _google_link(_google_on(final)) + f'<p><a href="/">{say("setup.onward")}</a></p>')


def _site_link(address: str) -> str:
    """The site's address as a link that opens it (PRESS-0232), or as text
    where it is not an http or https address."""
    shown = html.escape(address)
    if not address.startswith(("https://", "http://")):
        return shown
    return (f'<a href="{html.escape(address, quote=True)}" target="_blank" '
            f'rel="noopener">{shown}</a>')


def _google_on(saved: settings.Settings | None) -> bool:
    return saved is not None and saved.credentials.google_account is not None


def _google_link(on: bool) -> str:
    """The optional second step (PRESS-0122 § 4.5), where this copy can offer it.

    Once it is set up, the link names the current state rather than offering
    it again (PRESS-0207).
    """
    if not google_signin.available():
        return ""
    if on:
        return f"<p>{say('setup.google.on')}</p>" + google_setup.privacy()
    return f"<p>{say('setup.google.offer')}</p>" + google_setup.privacy()


def _shortcuts(face: Face, where: shortcuts.Places | None, request: Request) -> str:
    """PRESS-0183: make or remove the menu entry and the desktop icon, as ticked."""
    if where is None:
        return f"<p>{say('setup.shortcuts.unavailable')}</p>"
    parsed = request.form()
    menu, desktop = parsed.get("menu") == ["on"], parsed.get("desktop") == ["on"]
    before = shortcuts.present(where)
    try:
        shortcuts.apply(where, menu=menu, desktop=desktop and where.desktop is not None)
    except shortcuts.ShortcutError as exc:
        return face.fail(exc, publishing=False) + _shortcut_form(where, shortcuts.present(where))
    after = shortcuts.present(where)
    said = []
    if after[0] and not before[0]:
        said.append(f"<p>{say(_PINNING[where.windows])}</p>")
    elif before[0] and not after[0]:
        said.append(f"<p>{say('setup.shortcuts.removed', menu=say(_MENU[where.windows]))}</p>")
    if after[1] and not before[1]:
        said.append(f"<p>{say('setup.shortcuts.icon_added')}</p>")
    elif before[1] and not after[1]:
        said.append(f"<p>{say('setup.shortcuts.icon_removed')}</p>")
    return (("".join(said) or f"<p>{say('setup.shortcuts.unchanged')}</p>")
            + f'<p><a href="/">{say("setup.onward")}</a></p>')


# Keyed by whether this is Windows.
_MENU = {True: "setup.shortcuts.start_menu", False: "setup.shortcuts.app_menu"}
_PINNING = {True: "setup.shortcuts.pinning.windows", False: "setup.shortcuts.pinning"}


def _shortcut_form(where: shortcuts.Places, ticked: tuple[bool, bool]) -> str:
    """The two boxes, ticked as `ticked` says. The desktop box is left out
    where there is no desktop folder."""
    def box(name: str, on: bool, label: str) -> str:
        return (f'<p><label><input type="checkbox" name="{name}" value="on"'
                + (" checked" if on else "") + f"> {html.escape(label)}</label></p>")

    menu = say(_MENU[where.windows])
    title = "setup.shortcuts.title.windows" if where.windows else "setup.shortcuts.title"
    return (
        f"<h2>{say(title)}</h2>"
        f'<form method="post" action="{SHORTCUTS}">'
        + box("menu", ticked[0], say("setup.shortcuts.menu", menu=menu))
        + (box("desktop", ticked[1], say("setup.shortcuts.desktop"))
           if where.desktop is not None else "")
        + f"<p>{say('setup.shortcuts.untick')}</p>"
        + f'<p><button type="submit">{say("setup.shortcuts.save")}</button></p></form>'
    )


# --------------------------------------------- the setup wizard (PRESS-0212) ----
# docs/specs/PRESS-0212-setup-wizard.md § 4.4. First run, one step per screen.
# Every GitHub request goes through the Publisher; the key goes into
# Credentials the moment GitHub accepts it, and never into the progress file.

_ACCOUNT = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")
_PLACEHOLDER_ADDRESS = "https://github.com"


def _add_to_app(repository: str) -> str:
    """The repository step's hint where the app reaches chosen repositories
    and not this one. A hint is text, escaped where it is shown."""
    return say("setup.hint.add_to_app", repository=repository.partition("/")[2])


def _other_account(signed_in: str, typed: str) -> str:
    """PRESS-0231 INV-14: the sign-in reached an account he did not name."""
    return say("setup.hint.other_account", signed_in=signed_in, typed=typed)


def _sign_ins(own: Path, folder: Path) -> dict[str, str]:
    """PRESS-0347: the GitHub sign-ins Pressless's other sites keep in the
    keyring, by the name each is filed under, with the account it is for:
    the owner of a site a sign-in made. A copy would not do, because GitHub
    retires a sign-in's secret each time it is renewed, so the new site
    names the same entry. A sign-in kept in a site's own file stays its
    own."""
    found: dict[str, str] = {}
    for site, saved in _other_sites(own, folder):
        held = saved.credentials
        if held.store != "keyring" or held.github_account in found:
            continue
        try:
            secret = credentials.read(held.store, site, held.github_account)
        except credentials.FAILURES:
            continue
        if github_setup.signed_in(secret):
            found[held.github_account] = saved.repository.partition("/")[0]
    return found


def _first_run_wizard(face: Face, folder: Path, transport: publisher.Transport | None,
                      shortcut_places: Callable[[], shortcuts.Places | None],
                      own: Path | None = None) -> wizard.Wizard:
    own = own if own is not None else folder

    # Two flows share this function; `signing_in` below picks one. Each
    # section below names the closures it holds and the flow they serve, and
    # the steps are put together at the end, after every closure.

    def repository(answers: wizard.Answers) -> str:
        return f"{answers.get('account', '')}/{answers.get('repository', '')}"

    def probe(name: str, address: str = _PLACEHOLDER_ADDRESS) -> settings.Settings:
        """A candidate for the Publisher's reads and the shape rules, before
        the site step has asked for the rest."""
        return _candidate(folder, None, {
            "repository": name, "site_address": address,
            "daily_prompt_filter": "", "measurement_id": ""})

    def refused(candidate: settings.Settings) -> settings.SettingsError | None:
        try:
            settings.check(candidate)
        except settings.SettingsError as exc:
            return exc
        return None

    # PRESS-0231: where this copy carries a registered GitHub App, he signs in
    # rather than making a key, and Pressless makes the repository.
    signing_in = github_signin.available()
    noun = "failure.secret.github_sign_in" if signing_in else "failure.secret.publishing_key"
    sign_in = github_setup.SignIn()     # its device code, in memory only

    def filed_under(answers: wizard.Answers) -> str:
        """The name the key is filed under: another site's, where he
        continues with its sign-in (PRESS-0347), and this site's own."""
        return answers.get("reuse") or sites.account("github", folder)

    def key_for(answers: wizard.Answers) -> str | wizard.Stop:
        """The key in hand: a hand-made key, or the pass a sign-in buys."""
        try:
            return github_setup.token(folder, answers.get("store", ""), filed_under(answers))
        except credentials.FAILURES as exc:
            return wizard.Stop(_credential_failure(face, exc, noun))
        except publisher.PublishError as exc:
            return wizard.Stop(face.fail(exc, publishing=False))

    # The hand-made key's flow only: check_account, check_repository and
    # check_key. A signed-in writer never reaches them, so check_key names
    # the publishing key, the only secret this flow has.

    def check_account(answers: wizard.Answers):
        if not _ACCOUNT.fullmatch(answers["account"]):
            return wizard.Hint("account", say("setup.hint.type_account"))
        try:
            if not publisher.account_exists(answers["account"], transport):
                return wizard.Hint("account", say("setup.hint.no_account"))
        except publisher.PublishError as exc:
            return wizard.Stop(face.fail(exc, publishing=False))
        return answers

    def check_repository(answers: wizard.Answers):
        name = repository(answers)
        if refused(probe(name)) is not None:
            return wizard.Hint("repository", say("setup.hint.name_alone"))
        try:
            if not publisher.public_repository(name, transport):
                return wizard.Hint("repository", say("setup.hint.not_public"))
        except publisher.PublishError as exc:
            return wizard.Stop(face.fail(exc, publishing=False))
        return answers

    def check_key(answers: wizard.Answers):
        typed = answers.get("key", "")
        store = answers.get("store")
        # Sub-step 1: the box.
        if not typed:
            if not store:
                return wizard.Hint("key", say("setup.hint.key_missing"))
            held = key_for(answers)
            if isinstance(held, wizard.Stop):
                return held
            key = held
        elif _malformed(typed):
            return wizard.Hint("key", say("setup.hint.key_malformed"))
        else:
            key = typed
        name = repository(answers)
        # Sub-steps 2 and 3: ask GitHub.
        try:
            publisher.root_entries(probe(name), key, transport)
        except publisher.RemoteStateMissing:
            return wizard.Hint("key", say("setup.hint.key_not_granted"))
        except publisher.PublishError as exc:
            return wizard.Stop(face.fail(exc, publishing=False))
        try:
            publisher.pages(name, key, transport)
        except publisher.Refused:
            return wizard.Hint("key", say("setup.hint.no_pages_read"))
        except publisher.PublishError as exc:
            return wizard.Stop(face.fail(exc, publishing=False))
        if not typed:
            return answers
        # Sub-step 4: store it, choosing the store once.
        kept = dict(answers)
        try:
            if not store:
                choice = credentials.choose()
                kept.update(store=choice.store, store_name=choice.name)
            credentials.write(kept["store"], folder, sites.account("github", folder), typed)
        except credentials.FAILURES as exc:
            return wizard.Stop(_credential_failure(face, exc))
        return kept

    # Both flows: check_pages, check_site, and the site step's page,
    # show_site with show_bring_in.

    def check_pages(answers: wizard.Answers):
        name = repository(answers)
        key = key_for(answers)
        if isinstance(key, wizard.Stop):
            return key
        # The markers this step sets, cleared first, so a press after Back
        # decides again from what GitHub holds now.
        kept = {field: value for field, value in answers.items()
                if field not in _CARRY_MARKERS}
        try:
            shown = publisher.pages(name, key, transport)
            carried = _carried_in(folder, probe(name), key, shown, transport)
            if isinstance(carried, wizard.Hint):
                return carried
            kept.update(carried)
            if not shown.on:
                shown = publisher.switch_pages_on(name, key, transport)
        except publisher.Refused:
            return wizard.Hint("", say("setup.hint.app_cannot_reach" if signing_in
                                       else "setup.hint.no_pages_write"))
        except (publisher.PublishError, StoreError) as exc:
            return wizard.Stop(face.fail(exc, publishing=False))
        address = shown.address or ""
        problem = refused(probe(name, address))
        if problem is not None:
            return wizard.Stop(face.fail(problem, publishing=False))
        return {**kept, "site_address": address}

    def check_site(answers: wizard.Answers):
        # PRESS-0218 § 4.5: a take-in brings its own identity, or none; so does
        # a bring-in (PRESS-0210 § 4.9).
        bring_in_commit = answers.get("bring_in_commit", "")
        take_in_commit = answers.get("take_in_commit", "")
        carrying_in = bool(take_in_commit or bring_in_commit)
        identity = None
        if not carrying_in:
            # PRESS-0227 § 4.2: the pictures a carried Store already names are kept.
            try:
                held = store.read_identity(folder) or store.Identity("")
            except StoreError as exc:
                return wizard.Stop(face.fail(exc, publishing=False))
            # PRESS-0241 § 4.4: a new site speaks the screens' language.
            identity = dataclasses.replace(
                held, name=answers.get("site_name", ""),
                description=answers.get("site_description", ""),
                language=held.language or recorded_language(words.in_use()))
            refused_identity = _identity_hint(identity)
            if refused_identity is not None:
                return wizard.Hint(refused_identity, say(_HINTS[refused_identity]))
        candidate = _candidate(folder, None, {
            "repository": repository(answers),
            "site_address": answers.get("site_address", ""), "daily_prompt_filter": "",
            "measurement_id": ""})
        store_kind = answers.get("store", "")  # "keyring" or "file"
        candidate = dataclasses.replace(
            candidate, credentials=dataclasses.replace(
                candidate.credentials, store=store_kind, github_account=filed_under(answers)))
        if on_netlify(answers):
            candidate = dataclasses.replace(
                candidate, repository="", host="netlify",
                netlify_site=answers.get("netlify_site") or None,
                credentials=dataclasses.replace(
                    candidate.credentials,
                    netlify_account=answers.get("netlify_account") or None))
        problem = refused(candidate)
        if problem is not None:
            return wizard.Stop(face.fail(problem, publishing=False))
        # A Netlify site's save asks nothing of a host, so it needs no key.
        key = "" if on_netlify(answers) else key_for(answers)
        if isinstance(key, wizard.Stop):
            return key
        choice = credentials.Choice(store_kind, answers.get("store_name", store_kind))
        narrow = (_narrow(repository(answers))
                  if answers.get("all_repositories") == "yes" else "")
        done = _save_sequence(face, folder, candidate, identity, key, transport, typed_key="",
                              starter_ticked=not carrying_in and answers.get("start") == "starter",
                              look=answers.get("look", ""), choice=choice, where=shortcut_places(),
                              signed_in=signing_in or on_netlify(answers), narrow=narrow,
                              take_in_commit=take_in_commit,
                              bring_in_commit=bring_in_commit,
                              take_over=answers.get("take_over") == "yes")
        if isinstance(done, publisher.RemoteStateMissing):
            return wizard.Stop(face.fail(done, publishing=False))
        if isinstance(done, _Saved):
            return wizard.Done(done.page)
        return wizard.Stop(done)

    def show_site(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
        take_in_commit = answers.get("take_in_commit", "")
        bring_in_commit = answers.get("bring_in_commit", "")
        if bring_in_commit:
            return show_bring_in(answers, bring_in_commit)
        if not take_in_commit:
            return _show_site(folder, answers, hint)
        # PRESS-0218 § 4.5: what the state shown at pages holds, read again.
        key = key_for(answers)
        if isinstance(key, wizard.Stop):
            return key.fragment
        try:
            found = takein.look(folder, probe(repository(answers)), key, take_in_commit,
                                 transport)
        except (publisher.PublishError, StoreError) as exc:
            return face.fail(exc, publishing=False)
        return _show_take_in(found)

    def show_bring_in(answers: wizard.Answers, commit: str) -> str:
        # PRESS-0210 § 4.11: what is held, and what a publish will then change.
        key = key_for(answers)
        if isinstance(key, wizard.Stop):
            return key.fragment
        reading = probe(repository(answers))
        taking_over = answers.get("take_over") == "yes"
        try:
            address = answers.get("site_address", "") if taking_over else ""
            found = takein.read_held_or_fetch(folder, reading, key, commit, transport,
                                              address=address)
            entries = publisher.root_entries(reading, key, transport)
            if taking_over:
                shown = publisher.pages(reading.repository, key, transport)
                return _show_take_over(found, entries, folder, address,
                                       takeover.build_files(folder, reading, key, shown,
                                                            transport), shown)
        except (publisher.PublishError, StoreError, OSError) as exc:
            return face.fail(exc, publishing=False)
        return _show_bring_in(found, entries)

    # The sign-in flow only: check_signin, continue_as, check_install,
    # listed, show_new_repository and check_new_repository.

    def check_signin(answers: wizard.Answers):
        # § 4.3 signin: each press polls GitHub once; nothing is stored until
        # GitHub has issued the tokens (INV-4), and then only for the account
        # he named (INV-14). PRESS-0347: or he continues with another site's.
        if answers.get("reuse"):
            return continue_as(answers)
        typed = answers.get("account", "")
        if not _ACCOUNT.fullmatch(typed):
            return wizard.Hint("account", say("setup.hint.type_account"))
        try:
            pressed = sign_in.press()
            if isinstance(pressed, str):
                return wizard.Hint("", pressed)
            account = github_signin.account_name(pressed.access, transport)
        except publisher.PublishError as exc:
            return wizard.Stop(face.fail(exc, publishing=False))
        # GitHub's account names ignore case; the name kept is GitHub's.
        if account.lower() != typed.lower():
            return wizard.Hint("account", _other_account(account, typed))
        kept = dict(answers)
        try:
            if not kept.get("store"):
                choice = credentials.choose()
                kept.update(store=choice.store, store_name=choice.name)
            github_setup.store_sign_in(kept["store"], folder, pressed)
        except credentials.FAILURES as exc:
            return wizard.Stop(_credential_failure(face, exc, noun))
        kept["account"] = account
        return kept

    def continue_as(answers: wizard.Answers):
        if answers["reuse"] not in _sign_ins(own, folder):    # a stale tab
            return wizard.Hint("", say("setup.hint.sign_in_gone"))
        kept = {**answers, "store": "keyring"}
        try:
            key = github_setup.token(folder, "keyring", answers["reuse"])
            kept["account"] = github_signin.account_name(key, transport)
            if not answers.get("store_name"):
                kept["store_name"] = credentials.choose().name
        except credentials.FAILURES as exc:
            return wizard.Stop(_credential_failure(face, exc, noun))
        except publisher.PublishError as exc:
            return wizard.Stop(face.fail(exc, publishing=False))
        return kept

    def check_install(answers: wizard.Answers):
        key = key_for(answers)
        if isinstance(key, wizard.Stop):
            return key
        try:
            found = github_signin.installation(key, answers.get("account", ""), transport)
        except publisher.PublishError as exc:
            return wizard.Stop(face.fail(exc, publishing=False))
        if found is None:
            return wizard.Hint("", say("setup.hint.not_installed"))
        return {**answers, "all_repositories": "yes" if found.all_repositories else "no"}

    def listed(answers: wizard.Answers) -> tuple[str, ...] | None:
        """PRESS-0290: the account's sites on GitHub that no other site here
        holds, or None where GitHub could not be asked."""
        account = answers.get("account", "")
        key = key_for(answers)
        if isinstance(key, wizard.Stop):
            return None
        try:
            found = github_signin.installation(key, account, transport)
            names = (() if found is None
                     else github_signin.sites(key, found, account, transport))
        except publisher.PublishError as exc:
            face.fail(exc, publishing=False)    # logged; the step says it could not list
            return None
        held = _held_repositories(own, folder)
        return tuple(name for name in names if f"{account}/{name}".casefold() not in held)

    def show_new_repository(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
        return _show_new_repository(answers, hint, listed(answers))

    def check_new_repository(answers: wizard.Answers):
        # PRESS-0290: a site chosen from the list is named as if typed, so
        # the checks below take it as they take a taken name.
        if answers.get("pick"):
            answers = {**answers, "repository": answers["pick"]}
        name = repository(answers)
        if refused(probe(name)) is not None:
            return wizard.Hint("repository", say("setup.hint.name_alone"))
        key = key_for(answers)
        if isinstance(key, wizard.Stop):
            return key
        kept = {field: value for field, value in answers.items() if field != "existing"}
        try:
            # A 422 over a Public repository with nothing at its root is the
            # one an earlier press made and lost the answer to (INV-7). One
            # holding files goes on, its answers marked `existing` as PRESS-0218
            # § 4.5 asks; nothing reads the mark, since the pages step reads
            # the root again. Nothing is written to it here (INV-6).
            if not github_signin.create_repository(key, answers["repository"], transport):
                if not publisher.public_repository(name, transport):
                    return wizard.Hint("repository", say("setup.hint.taken"))
                if publisher.root_entries(probe(name), None, transport) != ():
                    kept["existing"] = "yes"
            found = github_signin.installation(key, answers.get("account", ""), transport)
            if found is None:
                return wizard.Hint("", say("setup.hint.not_installed"))
            if not github_signin.reaches(key, found, name, transport):
                return wizard.Hint("", _add_to_app(name))
        except publisher.PublishError as exc:
            return wizard.Stop(face.fail(exc, publishing=False))
        return kept

    # PRESS-0354 § 4.7: the Netlify path, offered where this copy carries a
    # registered Netlify app: host, then netlify_setup's sign-in and name.

    netlify_offered = netlify_signin.available()

    def check_host(answers: wizard.Answers):
        if answers.get("host") not in settings.HOSTS:
            return wizard.Hint("", say("setup.hint.choose_host"))
        return answers

    # Both flows: check_reports.

    def check_reports(answers: wizard.Answers):
        try:
            usage.set_answer(own, answers.get("reports") == "yes")
        except OSError as exc:
            return wizard.Stop(face.fail(exc, publishing=False))
        return answers

    # Each flow's steps. PRESS-0262 § 4.3: reports straight after welcome, in
    # a copy that can send. The answer is the machine's, so a later site's
    # setup does not ask again.
    reports = ((wizard.Step("reports", "usage.title", ("reports",), _show_reports,
                            check_reports),)
               if usage.can_send() and usage.answer(own) is None else ())
    pages = wizard.Step("pages", "setup.step.pages", (), _show_pages, check_pages,
                        when=on_github)
    site = wizard.Step("site", "setup.step.site",
                       ("site_name", "site_description", "start", "look"),
                       show_site, check_site)
    # PRESS-0354 § 4.7: with a Netlify app, `host` comes next, and each
    # GitHub step is taken on the GitHub path alone.
    on_netlify_path = ((
        wizard.Step("host", "setup.step.host", ("host",), _show_host, check_host),
        *netlify_setup.steps(face, folder, transport, when=on_netlify),
    ) if netlify_offered else ())

    def welcome(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
        return _show_welcome(answers, hint, hosts=netlify_offered)
    if signing_in:
        return wizard.Wizard("setup", (
            wizard.Step("welcome", "setup.step.welcome", (), welcome),
            *reports, *on_netlify_path,
            wizard.Step("signin", "github_setup.title", ("account", "reuse"),
                        lambda answers, hint: _show_signin(
                            answers, hint, sign_in, _sign_ins(own, folder)),
                        check_signin, when=on_github),
            wizard.Step("install", "setup.step.install", (), _show_install,
                        check_install, when=on_github),
            wizard.Step("repository", "setup.step.repository", ("repository", "pick"),
                        show_new_repository, check_new_repository, when=on_github),
            pages, site,
        ), folder, "/setup")
    return wizard.Wizard("setup", (
        wizard.Step("welcome", "setup.step.welcome", (), welcome),
        *reports, *on_netlify_path,
        wizard.Step("account", "setup.step.account", ("account",), _show_account,
                    check_account, when=on_github),
        wizard.Step("repository", "setup.step.repository", ("repository",),
                    _show_repository, check_repository, when=on_github),
        wizard.Step("key", "setup.step.key", ("key",), _show_key, check_key, when=on_github),
        pages, site,
    ), folder, "/setup")


def _show_welcome(answers: wizard.Answers, hint: wizard.Hint | None, *,
                  hosts: bool = False) -> str:
    """With `hosts`, the host is chosen later, so the words name both
    (PRESS-0503). PRESS-0278: before anything is published."""
    keys = (("setup.welcome.hosts", "setup.welcome.beside.hosts") if hosts
            else ("setup.welcome", "setup.welcome.beside"))
    return (f"<p>{say(keys[0])}</p><p>{say(keys[1])}</p>"
            f"<p>{say('about.independent')}</p>"
            # PRESS-0221: a site saved on another computer opens there instead.
            f'<p>{say("setup.welcome.moving")} '
            f'<a href="/sites">{say("setup.welcome.sites")}</a></p>')


def _show_reports(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
    """PRESS-0262 § 4.3: the explanation and one box, unticked."""
    ticked = " checked" if answers.get("reports") == "yes" else ""
    return (f"<p>{say('usage.explain')}</p>"
            f'<p><label><input type="checkbox" name="reports" value="yes"{ticked}> '
            f"{say('usage.agree')}</label></p>")


def on_netlify(answers: wizard.Answers) -> bool:
    """The answers took first run's Netlify path (PRESS-0354 § 4.7)."""
    return answers.get("host") == "netlify"


def on_github(answers: wizard.Answers) -> bool:
    return not on_netlify(answers)


def _show_host(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
    """PRESS-0354 § 4.7: where the site lives, and what each costs."""
    chosen = answers.get("host", "github")
    choices = "".join(
        f'<p><label><input type="radio" name="host" value="{value}"'
        f'{" checked" if chosen == value else ""}> <b>{say(label)}</b> '
        f"{say(cost)}</label></p>"
        for value, label, cost in (("github", "setup.host.github", "setup.host.github.cost"),
                                   ("netlify", "setup.host.netlify",
                                    "setup.host.netlify.cost")))
    return f"<p>{say('setup.host.explain')}</p>" + choices


def _sign_up() -> str:
    """How to make a GitHub account, for the wizard's first steps."""
    steps = "".join(f"<li>{say(key)}</li>" for key in (
        "setup.sign_up.1", "setup.sign_up.2", "setup.sign_up.3"))
    return f"<ol>{steps}</ol>"


def _show_account(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
    return (f"<p>{say('setup.account.have')}</p><p>{say('setup.account.make')}</p>"
            + _sign_up()
            + wizard.field("account", say("setup.field.account"), answers, hint))


def _show_signin(answers: wizard.Answers, hint: wizard.Hint | None,
                 sign_in: github_setup.SignIn, offers: dict[str, str]) -> str:
    # PRESS-0503: on GitHub's path, not before the host is chosen.
    own = (f"<p>{say('setup.account.need')}</p>" + _sign_up() + github_setup.how()
           + f"<p>{say('setup.signin.account')}</p>"
           + wizard.field("account", say("setup.field.account"), answers, hint)
           + sign_in.shown())
    if not offers:
        return own
    # PRESS-0347: another site's sign-in is ticked, so Next is the one click.
    # Signing in as someone else opens the usual sign-in beneath the choice.
    e = html.escape
    chosen = answers.get("reuse", next(iter(offers)))
    chosen = chosen if chosen in offers else ""     # one gone since: sign in afresh

    rows = "".join(_radio("reuse", name, say("setup.signin.continue_as", account=e(account)),
                          chosen)
                   for name, account in offers.items())
    return (f'<fieldset class="sign-ins"><legend>{say("setup.signin.which")}</legend>'
            + rows + _radio("reuse", "", say("setup.signin.someone_else"), chosen)
            + f'</fieldset><div class="someone-else">{own}</div>')


def _show_install(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
    # Its words follow GitHub's pages as the 2026-10-05 by-hand run found
    # them, from an account with no repositories (§ 7).
    e = html.escape
    address = github_signin.INSTALL_URL.format(github_signin.APP_SLUG)
    account = e(answers.get("account", ""))
    link = (f'<a href="{e(address, quote=True)}" target="_blank" '
            f'rel="noopener">{e(address)}</a>')
    return (f"<p>{say('setup.install')}</p><ol>"
            f"<li>{say('setup.install.1', link=link)}</li>"
            f"<li>{say('setup.install.2', account=account)}</li>"
            f"<li>{say('setup.install.3')}</li>"
            f"<li>{say('setup.install.4')}</li>"
            f"</ol><p>{say('setup.install.already')}</p>"
            # PRESS-0340: GitHub's terms, for whoever wants them.
            + wizard.happening("install", f"<p>{say('setup.install.happening')}</p>"))


def _show_new_repository(answers: wizard.Answers, hint: wizard.Hint | None,
                         listed: tuple[str, ...] | None) -> str:
    account = answers.get("account", "")
    filled = {**answers, "repository": answers.get("repository") or f"{account}.github.io"}
    e = html.escape
    own = (f"<p>{say('setup.new_repository')}</p>"
           f"<p>{say('setup.new_repository.named', account=e(account))}</p>"
           + wizard.field("repository", say("setup.field.home_name"), filled, hint)
           # PRESS-0340: GitHub's terms, for whoever wants them.
           + wizard.happening("repository",
                              f"<p>{say('setup.new_repository.happening')}</p>"))
    if listed is None:
        return f'<p class="hint">{say("setup.pick.unlisted")}</p>' + own
    if not listed:
        return own
    # PRESS-0290: the account's sites, beside a new one, which is ticked
    # until he picks; only the new one shows the box beneath.
    chosen = answers.get("pick", "")
    chosen = chosen if chosen in listed else ""

    rows = "".join(_radio("pick", name, f"<b>{e(name)}</b>", chosen) for name in listed)
    return (f'<fieldset class="picks"><legend>{say("setup.pick.which")}</legend>'
            + rows + _radio("pick", "", say("setup.pick.new"), chosen)
            + f'</fieldset><div class="new-one">{own}</div>')


def _held_repositories(own: Path, folder: Path) -> set[str]:
    """PRESS-0290: the repositories Pressless's other sites publish to,
    casefolded."""
    return {saved.repository.casefold() for _site, saved in _other_sites(own, folder)}


def _other_sites(own: Path, folder: Path) -> Iterator[tuple[Path, settings.Settings]]:
    """Each of Pressless's sites but `folder` that is set up, with its settings."""
    for site in sites.all_sites(own):
        if site == folder:
            continue
        try:
            yield site, settings.load(site)
        except (settings.NotSetUp, settings.SettingsError):
            continue


def _radio(name: str, value: str, text: str, chosen: str) -> str:
    """One labelled radio of a choice; `text` is markup, escaped by the caller."""
    ticked = " checked" if value == chosen else ""
    return (f'<label><input type="radio" name="{name}" '
            f'value="{html.escape(value, quote=True)}"{ticked}> {text}</label>')


def _narrow(repository: str) -> str:
    """The done page's advice where the app reaches every repository (§ 4.3)."""
    return f"<p>{say('setup.narrow', repository=html.escape(repository))}</p>"


def _show_repository(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
    return (f"<p>{say('setup.repository')}</p>"
            + _new_repository(html.escape(answers.get("account", "your-name")))
            + wizard.field("repository", say("setup.field.repository_name"), answers, hint))


def _show_key(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
    kept = f"<p>{say('setup.key.kept')}</p>" if answers.get("store") else ""
    return (f"<p>{say('setup.key')}</p>" + _new_key() + kept
            + wizard.field("key", say("setup.field.paste_key"), answers, hint, "password")
            + f"<p>{say('setup.key.safe')}</p>")


def _show_pages(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
    # PRESS-0340: GitHub's terms, for whoever wants them.
    return (f"<p>{say('setup.pages')}</p>"
            + wizard.happening("pages", f"<p>{say('setup.pages.happening')}</p>"
                               f"<p>{say('setup.pages.nojekyll')}</p>"))


def _counts(found: takein.Found) -> str:
    """What a take-in carries, counted (PRESS-0218 § 4.5)."""
    rows = [say("setup.takein.name", name=html.escape(found.identity.name))
            ] if found.identity is not None else []
    rows += [say(key, count=count) for key, count in (
        ("setup.takein.entries", found.entries), ("setup.takein.pages", found.pages),
        ("setup.takein.comments", found.comments),
        ("setup.takein.photographs", found.photographs), ("setup.takein.files", found.files))]
    return "<ul>" + "".join(f"<li>{row}</li>" for row in rows) + "</ul>"


def _show_take_in(found: takein.Found) -> str:
    """The site step's body for a take-in (PRESS-0218 § 4.5, INV-9): what was
    found, that Finish changes nothing on GitHub, and what stays behind."""
    left = [say("setup.takein.left.path", path=f"<code>{html.escape(path)}</code>")
            for path in found.left]
    left += [say(key) for key in ("setup.takein.never.drafts",
                                  "setup.takein.never.originals",
                                  "setup.takein.never.settings")]
    return (f"<p>{say('setup.takein')}</p>" + _counts(found)
            + f"<p>{say('setup.takein.finish')}</p>"
            + f"<p>{say('setup.takein.left')}</p><ul>"
            + "".join(f"<li>{row}</li>" for row in left) + "</ul>")


def _codes(rows: Iterable[str]) -> str:
    return "<ul>" + "".join(f"<li><code>{html.escape(row)}</code></li>" for row in rows) + "</ul>"


def _show_take_over(found: pressless_import.Found, entries: Iterable[str], folder: Path,
                    address: str, files: tuple[str, ...], shown: publisher.Pages) -> str:
    """The site step's body for a site built elsewhere (PRESS-0333 § 4.4, INV-3):
    what the first publish will change, then what a bring-in shows, and what the
    download could not read."""
    stale = any(entry.casefold() == publisher.CNAME.casefold() for entry in entries)
    rows = takeover.change_rows(files, address, shown, stale and not shown.domain)
    unread = pressless_import.read_folder_left(folder / pressless_import.IMPORT_FOLDER)
    body = (_show_bring_in(found, entries, intro="setup.takeover")
            + f"<p>{say('takeover.changes')}</p><ul>"
            + "".join(f"<li>{row}</li>" for row in rows) + "</ul>")
    if unread:
        body += f"<p>{say('setup.takeover.unread')}</p>" + _codes(path for path, _why in unread)
    return body + f"<p>{say('setup.takeover.limits')}</p>"


def _show_bring_in(found: pressless_import.Found, entries: Iterable[str],
                   intro: str = "setup.bringin") -> str:
    """The site step's body for a site Pressless did not make (PRESS-0210
    § 4.11, INV-15): what came, what Finish does, what the next publish changes
    on GitHub, and what stays there, each path that will not come across named."""
    stays = _without_roots(untouchable(entries), found.roots)
    stay_set = {settings.root_key(entry) for entry in stays}
    changes = [entry for entry in entries if settings.root_key(entry) not in stay_set]
    in_change = {settings.root_key(entry) for entry in changes}
    gone = [path for path, _why in found.left if path.split("/")[0].casefold() in in_change]
    kept = [path for path, _why in found.left if path.split("/")[0].casefold() not in in_change]
    links = [say("setup.bringin.link", page=html.escape(page), path=html.escape(path))
             for page, path in found.left_links if path.split("/")[0].casefold() in in_change]
    counts = [say(key, count=len(paths)) for key, paths in (
        ("setup.takein.pages", found.pages), ("setup.takein.photographs", found.photographs),
        ("setup.takein.files", found.files))]
    body = (f"<p>{say(intro)}</p><ul>"
            + "".join(f"<li>{row}</li>" for row in counts) + "</ul>"
            + f"<p>{say('setup.takein.finish')}</p>")
    if changes:
        body += f"<p>{say('setup.bringin.publish')}</p>" + _codes(changes)
    if gone:
        body += f"<p>{say('setup.bringin.gone')}</p>" + _codes(gone)
    if links:
        body += "<ul>" + "".join(f"<li>{row}</li>" for row in links) + "</ul>"
    if stays:
        body += f"<p>{say('setup.bringin.stays')}</p>" + _codes(stays)
    # A crawled site's leftovers are addresses on the web, not repository entries,
    # so only those under a listed entry are "among" the list above (PRESS-0333).
    among = [path for path in kept if path.split("/")[0].casefold() in stay_set]
    apart = [path for path in kept if path not in among]
    if among:
        body += f"<p>{say('setup.bringin.kept')}</p>" + _codes(among)
    if apart:
        body += f"<p>{say('setup.bringin.not_kept')}</p>" + _codes(apart)
    return body


def _show_site(folder: Path, answers: wizard.Answers, hint: wizard.Hint | None) -> str:
    try:
        offered = starter.offered(folder)
    except StoreError:
        offered = False       # setup's own check fails the page before this
    box = ""
    if offered:
        ticked = answers.get("start", "starter") == "starter"
        box = _starter_box(ticked, answers.get("look", ""))
    link = _site_link(answers.get("site_address", ""))
    # Netlify's save asks no host anything (PRESS-0503).
    finish = "setup.site.finish.netlify" if on_netlify(answers) else "setup.site.finish"
    return (f"<p>{say('setup.site', link=link)}</p>"
            + wizard.field("site_name", say("setup.field.site_name"), answers, hint)
            + wizard.field("site_description", say("setup.field.site_description"),
                           answers, hint)
            + box
            + f"<p>{say(finish)}</p>")
