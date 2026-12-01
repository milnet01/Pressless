"""The words table (PRESS-0242, docs/specs/PRESS-0242-screen-words.md)."""

from __future__ import annotations

import ast
import functools
import html
import json
import re
import shutil
import subprocess
import threading
from datetime import datetime
from pathlib import Path

import _marked_language
import pytest
from _face_session import Browser
from test_setup import _saved

from pressless import (
    _flag_data,
    about,
    builder,
    cheatsheet,
    dashboard,
    editor,
    face,
    face_scripts,
    files_screen,
    github_setup,
    google_setup,
    insights,
    look_screen,
    marks,
    page_editor,
    pressing,
    publishing,
    report,
    restarting,
    setup,
    starter,
    store,
    templates,
    undo,
    updating,
    wizard,
    words,
)
from pressless.notices import notify

SOURCE = Path(words.__file__).parent

# A run of two words, or one capitalised word, is English (spec INV-3).
ENGLISH_RUN = re.compile(r"[A-Za-z’']+\s+[A-Za-z’']+|\b[A-Z][a-z]{2,}\b")
KEY = re.compile(r"[a-z_]+(?:\.[A-Za-z0-9_-]+)+")
QUOTED_KEY = re.compile(r"""["']([a-z_]+(?:\.[A-Za-z0-9_-]+)+)["']""")


@pytest.fixture
def entry(monkeypatch):
    """Adds entries to ENGLISH for one test."""
    def add(key: str, text: str) -> None:
        monkeypatch.setitem(words.ENGLISH, key, text)
    return add


def test_say_fills_gaps_and_keeps_a_doubled_brace(entry) -> None:
    entry("test.hello", "Hello {name}, {{not a gap}}.")
    assert words.say("test.hello", name="you") == "Hello you, {not a gap}."


def test_a_missing_key_or_gap_raises(entry) -> None:
    """§ 6. Breaks when say() answers an unknown key or an unfilled gap with
    something a page would show."""
    entry("test.hello", "Hello {name}.")
    with pytest.raises(KeyError):
        words.say("test.no-such-key")
    with pytest.raises(KeyError):
        words.say("test.hello")


def test_say_count_chooses_one_for_one_and_many_otherwise(entry) -> None:
    """§ 4.1 (PRESS-0413). Breaks when the choice tests anything but exactly
    one, drops the other gaps, or overrides a `count` the caller wrote."""
    entry("test.files.one", "1 file in {where}")
    entry("test.files.many", "{count} files in {where}")
    assert words.say_count(1, "test.files.one", "test.files.many", where="a") == "1 file in a"
    assert words.say_count(0, "test.files.one", "test.files.many", where="a") == "0 files in a"
    assert words.say_count(2, "test.files.one", "test.files.many", where="a") == "2 files in a"
    assert words.say_count(1234, "test.files.one", "test.files.many", where="a",
                           count="1,234") == "1,234 files in a"


def test_a_table_in_use_comes_first_and_falls_back_to_english(entry) -> None:
    """§ 4.1. Breaks when use() hides English for keys its table lacks, or
    outlives its block."""
    entry("test.one", "One")
    entry("test.two", "Two")
    with words.use({"test.one": "Un"}):
        assert words.say("test.one") == "Un"
        assert words.say("test.two") == "Two"
    assert words.say("test.one") == "One"


def test_the_table_in_use_reaches_every_thread(entry) -> None:
    """§ 4.1: process-wide, so pages built on the server's threads follow it.
    Breaks when use() is made thread-local."""
    entry("test.one", "One")
    seen: list[str] = []
    with words.use({"test.one": "Un"}):
        reader = threading.Thread(target=lambda: seen.append(words.say("test.one")))
        reader.start()
        reader.join()
    assert seen == ["Un"]


def test_a_request_keeps_its_language_while_another_thread_chooses(
        entry, tmp_path, monkeypatch) -> None:
    """PRESS-0469: two requests on two threads, a language chosen between
    them, each speaking the language it started in. Breaks when held()
    keeps nothing, so `say` reads the language chosen since."""
    entry("test.one", "One")
    monkeypatch.setattr(words, "FOLDER", tmp_path)
    for code, said in (("fr", "Un"), ("de", "Eins")):
        (tmp_path / f"{code}.json").write_text(json.dumps(
            {"name": code, "words": {"test.one": [words.made_from("One"), said]}}),
            encoding="utf-8")
    words.choose("fr")
    holding, chosen = threading.Event(), threading.Event()
    seen: dict[str, tuple[str, str]] = {}

    def request(name: str, wait: bool) -> None:
        with words.held():
            if wait:
                holding.set()
                chosen.wait(5)
            seen[name] = (words.in_use(), words.say("test.one"))

    first = threading.Thread(target=request, args=("first", True))
    first.start()
    holding.wait(5)
    words.choose("de")
    second = threading.Thread(target=request, args=("second", False))
    second.start()
    second.join()
    chosen.set()
    first.join()
    assert seen == {"first": ("fr", "Un"), "second": ("de", "Eins")}
    assert words.say("test.one") == "Eins", "no request: the language chosen"


