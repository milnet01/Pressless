# INV-1..8 for PRESS-0001 (Settings). One test per invariant, named in that
# spec's §5 and §10. Unlabelled and needs nothing but a temporary directory
# (spec §7), unlike the archive test PRESS-0004 carries.
#
# Why this exists: docs/specs/PRESS-0001-settings.md is the contract.
from __future__ import annotations

import ast
import builtins
import dataclasses
import inspect
import io
import json
import os
import tempfile
import traceback
import warnings
from pathlib import Path

import pytest
from _durability_watch import _assert_synced_before_replace, _watch_durability
from _mode_support import _require_posix_modes
from _open_watch import _watch_opens

import pressless.settings as settings_module
from pressless import (
    _flag_data,
    english_words,
    marks,
    notices,
    os_reason,
    safe_write,
    words,
)
from pressless.settings import (
    Credentials,
    NotSetUp,
    Settings,
    SettingsError,
    SettingsNotice,
    load,
    path_for,
    save,
)

# The documented file name (§4.1, §4.2). Written out here rather than taken
# from path_for(), because several fixtures below must exist before anything
# in the module under test is called.
FILE_NAME = "settings.json"


def _valid_mapping(**overrides) -> dict:
    """§4.2's file, complete and valid. Overrides replace a key; a value of
    _ABSENT removes it, which is how INV-3's pair differs by one key only."""
    mapping = {
        "version": 1,
        # Absolute on the system running the suite: on Windows a path with no
        # drive is not absolute, and Settings rightly refuses it (PRESS-0120).
        "site_folder": os.path.abspath("/home/writer/Pressless/site"),
        "repository": "owner/owner.github.io",
        "site_address": "https://example.org",
        "daily_prompt_filter": "dailyprompt-*",
        "untouchable": ["CNAME", ".nojekyll", "README.md"],
        "credentials": {
            "store": "keyring",
            "github_account": "publishing-key",
            "google_account": "analytics",
        },
        "analytics_property_id": "123456789",
    }
    mapping.update(overrides)
    return {k: v for k, v in mapping.items() if v is not _ABSENT}


class _Absent:
    def __repr__(self):
        return "_ABSENT"


_ABSENT = _Absent()


def _write(folder: Path, mapping) -> Path:
    """Put a settings file in `folder`. A str is written byte for byte, so a
    fixture can be invalid JSON."""
    target = folder / FILE_NAME
    target.write_text(mapping if isinstance(mapping, str) else json.dumps(mapping))
    return target


# --------------------------------------------------------------- INV-1 ----

# Network modules, and nothing else. `os` is NOT here: §4.4 requires it, and
# INV-1 says so — it is INV-7 that holds the path rule. That is the one
# difference from test_marks_is_pure, which bans `os` outright.
_FORBIDDEN_TOP_LEVEL_IMPORTS = {
    "socket", "ssl", "urllib", "http", "requests", "httpx",
    "ftplib", "smtplib", "poplib", "imaplib", "xmlrpc", "webbrowser",
}


def _imports(module) -> tuple[set[str], list]:
    """Top-level names a module imports, and its relative imports."""
    imported = set()
    relative = []
    for node in ast.walk(ast.parse(inspect.getsource(module))):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                relative.append(node)
            elif node.module:
                imported.add(node.module)
    return imported, relative


def _calls(module) -> set[str]:
    """Every dotted name a module calls or imports to call, such as `os.fsync`:
    `os.fsync(fd)` and `t.mkstemp()` after `import tempfile as t` by their
    calls, and `from os import fsync` by its import."""
    tree = ast.parse(inspect.getsource(module))
    aliases = {alias.asname or alias.name: alias.name
               for node in ast.walk(tree) if isinstance(node, ast.Import)
               for alias in node.names}
    called = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name):
                owner = aliases.get(node.func.value.id, node.func.value.id)
                called.add(f"{owner}.{node.func.attr}")
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            called.update(f"{node.module}.{alias.name}" for alias in node.names)
    return called


def _pressless_modules(module) -> set[str]:
    """The pressless modules `module` imports, in either import form."""
    found = set()
    for node in ast.walk(ast.parse(inspect.getsource(module))):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names
                         if alias.name.split(".")[0] == "pressless")
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            if node.module == "pressless":
                found.update(f"pressless.{alias.name}" for alias in node.names)
            elif node.module.split(".")[0] == "pressless":
                found.add(node.module)
    return found


def test_settings_imports_nothing_forbidden():
    """INV-1: settings.py imports no network module and no other pressless
    module but pressless.safe_write and pressless.os_reason, which import
    neither, so the rule holds through them, and pressless.words (PRESS-0242,
    PRESS-0401). settings.py calls neither
    tempfile.mkstemp nor os.fsync itself, so §4.4's steps are not copied back
    (PRESS-0141).

    Walks each module's AST, as test_marks_is_pure does. Reads the source from
    the test, never from settings.py itself.

    Breaks when an implementer imports pressless.publisher to validate the
    repository name, or urllib to check it exists, or writes the save steps
    out here again.

    This test is weak in a way the spec names (§7): an import list proves what
    the module imports, never that loading or saving does anything. It passes
    against the stub by design."""
    imported, relative = _imports(settings_module)
    top = {name.split(".")[0] for name in imported}
    ours = {name for name in imported if name.split(".")[0] == "pressless"}
    assert not top & _FORBIDDEN_TOP_LEVEL_IMPORTS, top & _FORBIDDEN_TOP_LEVEL_IMPORTS
    allowed = {"pressless.safe_write", "pressless.words", "pressless.os_reason",
               "pressless.notices"}
    assert ours <= allowed, (
        f"settings.py imports {ours - allowed!r}. Its row in docs/design.md § The "
        f"parts is 'depends on nothing': no other part but the words table, which "
        f"touches no disk and no network (PRESS-0242)"
    )
    assert not relative, (
        f"settings.py has relative import(s) {[n.module for n in relative]!r}, "
        f"which can only name a sibling pressless module"
    )
    for leaf in (safe_write, os_reason, notices):
        helper, helper_relative = _imports(leaf)
        helper_top = {name.split(".")[0] for name in helper}
        assert not helper_top & (_FORBIDDEN_TOP_LEVEL_IMPORTS | {"pressless"}), helper_top
        assert not helper_relative, leaf.__name__
    # The words table builds from two modules and nothing else, and words
    # reads only the table, so the rule holds through both (PRESS-0242,
    # PRESS-0467).
    assert _pressless_modules(words) <= {"pressless.english_words"}, (
        _pressless_modules(words))
    table_parts = _pressless_modules(english_words)
    assert table_parts <= {"pressless._flag_data", "pressless.marks"}, table_parts
    for module in (words, english_words, marks, _flag_data):
        names, module_relative = _imports(module)
        names_top = {name.split(".")[0] for name in names}
        assert not names_top & _FORBIDDEN_TOP_LEVEL_IMPORTS, (module.__name__, names_top)
        assert not module_relative, module.__name__
        if module not in (words, english_words):
            assert "pressless" not in names_top, (module.__name__, names_top)
    copied = _calls(settings_module) & {"tempfile.mkstemp", "os.fsync"}
    assert not copied, f"settings.py calls {copied!r} itself; §4.4's steps live in safe_write"


