"""The running press and how it ended, known to Pressless itself (PRESS-0235).

A press is anything run through `run`: Press to site in either editor, Your
site's Publish, the takeover's first publish, and Undo the last press. It still
runs inside the request that started it; this module only records it beside that
request, so any page opened during it can say it is running, and then how it
ended (docs/specs/PRESS-0235-press-status.md § 4). Its page script, SCRIPT,
also carries the box that says what a press would change, which every
press screen shows before it presses (PRESS-0345 § 4.4).
"""
from __future__ import annotations

import html
import json
import threading
from collections.abc import Callable
from dataclasses import dataclass

from pressless import usage
from pressless.face import Face, Reply, Request
from pressless.words import say

PUBLISH, UNDO = "publish", "undo"

# The route that answers what a press would change. publishing serves it, and
# cannot be imported here (it imports this module), so it reads it from here.
PLAN_ADDRESS = "/publish/plan"

# Every press-row line has one home, the words table's `script.press.` keys,
# which Python and the scripts both read (§ 4.3, PRESS-0242).
_RUNNING = {PUBLISH: "script.press.publishing", UNDO: "script.press.undoing"}
_DONE = {PUBLISH: "script.press.published", UNDO: "script.press.undone"}
_FAILED = {PUBLISH: "script.press.not_published", UNDO: "script.press.not_undone"}


@dataclass(frozen=True)
class Outcome:
    """How a press ended: the line's words, the failure's HTML or None, and
    whether it succeeded, which the usage report reads (PRESS-0262 § 4.4)."""
    said: str
    failure: str | None = None
    done: bool = False


def ended(kind: str, done: bool, failure: str | None = None) -> Outcome:
    """How a press of `kind` ended, in that kind's own words: succeeded where
    `done`, else failed with `failure`."""
    if done:
        return Outcome(say(_DONE[kind]), None, done=True)
    return Outcome(say(_FAILED[kind]), failure)


def quiet() -> Outcome:
    """A press that published nothing and failed at nothing, such as a takeover
    finding the switch already made: no words, so each page shows its own
    standing words (§ 4.2's nothing to say)."""
    return Outcome("", None, done=True)


# One record per process. _LOCK is held only to read or change it, never for a
# press, so `state` answers while one runs (§ 4.1).
_LOCK = threading.Lock()
_running: str | None = None
_outcome: Outcome | None = None


def start(kind: str) -> bool:
    """Mark a press of `kind` running. False where one already is."""
    global _running, _outcome
    with _LOCK:
        if _running is not None:
            return False
        _running, _outcome = kind, None
        return True


def end(outcome: Outcome) -> None:
    """The press has ended, with `outcome`."""
    global _running, _outcome
    with _LOCK:
        _running, _outcome = None, outcome


def forget() -> None:
    """An ended outcome stops being shown (§ 3 decision 6); each screen whose
    action ends it calls this. While a press runs there is none to forget:
    `start` cleared it."""
    global _outcome
    with _LOCK:
        _outcome = None


def state() -> dict:
    """§ 4.2's JSON."""
    with _LOCK:
        if _running is not None:
            return {"running": True, "kind": _running, "said": say(_RUNNING[_running]),
                    "failure": None}
        if _outcome is not None:
            return {"running": False, "kind": None, "said": _outcome.said,
                    "failure": _outcome.failure}
        return {"running": False, "kind": None, "said": "", "failure": None}


def run(kind: str, busy: Callable[[str], Reply],
        press: Callable[[Callable[[Outcome], None]], Reply]) -> Reply:
    """§ 4.4: refuse at once where a press runs, answering `busy(running words)`;
    otherwise run `press`, which reports its outcome through the callable it is
    handed. The record ends in a `finally`, so an unforeseen exception still ends
    it, with the failed words. Only a press that started ends it."""
    if not start(kind):
        return busy(state()["said"])
    told = [ended(kind, False)]
    try:
        return press(lambda outcome: told.append(outcome))
    finally:
        end(told[-1])
        usage.report("press", kind=kind, ended="done" if told[-1].done else "failed")