def test_work_a_request_hands_on_keeps_its_language(entry) -> None:
    """PRESS-0469: carried() work speaks its request's language on any
    thread; a thread no request started speaks the one chosen. Breaks when
    carried() hands the language over unheld."""
    entry("test.one", "One")
    seen: list[str] = []

    def run(target) -> None:
        thread = threading.Thread(target=target)
        thread.start()
        thread.join()

    with words.use({"test.one": "Un"}), words.held(), words.use({}):
        run(words.carried(lambda: seen.append(words.say("test.one"))))
        run(lambda: seen.append(words.say("test.one")))
    assert seen == ["Un", "One"]


def test_scripts_get_every_script_entry_and_nothing_else(entry) -> None:
    """§ 4.3. Breaks when a script entry is left out, a server-only entry is
    sent, or the JSON can close the <script> it sits in."""
    entry("script.test.saved", "Saved </script> {count}")
    entry("test.server", "Server only")
    sent = words.for_scripts()
    assert "</" not in sent
    shipped = json.loads(sent)
    assert shipped["script.test.saved"] == "Saved </script> {count}"
    assert "test.server" not in shipped
    assert all(key.startswith("script.") for key in shipped)
    with words.use({"script.test.saved": "Enregistré"}):
        assert json.loads(words.for_scripts())["script.test.saved"] == "Enregistré"


def test_script_words_cannot_open_a_comment_that_hides_the_close(entry) -> None:
    """§ 4.1: safe inside <script>. In a script block, `<!--` then `<script`
    makes the parser skip the block's own `</script>`, and the rest of the
    page is swallowed. Breaks when only `</` is escaped."""
    entry("script.test.comment", "<!--<script> words")
    sent = words.for_scripts()
    assert "<" not in sent, sent
    assert json.loads(sent)["script.test.comment"] == "<!--<script> words"


def test_the_two_families_come_from_their_sources() -> None:
    """§ 4.1. Breaks when a country or a cheat-sheet row has no entry."""
    for code, name in _flag_data.NAMES.items():
        assert words.say(f"country.{code}") == name
    for row in marks.MARKS:
        assert words.say(f"mark.{row.name}") == row.explains
        assert words.say(f"mark.{row.name}.example") == row.example


# ------------------------------------------------------------- the source ---


def _parsed(path: Path) -> ast.Module:
    """`path`'s tree, parsed once per text: several tests walk every module,
    and none changes a tree."""
    return _tree(path.read_text(encoding="utf-8"))


@functools.cache
def _tree(source: str) -> ast.Module:
    return ast.parse(source)


def _docstrings(tree: ast.Module) -> set[int]:
    found = set()
    for node in ast.walk(tree):
        if (isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and node.body and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)):
            found.add(id(node.body[0].value))
    return found


def _strings(tree: ast.Module, skip: set[int]) -> list[ast.Constant]:
    return [node for node in ast.walk(tree) if isinstance(node, ast.Constant)
            and isinstance(node.value, str) and id(node) not in skip]


# ------------------------------------------------------------------ INV-4 ---


@functools.cache
def _asked() -> dict[str, str]:
    """Every literal key the source names, outside words.py and
    english_words.py, with where: a
    string that is a key, or a quoted key inside a script. Worked out once;
    callers only read it."""
    prefixes = {key.split(".", 1)[0] for key in words.ENGLISH}
    asked: dict[str, str] = {}
    # pressless_import words its Report too (PRESS-0210 § 4.12).
    for path in sorted((*SOURCE.glob("*.py"), *SOURCE.parent.glob("pressless_import/*.py"))):
        if path.name in ("words.py", "english_words.py"):   # the table names every key itself
            continue
        if path.name == "_public_suffixes.py":     # domain names, such as date.hokkaido.jp
            continue
        tree = _parsed(path)
        for node in _strings(tree, _docstrings(tree)):
            found = [node.value] if KEY.fullmatch(node.value) else QUOTED_KEY.findall(node.value)
            for key in found:
                # usage.json and Import's report.txt are files' names, not keys
                # (PRESS-0262, PRESS-0125).
                if key.split(".", 1)[0] in prefixes and not key.endswith((".json", ".txt")):
                    asked.setdefault(key, f"{path.name}:{node.lineno}")
    return asked


def _repeated_keys(source: str) -> list[str]:
    """Each key written twice in one dict literal of `source`, where the
    later silently replaces the earlier."""
    repeated = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Dict):
            seen: set[str] = set()
            for key in node.keys:
                if isinstance(key, ast.Constant):
                    if key.value in seen:
                        repeated.append(key.value)
                    seen.add(key.value)
    return repeated


def test_no_key_is_written_twice() -> None:
    """§ 4.1. A screen's keys sit in several places in the table, so a key
    added in one place can replace another's English unseen. The planted
    source shows the check can fail."""
    assert _repeated_keys('t = {"a.b": "x", "c": "y", "a.b": "z"}') == ["a.b"]
    assert _repeated_keys((SOURCE / "english_words.py").read_text(encoding="utf-8")) == []


def test_every_key_is_in_the_table() -> None:
    """INV-4. Breaks when a key is misspelled."""
    missing = {key: where for key, where in _asked().items() if key not in words.ENGLISH}
    assert not missing, missing


def test_no_entry_shows_a_ticket_id() -> None:
    """PRESS-0301. Breaks when words he reads name an internal roadmap id,
    which means nothing to him."""
    shown = {key: text for key, text in words.ENGLISH.items()
             if re.search(r"\b[A-Z]+-\d{4}\b", text)}
    assert not shown, shown