# --------------------------------------------------------------- INV-2 ----


def test_absent_and_unreadable_differ(tmp_path):
    """INV-2: no settings file raises NotSetUp; a file that is present but
    unreadable raises SettingsError. Neither is the other.

    Breaks when an implementer catches both as "no usable settings" and sends
    the writer to setup, which then overwrites the file he could have fixed."""
    # The two exceptions must also be unrelated by inheritance. If NotSetUp
    # were a subclass of SettingsError, both pytest.raises below would still
    # pass while a caller's `except SettingsError` swallowed the absent case —
    # the very confusion this invariant forbids, arriving by another route.
    assert not issubclass(NotSetUp, SettingsError), (
        "NotSetUp is a subclass of SettingsError, so `except SettingsError` "
        "catches both and the two outcomes are not distinguishable"
    )
    assert not issubclass(SettingsError, NotSetUp), (
        "SettingsError is a subclass of NotSetUp, so `except NotSetUp` "
        "catches both and the two outcomes are not distinguishable"
    )

    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(NotSetUp):
        load(empty)

    broken = tmp_path / "broken"
    broken.mkdir()
    _write(broken, "{")
    with pytest.raises(SettingsError):
        load(broken)


# --------------------------------------------------------------- INV-3 ----


def test_untouchable_absent_is_an_error(tmp_path):
    """INV-3: an absent `untouchable` key is a SettingsError; a key present
    and empty loads.

    The two files differ only in whether the key is present, so no other rule
    rejects either one. Breaks when an implementer gives the field a default
    of (), which is what lets a half-finished setup delete the CNAME and
    detach the domain (spec §3 decision 4)."""
    without = tmp_path / "without"
    without.mkdir()
    _write(without, _valid_mapping(untouchable=_ABSENT))
    with pytest.raises(SettingsError):
        load(without)

    empty_list = tmp_path / "empty_list"
    empty_list.mkdir()
    _write(empty_list, _valid_mapping(untouchable=[]))
    loaded = load(empty_list)
    assert loaded.untouchable == (), (
        f"an untouchable key present and empty must load as an empty "
        f"collection, got {loaded.untouchable!r}"
    )


# --------------------------------------------------------------- INV-4 ----


def test_relative_site_folder_is_rejected(tmp_path):
    """§4.3's shape row. A relative site_folder is present and correctly
    typed, so only a shape check catches it. Left accepted, the Builder
    resolves it against whatever directory the process happens to be in --
    different for the Face's server and a command-line run -- and the
    finished site lands in two places."""
    _write(tmp_path, _valid_mapping(site_folder="site"))
    with pytest.raises(SettingsError) as raised:
        load(tmp_path)
    assert "site_folder" in str(raised.value), (
        f"the error must name the key that is wrong, got {raised.value!r}"
    )


def test_unknown_keys_survive_a_save(tmp_path):
    """INV-4: a key load() does not recognise is present, unchanged, in the
    file after a save() of the loaded value.

    Breaks when save() is written from the dataclass alone rather than over
    the file's existing contents (spec §4.4). A newer Pressless must be able
    to write a key an older one then saves over."""
    stranger = {"written_by_a_later_pressless": {"nested": ["value", 1, None]}}
    target = _write(tmp_path, _valid_mapping(**stranger))

    save(tmp_path, load(tmp_path))

    after = json.loads(target.read_text())
    assert "written_by_a_later_pressless" in after, (
        f"save() dropped a key it did not recognise; the file now holds "
        f"{sorted(after)!r}"
    )
    assert after["written_by_a_later_pressless"] == stranger["written_by_a_later_pressless"], (
        f"save() altered an unrecognised key's value: "
        f"{after['written_by_a_later_pressless']!r}"
    )


# --------------------------------------------------------------- INV-5 ----


def test_save_is_atomic(tmp_path, monkeypatch):
    """INV-5: save() never leaves a file that load() rejects. After a save
    interrupted before completion, the file on disk is the previous one.

    Two halves, and the spec requires both. Asserting the MECHANISM is what
    makes the fixture bite: against a direct write into the target there is no
    replace to interrupt, so the interruption half alone would pass green
    against the implementation it exists to reject.

    path_for's own value is pinned here too. Comparing the replace destination
    to path_for(folder) alone passes when both are wrong together, and the
    file name is what setup and every later Pressless bind to (§4.2)."""
    assert path_for(tmp_path) == tmp_path / FILE_NAME, (
        f"path_for must name {FILE_NAME!r} inside the folder it is handed, "
        f"got {path_for(tmp_path)!r}"
    )

    previous = _valid_mapping()
    _write(tmp_path, previous)
    before = load(tmp_path)

    calls = []
    real_replace = os.replace

    def interrupted_replace(src, dst, *args, **kwargs):
        calls.append((os.fspath(src), os.fspath(dst)))
        raise OSError("interrupted before the replace completed")

    monkeypatch.setattr(os, "replace", interrupted_replace)

    changed = dataclasses.replace(before, repository="someone/else.github.io")
    # Not `Exception`: save wraps the OSError, so a blind assertion here
    # passed against any failure at all, including the wrong one.
    with pytest.raises(SettingsError):
        save(tmp_path, changed)

    monkeypatch.setattr(os, "replace", real_replace)

    assert calls, (
        "save() never reached os.replace — it wrote into the target directly, "
        "so there is no point at which an interruption leaves the old file"
    )
    destinations = {dst for _, dst in calls}
    assert destinations == {os.fspath(path_for(tmp_path))}, (
        f"save() replaced {destinations!r}; §4.4 requires the target to be "
        f"path_for(folder) = {path_for(tmp_path)!r}"
    )

    assert load(tmp_path) == before, (
        "after a save interrupted at the replace, load() no longer returns "
        "the previous settings — the old file was not left intact"
    )


# --------------------------------------------------------------- INV-6 ----


_SETTINGS_FIELDS = {
    "site_folder",
    "repository",
    "site_address",
    "daily_prompt_filter",
    "untouchable",
    "credentials",
    "analytics_property_id",
    "measurement_id",   # PRESS-0199 § 4.1
    "votes",            # PRESS-0211 § 4.1
    "youtube_channel",  # PRESS-0081 § 4.1
    "host",             # PRESS-0354 § 4.1
    "netlify_site",     # PRESS-0354 § 4.1
}
_CREDENTIALS_FIELDS = {"store", "github_account", "google_account", "youtube_account",
                       "netlify_account"}


