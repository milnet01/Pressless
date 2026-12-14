"""A wizard puts the site on its own domain name (PRESS-0222).

GitHub says to add the domain before the records at the seller, so another GitHub
account cannot claim it. So the person sees the records and what will change, Next
sets the domain on GitHub, and the last steps check the records and turn on the
secure address. Leaving part way is harmless: the wizard resumes from Settings.
"""
from __future__ import annotations

import dataclasses
import html
import secrets
import unicodedata
from collections.abc import Callable
from pathlib import Path

from pressless import (
    _public_suffixes,
    netlify,
    publisher,
    publishing,
    settings,
    takeover,
    wizard,
)
from pressless.face import Face, Request, render_notices
from pressless.words import say
from pressless_import import fetch

ADDRESS = "/domain"
_APEX_ADDRESSES = ("185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153")
_IPV6_ADDRESSES = ("2606:50c0:8000::153", "2606:50c0:8001::153", "2606:50c0:8002::153",
                   "2606:50c0:8003::153")
_GITHUB = frozenset({*_APEX_ADDRESSES, *_IPV6_ADDRESSES})
_LABEL_LONGEST = 63
_NAME_LONGEST = 253
_CERTIFICATE_READY = "approved"
_CERTIFICATE_FAILED = frozenset({"errored", "bad_authz", "dns_changed", "authorization_revoked"})
_OWN_NAMES = ("github.io", "github.com", "netlify.app")   # hosts', never a person's own
# PRESS-0354 § 4.9: Netlify's load balancer, and the record proving a subdomain.
NETLIFY_APEX = "75.2.60.5"
NETLIFY_CHALLENGE = "netlify-challenge"
# The full stops other alphabets type, which today's rules (UTS #46) read as ".".
_OTHER_DOTS = ("\u3002", "\uff0e", "\uff61")


def clean(typed: str) -> str | None:
    """The domain in what was typed, however it was pasted, or None. A name in another
    alphabet becomes the form GitHub and the seller's records use. One that Python's
    older IDNA rules would turn into a different name, such as `faß` into `fass`, or
    cannot read, is refused rather than changed: `checkable` tells the two apart."""
    name = _ascii(_typed(typed))
    if name is None:
        return None
    labels = name.split(".")
    if (len(labels) < 2 or len(name) > _NAME_LONGEST
            or not all(_good_label(label) for label in labels)
            or labels[-1].isdigit()   # an IP address, which bought_name() would accept
            or any(name == own or name.endswith(f".{own}") for own in _OWN_NAMES)
            or bought_name(name) is None):
        return None
    return name


def checkable(typed: str) -> bool:
    """Whether Python's IDNA rules, which predate today's, can read the name. One
    they cannot, such as `faß.de`, can still be typed in its `xn--` form."""
    name = _typed(typed)
    return name.isascii() or _ascii(name) is not None


def _typed(typed: str) -> str:
    name = typed.strip().lower()
    for dot in _OTHER_DOTS:
        name = name.replace(dot, ".")
    name = name.removeprefix("https://").removeprefix("http://")
    return unicodedata.normalize("NFC", name.split("/", 1)[0].rstrip("."))


def _ascii(name: str) -> str | None:
    """`name` in the form GitHub uses, or None where the IDNA 2003 codec would
    change it or cannot read it."""
    try:
        if not all(label.isascii() or label.encode("idna").decode("idna") == label
                   for label in name.split(".")):
            return None
        return name.encode("idna").decode("ascii")
    except UnicodeError:
        return None


def bought_name(name: str) -> str | None:
    """PRESS-0342: the name someone bought that `name` is, or is a part of, by the
    public suffix list: its ending plus one label. None where `name` is an ending
    itself, such as co.za. The longest rule matching wins, and where none does, the
    last label alone is the ending, as the list's own algorithm says."""
    labels = name.split(".")
    ending = 1
    for start in range(len(labels)):
        tail = labels[start:]
        if "!" + ".".join(tail) in _public_suffixes.RULES:
            ending = len(tail) - 1
            break
        if (".".join(tail) in _public_suffixes.RULES
                or (len(tail) > 1 and ".".join(["*", *tail[1:]]) in _public_suffixes.RULES)):
            ending = len(tail)
            break
    return ".".join(labels[-ending - 1:]) if ending < len(labels) else None