def test_every_entry_is_used() -> None:
    """INV-4. Breaks when a moved string leaves its old entry behind. The two
    families are asked for by prefix (country., mark.), so they count whole."""
    asked = _asked()
    # date. is asked for by words' own date functions (PRESS-0241 § 4.2).
    unused = [key for key in words.ENGLISH
              if key not in asked and not key.startswith(("country.", "mark.", "date."))]
    assert not unused, unused


# ------------------------------------------------------------------ INV-3 ---

_HTTP_HEADERS = "an HTTP header's name"
_ISSUE = "the issue form, read by whoever helps (decision 4)"
_FIELDS = "a field name in the entry file's format"
_MESSAGE = "part of an exception message (decision 4)"
_LAUNCHER = "the desktop launcher's own keys, or a file name"
_CSS = "CSS"

# Literals that are not words on a screen, named by the constant they are
# assigned to where they have one, else by their text, with why.
NOT_SCREEN_WORDS: dict[str, dict[str, str]] = {
    "assistant.py": {"Bearer": "the HTTP Authorization header's scheme",
                     "claude mcp add --scope user pressless --":
                         "a command line Claude Code reads, never translated",
                     **dict.fromkeys(("_CLAUDE_FOLDER", "_WINDOWS_SETTINGS", "_MAC_SETTINGS"),
                                     "a folder's name on disk")},
    "backups.py": {"DEFAULT_FOLDER": "a folder's name on disk"},
    # PRESS-0337 § 4.4: the bridge's JSON-RPC errors are read by the AI app.
    "bridge.py": {
        **dict.fromkeys(("not JSON", "not a JSON-RPC 2.0 message", "params is not an object",
                         "arguments is not an object", "no tool", "no method",
                         "internal error"),
                        "a JSON-RPC error message, read by the AI app"),
        "Unsupported protocol version": "MCP's own message for its error -32022",
        "Bearer": "the HTTP Authorization header's scheme",
        **dict.fromkeys(("Host", "Authorization", "Content-Type"), _HTTP_HEADERS),
    },
    "dashboard.py": {
        "_CHANNELS": "Google's channel names, matched against its answer",
        "where": "a value Google sends",
        "Search": "the end of Google's channel names, matched against its answer",
        "card wide": "CSS class names", "ranked pages": "CSS class names",
    },
    "editor.py": {
        "REPLACES": _FIELDS, "UNDONE": _FIELDS,
        "Escape": "a key's name, as the browser reports it",
    },
    "netlify_signin.py": {
        "Pressless": "the app's name",
        "Netlify": "the host's name, where Netlify gives no person's name",
        **dict.fromkeys(("Content-Type", "Content-Length", "Cache-Control",
                         "Referrer-Policy"), _HTTP_HEADERS),
    },
    "face.py": {
        "FILES_POLICY": "a Content-Security-Policy value",
        "_FRAMES_POLICY": "a Content-Security-Policy value",
        "_ANCESTORS_POLICY": "a Content-Security-Policy value",
        "cookie": "a cookie's attributes",
        "Page": "a type annotation",
        "_ICON": "the app's name, in its icon",
        "Pressless": "the app's name", "Press less": "the app's name, in the bar",
        "Escape": "a key's name, as the browser reports it",
        "a stop step": "a log line", "a step after a link was spent": "a log line",
        **dict.fromkeys(("Content-Type", "Content-Length", "Cache-Control",
                         "Content-Security-Policy", "X-Content-Type-Options", "Set-Cookie",
                         "Content-Disposition", "If-None-Match",
                         "Location", "Host", "Origin", "Cookie", "Authorization",
                         "origin", "location",
                         "length", "left", "jar"), _HTTP_HEADERS),
    },
    "editor_scripts.py": {
        "Enter": "a key's name, as the browser reports it",
        "Backspace": "a key's name, as the browser reports it",
    },
    "face_style.py": {"STYLE": _CSS, "SHAPES": _CSS},
    "face_scripts.py": {
        "SAY": "the script's own error for a missing key, read by whoever helps",
        "Escape": "a key's name, as the browser reports it",
    },
    "page_editor.py": {
        "Enter": "a key's name, as the browser reports it",
        "Backspace": "a key's name, as the browser reports it",
        "Escape": "a key's name, as the browser reports it",
        "picture enlarge": "the section kinds a panel control serves",
        "button download top countdown": "the section kinds a panel control serves",
    },
    "publishing.py": {"MESSAGE": "a git commit message (decision 4)"},
    "report.py": {"body": _ISSUE, "query": _ISSUE},
    "shortcuts.py": {
        "lines": _LAUNCHER, "wanted": _LAUNCHER, "found": _LAUNCHER, "done": _LAUNCHER,
        "_LINK": _LAUNCHER, "_BATCH": _LAUNCHER, "Desktop": "a folder's name",
        "Categories=Office;": _LAUNCHER, "Icon=": _LAUNCHER, "Terminal=true": _LAUNCHER,
        "Exec=": _LAUNCHER, "Comment=": _LAUNCHER,
        "_WINDOWS_SCRIPT": "PowerShell",
    },
    "look.py": {"_SUNRISE": _CSS, "_MEADOW": _CSS, "_HARBOUR": _CSS, "_JOURNAL_RULES": _CSS,
                "_LINK_RULES": _CSS, "_HEADER_LINK_RULES": _CSS, "_NAV_LINK_RULES": _CSS,
                "_PICTURE_RULE": _CSS, "_NO_EMPTY_DESCRIPTION": _CSS, "_FOOT_FOCUS": _CSS,
                "_BLOCK_RULES": _CSS,
                **dict.fromkeys(("_COLUMN_BODY", "_NAME_LEFT_MENU_RIGHT", "_MAIN_COLUMN",
                                 "_FOOT_RULES", "_STUDIO", "_MARKET", "_STAGE", "_COMMONS",
                                 "_LETTER"), _CSS),
                "_EFFECT_RULES": _CSS, "FONTS": _CSS, "_PALETTES": _CSS,
                ":root { color-scheme: light dark;": _CSS,
                **dict.fromkeys(("an effect is not one Pressless offers",
                                 "an effect is named twice", "no layout is called",
                                 "the colours are not exactly the look's colour names",
                                 "no text size is called", "no width is called",
                                 "no font is called"), _MESSAGE)},
    "starter.py": {"Home": "a data-nav name, which the Builder matches on",
                   "google analytics": "looked for in a page, whatever its words"},
    "store.py": {
        "RECOGNISED_FIELDS": _FIELDS, "one_line": _FIELDS,
        **dict.fromkeys(("Title", "Slug", "Date", "Categories", "Tags", "Title:", "Slug:",
                         "Date:", "Categories:", "Tags:", "Categories[", "Tags["), _FIELDS),
        "occupied": _MESSAGE,
        **dict.fromkeys(("a slug", "a template name", "a comments slug", "an address",
                         "extra name", "already holds", "a photograph", "a file"),
                        _MESSAGE),
    },
    "tray.py": {"the tray icon could not start:": "a log line",
                "a tray action failed:": "a log line",
                "the tray icon is left to the local web-server manager": "a log line"},
    "updating.py": {"The update check stopped at step": "a log line"},
    "votes.py": {
        "RULES": "Firestore's rules language", "_SCRIPT": "a script reading no words",
        "_APP_CHECK": "a script reading no words", "const CONFIG =": "a script reading no words",
    },
    "votes_setup.py": {
        **dict.fromkeys(("Content-Type", "Authorization", "Bearer"), _HTTP_HEADERS),
        "API key not valid": "Google's own message for a key it does not know, matched "
                             "against its answer",
    },
    "sendlog.py": {
        **dict.fromkeys(("Content-Type", "User-Agent"), _HTTP_HEADERS),
        "Pressless/": "the User-Agent the relay is sent",
        "_KEY": "part of the secret-shape pattern, matched and never shown",
    },
    "settings.py": {"settings file": _MESSAGE},
    "usage.py": {
        **dict.fromkeys(("Windows", "Linux", "Linux (", "an unknown system"),
                        "the system's name, sent in a report and the issue form"),
        "Content-Type": _HTTP_HEADERS,
        "usage report": "a log line", "not sent:": "a log line",
        "not sent: status": "a log line",
    },
}

