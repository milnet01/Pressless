"""Wizards (PRESS-0220): the rare tasks of many steps, one step per screen.

The contract is docs/specs/PRESS-0212-setup-wizard.md § 4.1 and § 4.2. A
wizard is a list of steps served at one address. Each screen shows one step,
says which of how many, and offers Back and Next; Next runs the step's check
first. What was done is kept in a small progress file, so closing Pressless
halfway resumes at the step reached. That file never holds a key.

It lives in the Face (`docs/design.md` rule 1): a wizard is an order of things
happening, and only the Face knows that.
"""

from __future__ import annotations

import html
import json
import threading
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from pressless import safe_write, usage
from pressless.face import Face, Request, message_box
from pressless.words import say

Answers = dict[str, str]

FOLDER = "wizards"          # inside the open site's folder, one per site
VERSION = 1


@dataclass(frozen=True)
class Hint:
    """A refused answer, shown beside its field."""
    field: str            # "" when the step has no field it is about
    text: str


@dataclass(frozen=True)
class Stop:
    """A failure fragment, from Face.fail, shown above the step."""
    fragment: str


@dataclass(frozen=True)
class Done:
    """The wizard is finished: show this, and forget the progress."""
    fragment: str


@dataclass(frozen=True)
class Step:
    name: str                                    # stable; the progress file names it
    title: str                                   # a words key, looked up when shown
    # The answers this step's form posts. A name ending in "key" is a secret
    # (is_secret): never saved, never filled back in. Name a secret so, and
    # nothing else.
    fields: tuple[str, ...]
    show: Callable[[Answers, Hint | None], str]  # the step's body, fields filled from Answers
    # The last step's check finishes the wizard only by returning Done; any
    # other answers show that step again, and nothing is saved.
    check: Callable[[Answers], Answers | Hint | Stop | Done] | None = None
    # Whether the answers so far take this step; None takes it always. A step
    # not taken is passed over both ways and left out of the count, so one
    # wizard can hold two paths (PRESS-0354 § 4.7).
    when: Callable[[Answers], bool] | None = None


def is_secret(name: str) -> bool:
    """A field the progress file never holds and a page never fills in."""
    return name.endswith("key")


def field(name: str, label: str, answers: Answers, hint: Hint | None,
          kind: str = "text", help_html: str = "") -> str:
    """One labelled box, filled from `answers` unless it holds a key, outlined
    and with its hint in a message box when the hint is about it. `help_html`, fixed text and never
    an answer, adds a "?" button beside the box that opens it in a dialog."""
    e = html.escape
    value = "" if is_secret(name) else f' value="{e(answers.get(name, ""), quote=True)}"'
    # PRESS-0236: a refused box's hint opens over the page, and the box is
    # outlined, so nothing below it moves.
    refused = hint is not None and hint.field == name
    shown = message_box(f"{name}-hint", e(hint.text), focus=name) if refused else ""
    invalid = f' aria-invalid="true" aria-describedby="{name}-hint"' if refused else ""
    # Outside the label, which would otherwise hand the box's clicks to it.
    button, dialog = help_parts(name, label, help_html)
    return (f'<p><label>{e(label)} <input type="{kind}" name="{name}"{value}{invalid} '
            f'autocomplete="off"></label>{button}</p>{dialog}{shown}')


def help_parts(name: str, label: str, help_html: str) -> tuple[str, str]:
    """The "?" button beside `name`'s box and the dialog it opens; both
    empty where there is no `help_html`."""
    if not help_html:
        return "", ""
    e = html.escape
    button = (f' <button type="button" class="help" data-help="{name}-help" '
              f'aria-haspopup="dialog" '
              f'aria-label="{e(say("wizard.help", label=label), quote=True)}">'
              "?</button>")
    return button, _dialog(f"{name}-help", e(label), help_html)


def happening(name: str, explained_html: str) -> str:
    """PRESS-0340: a What's happening button, and the box it opens over the
    page, for the GitHub terms a step's own words leave out."""
    title = say("wizard.happening")
    return (f'<p><button type="button" data-help="{name}-happening" aria-haspopup="dialog">'
            f"{title}</button></p>" + _dialog(f"{name}-happening", title, explained_html))


def _dialog(ident: str, title_html: str, body_html: str) -> str:
    """A box the Face's script opens by its id and shuts with Close."""
    return (f'<dialog id="{ident}" aria-labelledby="{ident}-title">'
            f'<h2 id="{ident}-title">{title_html}</h2>{body_html}'
            f'<p><button type="button" data-close>{say("wizard.close")}</button></p>'
            "</dialog>")