def _good_label(label: str) -> bool:
    return (0 < len(label) <= _LABEL_LONGEST and not label.startswith("-")
            and not label.endswith("-")
            and all(c.isascii() and (c.isalnum() or c == "-") for c in label))


def _record_row(kind: str, name: str, value: str) -> str:
    e = html.escape
    return (f"<tr><td>{kind}</td><td><code>{e(name)}</code></td>"
            f"<td><code>{e(value)}</code></td></tr>")


def _table(rows: list[str]) -> str:
    return (f"<table><thead><tr><th>{say('domain.records.type')}</th>"
            f"<th>{say('domain.records.name')}</th><th>{say('domain.records.value')}</th></tr>"
            f"</thead><tbody>{''.join(rows)}</tbody></table>")


def _apex_rows() -> list[str]:
    return [_record_row("A", "@", address) for address in _APEX_ADDRESSES]


def _part(domain: str) -> tuple[str, str]:
    """The bought name, and the part of it `domain` names ("" for the whole)."""
    whole = bought_name(domain) or domain
    return whole, domain.removesuffix(whole).removesuffix(".")


def records(domain: str, repository: str, *, netlify_name: str | None = None,
            challenge: str = "") -> str:
    """The records to copy to the seller, the host's own values: the address records
    for a whole bought name, one CNAME for a part of one, and both for www, so the
    bought name leads to the site too (PRESS-0342). On Netlify, `netlify_name` is
    the site's name there, and a part also carries `challenge` in a TXT record
    (PRESS-0354 § 4.9)."""
    e = html.escape
    whole, part = _part(domain)
    if netlify_name is None:
        host = f"{repository.split('/', 1)[0].lower()}.github.io"
        apex = _apex_rows()
        own: list[str] = []
    else:
        host = f"{netlify_name}.netlify.app"
        apex = [_record_row("A", "@", NETLIFY_APEX)]
        own = [_record_row("TXT", NETLIFY_CHALLENGE, challenge)]
    if part == "www":
        return (f"<p>{say('domain.records.www', domain=e(domain), bought=e(whole))}</p>"
                + _table([_record_row("CNAME", "www", host), *apex, *own]))
    # The line before the table says "this one" or "these" as its rows number (PRESS-0503).
    if not part:
        key = "domain.records.whole" if len(apex) > 1 else "domain.records.whole.one"
        return f"<p>{say(key, domain=e(domain))}</p>" + _table(apex)
    rows = [_record_row("CNAME", part, host), *own]
    key = "domain.records.part.many" if len(rows) > 1 else "domain.records.part"
    return (f"<p>{say(key, domain=e(domain), bought=e(whole), part=e(part))}</p>"
            + _table(rows))


def _addresses(name: str, resolve: fetch.Resolve) -> set[str]:
    try:
        return set(resolve(name, 443))
    except (OSError, UnicodeError):
        return set()


def _where_it_leads(domain: str, resolve: fetch.Resolve, netlify_name: str | None = None) -> str:
    """Where the name leads from this computer, as a words key. On Netlify a
    whole name leads there where its only address is Netlify's, and a part
    where it has the addresses its `.netlify.app` name has (§ 4.9)."""
    found = _addresses(domain, resolve)
    if not found:
        return "domain.state.not_yet"
    if netlify_name is None:
        return "domain.state.ready" if found <= _GITHUB else "domain.state.elsewhere"
    expected = ({NETLIFY_APEX} if not _part(domain)[1]
                else _addresses(f"{netlify_name}.netlify.app", resolve))
    return "domain.state.ready" if expected and found == expected else "domain.state.elsewhere"