def test_field_names_are_the_documented_set():
    """INV-6: the field names of Settings and Credentials are exactly the set
    §4.1 lists.

    Stated as the whole set rather than as "no secret field": that form passes
    against every settings value that happens not to have one, so only a rule
    about the set itself fails when a field is added. Breaks when someone adds
    github_token "just for the fallback path", or renames a key six other
    parts read.

    `version` is absent on purpose — §4.2 makes it the file's, written from
    the schema and never from a dataclass field.

    This test passes against the stub by design (spec §7)."""
    assert {f.name for f in dataclasses.fields(Settings)} == _SETTINGS_FIELDS, (
        f"Settings' fields are {sorted(f.name for f in dataclasses.fields(Settings))!r}, "
        f"not §4.1's set {sorted(_SETTINGS_FIELDS)!r}"
    )
    assert {f.name for f in dataclasses.fields(Credentials)} == _CREDENTIALS_FIELDS, (
        f"Credentials' fields are "
        f"{sorted(f.name for f in dataclasses.fields(Credentials))!r}, "
        f"not §4.1's set {sorted(_CREDENTIALS_FIELDS)!r}"
    )


# --------------------------------------------------------------- INV-7 ----


def test_only_touches_its_own_file(tmp_path, monkeypatch):
    """INV-7: load() and save() open no path outside `folder`, and leave
    nothing inside it but path_for(folder). §4.4's temporary file is the one
    permitted extra path and is gone once save() returns.

    Breaks when a search for a settings file in a parent or the home directory
    is added, which is scope decision 2 undone. Listing the folder cannot
    catch that — a read elsewhere leaves the listing identical — which is why
    every path opened is recorded, not just what the folder ends up holding."""
    _write(tmp_path, _valid_mapping())
    # INV-7 is an ADDITION rule, never a cleanup rule (§5): other parts keep
    # files in this same folder, and ADR-0003's fallback holds the publishing
    # key. An empty fixture cannot tell the two readings apart -- it passes
    # against a save() that swept the folder -- so a file Settings did not
    # write goes in first and must survive. The name is written out here
    # rather than imported from credentials.py: sharing the literal would
    # compare that module against itself.
    stranger = tmp_path / "credentials.json"
    stranger.write_text("not Settings' file\n", encoding="utf-8")
    folder = Path(os.path.realpath(tmp_path))
    opened: list[str] = []

    def _record(path):
        try:
            opened.append(os.path.realpath(os.fspath(path)))
        except TypeError:
            pass  # an already-open file descriptor names no path

    real_open, real_io_open, real_os_open = builtins.open, io.open, os.open

    def watched_open(file, *args, **kwargs):
        _record(file)
        return real_open(file, *args, **kwargs)

    def watched_io_open(file, *args, **kwargs):
        _record(file)
        return real_io_open(file, *args, **kwargs)

    def watched_os_open(path, *args, **kwargs):
        _record(path)
        return real_os_open(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", watched_open)
    monkeypatch.setattr(io, "open", watched_io_open)
    monkeypatch.setattr(os, "open", watched_os_open)
    try:
        loaded = load(tmp_path)
        save(tmp_path, loaded)
    finally:
        monkeypatch.undo()

    # The folder itself is opened too, read-only, so its entry for the new file
    # survives a power loss (safe_write.sync_folder). That reaches no other folder.
    strays = [p for p in opened
              if p != os.fspath(folder) and os.path.dirname(p) != os.fspath(folder)]
    assert not strays, (
        f"load()/save() opened {strays!r}, which is outside the folder they "
        f"were handed ({folder!r}). Settings is handed its folder and never "
        f"searches for another (spec §3 decision 2)"
    )
    assert opened, "no filesystem call was recorded at all — the watch did not fire"

    left = sorted(p.name for p in tmp_path.iterdir())
    assert left == sorted([FILE_NAME, stranger.name]), (
        f"after save() returned the folder holds {left!r}; §4.4's temporary "
        f"file must be gone, and a file Settings did not write must still "
        f"be there -- INV-7 adds, it does not clean up"
    )
    assert stranger.read_text(encoding="utf-8") == "not Settings' file\n", (
        "save() rewrote a file it did not write"
    )

    # The breach this invariant names arrives by a route the phase above
    # cannot reach: a fallback that searches upwards only runs when the
    # folder it was handed has no file. Measured by mutation 2026-08-25 —
    # add that fallback and every assertion above stays green. So the
    # second phase hands load() an EMPTY folder whose parent does hold a
    # settings file, which is the shape a parent search would satisfy.
    # A parent search written as `Path.exists()` opens nothing and asks
    # `os.stat` instead, so this phase watches that too (PRESS-0139).
    child = tmp_path / "pressless"
    child.mkdir()
    opened.clear()
    real_stat = os.stat

    def watched_stat(path, *args, **kwargs):
        _record(path)
        return real_stat(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", watched_open)
    monkeypatch.setattr(io, "open", watched_io_open)
    monkeypatch.setattr(os, "open", watched_os_open)
    monkeypatch.setattr(os, "stat", watched_stat)
    try:
        with pytest.raises(NotSetUp):
            load(child)
    finally:
        monkeypatch.undo()

    assert opened, "no filesystem call was recorded in phase 2 — the watch did not fire"
    outside = [p for p in opened if os.path.dirname(p) != os.path.realpath(child)]
    assert not outside, (
        f"load() on a folder with no settings file opened {outside!r} — it "
        f"searched outside the folder it was handed (spec §3 decision 2)"
    )


# --------------------------------------------- PRESS-0044 (§4.3's shape) ----


def test_a_nested_untouchable_entry_is_rejected(tmp_path):
    """§4.3's shape rule, applied to the untouchable list.

    PRESS-0009 §4.4 matches an entry against a path's FIRST segment, so an
    entry naming a path inside a directory protects nothing -- not even
    itself -- while being a str that passes every type check. Nothing at any
    layer said so, and a guard that reads as configured and is inert is the
    one failure this list cannot afford (PRESS-0044).

    An empty entry is refused for the same reason. A trailing slash is not:
    it names one root entry unambiguously, and the Publisher ignores it, so
    refusing the file over it would stop a working installation loading.

    Breaks when an implementer checks isinstance and stops.
    """
    for index, entry in enumerate(("docs/robots.txt", "a/b/c", "")):
        folder = tmp_path / f"rejected-{index}"
        folder.mkdir()
        _write(folder, _valid_mapping(untouchable=[entry]))
        with pytest.raises(SettingsError):
            load(folder)

    accepted = tmp_path / "accepted"
    accepted.mkdir()
    _write(accepted, _valid_mapping(untouchable=["CNAME/"]))
    assert load(accepted).untouchable == ("CNAME/",), (
        "a trailing slash names one root entry unambiguously and must load; "
        "the Publisher is what ignores it"
    )


# ------------------------------------------------------------ PRESS-0039 ----


def test_save_reaches_the_disk_before_the_rename(tmp_path, monkeypatch):
    """§4.4's "never a truncated one" must hold against a power loss, not only
    against an exception.

    Asserting the ORDER is the whole test: the file left on disk is identical
    whether or not the temporary was synced, so nothing read back can tell a
    durable write from one whose blocks are still in the kernel's cache.

    Breaks when save() renames an unsynced temporary, which leaves an empty
    settings file where §4.4 promises the previous one.
    """
    _write(tmp_path, _valid_mapping())
    before = load(tmp_path)

    events = _watch_durability(monkeypatch)
    try:
        save(tmp_path, dataclasses.replace(before, repository="someone/else.github.io"))
    finally:
        monkeypatch.undo()

    _assert_synced_before_replace(events, "save()")


def test_save_names_the_line_endings(tmp_path, monkeypatch):
    """§4.2's file is a shape the installation carries between machines, so its
    bytes may not depend on which machine wrote it.

    Asserting what save() NAMED rather than the bytes it produced: os.linesep
    is "\\n" on the machine running this suite, so a write that left the
    newline to the platform produces the same bytes here as one that named it,
    and a byte-level assertion passes against the defect it exists to catch.

    Breaks when save() opens its temporary without newline="\\n", which writes
    CRLF on Windows.
    """
    _write(tmp_path, _valid_mapping())
    before = load(tmp_path)

    opens = _watch_opens(monkeypatch)
    try:
        save(tmp_path, before)
    finally:
        monkeypatch.undo()

    writing = [record for record in opens if record.writes() and not record.binary]
    assert writing, "no text write was recorded at all -- the watch did not fire"
    unnamed = [record for record in writing if record.newline != "\n"]
    assert not unnamed, (
        f"save() opened a text file naming newline "
        f"{[record.newline for record in unnamed]!r}; §4.2 requires '\\n' so "
        f"the file is byte-identical on both systems"
    )


# ------------------------------------------------------------ PRESS-0049 ----


def test_an_undecodable_settings_file_is_a_typed_failure(tmp_path):
    """PRESS-0049: a byte that is not UTF-8 raises UnicodeDecodeError, which
    is a ValueError and NOT an OSError -- so it escaped both arms of load()
    and reached the caller as neither NotSetUp nor SettingsError.

    §4.3 has the row: a file present but not decodable as UTF-8 is a
    SettingsError naming the file. It was not implemented. The guard EXISTED
    but sat around json.loads, which is handed a str and can never raise it.

    The module's own docstring names the scenario: a cp1252 write on Windows
    of an accented site_folder, written there and unreadable here.

    Breaks when an implementer catches OSError and assumes a read covers
    every way a read can fail. Nothing looks wrong -- the guard is right
    there, one block down.
    """
    target = tmp_path / FILE_NAME
    target.write_bytes(b'{"version": 1, "site_folder": "caf\xe9"}')

    with pytest.raises(SettingsError):
        load(tmp_path)


def test_saving_over_an_undecodable_file_is_a_typed_failure(tmp_path):
    """PRESS-0049: save() reads the existing file first, to carry through
    keys it does not recognise, and had the same hole.

    Breaks the same way, and matters more: this one is reached while the
    writer is trying to save.
    """
    target = tmp_path / FILE_NAME
    target.write_bytes(b'{"version": 1, "site_folder": "caf\xe9"}')

    settings = Settings(
        site_folder=tmp_path / "site",
        repository="owner/name",
        site_address="https://example.org",
        daily_prompt_filter="dailyprompt-*",
        untouchable=("CNAME",),
        credentials=Credentials(store="keyring",
                                github_account="publishing-key",
                                google_account=None),
        analytics_property_id=None,
    )

    with pytest.raises(SettingsError):
        save(tmp_path, settings)


def test_no_failure_chains_what_it_caught(tmp_path):
    """docs/design.md § Logging: no full path in anything Pressless shows or
    writes down. A stock OSError's words quote the path it failed on, so a
    SettingsError raised in its place must not carry it as its cause or its
    context, where a formatted traceback prints it. Credentials holds the
    same rule as PRESS-0002 INV-13.

    Breaks when a raise inside an `except` keeps `from exc`."""
    a_folder = tmp_path / "a-folder"
    (a_folder / FILE_NAME).mkdir(parents=True)          # read: not a file
    undecodable = tmp_path / "undecodable"
    undecodable.mkdir()
    (undecodable / FILE_NAME).write_bytes(b'{"version": 1, "site_folder": "caf\xe9"}')
    not_json = tmp_path / "not-json"
    not_json.mkdir()
    (not_json / FILE_NAME).write_text("{not json", encoding="utf-8")
    valid = Settings(
        site_folder=tmp_path / "site", repository="owner/name",
        site_address="https://example.org", daily_prompt_filter="",
        untouchable=(), credentials=Credentials(store="keyring",
                                                github_account="publishing-key",
                                                google_account=None),
        analytics_property_id=None)
    calls = {
        "read fails": lambda: load(a_folder),
        "not UTF-8": lambda: load(undecodable),
        "not JSON": lambda: load(not_json),
        "saving over what is not JSON": lambda: save(not_json, valid),
        "write fails": lambda: save(tmp_path / "no-such-folder", valid),
    }
    printed = []
    for name, call in calls.items():
        with pytest.raises(SettingsError) as caught:
            call()
        shown = "".join(traceback.format_exception(caught.value))
        # Only a cause, or a context left unsuppressed, prints beneath it.
        context = caught.value.__context__ is not None and not caught.value.__suppress_context__
        if caught.value.__cause__ is not None or context or str(tmp_path) in shown:
            printed.append(name)
    assert not printed, f"a traceback would print what these caught: {printed!r}"


# ------------------------------------------------------------ PRESS-0053 ----


def test_saving_over_a_newer_settings_file_is_refused(tmp_path):
    """PRESS-0053: save() carried an existing file's unknown keys forward
    while stamping this build's version over them, and never looked at the
    version it had read.

    So the same file the read path refuses "rather than guessing at it" was
    guessed at on the way out: an older build produced a file labelled v1
    still carrying v2's keys, the old build then read it, and the new build
    rejected its own settings.

    Unreachable until a version 2 exists, which is exactly why it is cheap
    to hold now. Breaks when an implementer carries keys forward without
    asking what wrote them.
    """
    _write(tmp_path, {"version": 2, "site_folder": "/writer/site",
                      "something_new": "a key this build does not know"})
    settings = Settings(
        site_folder=tmp_path / "site",
        repository="owner/name",
        site_address="https://example.org",
        daily_prompt_filter="dailyprompt-*",
        untouchable=("CNAME",),
        credentials=Credentials(store="keyring",
                                github_account="publishing-key",
                                google_account=None),
        analytics_property_id=None,
    )

    with pytest.raises(SettingsError):
        save(tmp_path, settings)


def test_the_first_save_still_works_with_no_file_to_carry(tmp_path):
    """PRESS-0053's counter-case. The check must look only at a file that is
    THERE: setup's first save has nothing to carry, and refusing it would
    make the app unusable from the start.
    """
    settings = Settings(
        site_folder=tmp_path / "site",
        repository="owner/name",
        site_address="https://example.org",
        daily_prompt_filter="dailyprompt-*",
        untouchable=("CNAME",),
        credentials=Credentials(store="keyring",
                                github_account="publishing-key",
                                google_account=None),
        analytics_property_id=None,
    )

    save(tmp_path, settings)  # the assertion is that this does not raise

    assert (tmp_path / FILE_NAME).exists(), "the first save wrote nothing"


# ------------------------------------------------------------ PRESS-0066 ----
#
# Four review-code findings (2026-08-31). Regression tests, not invariants:
# §4.3's table already requires SettingsError for each of the first three, so
# nothing here asks the module for behaviour the spec does not state.


@pytest.mark.parametrize("version, what", [
    (True, "a JSON boolean"),
    (1.0, "a JSON number that is not the integer"),
])
def test_a_version_that_is_not_the_number_one_is_refused(tmp_path, version, what):
    """§4.3: version absent or not 1 is a SettingsError. The gate compared
    with != alone, and in Python True != 1 and 1.0 != 1 are both False -- so
    both loaded as if the file said 1.

    This sits on the gate protecting every future migration: a file some
    other build wrote would be read as one this build understands.
    """
    _write(tmp_path, _valid_mapping(version=version))

    with pytest.raises(SettingsError):
        load(tmp_path)


@pytest.mark.parametrize("repository", [
    "owner/name?x=y",     # a query string on every GitHub API call
    "owner/name#frag",    # a fragment, which truncates the request
    "owner/name%2fz",     # decoded server-side into another path segment
    "owner/name ",        # trailing space
    "owner/name\tz",      # an embedded tab
])
def test_a_repository_carrying_url_punctuation_is_refused(tmp_path, repository):
    """§4.3: a repository whose SHAPE is not owner/name is a SettingsError.
    The gate only split on the first slash and checked both halves were
    non-empty, so anything without a second slash passed -- and the value
    goes straight into an API URL.

    Neither half of a GitHub name holds anything but letters, digits and
    . _ - , so refusing the rest states the shape rather than guessing it.
    """
    _write(tmp_path, _valid_mapping(repository=repository))

    with pytest.raises(SettingsError):
        load(tmp_path)


def test_a_repository_with_the_punctuation_github_allows_still_loads(tmp_path):
    """The other side of the rule above: a real repository name carries dots,
    dashes and underscores, and refusing those would reject the writer's own
    site -- the default GitHub Pages repository is named for its owner and
    ends in a dot-separated domain.
    """
    _write(tmp_path, _valid_mapping(repository="the-owner_1/owner.github.io"))

    assert load(tmp_path).repository == "the-owner_1/owner.github.io"


@pytest.mark.parametrize("repository", ["owner/..", "../name", "owner/.", "./name"])
def test_a_repository_half_of_dot_or_dotdot_is_refused(tmp_path, repository):
    """§4.3 (PRESS-0171): a half that is "." or ".." is a dot segment in the
    API URL, which can resolve to a different path than the one typed. Every
    character is a name character, so the character check alone passed them.
    """
    _write(tmp_path, _valid_mapping(repository=repository))

    with pytest.raises(SettingsError):
        load(tmp_path)


@pytest.mark.parametrize("repository", ["owner/.github", "a..b/c", ".../x"])
def test_a_repository_half_with_dots_that_is_not_a_dot_segment_loads(tmp_path, repository):
    """The other side of the rule above: only "." and ".." are dot segments, so
    a rule refusing more -- any leading dot, any "..", any all-dot half --
    would reject names that are not. `.github` is a real repository name.
    """
    _write(tmp_path, _valid_mapping(repository=repository))

    assert load(tmp_path).repository == repository


@pytest.mark.parametrize("site_address", [
    "example.org",
    "ftp://example.org",
    "https://",
    "https://example.org/?page=1",
    "https://example.org/#top",
    "https://example.org/a b",
    "https://exämple.org",
    "https://example.org/%7Ewriter",
    "https://user@example.org",
])
def test_a_site_address_that_is_not_an_address_is_refused(tmp_path, site_address):
    """§4.3's site_address row. The address is joined into sitemap.xml and
    robots.txt (PRESS-0008 §4.9), where a query, a fragment, a percent escape,
    whitespace or a non-ASCII host carries an address the site does not
    serve. The refusal names the key and never quotes the value, which
    identifies the site.
    """
    _write(tmp_path, _valid_mapping(site_address=site_address))

    with pytest.raises(SettingsError) as raised:
        load(tmp_path)
    assert "site_address" in str(raised.value)
    assert site_address not in str(raised.value)


@pytest.mark.parametrize("site_address", [
    "https://example.org",
    "https://example.org/",
    "http://example.org:8080",
    "https://owner.github.io/a-journal/",
])
def test_a_site_address_the_builder_can_join_still_loads(tmp_path, site_address):
    """The half that matters: a trailing slash, a port and a project site's
    path all load, so the rule refuses punctuation without refusing his site.
    The save goes into an EMPTY folder: saving over the file it came from
    carries the key through whether or not save() writes it.
    """
    source = tmp_path / "source"
    source.mkdir()
    _write(source, _valid_mapping(site_address=site_address))

    target = tmp_path / "target"
    target.mkdir()
    save(target, load(source))
    reloaded = load(target)
    assert reloaded.site_address == site_address


def test_deeply_nested_json_is_a_typed_failure(tmp_path):
    """§4.3: a file that is not valid JSON is a SettingsError. json.loads
    raises RecursionError on deep nesting, which is not a ValueError, so it
    escaped both arms and left load() raising something in neither of this
    module's families -- the same family as PRESS-0049, far cheaper.
    """
    _write(tmp_path, "[" * 200_000 + "]" * 200_000)

    with pytest.raises(SettingsError):
        load(tmp_path)


def test_a_save_whose_temporary_file_cannot_be_opened_leaks_no_descriptor(
    tmp_path, monkeypatch
):
    """mkstemp hands back a RAW descriptor, and only os.fdopen takes
    ownership of it. Where fdopen itself raised, _discard unlinked the path
    and the descriptor stayed open for the life of the process -- one leaked
    per failed save.
    """
    _write(tmp_path, _valid_mapping())
    settings = load(tmp_path)

    handed = []
    real_mkstemp = tempfile.mkstemp

    def recording_mkstemp(*args, **kwargs):
        handle, path = real_mkstemp(*args, **kwargs)
        handed.append(handle)
        return handle, path

    real_fdopen = os.fdopen

    def refusing_fdopen(fd, mode="r", *args, **kwargs):
        # The save's own read of the file goes through fdopen too; only the
        # temporary's write is refused.
        if "w" not in mode:
            return real_fdopen(fd, mode, *args, **kwargs)
        raise OSError("no descriptors left")

    monkeypatch.setattr(tempfile, "mkstemp", recording_mkstemp)
    monkeypatch.setattr(os, "fdopen", refusing_fdopen)

    with pytest.raises(SettingsError):
        save(tmp_path, settings)

    assert handed, "mkstemp was never reached, so this test proved nothing"
    with pytest.raises(OSError):
        # An open descriptor answers fstat; a closed one raises EBADF.
        os.fstat(handed[0])


@pytest.mark.parametrize("property_id", [
    "G-ABC123DEF4",          # the tag from the site's footer
    "properties/123456789",  # Google's own resource name for it
    "123456789 ",            # a trailing space off a paste
    "12 34",
    "abc",
    "",                      # neither a property id nor a declined dashboard
])
def test_a_property_id_that_is_not_numeric_is_refused(tmp_path, property_id):
    """§4.2 fixes this field as the numeric property id, "not the `G-…`
    tag" -- "a different identifier" that "fails every fetch". §4.3
    type-checked it and stopped, so a pasted tag loaded happily and the
    writer got "Google answered 404" instead of a sentence naming the
    confusion (PRESS-0056).
    """
    _write(tmp_path, _valid_mapping(analytics_property_id=property_id))

    with pytest.raises(SettingsError):
        load(tmp_path)


def test_a_declined_dashboard_still_loads(tmp_path):
    """The other side of that rule. ADR-0005 makes the Google step
    declinable, and §4.2 says the field is optional -- so absent and null
    must both survive the shape check above.
    """
    _write(tmp_path, _valid_mapping(analytics_property_id=None))
    assert load(tmp_path).analytics_property_id is None

    _write(tmp_path, _valid_mapping(analytics_property_id=_ABSENT))
    assert load(tmp_path).analytics_property_id is None


@pytest.mark.parametrize("version", [True, 1.0])
def test_a_save_over_a_version_that_is_not_the_number_one_is_refused(
    tmp_path, version
):
    """§4.2 pins the version test by type as well as value, and §4.4 says
    save()'s gate is that same test. It was not: load() checked both and
    save() compared with != alone, so a file this build cannot read was one
    it would happily overwrite -- relabelled to 1 with its unrecognised keys
    carried forward, which is the PRESS-0053 harm the refusal exists to stop.

    Found by review-contract loop 5 on PRESS-0001, by two lanes.
    """
    source = tmp_path / "source"
    source.mkdir()
    _write(source, _valid_mapping())
    settings = load(source)

    target = tmp_path / "target"
    target.mkdir()
    _write(target, _valid_mapping(version=version, stranger="keep me"))

    with pytest.raises(SettingsError):
        save(target, settings)

    held = json.loads((target / FILE_NAME).read_text(encoding="utf-8"))
    assert held["version"] == version and held["stranger"] == "keep me", (
        f"the refused file was rewritten: version is {held.get('version')!r} "
        f"and the stranger key is {'present' if 'stranger' in held else 'gone'}"
    )


def test_a_saved_file_is_owner_only(tmp_path):
    """INV-8: after save() returns, the settings file is readable and writable
    by its owner and by nobody else.

    The exact mode is asserted, not just that the group and other bits are
    clear: `mode & 0o077 == 0` is true of 0400 and of 0000, so the owner half
    of INV-8 would have had no falsifier and a defensive chmod could breach
    the invariant while staying green.

    The widening half bites for its own reason: a fresh save inherits
    mkstemp's 0600 whatever the code intends, so asserting the first save
    alone passes against an implementation carrying no rule at all.

    Breaks when an implementer opens the target directly, or carries the old
    file's mode onto the new one to preserve what the writer chose.

    Guarded on the CAPABILITY, not the platform: this rule holds only where the
    mount enforces POSIX modes, and os.name cannot see a mount (§5 INV-8)."""
    _require_posix_modes(tmp_path)
    _write(tmp_path, _valid_mapping())
    settings = load(tmp_path)
    target = path_for(tmp_path)

    save(tmp_path, settings)
    mode = os.stat(target).st_mode & 0o777
    assert mode == 0o600, f"a fresh save left mode {mode:#o}, not 0o600"

    os.chmod(target, 0o644)
    save(tmp_path, dataclasses.replace(settings, repository="someone/else.github.io"))
    mode = os.stat(target).st_mode & 0o777
    assert mode == 0o600, f"a save over a widened file left mode {mode:#o}, not 0o600"


def test_the_file_is_read_and_written_as_utf8(tmp_path, monkeypatch):
    """§4.2: the file is UTF-8, read and written, whatever the machine's locale.

    Asserting what the open NAMED rather than the bytes it produced, exactly as
    the line-endings twin does and for the same reason: this suite runs where
    the locale is already UTF-8, so an open that named no encoding produces
    identical bytes here. Only Windows, where the default is cp1252, would show
    the difference -- and that is the harm §4.2 names.

    Breaks when an implementer writes read_text() or open(..., "w") with no
    encoding=, which writes an accented site_folder as cp1252 on Windows and
    leaves it unreadable everywhere else.
    """
    _write(tmp_path, _valid_mapping())

    opens = _watch_opens(monkeypatch)
    try:
        loaded = load(tmp_path)
        save(tmp_path, loaded)
    finally:
        monkeypatch.undo()

    text = [record for record in opens if not record.binary]
    assert text, "no text open was recorded at all -- the watch did not fire"
    unnamed = [
        record for record in text
        if (record.encoding or "").lower().replace("-", "") != "utf8"
    ]
    assert not unnamed, (
        f"load()/save() opened a text file naming encoding "
        f"{[record.encoding for record in unnamed]!r}; §4.2 requires UTF-8 so "
        f"the file does not depend on the machine's locale"
    )


# --- INV-8's notice half (PRESS-0097) --------------------------------------


def _wide_grant(monkeypatch, mode=0o644):
    """Make the descriptor read report a mount that granted more than 0600.

    INV-8's notice half fires on what the filesystem GRANTED, and every
    filesystem the suite runs on grants 0600 -- which is why the owner-only
    test skips on the capability. Patching the read is what makes this branch
    observable here (§5 INV-8).

    os.fdopen and os.replace reach fstat through C rather than through this
    attribute, so patching it touches the mode read and nothing else.
    """
    real = os.fstat

    def reported(fd: int) -> os.stat_result:
        # Only the mode is changed: pytest's own capture reads st_size.
        return os.stat_result((0o100000 | mode, *tuple(real(fd))[1:]))

    monkeypatch.setattr(os, "fstat", reported)
    # The report is POSIX-only by design (§4.5), so on Windows the branch
    # returns before the read; the platform is what a test patches.
    monkeypatch.setattr(settings_module, "_is_windows", lambda: False)


def test_a_wider_grant_is_reported(tmp_path, monkeypatch):
    """INV-8: where the mount granted a mode wider than owner-only, save()
    says so and completes.

    Never skips. The owner-only half skips on the capability, and that
    capability is exactly the case this half fires in -- so without a patched
    read the clause would be unfalsifiable on every machine the suite runs on.

    It completes: Settings holds no secret (§4.5), so refusing would stop the
    writer saving from a memory stick to protect nothing. Credentials refuses
    on the same reading, because what it holds is one."""
    _write(tmp_path, _valid_mapping())
    settings = load(tmp_path)
    _wide_grant(monkeypatch)

    with pytest.warns(SettingsNotice) as caught:
        save(tmp_path, settings)

    target = path_for(tmp_path)
    assert target.is_file(), "the save did not complete"
    assert load(tmp_path) == settings, "the settings did not survive the save"
    said = " ".join(str(each.message) for each in caught)
    assert FILE_NAME.removesuffix(".json") in said or "settings file" in said, (
        f"the notice did not name the file by what it is; it said {said!r}"
    )


def test_the_notice_names_no_path(tmp_path, monkeypatch):
    """INV-8's fifth row: the notice says WHICH file without saying where.

    The other four rows assert only WHETHER a notice fires, so without this
    one INV-8's naming clause cannot fail. It is not hypothetical -- this
    test's own sibling above asserted the opposite until PRESS-0117, that
    the full path WAS in the notice, and a conformer keeping it green
    breached docs/design.md § Logging with the suite silent.

    Breaks when an implementer interpolates the target to say which file,
    which is the obvious way to write the sentence."""
    _write(tmp_path, _valid_mapping())
    settings = load(tmp_path)
    _wide_grant(monkeypatch)

    with pytest.warns(SettingsNotice) as caught:
        save(tmp_path, settings)

    said = " ".join(str(each.message) for each in caught)
    assert str(path_for(tmp_path)) not in said, (
        f"the notice names the settings file's full path: {said!r}. It "
        f"carries his home directory, and the Face renders and logs it."
    )
    assert str(tmp_path) not in said, (
        f"the notice names the folder holding the settings file: {said!r}"
    )


def test_an_ordinary_save_emits_no_notice(tmp_path):
    """INV-8: an ordinary save on a mode-enforcing mount says nothing.

    Not optional. Without it a condition that is inverted, or keyed on
    anything but the grant, warns on every save and the suite stays green."""
    _require_posix_modes(tmp_path)
    _write(tmp_path, _valid_mapping())
    settings = load(tmp_path)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        save(tmp_path, settings)

    notices = [each for each in caught if issubclass(each.category, SettingsNotice)]
    assert not notices, f"an ordinary save said {[str(n.message) for n in notices]}"


def test_a_grant_wider_only_for_the_owner_is_not_reported(tmp_path, monkeypatch):
    """INV-8: the predicate is any GROUP or OTHER bit, not a difference from
    0600.

    The refuting case for the predicate, and the only one that separates the
    two candidates: on 0700 `granted & 0o077` is nothing and `granted != 0o600`
    is true, so a test using 0644 alone passes against either. §4.4 pins
    Credentials' `& 0o077`; `tests/_mode_support.py`'s exact 0600 asks the
    different question of whether the mount enforces modes at all."""
    _write(tmp_path, _valid_mapping())
    settings = load(tmp_path)
    _wide_grant(monkeypatch, mode=0o700)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        save(tmp_path, settings)

    notices = [each for each in caught if issubclass(each.category, SettingsNotice)]
    assert not notices, (
        f"a grant of 0700 is owner-only and said {[str(n.message) for n in notices]}"
    )


def test_no_notice_where_the_platform_is_windows(tmp_path, monkeypatch):
    """INV-8: the notice is suppressed where the platform is Windows.

    §4.4 makes the platform the discriminator, because mkstemp never grants
    0600 there and the grant is therefore identical in the case that must
    notice and the case that must not. The branch is observable here even
    though the Windows behaviour it exists for is not.

    The platform helper is patched rather than os.name: pathlib branches on
    os.name to choose a path class, so setting it strands every Path the save
    is about to make."""
    _write(tmp_path, _valid_mapping())
    settings = load(tmp_path)
    _wide_grant(monkeypatch)
    monkeypatch.setattr(settings_module, "_is_windows", lambda: True)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        save(tmp_path, settings)

    notices = [each for each in caught if issubclass(each.category, SettingsNotice)]
    assert not notices, f"a wide grant on Windows said {[str(n.message) for n in notices]}"
    assert path_for(tmp_path).is_file(), "the save did not complete"


def test_a_save_whose_grant_report_raises_leaks_no_descriptor(tmp_path, monkeypatch):
    """The same leak as PRESS-0066, by the route the wide-grant report opened.

    _report_a_wide_grant runs on the RAW descriptor, before os.fdopen takes
    ownership of it. A caller whose warning filter turns SettingsNotice into an
    error -- `-W error`, or pytest's own `filterwarnings = error` -- makes that
    call raise, and _discard unlinks the path without closing the descriptor.

    Found by a test review on 2026-09-07, one line above the fix that closed
    the first route.
    """
    _write(tmp_path, _valid_mapping())
    settings = load(tmp_path)

    handed = []
    real_mkstemp = tempfile.mkstemp

    def recording_mkstemp(*args, **kwargs):
        handle, path = real_mkstemp(*args, **kwargs)
        handed.append(handle)
        return handle, path

    monkeypatch.setattr(tempfile, "mkstemp", recording_mkstemp)
    _wide_grant(monkeypatch)

    with warnings.catch_warnings():
        warnings.simplefilter("error", SettingsNotice)
        with pytest.raises((SettingsNotice, SettingsError)):
            save(tmp_path, settings)

    # _wide_grant patched os.fstat, and the assertion below calls it -- without
    # this the fake answers and no closed descriptor can ever be observed.
    monkeypatch.undo()
    assert handed, "mkstemp was never reached, so this test proved nothing"
    with pytest.raises(OSError):
        # An open descriptor answers fstat; a closed one raises EBADF.
        os.fstat(handed[0])


# ----------------------------------------------------- PRESS-0021 INV-11 ----

# Each shape refusal, as the key it must name, the file override that makes
# load() refuse, and the Settings field values that make check() refuse. The
# keys are written out rather than read from the module (the FILE_NAME rule
# above): shared, they would compare check() against itself.
_SHAPE_REFUSALS = [
    ("site_folder", {"site_folder": "site"}, {"site_folder": Path("site")}),
    ("repository", {"repository": "ownername"}, {"repository": "ownername"}),
    ("site_address", {"site_address": "ftp://example.org"},
     {"site_address": "ftp://example.org"}),
    ("untouchable", {"untouchable": ["assets/css"]}, {"untouchable": ("assets/css",)}),
    ("untouchable", {"untouchable": [7]}, {"untouchable": (7,)}),
    ("credentials", {"credentials": {"store": "vault", "github_account": "g"}},
     {"credentials": Credentials(store="vault", github_account="g", google_account=None)}),
    ("analytics_property_id", {"analytics_property_id": "G-ABC123"},
     {"analytics_property_id": "G-ABC123"}),
]


@pytest.mark.parametrize(("key", "on_disk", "in_memory"), _SHAPE_REFUSALS)
def test_check_refuses_what_load_refuses(tmp_path, key, on_disk, in_memory):
    """PRESS-0021 INV-11: check() and load() refuse the same shapes, and a
    shape refusal names its key.

    Breaks when a rule is removed from check() but kept inline in load(), or
    when `key` names the wrong field. Setup builds a Settings in memory and
    calls check() on it, so a rule living only in load() lets setup save a
    file the next launch refuses."""
    _write(tmp_path, _valid_mapping())
    valid = load(tmp_path)
    settings_module.check(valid)

    with pytest.raises(SettingsError) as refused:
        settings_module.check(dataclasses.replace(valid, **in_memory))
    assert refused.value.key == key

    _write(tmp_path, _valid_mapping(**on_disk))
    with pytest.raises(SettingsError) as loaded:
        load(tmp_path)
    assert loaded.value.key == key


def test_a_refusal_of_the_file_itself_names_no_key(tmp_path):
    """PRESS-0021 § 4.1: a refusal of the file -- its JSON, its version, a
    missing or mistyped field -- carries `key` None, so setup never reads one
    as a refused answer."""
    for broken in ("{not json", _valid_mapping(version=2),
                   _valid_mapping(repository=_ABSENT), _valid_mapping(site_address=3)):
        _write(tmp_path, broken)
        with pytest.raises(SettingsError) as refused:
            load(tmp_path)
        assert refused.value.key is None, broken


@pytest.mark.parametrize("refusals, written", [(2, True), (50, False)])
def test_a_replace_windows_refuses_for_a_moment_is_retried(tmp_path, monkeypatch,
                                                           refusals, written):
    """PRESS-0159: on Windows, replacing a file another program holds open --
    Defender or the search indexer scanning what was just written -- fails
    with access denied (measured on the Windows box: error 5), where Linux
    succeeds. The Store retries for a moment there (PRESS-0135 #2); the
    settings save had its own os.replace and did not. One still refused
    after the wait is a SettingsError, as before, and nothing was replaced.

    Breaks when the first refusal is final on Windows.
    """
    monkeypatch.setattr(safe_write, "_is_windows", lambda: True)
    monkeypatch.setattr(safe_write.time, "sleep", lambda seconds: None)
    _write(tmp_path, _valid_mapping())
    before = load(tmp_path)
    real = os.replace
    left = [refusals]

    def held(source, target):
        if left[0]:
            left[0] -= 1
            raise PermissionError(13, "Access is denied")
        return real(source, target)

    monkeypatch.setattr(os, "replace", held)
    after = dataclasses.replace(before, repository="someone/else.github.io")
    if written:
        save(tmp_path, after)
    else:
        with pytest.raises(SettingsError):
            save(tmp_path, after)
    monkeypatch.setattr(os, "replace", real)
    assert (load(tmp_path).repository == after.repository) is written


# PRESS-0199 INV-1 (docs/specs/PRESS-0199-counting-code.md § 4.1).


def test_the_measurement_id_is_optional_and_shaped(tmp_path):
    """INV-1. Breaks when an older file fails to load, or a malformed id is
    saved."""
    _write(tmp_path, _valid_mapping())
    older = settings_module.load(tmp_path)
    assert older.measurement_id is None
    for bad in ("UA-1234", "g-abc", "G-", "G-abc"):
        with pytest.raises(settings_module.SettingsError) as refused:
            settings_module.check(dataclasses.replace(older, measurement_id=bad))
        assert refused.value.key == "measurement_id", bad
    settings_module.save(tmp_path, dataclasses.replace(older, measurement_id="G-ABC123"))
    written = json.loads((tmp_path / FILE_NAME).read_text(encoding="utf-8"))
    assert written["measurement_id"] == "G-ABC123"
    assert settings_module.load(tmp_path).measurement_id == "G-ABC123"


# ----------------------------------------------------- PRESS-0213 INV-3 ----


def test_save_retires_only_what_it_is_told(tmp_path):
    """PRESS-0213 INV-3 (docs/specs/PRESS-0213-site-identity.md § 4.2): the
    old site_name is carried through by an ordinary save, and left out only by
    a save told to retire it, so no save but the carry-across can lose a name.

    Breaks when an ordinary save drops the key, or `retire` keeps it."""
    _write(tmp_path, _valid_mapping(site_name="Old"))
    assert settings_module.retired_site_name(tmp_path) == "Old"

    save(tmp_path, load(tmp_path))
    assert json.loads((tmp_path / FILE_NAME).read_text(encoding="utf-8"))["site_name"] == "Old"

    save(tmp_path, load(tmp_path), retire=("site_name",))
    assert "site_name" not in json.loads((tmp_path / FILE_NAME).read_text(encoding="utf-8"))
    assert settings_module.retired_site_name(tmp_path) is None


@pytest.mark.parametrize("on_disk", [" ", "two\nlines", 3, None])
def test_retired_site_name_answers_none_for_what_is_no_name(tmp_path, on_disk):
    """PRESS-0213 § 4.2: no file, or a value the Store would refuse as a
    name, is None, and the function raises nothing."""
    assert settings_module.retired_site_name(tmp_path) is None
    _write(tmp_path, _valid_mapping(site_name=on_disk) if on_disk is not None
           else _valid_mapping())
    assert settings_module.retired_site_name(tmp_path) is None
    (tmp_path / FILE_NAME).write_bytes(b"\xff{not json")
    assert settings_module.retired_site_name(tmp_path) is None


# ---------------------------------------------------------- PRESS-0354 ----


def test_host_defaults_to_github(tmp_path):
    """PRESS-0354 INV-1: a file written before Netlify loads as a GitHub site,
    and loading rewrites nothing. Breaks when `host` becomes required."""
    before = json.dumps(_valid_mapping())
    (tmp_path / FILE_NAME).write_text(before)
    loaded = load(tmp_path)
    assert loaded.host == "github"
    assert loaded.netlify_site is None
    assert loaded.credentials.netlify_account is None
    assert (tmp_path / FILE_NAME).read_text() == before


def test_netlify_site_needs_its_id_and_account(tmp_path):
    """PRESS-0354 INV-1: `check` refuses a Netlify site lacking its site id or
    its keyring account, and takes one with both, with or without a GitHub
    repository. Breaks when a Netlify file with `netlify_site: null` passes."""
    netlify = _valid_mapping(host="netlify", netlify_site="3970e0fe-8564-4903",
                             repository="")
    netlify["credentials"] = dict(netlify["credentials"], netlify_account="netlify-1")
    _write(tmp_path, netlify)
    loaded = load(tmp_path)
    assert (loaded.host, loaded.netlify_site) == ("netlify", "3970e0fe-8564-4903")
    assert loaded.credentials.netlify_account == "netlify-1"
    moved = dataclasses.replace(loaded, repository="owner/owner.github.io")
    settings_module.check(moved)

    for broken, key in (
        (dataclasses.replace(loaded, netlify_site=None), "netlify_site"),
        (dataclasses.replace(loaded, netlify_site="a/../b"), "netlify_site"),
        (dataclasses.replace(loaded, credentials=dataclasses.replace(
            loaded.credentials, netlify_account=None)), "credentials"),
        (dataclasses.replace(loaded, host="gitlab"), "host"),
        (dataclasses.replace(loaded, host="github"), "repository"),
    ):
        with pytest.raises(settings_module.SettingsError) as refused:
            settings_module.check(broken)
        assert refused.value.key == key, broken

    save(tmp_path, moved)
    written = json.loads((tmp_path / FILE_NAME).read_text(encoding="utf-8"))
    assert written["host"] == "netlify"
    assert written["credentials"]["netlify_account"] == "netlify-1"
    assert load(tmp_path) == moved