_SELECTOR = re.compile(r"[#.]?[\w-]+(?:\[[^\]]*\])?(?: [#.]?[\w-]+(?:\[[^\]]*\])?)*")


def _screen_modules() -> list[Path]:
    """Every module importing face or words but builder.py, plus starter.py,
    templates.py and sites.py, whose failure __main__ prints (PRESS-0223 § 4.3),
    face_scripts.py and face_style.py, which hold the Face's scripts and sheet, and
    editor_scripts.py, which holds the scripts both editors load."""
    chosen = []
    for path in sorted(SOURCE.glob("*.py")):
        names = set()
        for node in ast.walk(_parsed(path)):
            if isinstance(node, ast.ImportFrom) and node.module == "pressless":
                names |= {alias.name for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module in ("pressless.face",
                                                                       "pressless.words"):
                names.add(node.module.rsplit(".", 1)[1])
        # builder.py writes the site's words, not a screen's: PRESS-0241's
        # test_published_words_follow_the_site checks those.
        if path.name == "builder.py":
            continue
        if names & {"face", "words"} or path.name in ("starter.py", "templates.py",
                                                         "sites.py", "face_scripts.py",
                                                         "face_style.py", "editor_scripts.py"):
            chosen.append(path)
    return chosen


def _not_shown(tree: ast.Module) -> tuple[set[int], dict[int, str]]:
    """Docstrings, exception messages and log lines; and each literal's
    constant name, where it is assigned to one."""
    skip, named = _docstrings(tree), {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Raise) and node.exc is not None:
            skip |= {id(inner) for inner in ast.walk(node.exc)}
        elif isinstance(node, ast.Call) and getattr(node.func, "attr", "") in ("note", "warn"):
            skip |= {id(inner) for inner in ast.walk(node)}
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    named.update((id(inner), target.id) for inner in ast.walk(node.value))
    return skip, named


def _english(text: str) -> list[str]:
    """The pieces of `text` that read as English. Markup is stripped, keeping
    the values of title, alt, placeholder and aria-label; a script gives its
    string literals; a key is a key."""
    if text in words.ENGLISH or KEY.fullmatch(text):
        return []
    if "=>" in text or "document." in text or "function " in text:
        pieces = [re.sub(r"<[^>]*>|\$\{[^}]*\}", " ", literal) for literal in
                  (next(g for g in m.groups() if g is not None) for m in re.finditer(
                      r'"((?:[^"\\\n]|\\.)*)"|\'((?:[^\'\\\n]|\\.)*)\'|`([^`]*)`', text))]
    else:
        kept = re.findall(r'\b(?:title|alt|placeholder|aria-label)="([^"]*)"', text)
        bare = re.sub(r"<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->", " ", text,
                      flags=re.S)
        bare = re.sub(r"<[^>]*>?", " ", bare)
        pieces = [piece for piece in re.split(r"\s{2,}|\n", bare) if piece.strip()] + kept
    found = []
    for piece in (piece.strip() for piece in pieces):
        if not ENGLISH_RUN.search(piece) or KEY.fullmatch(piece) or '="' in piece:
            continue    # no words, a key, or a fragment of a tag's attributes
        if _SELECTOR.fullmatch(piece) and re.search(r"[#.\[]", piece):
            continue    # a CSS selector a script queries
        found.append(piece)
    return found


def test_no_screen_writes_english() -> None:
    """INV-3. Breaks when someone adds "Saved" to a script or
    f"<p>Nothing here</p>" to a page builder. PRESS-0241 INV-7 widens it to
    every module: no month or day named through strftime("%b") or
    f"{when:%d %b}"; a name built another way passes it."""
    named = [hit for path in sorted(SOURCE.glob("*.py"))
             for hit in _date_names_from_the_system(path)]
    assert not named, named
    assert not hasattr(builder, "_MONTHS")
    written = []
    for path in _screen_modules():
        tree = _parsed(path)
        skip, named = _not_shown(tree)
        allowed = NOT_SCREEN_WORDS.get(path.name, {})
        for node in _strings(tree, skip):
            if named.get(id(node)) in allowed:
                continue
            written += [f"{path.name}:{node.lineno} {piece!r}"
                        for piece in _english(node.value) if piece not in allowed]
    assert not written, "\n".join(written)


# ------------------------------------------------------------------ INV-2 ---

OPEN, CLOSE = "⟦", "⟧"
MARKED = {key: OPEN + text + CLOSE for key, text in words.ENGLISH.items()}
# Outside a marker a page may show the app's name, and nothing else: its
# months and days are entries too (PRESS-0241 § 4.2).
_NAMES = re.compile(r"\bPress\W*less\b")

def _without_language_names(text: str) -> str:
    """`text` without the names the language pickers show, each in its own
    words, which no translation changes (PRESS-0241 § 4.3)."""
    names = "|".join(rf"\b{re.escape(words.name(code))}\b" for code in words.LANGUAGES)
    return re.sub(names, " ", text)

# The writer's own content: lowercase single words, which are not English
# by ENGLISH_RUN, so anything left over is the app's.
OWN = "zz"


def _unmarked(page: str, *, comments: bool = False) -> list[str]:
    """English a reader sees that no marker holds. Markup is stripped,
    keeping title, alt, placeholder and aria-label; so are scripts, styles,
    the details Show details holds (decision 4), and the box holding his own
    file, which the page editor carries in either view (PRESS-0285 § 4.3)."""
    page = re.sub(r'<textarea name="text"[^>]*>.*?</textarea>', " ", page, flags=re.S)
    page = re.sub(r"<script\b.*?</script>|<style\b.*?</style>|<pre>.*?</pre>"
                  r"|<!-- *[A-Z]+:(?:START|END)\b.*?-->", " ", page, flags=re.S)
    if not comments:
        page = re.sub(r"<!--.*?-->", " ", page, flags=re.S)
    kept = re.findall(r'\b(?:title|alt|placeholder|aria-label)="([^"]*)"', page)
    # A tag ends a run of words: two list items are not a sentence.
    text = html.unescape("\0".join([re.sub(r"<(?!!--)[^>]*>", "\0", page), *kept]))
    while True:     # innermost first: a marked entry can hold another
        inner = re.sub(f"{OPEN}[^{OPEN}{CLOSE}]*{CLOSE}", " ", text)
        if inner == text:
            break
        text = inner
    return ENGLISH_RUN.findall(_NAMES.sub(" ", _without_language_names(text)))


def _served(folder: Path) -> face.Face:
    """The Face with every screen registered, as __main__ registers them."""
    served = face.serve(folder)
    setup.register(served, folder)
    github_setup.register(served, folder)
    google_setup.register(served, folder)
    dashboard.register(served, folder)
    editor.register(served, folder)
    cheatsheet.register(served)
    report.register(served)
    about.register(served)
    templates.register(served, folder)
    publishing.register(served, folder)
    undo.register(served, folder)
    page_editor.register(served, folder)
    look_screen.register(served, folder)
    files_screen.register(served, folder)
    pressing.register(served)
    updating.register(served, folder)
    restarting.register(served, lambda: None)
    return served


def _report() -> insights.Report:
    return insights.Report(
        people=1234, countries=(insights.Country("ZA", 9),
                                insights.Country(insights.UNKNOWN_COUNTRY, 1)),
        days=28, fetched_at=1_760_000_000.0, stale=True,
        daily=(insights.Day("2026-10-01", 0), insights.Day("2026-10-02", 3)),
        pages=(insights.Page("/zz/", 3, 2, 75.0),),
        sources=(insights.Source("Organic Search", OWN, 4, 2),
                 insights.Source(OWN, OWN, 1, 1)))


def _pages(tmp_path: Path, monkeypatch) -> dict[str, str]:
    """Every page the tests can reach, rendered under the table in use."""
    shown: dict[str, str] = {}
    fresh = tmp_path / "fresh"
    fresh.mkdir()
    served = _served(fresh)
    try:
        browser = Browser(served)
        first_run = setup._first_run_wizard(served, fresh, None, lambda: None)
        for step in first_run._steps:
            first_run.progress.parent.mkdir(parents=True, exist_ok=True)
            first_run.progress.write_text(json.dumps(
                {"version": wizard.VERSION, "step": step.name, "answers": {}}),
                encoding="utf-8")
            shown[f"setup step {step.name}"] = browser.request("GET", "/setup")[2]
    finally:
        served.stop()

    folder = tmp_path / "data"
    folder.mkdir()
    _saved(folder, site_folder=folder / OWN)
    starter.fill(folder, OWN, code=words.in_use())   # as the wizard records it
    store.write(folder, store.Entry(slug=OWN, title=OWN, date=datetime(2020, 1, 2),
                                    categories=(), tags=(), body=OWN, extra=()), draft=True)
    (folder / store.FILES_FOLDER).mkdir()
    (folder / store.FILES_FOLDER / f"{OWN}.pdf").write_bytes(b"%PDF- made up")
    served = _served(folder)
    try:
        browser = Browser(served)
        for name, address in (
                ("the list", "/"), ("the editor", f"/edit?slug={OWN}"),
                ("the page editor", "/page?kind=pages&name=about"),
                ("Settings", "/setup"), ("GitHub sign-in", github_setup.PAGE),
                ("visitor numbers setup", google_setup.PAGE), ("the dashboard", dashboard.PAGE),
                ("the report page", report.ADDRESS), ("the cheat sheet", cheatsheet.ADDRESS),
                ("the About page", about.ADDRESS),
                ("a template", "/template?name=poem"), ("restarting", restarting.PATH),
                ("the Look screen", look_screen.ADDRESS),
                ("the Files screen", files_screen.ADDRESS)):
            status, _, page = browser.request("GET", address)
            assert status == 200, (name, status)
            if name == "the list":
                # PRESS-0237: the site's own page names, shown as labels. They
                # are file names, which stay English, not the app's words.
                for own in store.list_html(folder, store.PAGES_FOLDER):
                    page = page.replace(f">{builder.label(own)}</a>", f">{OWN}</a>")
            shown[name] = page
        monkeypatch.setattr(pressing, "_running", pressing.PUBLISH)
        shown["the holding page"] = browser.request("GET", f"/edit?slug={OWN}")[2]
        monkeypatch.setattr(pressing, "_running", None)
        shown["a failure"] = served.fail(store.StoreError(OWN), publishing=True)
        with served.capture() as notices:
            notify(store.StoreNotice("notice.store.passed_over", file=OWN, reason=OWN),
                   stacklevel=1)
        shown["a notice"] = face.render_notices(notices)
    finally:
        served.stop()
    shown["the dashboard's numbers"] = dashboard._report(_report(), "https://example.org")
    return shown


def test_pages_take_their_words_from_the_table(tmp_path, monkeypatch) -> None:
    """INV-2. Breaks when a module fixes its words at import, or a page
    builder writes English itself."""
    # PRESS-0241: in a language, as a new site is made in one, so the
    # starter's pages speak it too.
    with _marked_language.speaking(tmp_path / "languages", monkeypatch):
        shown = _pages(tmp_path, monkeypatch)
        site = tmp_path / "data"
        for path in sorted(site.rglob("*.html")):
            shown[f"the starter's {path.relative_to(site)}"] = path.read_text(encoding="utf-8")
        style = store.style_code_path(site).read_text(encoding="utf-8")
        shown["the starter's style notes"] = " ".join(re.findall(r"/\*(.*?)\*/", style,
                                                                 flags=re.S))
        for name in store.list_templates(site):
            starter_template = store.read(store.template_path_for(site, name))
            shown[f"the starter's template {name}"] = (
                f"{starter_template.title}\n{starter_template.body}")
        starter.add_privacy(site, OWN, counting=True, votes=True, recaptcha=True)
        privacy = store.html_path_for(site, store.PAGES_FOLDER, "privacy")
        shown["the Privacy page"] = privacy.read_text(encoding="utf-8")
    left = {name: found for name, page in shown.items()
            if (found := _unmarked(page, comments=name.startswith("the starter's")))}
    assert not left, left
    assert len(shown) > 20, sorted(shown)


# ------------------------------------------------------- PRESS-0241 INV-7 ---

_NAMED_DATE = re.compile(r"%[aAbB]")


def _date_names_from_the_system(path: Path) -> list[str]:
    """Each place `path` asks strftime, or a date's format in an f-string,
    for a month's or a day's name. A comment is not a format."""
    found = []
    for node in ast.walk(_parsed(path)):
        if (isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "strftime"
                and node.args and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
                and _NAMED_DATE.search(node.args[0].value)):
            found.append(f"{path.name}:{node.lineno}")
        elif isinstance(node, ast.FormattedValue) and node.format_spec is not None:
            spec = "".join(part.value for part in ast.walk(node.format_spec)
                           if isinstance(part, ast.Constant) and isinstance(part.value, str))
            if _NAMED_DATE.search(spec):
                found.append(f"{path.name}:{node.lineno}")
    return found


def test_the_date_check_sees_both_shapes(tmp_path) -> None:
    """test_no_screen_writes_english's date check can fail: each shape it
    refuses, planted, is found, and %APPDATA% in a comment is not."""
    planted = tmp_path / "planted.py"
    planted.write_text('# %APPDATA%\nimport time\ntime.strftime("%d %b")\n'
                       'when = None\nshown = f"{when:%A}"\nkept = f"{when:%Y-%m-%d}"\n',
                       encoding="utf-8")
    assert _date_names_from_the_system(planted) == ["planted.py:3", "planted.py:5"]


# ------------------------------------------------------- PRESS-0241 INV-8 ---

def test_say_count_follows_the_language(entry, tmp_path, monkeypatch) -> None:
    """PRESS-0241 INV-8. Breaks when say_count keeps `number == 1`, or a
    count's thousands ignore the language."""
    entry("test.one", "{count} thing")
    entry("test.many", "{count} things")
    monkeypatch.setattr(words, "FOLDER", tmp_path)
    (tmp_path / "fr.json").write_text(json.dumps({"name": "Français", "one": [0, 1],
                                                  "thousands": " ", "words": {}}),
                                      encoding="utf-8")
    (tmp_path / "de.json").write_text(json.dumps({"name": "Deutsch", "one": [1],
                                                  "thousands": ".", "words": {}}),
                                      encoding="utf-8")
    assert [words.say_count(n, "test.one", "test.many", code="fr") for n in (0, 1, 2)] == [
        "0 thing", "1 thing", "2 things"]
    assert [words.say_count(n, "test.one", "test.many") for n in (0, 1, 2)] == [
        "0 things", "1 thing", "2 things"]
    assert words.number(1234, "de") == "1.234"
    assert words.number(1234) == "1,234"
    assert words.say_count(1234, "test.one", "test.many", code="fr") == "1 234 things"
    assert words.say_count(1234, "test.one", "test.many", code="de",
                           count="1234") == "1234 things"     # the Builder's own digits


_ONE = re.compile(r"(^|[._])one([._]|$)")


def _counted_pairs() -> dict[tuple[str, str], str]:
    """Every (one, many) pair of keys the source hands to a count, with
    where: the two keys of a `say_count` call, and two adjacent keys, the
    first named as a one form, in any other call or tuple, which is how
    `import_report.counted` and the Overview's list pass theirs."""
    pairs: dict[tuple[str, str], str] = {}
    for path in sorted((*SOURCE.glob("*.py"), *SOURCE.parent.glob("pressless_import/*.py"))):
        for node in ast.walk(_parsed(path)):
            direct = (isinstance(node, ast.Call)
                      and getattr(node.func, "id", getattr(node.func, "attr", "")) == "say_count")
            if direct:
                run = node.args[1:3]
            elif isinstance(node, (ast.Call, ast.Tuple)):
                run = node.args if isinstance(node, ast.Call) else node.elts
            else:
                continue
            for first, second in zip(run, run[1:], strict=False):
                keys = [part.value for part in (first, second)
                        if isinstance(part, ast.Constant) and part.value in words.ENGLISH]
                if len(keys) == 2 and (direct or _ONE.search(keys[0])):
                    pairs.setdefault((keys[0], keys[1]), f"{path.name}:{node.lineno}")
        # A page script counts through sayCount (§ 4.7).
        for found in _SAY_COUNT.finditer(path.read_text(encoding="utf-8")):
            pairs.setdefault((found["one"], found["many"]), f"{path.name}:sayCount")
    return pairs


_SAY_COUNT = re.compile(r'sayCount\([^,()]+,\s*"(?P<one>[\w.]+)",\s*"(?P<many>[\w.]+)"')


def test_every_counted_one_form_carries_its_count() -> None:
    """PRESS-0241 INV-8. A language's one form may cover amounts other than
    1 (French's covers 0), so a one form that writes "1" shows "1 brouillon"
    for no drafts. Breaks when a counted one form drops `{count}`."""
    pairs = _counted_pairs()
    assert ("overview.drafts.one", "overview.drafts.many") in pairs     # the finder finds
    assert ("import.count.files.one", "import.count.files.many") in pairs
    assert ("overview.waiting.pages.one", "overview.waiting.pages.many") in pairs
    assert ("script.plan.added_one", "script.plan.added") in pairs       # a page script's
    bare = {one: where for (one, _), where in pairs.items()
            if "{count}" not in words.ENGLISH[one]}
    assert not bare, bare


def _with_forms(folder: Path, code: str, many: str | dict[str, str]) -> None:
    """A language file holding test.one and test.many, the latter `many`."""
    (folder / f"{code}.json").write_text(json.dumps({"name": code, "words": {
        "test.one": [words.made_from("{count} thing"), "{count} O"],
        "test.many": [words.made_from("{count} things"), many]}}), encoding="utf-8")


def test_a_count_takes_its_languages_form(entry, tmp_path, monkeypatch) -> None:
    """PRESS-0241 INV-10. Breaks when say_count keeps two forms, or a rule
    takes 11 as Russian `one`."""
    entry("test.one", "{count} thing")
    entry("test.many", "{count} things")
    monkeypatch.setattr(words, "FOLDER", tmp_path)
    _with_forms(tmp_path, "ru", {"few": "{count} F", "many": "{count} M"})
    _with_forms(tmp_path, "pl", {"few": "{count} F", "many": "{count} M"})
    _with_forms(tmp_path, "ar", {"zero": "{count} Z", "two": "{count} T", "few": "{count} F",
                                 "many": "{count} M", "other": "{count} X"})
    _with_forms(tmp_path, "ja", "{count} J")

    def said(code, *amounts):
        return [words.say_count(n, "test.one", "test.many", code=code) for n in amounts]

    assert said("ru", 1, 21, 2, 24, 5, 11, 112) == [
        "1 O", "21 O", "2 F", "24 F", "5 M", "11 M", "112 M"]
    assert said("pl", 1, 21, 22, 25) == ["1 O", "21 M", "22 F", "25 M"]
    assert said("ar", 0, 1, 2, 103, 111, 100) == [
        "0 Z", "1 O", "2 T", "103 F", "111 M", "100 X"]
    assert said("ja", 1, 2) == ["1 J", "2 J"]
    assert words.say_in("ru", "test.many", count="5") == "5 M"   # say: the form for 5


@pytest.mark.parametrize("code", [*sorted(words.PLURALS), "en", "fr"])
def test_every_rule_repeats_past_199(code) -> None:
    """PRESS-0241 INV-12: what lets a page be sent the forms of 0 to 199
    alone. Breaks when a rule reads `amount % 1000`."""
    assert all(words.form(n, code) == words.form(100 + n % 100, code)
               for n in range(200, 10_001))


_COUNT_HARNESS = """const document = {getElementById: (id) => ({textContent: {
  "pressless-words": %s, "pressless-forms": %s}[id]})};
%s
const amounts = [...Array(301).keys(), 1234];
process.stdout.write(JSON.stringify(
  amounts.map((n) => sayCount(n, "script.test.one", "script.test.many"))));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node to run the page's script")
@pytest.mark.parametrize("code", ["en", "fr", "ru", "pl", "ar", "he", "ja"])
def test_page_scripts_count_as_say_count(code, entry, tmp_path, monkeypatch) -> None:
    """PRESS-0241 INV-12. Breaks when sayCount keeps `=== 1`, or reads an
    amount past 199 other than as `100 + amount % 100`."""
    entry("script.test.one", "{count} thing")
    entry("script.test.many", "{count} things")
    monkeypatch.setattr(words, "FOLDER", tmp_path)
    forms = sorted(words.forms(code) - {"one"})
    many = "{count} things" if forms == ["other"] else {f: f"{{count}} {f}" for f in forms}
    (tmp_path / f"{code}.json").write_text(json.dumps({
        "name": code, "one": [0, 1] if code == "fr" else [1], "thousands": ".",
        "words": {"script.test.one": [words.made_from("{count} thing"), "{count} one"],
                  "script.test.many": [words.made_from("{count} things"), many]}}),
        encoding="utf-8")
    monkeypatch.setattr(words, "_current", (code, words.table(code)))
    harness = tmp_path / "count.js"
    harness.write_text(_COUNT_HARNESS % (json.dumps(words.for_scripts()),
                                         json.dumps(words.forms_for_scripts()),
                                         face_scripts.SAY), encoding="utf-8")
    run = subprocess.run([shutil.which("node"), str(harness)], capture_output=True,  # noqa: S603
                         check=True, timeout=30)
    expected = [words.say_count(n, "script.test.one", "script.test.many")
                for n in [*range(301), 1234]]
    assert json.loads(run.stdout) == expected


# `=== 1 ?` followed, within the same expression, by two script keys.
_ONE_CHOICE = re.compile(r'=== 1 \?[^;]*?"(script\.[\w.]+)"[^;]*?"(script\.[\w.]+)"')


def _chosen_by_one(text: str) -> list[str]:
    """Each `=== 1 ?` choosing between a count's two script entries."""
    return [found[2] for found in _ONE_CHOICE.finditer(text)
            if "{count}" in words.ENGLISH.get(found[2], "")]


def test_no_page_script_counts_by_one() -> None:
    """PRESS-0241 INV-12: a page script counts through sayCount. Breaks when
    a script picks a count's words with `=== 1`. The planted text shows the
    check can fail."""
    planted = ('box.append(say(added === 1 ? "script.plan.added_one"\n'
               '    : "script.plan.added", {count: added}));')
    assert _chosen_by_one(planted) == ["script.plan.added"]
    found = {path.name: hits for path in sorted(SOURCE.glob("*.py"))
             if (hits := _chosen_by_one(path.read_text(encoding="utf-8")))}
    assert not found, found


def test_dates_are_written_from_the_table(entry) -> None:
    """PRESS-0241 § 4.2: each date function fills its format from entries."""
    when = datetime(2026, 3, 5)
    assert words.long_date(when) == "5 March 2026"
    assert words.medium_date(when) == "05 Mar 2026"
    assert words.short_date(when) == "5 Mar"
    assert words.month_year(when) == "March 2026"
    assert words.mon_year(when) == "Mar 2026"
    assert words.weekday(when) == "Thu 5 Mar"
    with words.use({"date.of.3": "maart", "date.long": "{day} {month} {year}"}):
        assert words.long_date(when) == "5 maart 2026"
    # Russian, Ukrainian and Polish name a month one way after its day and
    # another alone (PRESS-0498): "5 марта 2026", "март 2026".
    with words.use({"date.month.3": "март", "date.of.3": "марта"}):
        assert words.long_date(when) == "5 марта 2026"
        assert words.month_year(when) == "март 2026"