# PRESS-0354 § 4.2: the words a Netlify site reads in place of GitHub's.
_ON_NETLIFY = {
    "domain.change": "domain.change.netlify",
    "domain.change.file": "domain.change.file.netlify",
    "domain.change.gap": "domain.change.gap.netlify",
    "domain.change.verify": "domain.change.verify.netlify",
    "domain.set": "domain.set.netlify",
    "domain.state.ready": "domain.state.ready.netlify",
    "domain.state.elsewhere": "domain.state.elsewhere.netlify",
    "domain.leave": "domain.leave.netlify",
    "domain.secure": "domain.secure.netlify",
    "domain.done.remove": "domain.done.remove.netlify",
}


def _words(host: str, key: str, **slots: str) -> str:
    """`key`'s words, or its Netlify variant's on a Netlify site."""
    return say(_ON_NETLIFY.get(key, key) if host == "netlify" else key, **slots)


def _steps(face: Face, folder: Path, transport: publisher.Transport | None,
           resolve: fetch.Resolve) -> tuple[wizard.Step, ...]:
    def settings_and_key() -> tuple[settings.Settings, str]:
        return publishing.settings_and_key(folder, lambda step: step())

    def stopped(exc: Exception) -> wizard.Stop:
        return wizard.Stop(publishing.press_failure(face, exc))

    def repository() -> str:
        return settings.load(folder).repository

    def host() -> str:
        return settings.load(folder).host

    def shown_records(answers: wizard.Answers) -> str:
        domain = answers.get("domain", "")
        if host() == "netlify":
            return records(domain, "", netlify_name=answers.get("netlify_name", ""),
                           challenge=answers.get("challenge", ""))
        return records(domain, repository())

    def show_name(answers: wizard.Answers, hint: wizard.Hint | None) -> str:
        return (f"<p>{say('domain.intro')}</p>"
                + wizard.field("domain", say("domain.field"), answers, hint))

    def check_name(answers: wizard.Answers):
        typed = answers.get("domain", "")
        domain = clean(typed)
        if domain is None:
            return wizard.Hint("domain", say("domain.hint.name" if checkable(typed)
                                             else "domain.hint.alphabet"))
        if takeover.owed(folder):
            return wizard.Hint("", say("domain.hint.takeover"))
        try:
            saved, key = settings_and_key()
            if saved.host == "netlify":
                # PRESS-0354 § 4.9: the records name the site's Netlify name,
                # and a part proves itself with a value made here, once.
                return {**answers, "domain": domain,
                        "netlify_name": netlify.site(saved, key, transport)["name"],
                        "challenge": answers.get("challenge") or secrets.token_hex(16)}
            shown = publisher.pages(saved.repository, key, transport)
        except Exception as exc:  # noqa: BLE001 -- every failure is shown on the page
            return stopped(exc)
        if not shown.on or not shown.serves_root:
            return wizard.Hint("", say("domain.hint.not_serving"))
        return {**answers, "domain": domain}

    def show_change(answers: wizard.Answers, _hint: wizard.Hint | None) -> str:
        e = html.escape
        domain = answers.get("domain", "")
        on = host()
        rows = "".join(f"<li>{_words(on, key, domain=e(domain))}</li>" for key in (
            "domain.change.address", "domain.change.file", "domain.change.gap"))
        # Netlify's verify line names "the records below", so it comes before them.
        return (f"<p>{_words(on, 'domain.change')}</p><ul>{rows}</ul>"
                + f"<p>{_words(on, 'domain.change.verify')}</p>"
                + f"<p>{say('domain.change.ready')}</p>" + shown_records(answers)
                + f"<p>{say('domain.change.next')}</p>")

    def check_change(answers: wizard.Answers):
        domain = answers.get("domain", "")
        try:
            saved, key = settings_and_key()
            if saved.host == "netlify":
                # § 4.9: Netlify keeps the name; no CNAME file is written.
                part = _part(domain)[1]
                netlify.change_site(saved, key, {"custom_domain": domain, **(
                    {"txt_record_value": answers.get("challenge", "")} if part else {})},
                    transport)
                settings.save(folder, dataclasses.replace(
                    saved, site_address=f"https://{domain}/"))
                return answers
            publisher.set_domain(saved.repository, key, domain, transport)
            # A branch build keeps its CNAME file only while a publish leaves
            # it alone, so the domain joins the untouchable files.
            settings.save(folder, dataclasses.replace(
                saved, site_address=f"https://{domain}/",
                untouchable=publisher.kept_on_a_branch(saved.untouchable, domain)))
        except Exception as exc:  # noqa: BLE001 -- every failure is shown on the page
            return stopped(exc)
        return answers

    def show_records(answers: wizard.Answers, _hint: wizard.Hint | None) -> str:
        domain = answers.get("domain", "")
        on = host()
        leads = _where_it_leads(domain, resolve, answers.get("netlify_name") if on == "netlify"
                                else None)
        return (f"<p>{_words(on, 'domain.set', domain=html.escape(domain))}</p>"
                + shown_records(answers)
                + f'<p id="domain-state">{_words(on, leads)}</p>'
                + f"<p>{_words(on, 'domain.leave')}</p>")

    def show_secure(answers: wizard.Answers, _hint: wizard.Hint | None) -> str:
        domain = html.escape(answers.get("domain", ""))
        return f"<p>{_words(host(), 'domain.secure', domain=domain)}</p>"

    def check_secure(answers: wizard.Answers):
        domain = answers.get("domain", "")
        try:
            saved, key = settings_and_key()
            if saved.host == "netlify":
                return _secure_on_netlify(saved, key, domain, transport)
            shown = publisher.pages(saved.repository, key, transport)
            if not shown.https_enforced:
                if shown.certificate in _CERTIFICATE_FAILED:
                    return wizard.Hint("", say("domain.hint.certificate_failed"))
                if shown.certificate != _CERTIFICATE_READY:
                    return wizard.Hint("", say("domain.hint.certificate_wait"))
                publisher.enforce_https(saved.repository, key, domain, transport)
        except Exception as exc:  # noqa: BLE001 -- every failure is shown on the page
            return stopped(exc)
        return wizard.Done(_finished(domain))

    return (
        wizard.Step("name", "domain.step.name", ("domain",), show_name, check_name),
        wizard.Step("change", "domain.step.change", (), show_change, check_change),
        wizard.Step("records", "domain.step.records", (), show_records),
        wizard.Step("secure", "domain.step.secure", (), show_secure, check_secure),
    )