class Wizard:
    def __init__(self, name: str, steps: Sequence[Step], folder: Path, address: str) -> None:
        self._name = name
        self._steps = tuple(steps)
        self._folder = Path(folder)
        self._address = address
        self._lock = threading.Lock()

    @property
    def progress(self) -> Path:
        return self._folder / FOLDER / f"{self._name}.json"

    def page(self, face: Face, request: Request) -> str:
        with self._lock:
            index, answers = self._read()
            if request.method != "POST":
                return self._show(index, answers)
            posted = request.form(blanks=True)

            def one(name: str) -> str:
                return (posted.get(name) or [""])[0]

            step = self._steps[index]
            if one("step") != step.name:          # a stale tab, or a forged post
                return self._show(index, answers)
            if one("go") == "back":
                before = self._taken(answers, below=index)
                if not before:
                    return self._show(index, answers)
                return self._move(face, before[-1], index, answers)
            merged = {**answers, **{name: one(name).strip() for name in step.fields}}
            result = step.check(merged) if step.check is not None else merged
            if isinstance(result, Hint):
                return self._show(index, merged, hint=result)
            if isinstance(result, Stop):
                return self._show(index, merged, above=result.fragment)
            if isinstance(result, Done):
                usage.report("wizard_done", wizard=self._name)
                self._forget(face)
                return result.fragment
            after = [taken for taken in self._taken(result) if taken > index]
            if not after:
                return self._show(index, result)
            return self._move(face, after[0], index, result)

    def _taken(self, answers: Answers, *, below: int | None = None) -> list[int]:
        """The steps `answers` take, by index, those before `below` alone."""
        return [index for index, step in enumerate(self._steps)
                if (below is None or index < below)
                and (step.when is None or step.when(answers))]

    def _move(self, face: Face, index: int, stay: int, answers: Answers) -> str:
        """Record `index` as the step reached and show it; on a write failure,
        stay on `stay` with the failure above it."""
        kept = {name: value for name, value in answers.items() if not is_secret(name)}
        record = {"version": VERSION, "step": self._steps[index].name, "answers": kept}
        try:
            self.progress.parent.mkdir(parents=True, exist_ok=True)
            safe_write.write_whole(self.progress, json.dumps(record, indent=1) + "\n",
                                   prefix=".wizard-")
        except OSError as exc:
            return self._show(stay, answers, above=face.fail(exc, publishing=False))
        return self._show(index, answers)

    def _forget(self, face: Face) -> None:
        try:
            self.progress.unlink(missing_ok=True)
        except OSError as exc:
            face.fail(exc, publishing=False)    # logged, not shown (§ 4.2)

    def _read(self) -> tuple[int, Answers]:
        try:
            # A scanner holding the file just written refuses a read of it
            # for a moment on Windows; that is no missing progress (PRESS-0351).
            record = json.loads(safe_write.patiently(
                lambda: self.progress.read_text(encoding="utf-8")))
            names = [step.name for step in self._steps]
            answers = record["answers"]
            if (record.get("version") != VERSION or record.get("step") not in names
                    or not isinstance(answers, dict)
                    or not all(isinstance(k, str) and isinstance(v, str)
                               for k, v in answers.items())):
                raise ValueError("not a progress file")
            return names.index(record["step"]), answers
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return 0, {}

    def _show(self, index: int, answers: Answers, *, hint: Hint | None = None,
              above: str = "") -> str:
        e = html.escape
        step = self._steps[index]
        usage.report("wizard_step", wizard=self._name, step=step.name)
        loose = (message_box("step-hint", e(hint.text))
                 if hint is not None and hint.field not in step.fields else "")
        taken = self._taken(answers)
        number = sum(1 for one in taken if one <= index)
        back = (f'<button type="submit" name="go" value="back">{say("wizard.back")}</button>'
                if self._taken(answers, below=index) else "")
        return (
            f"<h1>{e(say(step.title))}</h1>"
            f'<p class="wizard-step">'
            f'{say("wizard.step", number=str(number), total=str(len(taken)))}</p>'
            + above + loose
            + f'<form method="post" action="{e(self._address, quote=True)}">'
            f'<input type="hidden" name="step" value="{e(step.name, quote=True)}">'
            + step.show(answers, hint)
            # Next comes first, so pressing Enter in a box means Next.
            + f'<p><button type="submit" name="go" value="next">{say("wizard.next")}</button> '
            + back + "</p></form>"
        )