def register(face: Face) -> None:
    """Add GET /press and POST /press/forget. Neither takes editor.LOCK, so
    both answer during a press."""
    face.add_page("GET", "/press", _press)
    face.add_page("POST", "/press/forget", _forget)


def _press(request: Request) -> Reply:
    return Reply(json.dumps(state()).encode("utf-8"), "application/json")


def _forget(request: Request) -> Reply:
    forget()
    return Reply(b"", "text/plain; charset=utf-8", status=204)


def shown(standing: str) -> tuple[str, bool, str | None]:
    """A page's press-row line rendered now (§ 4.5): its words (the running
    words, the ended outcome's, else `standing`), whether a press runs, and the
    outcome's failure."""
    now = state()
    return now["said"] or standing, now["running"], now["failure"]


def holding() -> str | None:
    """An editor opened during a press (§ 4.5): a page holding the running words,
    which reloads itself when the press ends. None where no press runs."""
    now = state()
    if not now["running"]:
        return None
    return (f'<p class="nav"><a href="/">{say("face.your_site")}</a></p>'
            '<p id="publish-status" class="press-status" role="status" data-press="hold">'
            f"{html.escape(now['said'])}</p><script>{SCRIPT}</script>")


# Every page with a press row carries this, ahead of its own script. The first
# copy on a page makes the one asker; later copies find it. It asks GET /press
# every two seconds while a press runs, with Press to site and Undo disabled,
# then writes how it ended (§ 4.5). A holding page reloads instead. A page
# whose asks keep failing stops, says so and gives its buttons back (decision
# 5). It also defines presslessCheck and presslessPlan, the box saying what a
# press would change, which POST /publish/plan answers (PRESS-0345 § 4.3), and
# presslessFailed, a failure no press row shows (PRESS-0337 § 4.6).
SCRIPT = """
window.presslessPress = window.presslessPress || (() => {
  const line = document.getElementById("publish-status") ||
    document.getElementById("undo-status");
  const failure = document.getElementById("failure") ||
    document.getElementById("undo-result");
  const buttons = () =>
    document.querySelectorAll("button[data-editor=publish], button[data-undo]");
  let standing = () => "";
  let asking = false;
  const MISSED_ASKS = 5;   // ten seconds of no answer: Pressless has stopped
  const ask = async () => {
    if (asking || !line) return;
    asking = true;
    buttons().forEach((button) => { button.disabled = true; });
    let missed = 0;
    for (;;) {
      await new Promise((resolve) => setTimeout(resolve, 2000));
      let now;
      try { now = await (await fetch("/press")).json(); } catch (error) {
        missed += 1;
        if (missed < MISSED_ASKS) continue;
        line.textContent = say("script.press.unreachable");
        break;
      }
      missed = 0;
      // PRESS-0435: the frame's note shows how far the press has got.
      if (now.running) {
        line.textContent = now.said;
        if (window.presslessWorking) window.presslessWorking("script.working");
        continue;
      }
      document.getElementById("working-note")?.remove();
      if (line.dataset.press === "hold") { window.location.reload(); return; }
      line.textContent = now.said || standing();
      if (failure && now.failure) failure.innerHTML = now.failure;
      break;
    }
    asking = false;
    buttons().forEach((button) => { button.disabled = false; });
  };
  // PRESS-0235: a reply saying another press runs puts its words on the line
  // and asks until that press ends. True where the reply said so.
  const busy = (reply) => {
    if (!reply.busy) return false;
    if (line) line.textContent = reply.said;
    ask();
    return true;
  };
  // PRESS-0234: a press put something on the site, so View site can open it.
  const viewable = () => {
    const view = document.querySelector("button[data-view-site]");
    if (view && view.dataset.viewSite) view.disabled = false;
  };
  if (line && line.dataset.press) ask();
  return {ask, busy, viewable, asking: () => asking,
          standing: (given) => { standing = given; }};
})();
// PRESS-0345 § 4.3: ask what a press of `body` would change, and show it. True
// to go on; false where the box was turned down or the plan failed, whose words
// go in the failure box. A dropped connection throws, as a fetch does.
// `options` are presslessPlan's.
window.presslessCheck = window.presslessCheck || (async (body, options = {}) => {
  const plan = await (await fetch(PLAN_ADDRESS, {method: "POST", body: body})).json();
  if (plan.failure) {
    document.getElementById("failure").innerHTML = plan.failure;
    return false;
  }
  return window.presslessPlan(plan, options);
});
// PRESS-0337 § 4.6: the failure of an AI helper's ask that runs no press, so no
// press row shows it, in a message box made for it (face.message_box's shape).
// `failure` is the Face's own fragment, its words escaped (face.render_failure).
window.presslessFailed = window.presslessFailed || ((failure) => {
  const box = document.createElement("dialog");
  box.classList.add("message");
  const words = document.createElement("div");
  words.innerHTML = failure;
  const ok = document.createElement("button");
  ok.type = "button";
  ok.dataset.close = "";
  ok.textContent = say("script.message.ok");
  const row = document.createElement("p");
  row.append(ok);
  box.append(words, row);
  box.addEventListener("close", () => box.remove());
  document.body.append(box);
  box.showModal();
});
// PRESS-0345 § 4.4: what a press would change, in a box over the page. True
// for Publish now; false for Not yet, Escape or a box that cannot open.
// PRESS-0337 § 4.6: `plan.lines` are more sentences; `options` names the words
// of the title and the two buttons, and the request the box shows. PRESS-0366:
// `options.nothing`, a template, is shown in place of script.plan.nothing.
window.presslessPlan = window.presslessPlan || ((plan, options = {}) => new Promise((resolve) => {
  const make = (tag, text) => {
    const made = document.createElement(tag);
    if (text !== undefined) made.textContent = text;
    return made;
  };
  const box = make("dialog");
  box.classList.add("message", "plan");
  if (options.request) box.dataset.request = options.request;
  box.append(make("h2", say(options.title || "script.plan.title")));
  const pages = plan.pages || [], added = plan.added || 0, removed = plan.removed || 0;
  const lines = plan.lines || [];
  lines.forEach((line) => box.append(make("p", line)));
  if (pages.length) {
    box.append(make("p", say("script.plan.pages")));
    const list = make("ul");
    pages.forEach((title) => list.append(make("li", title)));
    box.append(list);
  }
  if (added) box.append(make("p", sayCount(added, "script.plan.added_one",
    "script.plan.added")));
  if (removed) box.append(make("p", sayCount(removed, "script.plan.removed_one",
    "script.plan.removed")));
  if (!pages.length && !added && !removed && !lines.length) {
    box.append(options.nothing ? options.nothing.content.cloneNode(true)
      : make("p", say("script.plan.nothing")));
  }
  if (plan.allowance) {   // PRESS-0354 § 4.5: a host's publish limit
    const allowance = make("p", plan.allowance);
    allowance.classList.add("allowance");
    if (plan.warn) allowance.classList.add("warning");
    box.append(allowance);
  }
  const go = make("button", say(options.go || "script.plan.go"));
  const wait = make("button", say(options.wait || "script.plan.wait"));
  go.type = wait.type = "button";
  const row = make("p");
  row.append(go, " ", wait);
  box.append(row);
  const done = (answer) => { box.close(); box.remove(); resolve(answer); };
  go.addEventListener("click", () => done(true));
  wait.addEventListener("click", () => done(false));
  box.addEventListener("cancel", (event) => { event.preventDefault(); done(false); });
  document.body.append(box);
  try {
    box.showModal();
  } catch (error) {   // a box that cannot open is Not yet, not a dropped press
    done(false);
    return;
  }
  go.focus();
}));
""".replace("PLAN_ADDRESS", json.dumps(PLAN_ADDRESS))