def _secure_on_netlify(saved: settings.Settings, key: str, domain: str,
                       transport: publisher.Transport | None):
    """§ 4.9: HTTPS is Netlify's. Once https://<domain>/ answers, Netlify is
    told to send every visitor there."""
    try:
        (transport or publisher._Urllib()).request("GET", f"https://{domain}/", None, {})
    except OSError:
        return wizard.Hint("", say("domain.hint.certificate_wait.netlify"))
    netlify.change_site(saved, key, {"force_ssl": True}, transport)
    return wizard.Done(_finished(domain, saved.host))


def _finished(domain: str, host: str = "github") -> str:
    e = html.escape
    address = e(f"https://{domain}/", quote=True)
    link = f'<a href="{address}">{e(domain)}</a>'
    return (f"<h1>{say('domain.done.heading')}</h1><p>{say('domain.done', link=link)}</p>"
            f"<p>{say('domain.done.publish')}</p><p>{_words(host, 'domain.done.remove')}</p>"
            f'<p class="nav"><a href="/">{say("face.your_site")}</a></p>')


def register(face: Face, folder: Path, *, transport: publisher.Transport | None = None,
             resolve: Callable[[str, int], list[str]] | None = None) -> None:
    flow = wizard.Wizard("domain",
                         _steps(face, Path(folder), transport, resolve or fetch.addresses),
                         Path(folder), ADDRESS)

    def page(request: Request) -> str:
        with face.capture() as notices:
            try:
                settings.load(folder)
            except (settings.NotSetUp, settings.SettingsError) as exc:
                return render_notices(notices) + face.fail(exc, publishing=False)
            body = flow.page(face, request)
        return render_notices(notices) + body

    face.add_page("GET", ADDRESS, page)
    face.add_page("POST", ADDRESS, page)
