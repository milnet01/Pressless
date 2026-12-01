# INV-1..11 for PRESS-0005 (the Store). One test per invariant, named in that
# spec's §5 and §10. Unlabelled: it needs nothing but a temporary directory and
# must run everywhere (§7), unlike the archive round trip, which lives in
# tests/test_store_archive.py because it needs the WordPress export.
#
# Why this exists: docs/specs/PRESS-0005-store.md is the contract.
from __future__ import annotations

import dataclasses
import json
import os
import tempfile
import warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from _durability_watch import _assert_synced_before_replace, _watch_durability
from _mode_support import (
    _require_distinct_case,
    _require_hard_links,
    _require_posix_modes,
)
from _open_watch import _Open, _watch_opens  # noqa: F401 -- _Open documents the record shape

import pressless.store as store_module
from pressless import safe_write
from pressless.store import (
    RECOGNISED_FIELDS,
    Entry,
    SlugInUse,
    StoreError,
    StoreNotice,
    exists,
    list_html,
    list_slugs,
    list_templates,
    move_to_bin,
    path_for,
    publish,
    read,
    unpublish,
    write,
)

# The documented folder names and suffix (§4.1, §4.3), written out here rather
# than imported from the module under test. Sharing the literal would have the
# module compared against itself: PUBLISHED_FOLDER could name anything and
# every assertion below would stay green.
_PUBLISHED = "published"
_DRAFTS = "drafts"
_SUFFIX = ".txt"

# Naive on purpose: §4.2's Date is `YYYY-MM-DD HH:MM:SS` and carries no zone,
# so an aware fixture would be the wrong shape for the format under test.
_A_DATE = datetime(2014, 11, 9, 21, 32, 0)  # noqa: DTZ001 -- see above


def _entry(slug: str = "an-example", **overrides) -> Entry:
    """§4.1's Entry, valid unless an override makes it otherwise."""
    fields = {
        "slug": slug,
        "title": "An example",
        "date": _A_DATE,
        "categories": ("poetry",),
        "tags": ("one", "two"),
        "body": "The body starts here.\n",
        "extra": (),
    }
    fields.update(overrides)
    return Entry(**fields)


def _snapshot(folder: Path) -> dict[str, bytes | None]:
    """Every file and folder under `folder`, by path relative to it: a
    file's bytes, and None for a folder.

    The key set catches a path created or removed -- a folder included, so
    a path function that makes one eagerly is seen (PRESS-0139) -- and the
    bytes catch a file rewritten in place."""
    return {
        str(path.relative_to(folder)): path.read_bytes() if path.is_file() else None
        for path in sorted(folder.rglob("*"))
    }




# --------------------------------------------------------------- INV-1 ----

# INV-1's test is tests/test_store_extras.py::test_store_imports_nothing_forbidden,
# whose forbidden set holds every network module INV-1 names.


# --------------------------------------------------------------- INV-2 ----

_WITH_AN_UNKNOWN_FIELD = (
    "Title: An example\n"
    "Slug: an-example\n"
    "Date: 2014-11-09 21:32:00\n"
    "Categories: poetry\n"
    "Tags: one, two\n"
    "X-Wordpress-Id: 1234\n"
    "\n"
    "The body starts here.\n"
)

# Untidy but parseable by §4.2: no Title line (absent is empty, not an error),
# the fields out of §4.2's order, no space after the list comma, and runs of
# spaces after a colon. Every one of those is something a repairing read would
# rewrite -- which is why INV-2 needs this file. Against a well-formed one
# there is nothing to repair and the assertion stays green whatever read does.
_UNTIDY = (
    "Slug: untidy\n"
    "Date:   2014-11-10 08:05:00\n"
    "Tags: one,two\n"
    "Categories:   poetry\n"
    "X-Untidy:   spaced\n"
    "\n"
    "Body of the untidy one.\n"
)


def test_reading_never_writes(tmp_path, monkeypatch):
    """INV-2: read and list_slugs open no path for writing and leave the
    folder's file list unchanged.

    Breaks when an implementer makes read normalise a header it finds untidy,
    or list_slugs build an index file (§4.4). The cost is S3: a file the writer
    hand-edited is silently rewritten under him, and a Store that repairs on
    read cannot be trusted to have left twelve years of writing alone."""
    published = tmp_path / _PUBLISHED
    published.mkdir()
    (published / ("an-example" + _SUFFIX)).write_text(_WITH_AN_UNKNOWN_FIELD, encoding="utf-8")
    (published / ("untidy" + _SUFFIX)).write_text(_UNTIDY, encoding="utf-8")

    before = _snapshot(tmp_path)

    try:
        opens = _watch_opens(monkeypatch)
        read(published / ("an-example" + _SUFFIX))
        read(published / ("untidy" + _SUFFIX))
        list_slugs(tmp_path, draft=False)
        list_slugs(tmp_path, draft=True)
    finally:
        monkeypatch.undo()

    assert opens, (
        "no filesystem open was recorded at all -- the watch did not fire, so "
        "this test proves nothing about what read() and list_slugs() opened"
    )
    writing = [record for record in opens if record.writes()]
    assert not writing, (
        f"read()/list_slugs() opened {[(r.path, r.mode) for r in writing]!r} "
        f"for writing. §4.4: reading writes nothing -- not a repair, not a "
        f"normalisation, not an index. Expected every open to be read-only"
    )

    after = _snapshot(tmp_path)
    assert sorted(after) == sorted(before), (
        f"the folder's file list changed across a read: before "
        f"{sorted(before)!r}, after {sorted(after)!r}"
    )
    for name, content in before.items():
        assert after[name] == content, (
            f"{name} was rewritten by a read. Expected {content!r}, "
            f"got {after[name]!r}"
        )


# --------------------------------------------------------------- INV-3 ----


def test_write_is_atomic(tmp_path, monkeypatch):
    """INV-3: after a write interrupted before completion, the file on disk is
    the previous one.

    Asserting os.replace's DESTINATION as well as the effect is what pins the
    mechanism (§4.5). Against an implementation that opens the target and
    writes into it the patch never fires, the write completes, and the entry on
    disk is the new one -- so the effect half alone would not bite.

    Breaks when an implementer writes straight into the target: a crash
    mid-save then leaves half an entry where a whole one used to be."""
    previous = _entry(body="The previous body.\n")
    target = write(tmp_path, previous, draft=False)
    before = Path(target).read_bytes()

    calls: list[tuple[str, str]] = []

    def interrupted_replace(src, dst, *args, **kwargs):
        calls.append((os.fspath(src), os.fspath(dst)))
        raise OSError("interrupted before the replace completed")

    monkeypatch.setattr(os, "replace", interrupted_replace)
    # Not a bare Exception: a blind assertion here passes against any failure
    # at all, the stub's NotImplementedError included.
    with pytest.raises((StoreError, OSError)):
        write(tmp_path, _entry(body="The new body.\n"), draft=False)
    monkeypatch.undo()

    assert calls, (
        "write() never reached os.replace -- it wrote into the target "
        "directly, so there is no point at which an interruption leaves the "
        "previous file (§4.5)"
    )
    expected = os.fspath(path_for(tmp_path, previous.slug, draft=False))
    destinations = {destination for _, destination in calls}
    assert destinations == {expected}, (
        f"write() replaced {destinations!r}; §4.5 requires the destination to "
        f"be path_for(folder, slug, draft=False) = {expected!r}"
    )

    assert Path(target).read_bytes() == before, (
        f"after a write interrupted at the replace the file on disk is not the "
        f"previous one. Expected {before!r}, got {Path(target).read_bytes()!r}"
    )
    assert read(target) == previous, (
        f"after an interrupted write read() no longer returns the previous "
        f"entry. Expected {previous!r}, got {read(target)!r}"
    )


# --------------------------------------------------------------- INV-4 ----


def test_unknown_header_fields_survive(tmp_path):
    """INV-4: a header field the Store does not recognise is present and
    byte-identical after a read followed by a write, and two of them keep their
    order relative to each other.

    Breaks when write is built from the dataclass's five known fields alone.
    This is ADR-0001's promise -- nothing dropped, nothing altered -- and it is
    the one an implementation drops without noticing, because every test that
    only round-trips the five recognised fields stays green."""
    source = tmp_path / "source"
    (source / _PUBLISHED).mkdir(parents=True)
    original = (
        "Title: An example\n"
        "Slug: an-example\n"
        "Date: 2014-11-09 21:32:00\n"
        "Categories: poetry\n"
        "Tags: one, two\n"
        "X-Wordpress-Id: 1234\n"
        "X-Comment-Count: 7\n"
        "\n"
        "The body starts here.\n"
    )
    (source / _PUBLISHED / ("an-example" + _SUFFIX)).write_text(original, encoding="utf-8")

    entry = read(source / _PUBLISHED / ("an-example" + _SUFFIX))
    assert entry.extra == (("X-Wordpress-Id", "1234"), ("X-Comment-Count", "7")), (
        f"read() lost or reordered the unrecognised fields. Expected "
        f"(('X-Wordpress-Id', '1234'), ('X-Comment-Count', '7')), got "
        f"{entry.extra!r}"
    )

    destination = tmp_path / "destination"
    destination.mkdir()
    written = Path(write(destination, entry, draft=False))
    raw = written.read_text(encoding="utf-8")

    for name, value in (("X-Wordpress-Id", "1234"), ("X-Comment-Count", "7")):
        assert f"{name}: {value}\n" in raw, (
            f"write() did not carry the unrecognised field {name!r} through "
            f"byte-identically. Expected a line {name + ': ' + value!r} in the "
            f"file, got:\n{raw}"
        )
    assert raw.index("X-Wordpress-Id") < raw.index("X-Comment-Count"), (
        f"two unrecognised fields did not keep their order relative to each "
        f"other (§4.2). Expected X-Wordpress-Id before X-Comment-Count, got:"
        f"\n{raw}"
    )

    again = read(written)
    assert again.extra == entry.extra, (
        f"the unrecognised fields did not survive read->write->read. Expected "
        f"{entry.extra!r}, got {again.extra!r}"
    )


# --------------------------------------------------------------- INV-5 ----


def test_body_survives_a_round_trip(tmp_path):
    """INV-5: a body survives read then write byte-for-byte, including
    consecutive newlines, trailing newlines, a line that looks like a header
    field, and CRLF endings.

    Breaks when an implementer strips, collapses or normalises the body, which
    is S2 broken -- every line break the writer typed is still there. The
    'Looks: like a field' line is what catches a parser that goes on reading
    the header past the blank line (§4.2).

    The CRLF case is what separates this rule from INV-6, which is about the
    bytes the Store WRITES: §4.2 reads a file a Windows editor re-saved, so a
    CRLF body is reachable rather than hypothetical, and it must come back
    unconverted rather than normalised to LF."""
    bodies = {
        "no trailing newline": (
            "First line.\n"
            "\n"
            "Looks: like a field\n"
            "\n"
            "\n"
            "Last line with no trailing newline."
        ),
        "two trailing newlines": (
            "First line.\n"
            "Looks: like a field\n"
            "\n"
            "Last line.\n"
            "\n"
        ),
        "CRLF endings": (
            "First line.\r\n"
            "\r\n"
            "Looks: like a field\r\n"
            "\r\n"
            "Last line.\r\n"
        ),
    }

    for index, (case, body) in enumerate(bodies.items()):
        slug = f"round-trip-{index}"
        written = Path(write(tmp_path, _entry(slug=slug, body=body), draft=False))
        first = read(written)
        assert first.body == body, (
            f"{case}: the body did not survive write->read. Expected "
            f"{body!r}, got {first.body!r}"
        )

        rewritten = Path(write(tmp_path, first, draft=False))
        second = read(rewritten)
        assert second.body == body, (
            f"{case}: the body did not survive a second round trip. Expected "
            f"{body!r}, got {second.body!r}"
        )


# --------------------------------------------------------------- INV-6 ----


def test_written_bytes_are_utf8_lf(tmp_path, monkeypatch):
    """INV-6: files are written UTF-8 with LF line endings whatever the
    platform's defaults.

    Two halves, and the spec requires both. The newline lives in the BODY:
    INV-9 refuses one in a title, so a fixture putting it there could never
    reach its assertion.

    The byte half cannot catch the defect on this platform, and that was
    measured rather than reasoned (§5 INV-6): on Linux the unnamed defaults are
    already UTF-8 and LF, so an implementation that names neither produces
    identical bytes and the test goes green against exactly the code it exists
    to reject. It is Windows that would write CRLF in cp1252. Asserting the
    OPEN CALL is what makes the invariant bite on the platform the suite has --
    do not simplify this back to bytes alone."""
    entry = _entry(
        slug="accented",
        title="Un été à Paris",
        body="Première ligne\nDeuxième ligne\nTroisième ligne\n",
    )

    try:
        opens = _watch_opens(monkeypatch)
        written = Path(write(tmp_path, entry, draft=False))
    finally:
        monkeypatch.undo()

    raw = written.read_bytes()
    assert b"\r" not in raw, (
        f"the written file carries a carriage return, so its line endings are "
        f"not LF (§4.2). Expected no b'\\r' anywhere, got {raw!r}"
    )
    assert entry.title.encode("utf-8") in raw, (
        f"the accented title is not in the file as UTF-8. Expected "
        f"{entry.title.encode('utf-8')!r} in the bytes, got {raw!r}"
    )
    assert entry.body.encode("utf-8") in raw, (
        f"the accented body is not in the file as UTF-8, or its line breaks "
        f"were altered. Expected {entry.body.encode('utf-8')!r} in the bytes, "
        f"got {raw!r}"
    )

    writing = [record for record in opens if record.writes()]
    assert writing, (
        "write() performed no recorded open at all, so nothing here shows how "
        "the file was opened -- the watch did not fire"
    )
    unnamed = [
        record for record in writing
        if not record.binary
        and (
            (record.encoding or "").lower().replace("-", "") != "utf8"
            or record.newline not in ("\n", "")
        )
    ]
    assert not unnamed, (
        f"write() opened a file in text mode without naming UTF-8 and an "
        f"explicit newline: {[(r.path, r.mode, r.encoding, r.newline) for r in unnamed]!r}. "
        f"Expected encoding='utf-8' and newline='\\n' (or '') on every text "
        f"write. On Linux the unnamed defaults produce the right bytes anyway; "
        f"on Windows they produce CRLF in cp1252 (§4.2)"
    )


# --------------------------------------------------------------- INV-7 ----


def test_a_draft_never_reaches_published(tmp_path):
    """INV-7: list_slugs(folder, draft=False) never returns a slug whose file
    is in the drafts folder, and write(..., draft=True) never creates a file
    under published/.

    Breaks when the two folders are collapsed into one with a header field, or
    when publish copies rather than moves and leaves the draft behind. This is
    where S7 starts: the worst failure this project has is an unfinished poem
    on the live site with nobody noticing."""
    _require_hard_links(tmp_path)
    slug = "unfinished"
    written = Path(write(tmp_path, _entry(slug=slug), draft=True))

    assert written == tmp_path / _DRAFTS / (slug + _SUFFIX), (
        f"write(draft=True) put the file at {written!r}; §4.3 requires "
        f"{tmp_path / _DRAFTS / (slug + _SUFFIX)!r}"
    )
    assert not (tmp_path / _PUBLISHED / (slug + _SUFFIX)).exists(), (
        f"write(draft=True) created a file under {_PUBLISHED}/ as well -- the "
        f"drafts folder is not the only place a draft may sit (§4.3)"
    )
    assert slug not in list_slugs(tmp_path, draft=False), (
        f"list_slugs(draft=False) returned {slug!r}, whose only file is in "
        f"{_DRAFTS}/. Expected it absent, got {list_slugs(tmp_path, draft=False)!r}"
    )
    assert slug in list_slugs(tmp_path, draft=True), (
        f"list_slugs(draft=True) did not return {slug!r}, which was just "
        f"written as a draft. Got {list_slugs(tmp_path, draft=True)!r}"
    )

    # Second phase: this is what catches a publish that COPIES. The first
    # cannot, because nothing has moved yet (§5 INV-7).
    moved = Path(publish(tmp_path, slug))
    assert moved == tmp_path / _PUBLISHED / (slug + _SUFFIX), (
        f"publish() returned {moved!r}; §4.3 requires "
        f"{tmp_path / _PUBLISHED / (slug + _SUFFIX)!r}"
    )
    assert not (tmp_path / _DRAFTS / (slug + _SUFFIX)).exists(), (
        f"after publish() the drafts folder still holds {slug + _SUFFIX!r} -- "
        f"publish copied rather than moved, so the draft is still there to be "
        f"published again (§4.1)"
    )
    assert slug not in list_slugs(tmp_path, draft=True), (
        f"after publish() list_slugs(draft=True) still returns {slug!r}. Got "
        f"{list_slugs(tmp_path, draft=True)!r}"
    )
    assert slug in list_slugs(tmp_path, draft=False), (
        f"after publish() list_slugs(draft=False) does not return {slug!r}. "
        f"Got {list_slugs(tmp_path, draft=False)!r}"
    )


# --------------------------------------------------------------- INV-8 ----

# §4.2's five names, in §4.2's order, and §4.1's Entry fields. Written out here
# rather than imported: sharing the literal with the module would have the
# module compared against itself, and RECOGNISED_FIELDS could then name
# anything at all and stay green.
_RECOGNISED_FIELDS = ("Title", "Slug", "Date", "Categories", "Tags")
_ENTRY_FIELDS = {"slug", "title", "date", "categories", "tags", "body", "extra"}


def test_field_names_are_the_documented_set():
    """INV-8: RECOGNISED_FIELDS is exactly the five names §4.2 lists, in that
    order, and Entry's field names are exactly the set §4.1 lists.

    Stated as the whole set rather than as "no extra field": that form passes
    against every file that happens not to have one, so only a rule about the
    set itself fails when a sixth is added. Breaks when someone adds a field,
    which changes the file format three other items bind to and which the 1.0
    promise says stays readable for ever (§2).

    This test passes against the stub by design (§7)."""
    assert tuple(RECOGNISED_FIELDS) == _RECOGNISED_FIELDS, (
        f"RECOGNISED_FIELDS is {tuple(RECOGNISED_FIELDS)!r}, not §4.2's five "
        f"names in order {_RECOGNISED_FIELDS!r}"
    )
    actual = {field.name for field in dataclasses.fields(Entry)}
    assert actual == _ENTRY_FIELDS, (
        f"Entry's fields are {sorted(actual)!r}, not §4.1's set "
        f"{sorted(_ENTRY_FIELDS)!r}"
    )


# --------------------------------------------------------------- INV-9 ----


def test_a_value_that_would_break_the_format_is_refused(tmp_path):
    """INV-9: a value the format or the file system cannot carry is refused
    with StoreError and NOTHING IS WRITTEN.

    The written-nothing half is the load-bearing one: raising after a partial
    write leaves a file the next read cannot parse, so every case below asserts
    the folder is byte-for-byte unchanged afterwards.

    Date needs TWO cases pointing opposite ways, because being a datetime
    refuses neither of the things the format cannot hold: a zone is refused,
    a fraction of a second is truncated and read back at whole seconds. The
    second is what stops the rule being met by refusing every datetime the
    format cannot hold exactly, which would reject datetime.now().

    The positive cases are the opposite direction generally, and are what stop
    the rule being widened into one Import cannot satisfy: a comma in a TITLE
    is ordinary, the header runs to the end of the line, and archive titles
    carry commas.

    Breaks when an implementer writes the value anyway, which splits a category
    on the next read or writes a file outside the folder the Store was handed."""
    (tmp_path / _PUBLISHED).mkdir()
    (tmp_path / _DRAFTS).mkdir()
    (tmp_path / _PUBLISHED / ("an-example" + _SUFFIX)).write_text(
        _WITH_AN_UNKNOWN_FIELD, encoding="utf-8"
    )
    before = _snapshot(tmp_path)

    refused = {
        # A newline in each of the four string-valued header fields ...
        "newline in title": _entry(title="Two\nlines"),
        "newline in slug": _entry(slug="two\nlines"),
        "newline in a category": _entry(categories=("po\netry",)),
        "newline in a tag": _entry(tags=("one", "t\nwo")),
        # ... and in an unrecognised one, which §4.2 reaches deliberately:
        # writing back a field the next read cannot parse breaks ADR-0001's
        # promise in the act of keeping it.
        "newline in an extra field's value": _entry(extra=(("X-Note", "two\nlines"),)),
        "newline in an extra field's name": _entry(extra=(("X-\nNote", "one line"),)),
        # A comma in the two list fields, which the next read would split.
        "comma in a category": _entry(categories=("poetry, prose",)),
        "comma in a tag": _entry(tags=("one, two",)),
        # A list value the next read changes: an empty one is dropped and a
        # padded one is stripped (PRESS-0162, L1.2).
        "empty category": _entry(categories=("",)),
        "space-padded tag": _entry(tags=(" sea",)),
        # A slug outside a-z, 0-9 and -, the empty slug included. Unpinned,
        # a slug writes outside the handed folder (§4.2).
        "slug with a path separator": _entry(slug="../escape"),
        "slug with an upper-case letter": _entry(slug="An-Example"),
        "empty slug": _entry(slug=""),
        # A name Windows reserves as a device, refused on every system
        # (§4.2). Windows resolves it whatever the extension, so there the
        # write reaches the null device and the entry is silently gone --
        # which is worse than a refusal, and why the rule is not per-system.
        "slug reserved as a device name": _entry(slug="nul"),
        # A body UTF-8 cannot encode. The refusal comes from the write
        # itself rather than from the up-front check, so this is the one
        # case that proves the invariant holds on that route too
        # (PRESS-0067 item 5).
        "lone surrogate in the body": _entry(body="a lone \ud800 surrogate"),
        # A Date carrying a zone. §4.2's format has no offset field, so
        # writing one drops it in silence and stores a wall clock from
        # somewhere else (PRESS-0067 item 6).
        "date carrying a zone": _entry(
            date=datetime(2014, 11, 9, 21, 32, 0, tzinfo=timezone(timedelta(hours=2)))
        ),
    }

    failures: list[str] = []
    for case, entry in refused.items():
        try:
            write(tmp_path, entry, draft=False)
        except StoreError:
            pass
        except Exception as exc:  # noqa: BLE001 -- reported, never swallowed
            failures.append(
                f"{case}: write() raised {exc!r}; expected StoreError"
            )
        else:
            failures.append(
                f"{case}: write() accepted the value; expected StoreError"
            )
        after = _snapshot(tmp_path)
        if after != before:
            failures.append(
                f"{case}: the folder changed although the value was refused. "
                f"Expected {sorted(before)!r} with unchanged bytes, got "
                f"{sorted(after)!r}"
            )
    assert not failures, "INV-9 breaches:\n" + "\n".join(failures)

    # The positive case. A comma in a title is written unchanged.
    with_a_comma = _entry(slug="comma-title", title="Yes, a comma")
    written = Path(write(tmp_path, with_a_comma, draft=False))
    assert read(written).title == with_a_comma.title, (
        f"a title carrying a comma did not survive a round trip. Expected "
        f"{with_a_comma.title!r}, got {read(written).title!r}"
    )

    # The other positive case, and it points the opposite way to the zone
    # case above: §4.2 truncates a fraction of a second rather than
    # refusing it, because refusing it would reject datetime.now() -- the
    # value the Face has when the writer saves. Without this the rule
    # could be met by refusing every datetime the format cannot hold
    # exactly, which is what §4.2 rules out.
    with_microseconds = _entry(
        slug="microseconds", date=datetime(2014, 11, 9, 21, 32, 0, 123456)
    )
    at_whole_seconds = Path(write(tmp_path, with_microseconds, draft=False))
    assert read(at_whole_seconds).date == with_microseconds.date.replace(microsecond=0), (
        f"a Date carrying microseconds was not written and read back at whole "
        f"seconds. Expected "
        f"{with_microseconds.date.replace(microsecond=0)!r}, got "
        f"{read(at_whole_seconds).date!r}"
    )


def test_an_interruption_is_not_dressed_up_as_a_store_error(tmp_path, monkeypatch):
    """The counter-case to INV-9's widening (PRESS-0067 item 5).

    INV-9 requires StoreError for a value the format cannot carry, and the
    write catches UnicodeError to keep that promise on the encode route. The
    cheapest way to pass that is to catch everything, which would turn a
    Ctrl-C mid-save into a StoreError -- an interruption the writer caused,
    reported as a fault in his entry. So this asserts the other direction:
    what is not a format failure still escapes as itself, and the temporary
    file is discarded either way.

    Breaks when the BaseException clause raises StoreError instead of
    re-raising, which no INV-9 case can see."""
    (tmp_path / _PUBLISHED).mkdir()
    before = _snapshot(tmp_path)

    def interrupted_replace(src, dst, *args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(os, "replace", interrupted_replace)
    with pytest.raises(KeyboardInterrupt):
        write(tmp_path, _entry(), draft=False)
    monkeypatch.undo()

    assert _snapshot(tmp_path) == before, (
        f"an interrupted write left something behind. Expected "
        f"{sorted(before)!r}, got {sorted(_snapshot(tmp_path))!r}"
    )


# -------------------------------------------------------------- INV-10 ----


def test_a_move_never_overwrites(tmp_path):
    """INV-10: neither publish nor unpublish overwrites a file at its
    destination: given a slug held in both folders, each raises SlugInUse,
    moves nothing, and leaves both files byte-identical.

    Comparing BOTH files' bytes before and after is what makes it bite:
    asserting the exception alone passes against an implementation that raises
    after moving, and the entry at the destination is then already gone.

    Breaks when a move is written as os.replace, which is what §4.5 prescribes
    for write and is silent about a destination that exists. §3 decision 5's
    Store-wide uniqueness rule is what this enforces at the one place the Store
    can see a collision."""
    slug = "held-in-both"
    as_draft = Path(write(tmp_path, _entry(slug=slug, body="The draft body.\n"), draft=True))
    as_published = Path(
        write(tmp_path, _entry(slug=slug, body="The published body.\n"), draft=False)
    )
    draft_before = as_draft.read_bytes()
    published_before = as_published.read_bytes()
    assert draft_before != published_before, (
        "the fixture's two files are identical, so a move that overwrote one "
        "with the other would leave no trace -- this test would prove nothing"
    )

    for direction, move in (("publish", publish), ("unpublish", unpublish)):
        with pytest.raises(SlugInUse):
            move(tmp_path, slug)
        assert as_draft.exists(), (
            f"{direction}() removed the drafts file although the destination "
            f"was occupied (§6). Expected {as_draft!r} to still be there"
        )
        assert as_published.exists(), (
            f"{direction}() removed the published file although the "
            f"destination was occupied (§6). Expected {as_published!r} to "
            f"still be there"
        )
        assert as_draft.read_bytes() == draft_before, (
            f"{direction}() altered the drafts file. Expected "
            f"{draft_before!r}, got {as_draft.read_bytes()!r}"
        )
        assert as_published.read_bytes() == published_before, (
            f"{direction}() altered the published file. Expected "
            f"{published_before!r}, got {as_published.read_bytes()!r}"
        )


# ------------------------------------------------------------ PRESS-0039 ----


def test_write_reaches_the_disk_before_the_rename(tmp_path, monkeypatch):
    """§4.5 and INV-9's "the previous file rather than half a new one" must
    hold against a power loss, not only against an exception.

    Asserting the ORDER is the whole test: the file left on disk is identical
    whether or not the temporary was synced, so nothing read back can tell a
    durable write from one whose blocks are still in the kernel's cache.

    Breaks when write() renames an unsynced temporary, which can leave an empty
    entry where §4.5 promises the previous one.
    """
    events = _watch_durability(monkeypatch)
    try:
        write(tmp_path, _entry(body="The new body.\n"), draft=False)
    finally:
        monkeypatch.undo()

    _assert_synced_before_replace(events, "write()")


# ------------------------------------------------------------ PRESS-0047 ----

# The same entry a Windows editor leaves behind: every line break CRLF. The
# body deliberately carries a paragraph break of its own, so the file holds
# more than one "\r\n\r\n" and a reader that takes the wrong one is visible.
_CRLF_ENTRY = (
    "Title: An example\r\n"
    "Slug: an-example\r\n"
    "Date: 2014-11-09 21:32:00\r\n"
    "Categories: poetry\r\n"
    "Tags: one, two\r\n"
    "X-Wordpress-Id: 1234\r\n"
    "\r\n"
    "The body starts here.\r\n"
    "\r\n"
    "And continues.\r\n"
)

# LF header, CRLF inside the body: the shape that punishes a reader which
# looks for "\r\n\r\n" first rather than for whichever break comes first.
_MIXED_ENTRY = (
    "Title: An example\n"
    "Slug: an-example\n"
    "Date: 2014-11-09 21:32:00\n"
    "\n"
    "The body starts here.\r\n"
    "\r\n"
    "And continues.\r\n"
)


def _put(folder: Path, text: str, slug: str = "an-example") -> Path:
    """Write an entry file byte for byte, so no newline translation reaches
    the fixture on its way to disk."""
    published = folder / _PUBLISHED
    published.mkdir(exist_ok=True)
    target = published / (slug + _SUFFIX)
    target.write_bytes(text.encode("utf-8"))
    return target


def test_an_entry_with_windows_line_endings_reads(tmp_path):
    """§4.2's blank line ends the header, and a Windows editor spells that
    line "\\r\\n\\r\\n" -- which contains no "\\n\\n" at all.

    S3 invites the writer to open his entries without Pressless, and the app
    ships on Windows, so an editor that normalises on save turned his own
    entry into a file the Store rejected, with a message naming a blank line
    that is plainly there (PRESS-0047).

    The body is asserted byte for byte, because INV-5 keeps every line break
    he typed: reading a CRLF file must not quietly convert his body to LF.

    Breaks when the header separator is looked for as "\\n\\n" alone.
    """
    entry = read(_put(tmp_path, _CRLF_ENTRY))

    assert entry.slug == "an-example"
    assert entry.title == "An example"
    assert entry.date == _A_DATE
    assert entry.categories == ("poetry",)
    assert entry.tags == ("one", "two"), (
        f"the last header field before the blank line lost its value to the "
        f"carriage return: got {entry.tags!r}"
    )
    assert entry.extra == (("X-Wordpress-Id", "1234"),), (
        f"the unrecognised field did not survive a CRLF file: {entry.extra!r}"
    )
    assert entry.body == "The body starts here.\r\n\r\nAnd continues.\r\n", (
        f"the body came back as {entry.body!r}. INV-5 keeps every line break "
        f"the writer typed, so a CRLF body stays CRLF -- and the header's own "
        f"blank line is the one that must be consumed, not a later one"
    )


def test_a_body_of_its_own_line_endings_does_not_end_the_header(tmp_path):
    """The header ends at the FIRST blank line, whichever way it is spelled.

    This guards the fix rather than the defect: an LF file whose body happens
    to contain "\\r\\n\\r\\n" reads correctly today, and a reader that looked
    for the Windows spelling first would split inside the body and report a
    header line with no colon. Proved by mutation rather than by a red run,
    because the mistake it names does not exist until the fix is written.

    Breaks when the two spellings are tried in a fixed order instead of the
    earlier one winning.
    """
    entry = read(_put(tmp_path, _MIXED_ENTRY))

    assert entry.slug == "an-example"
    assert entry.body == "The body starts here.\r\n\r\nAnd continues.\r\n", (
        f"the body came back as {entry.body!r}; the header ends at its own "
        f"blank line and the body's paragraph break belongs to the body"
    )


def test_a_move_takes_the_windows_route_where_the_platform_is_windows(
    tmp_path, monkeypatch
):
    """PRESS-0129: a move chooses its route through `safe_write._is_windows()`,
    the one platform signal a test can set (§4.5, PRESS-0302), so the Windows
    route runs on Linux too.

    Breaks when: the move branches on `os.name` again, which a test cannot
    patch without stranding every Path, so only Windows CI could reach it.
    """
    write(tmp_path, _entry(slug="moved"), draft=True)
    monkeypatch.setattr(safe_write, "_is_windows", lambda: True)
    renamed = []
    real_rename = os.rename
    monkeypatch.setattr(os, "rename", lambda a, b: (renamed.append(b), real_rename(a, b)))

    def no_link(*args):
        raise AssertionError("the POSIX route ran where the platform is Windows")

    monkeypatch.setattr(os, "link", no_link)

    target = publish(tmp_path, "moved")

    assert renamed == [target], f"the move made these renames: {renamed!r}"


def test_one_windows_check_gives_a_move_its_rename_and_its_retry(
    tmp_path, monkeypatch
):
    """PRESS-0302: the move's Windows rename and the retry around it read the
    same platform check, safe_write's. Patching that one check alone takes
    the rename route, and a scanner's brief refusal of the rename is retried.

    Breaks when the move branches on a check of its own again: patching one
    then gives the rename without its retry, or the retry with no rename.
    """
    write(tmp_path, _entry(slug="moved"), draft=True)
    monkeypatch.setattr(safe_write, "_is_windows", lambda: True)
    monkeypatch.setattr(safe_write.time, "sleep", lambda seconds: None)
    renamed = []
    real_rename = os.rename

    def held_once(source, target):
        renamed.append(target)
        if len(renamed) == 1:
            raise PermissionError(13, "Access is denied")
        return real_rename(source, target)

    monkeypatch.setattr(os, "rename", held_once)

    target = publish(tmp_path, "moved")

    assert renamed == [target, target], (
        f"the move made these renames: {renamed!r}; expected one refused "
        f"rename and its retry"
    )
    assert target.is_file()


# ------------------------------------------------------------ PRESS-0067 ----


def test_a_move_refuses_even_when_the_check_cannot_see_the_destination(
    tmp_path, monkeypatch
):
    """INV-10 again, this time against the window between the check and the
    move rather than against the ordinary case.

    _move asked `target.exists()` and then called os.replace, which is silent
    about a destination that exists. A check is not a guarantee: §6 names a
    second copy of the app as a real case, and between the two calls that copy
    -- or a hand copy -- can create the destination, after which the rename
    destroys it. INV-10 says that cannot happen.

    The window is simulated rather than raced, so the test is deterministic:
    the destination is on disk throughout, and only the check is blinded to
    it. An implementation that refuses in the operation itself passes; one
    that relies on the check does not.

    Breaks when the refusal is the exists() check rather than the move.
    """
    _require_hard_links(tmp_path)
    slug = "held-in-both"
    as_draft = Path(write(tmp_path, _entry(slug=slug, body="The draft body.\n"), draft=True))
    as_published = Path(
        write(tmp_path, _entry(slug=slug, body="The published body.\n"), draft=False)
    )
    draft_before = as_draft.read_bytes()
    published_before = as_published.read_bytes()
    assert draft_before != published_before, (
        "the fixture's two files are identical, so an overwrite would leave "
        "no trace and this test would prove nothing"
    )

    real_exists = Path.exists

    def blind_to_the_destination(self, *args, **kwargs):
        if self == as_published:
            return False
        return real_exists(self, *args, **kwargs)

    monkeypatch.setattr(Path, "exists", blind_to_the_destination)
    try:
        with pytest.raises(SlugInUse):
            publish(tmp_path, slug)
    finally:
        monkeypatch.undo()

    assert as_published.read_bytes() == published_before, (
        "publish() overwrote the published entry once the exists() check was "
        "blinded to it. INV-10's refusal has to be made by the move itself, "
        "because the check cannot see what appears after it returns"
    )
    assert as_draft.read_bytes() == draft_before, (
        "publish() consumed the drafts file although nothing was published"
    )


def test_a_file_named_only_the_suffix_is_not_a_slug(tmp_path):
    """list_slugs reads a slug off a file name by removing the suffix, and a
    file named exactly ".txt" leaves nothing behind.

    The empty string is not a legal slug, so every caller that round-trips a
    listing back through path_for raises on it -- a stray file in his own
    folder breaking a listing he did not ask about.

    Breaks when the suffix is stripped without checking that a name remains.
    """
    published = tmp_path / _PUBLISHED
    published.mkdir()
    (published / _SUFFIX).write_text("not an entry\n", encoding="utf-8")
    write(tmp_path, _entry(slug="a-real-entry"), draft=False)

    with pytest.warns(StoreNotice):   # the stray name is named; asserted at INV-12
        listed = list_slugs(tmp_path, draft=False)

    assert "" not in listed, (
        f"list_slugs returned an empty slug: {listed!r}. path_for refuses it, "
        f"so the listing cannot be handed back to the Store"
    )
    assert listed == ("a-real-entry",), (
        f"expected the real entry alone; got {listed!r}"
    )


# ------------------------------------------------- PRESS-0067 items 2, 3 ----


def test_every_windows_device_name_is_refused_and_near_misses_are_not(tmp_path):
    """§4.2: the reserved device names are refused on every system.

    The whole set, because a rule tested on one member passes against an
    implementation that hard-codes that member. The near misses matter as
    much: refuse too widely and an ordinary title stops being addressable.

    Breaks when the name rule is the character set alone, which admits every
    one of these -- and on Windows the write then reaches the device rather
    than failing, so the entry is gone with nothing said.
    """
    reserved = ["con", "prn", "aux", "nul"]
    reserved += [f"com{n}" for n in range(1, 10)]
    reserved += [f"lpt{n}" for n in range(1, 10)]

    accepted = []
    for slug in reserved:
        try:
            write(tmp_path, _entry(slug=slug), draft=False)
        except StoreError:
            continue
        accepted.append(slug)
    assert not accepted, (
        f"these reserved device names were accepted as slugs: {accepted!r}. "
        f"On Windows a file so named is not a file, so the entry is lost"
    )

    # Not reserved, and each is a name a real title could resolve to.
    for slug in ("nul-thoughts", "com10", "console", "aux-verb", "lpt", "con-fusion"):
        write(tmp_path, _entry(slug=slug), draft=False)


def test_a_reserved_name_is_refused_before_anything_is_written(tmp_path):
    """§4.2's refusal reaches `path_for` and `exists`, not only `write`.

    §4.1 has PRESS-0012 ask `exists` about a name the writer typed and
    PRESS-0007 ask it about a resolved one, so a refusal that fired only in
    `write` would let a caller act on an address that can never hold a file.

    Breaks when the check is added to `write` rather than to the one place a
    name becomes a path.
    """
    (tmp_path / _PUBLISHED).mkdir()
    before = _snapshot(tmp_path)

    with pytest.raises(StoreError):
        path_for(tmp_path, "nul", draft=False)
    with pytest.raises(StoreError):
        exists(tmp_path, "aux")

    assert _snapshot(tmp_path) == before, "a refused name left something behind"


def test_the_suffix_is_matched_ignoring_case_and_the_two_views_agree(tmp_path):
    """§4.3: `list_slugs` and `exists` match the suffix ignoring case, and a
    slug two files claim is returned once.

    The two are asserted TOGETHER because the defect was never in either
    alone -- it was the pair disagreeing about whether an address was taken.
    Checking one would pass against an implementation that fixed it and left
    the other composing `.txt` exactly.

    Breaks when the suffix is compared with `endswith` on the raw name, and
    when a case-folded listing collects into a list rather than a set.
    """
    published = tmp_path / _PUBLISHED
    published.mkdir()
    (published / ("hand-renamed" + _SUFFIX.upper())).write_text(
        _WITH_AN_UNKNOWN_FIELD.replace("an-example", "hand-renamed"), encoding="utf-8"
    )
    write(tmp_path, _entry(slug="ordinary"), draft=False)

    listed = list_slugs(tmp_path, draft=False)
    assert "hand-renamed" in listed, (
        f"a file ending {_SUFFIX.upper()} was not listed: {listed!r}. §4.3 "
        f"matches the suffix ignoring case, so the Store can see a file the "
        f"writer's editor renamed"
    )
    assert exists(tmp_path, "hand-renamed"), (
        "list_slugs sees the file and exists does not, which is the "
        "disagreement §4.3 exists to remove"
    )
    assert exists(tmp_path, "ordinary") and "ordinary" in listed


def test_two_files_claiming_one_slug_return_it_once(tmp_path):
    """§4.3, third claim: two files differing only in the suffix's case
    name one slug, and it is returned once.

    Reachable on Linux only and never produced by the Store -- it needs a
    file the writer renamed himself.

    Split out of the test above by PRESS-0109 rather than skipped inside
    it. A case-folding mount -- every Windows and macOS default -- makes
    the second write land on the first file, so only one exists and the
    count holds whatever the code does. Skipping mid-test would have taken
    the two suffix assertions above down with it, on exactly the platform
    whose editors rename a file to .TXT.

    Breaks when a case-folded listing collects into a list rather than a
    set. MEASURED live here: removing the de-duplication is caught.
    """
    _require_distinct_case(tmp_path)
    published = tmp_path / _PUBLISHED
    published.mkdir()
    write(tmp_path, _entry(slug="ordinary"), draft=False)
    (published / ("ordinary" + _SUFFIX.upper())).write_text(
        _WITH_AN_UNKNOWN_FIELD.replace("an-example", "ordinary"), encoding="utf-8"
    )

    again = list_slugs(tmp_path, draft=False)
    assert again.count("ordinary") == 1, (
        f"two files differing only in the suffix's case returned the slug "
        f"{again.count('ordinary')} times: {again!r}"
    )


# ------------------------------------------------------------ PRESS-0048 ----


@pytest.mark.parametrize("name", ["A:B", "Mood: today"])
def test_a_colon_in_an_extra_name_is_refused(tmp_path, name):
    """PRESS-0048 item 1: a colon is what separates a name from its value, so
    an extra field carrying one is read back split at the first colon.

    Measured before the fix: extra=(("A:B", "v"),) was written as "A:B: v"
    and read back as ("A", "B: v"). Silent -- the write succeeded.
    """
    before = _snapshot(tmp_path)

    with pytest.raises(StoreError):
        write(tmp_path, _entry(extra=((name, "a value"),)), draft=False)

    assert _snapshot(tmp_path) == before, (
        "the entry was refused but something was written anyway; INV-9 "
        "requires the refusal to come before any write"
    )


@pytest.mark.parametrize("name", RECOGNISED_FIELDS)
def test_an_extra_named_like_a_real_field_is_refused(tmp_path, name):
    """PRESS-0048 item 2, the worst of the three: read()'s loop is last-wins,
    so an extra field named like a recognised one REPLACES the entry's own
    value and then disappears.

    Measured before the fix: Entry(title="Real", extra=(("Title","Other"),))
    read back with title='Other' and extra=(). With "Slug" the file became
    permanently unreadable, because the stem check then disagrees with the
    header.

    Parametrized over the real list rather than a copy of it: a field added
    to the format must be refused here too, and a hand-written list would go
    quietly out of date.

    Breaks when an implementer checks the name for line breaks only, which
    is what the guard did.
    """
    before = _snapshot(tmp_path)

    with pytest.raises(StoreError):
        write(tmp_path, _entry(title="the writer's own title",
                               extra=((name, "something else"),)), draft=False)

    assert _snapshot(tmp_path) == before, (
        "nothing may be written when the entry is refused"
    )


def test_an_extra_name_that_is_only_spaces_is_refused(tmp_path):
    """PRESS-0048: a name with nothing in it but whitespace writes a header
    line with nothing before the colon, which reads back as a field named ''.
    """
    with pytest.raises(StoreError):
        write(tmp_path, _entry(extra=(("   ", "a value"),)), draft=False)


def test_a_header_name_is_matched_with_its_spaces_ignored(tmp_path):
    """PRESS-0048 item 3: matching was exact, so " Title: x" missed Title,
    routed to extra, and left the entry with an EMPTY title -- and write()
    then emitted a second, empty "Title:" line beside the original.

    Breaks when an implementer compares the name before stripping it. The
    entry still reads and still round-trips, so nothing fails; the title is
    just quietly gone.
    """
    folder = tmp_path / _PUBLISHED
    folder.mkdir()
    target = folder / f"an-example{_SUFFIX}"
    target.write_text(
        " Title: the writer's real title\n"
        "Slug: an-example\n"
        "Date: 2014-11-09 21:32:00\n"
        "\n"
        "The body starts here.\n",
        encoding="utf-8",
    )

    entry = read(target)

    assert entry.title == "the writer's real title", (
        f"a header name with a leading space missed Title and became an "
        f"extra field, leaving the title {entry.title!r}"
    )
    assert entry.extra == (), (
        f"the near-miss header was kept as an extra field as well: "
        f"{entry.extra!r}"
    )

    write(tmp_path, entry, draft=False)
    header = target.read_text(encoding="utf-8").split("\n\n")[0]
    assert header.count("Title:") == 1, (
        f"the round trip left two Title lines in the header:\n{header}"
    )


def test_an_ordinary_extra_field_still_survives_a_round_trip(tmp_path):
    """PRESS-0048's counter-case, and the one that stops the guard being met
    by refusing every extra field. ADR-0001 promises an unrecognised field is
    kept and never dropped.
    """
    target = write(tmp_path, _entry(extra=(("Mood", "sunny"), ("Weather", "y"))),
                   draft=False)

    assert read(target).extra == (("Mood", "sunny"), ("Weather", "y")), (
        f"an ordinary extra field did not survive: {read(target).extra!r}"
    )


# ------------------------------------------------------- PRESS-0074 item 2 ----


def test_a_header_slug_the_store_cannot_write_is_refused_on_read(tmp_path):
    """§4.2: a slug is one or more of a-z, 0-9 and '-', stated of a slug and
    not only of one being written.

    Only the stem and the header were compared, so a hand-created
    My_Entry.txt agreeing with its own header read as an Entry the Store can
    never save: write raises on the same slug read had just accepted, so the
    refusal reached the writer after he had edited rather than when he opened.

    Breaks when the check is put in write alone -- read then returns the
    entry and the assertion below fails on the read, not on the save.
    """
    published = tmp_path / _PUBLISHED
    published.mkdir()
    target = published / f"My_Entry{_SUFFIX}"
    target.write_text(
        "Title: T\nSlug: My_Entry\nDate: 2020-01-01 00:00:00\n\nbody\n",
        encoding="utf-8",
    )

    with pytest.raises(StoreError) as refusal:
        read(target)

    assert "My_Entry" in str(refusal.value), (
        f"the refusal does not name the slug: {refusal.value!r}"
    )
    assert target.read_text(encoding="utf-8").startswith("Title: T"), (
        "the refused file was rewritten; read writes nothing (INV-2)"
    )


# ------------------------------------------------------- PRESS-0060 item 1 ----


def test_an_absent_recognised_field_is_not_written_back(tmp_path):
    """§4.2: the header carries what the entry has and nothing else.

    Asserts the emitted BYTES. A re-read cannot see this: §4.2 reads an absent
    Title, Categories or Tags as empty, so an omitted line and an empty one
    produce the same Entry and an assertion on the round trip passes against
    either.

    Breaks when the header is built from the five names unconditionally, which
    adds two lines to every entry of twelve imported years -- Pressless
    editing files nobody asked it to change.
    """
    published = tmp_path / _PUBLISHED
    published.mkdir()
    target = published / f"an-example{_SUFFIX}"
    target.write_bytes(
        b"Slug: an-example\nDate: 2014-11-09 21:32:00\n\nbody\n"
    )

    write(tmp_path, read(target), draft=False)

    written = target.read_bytes()
    # All three, because each is a separate branch: a fixture carrying a
    # title leaves the Title branch unexercised, and an untitled entry is
    # the archive's common case rather than an edge one (§4.2).
    for absent in (b"Title:", b"Categories:", b"Tags:"):
        assert absent not in written, (
            f"a {absent.decode()} line was added to an entry that never had "
            f"one: {written!r}"
        )
    assert written == (
        b"Slug: an-example\nDate: 2014-11-09 21:32:00\n\nbody\n"
    ), f"the entry did not survive its own round trip: {written!r}"


def test_a_recognised_field_the_entry_has_is_still_written(tmp_path):
    """The other half of §4.2's rule: omission is for an EMPTY value only.

    Without this the rule above is satisfied by an emitter that drops
    Categories and Tags always, which would lose the site its categories and
    its tags -- what §4.2 says losing them costs.
    """
    published = tmp_path / _PUBLISHED
    published.mkdir()
    target = write(tmp_path, _entry(slug="an-example", title="A title",
                                    categories=("poetry",),
                                    tags=("one", "two")), draft=False)

    written = target.read_bytes()
    assert b"Title: A title\n" in written, f"title lost: {written!r}"
    assert b"Categories: poetry\n" in written, f"categories lost: {written!r}"
    assert b"Tags: one, two\n" in written, f"tags lost: {written!r}"


def test_a_written_entry_is_owner_only(tmp_path):
    """INV-11: after write returns, the entry file is readable and writable by
    its owner and by nobody else.

    The exact mode is asserted, not just that the group and other bits are
    clear: `mode & 0o077 == 0` is true of 0400 and of 0000, so the owner half
    of INV-11 would have had no falsifier.

    The widening half bites for its own reason: a fresh write inherits
    mkstemp's 0600 whatever the code intends, so asserting the first write
    alone passes against an implementation carrying no rule at all.

    Breaks when an implementer opens the target directly, or carries the old
    file's mode onto the new one to preserve what the writer chose.

    Guarded on the CAPABILITY, not the platform: this rule holds only where the
    mount enforces POSIX modes, and os.name cannot see a mount (§5 INV-11)."""
    _require_posix_modes(tmp_path)
    target = write(tmp_path, _entry(body="The first body.\n"), draft=False)
    mode = os.stat(target).st_mode & 0o777
    assert mode == 0o600, f"a fresh write left mode {mode:#o}, not 0o600"

    os.chmod(target, 0o644)
    again = write(tmp_path, _entry(body="A second body.\n"), draft=False)
    mode = os.stat(again).st_mode & 0o777
    assert mode == 0o600, f"a write over a widened file left mode {mode:#o}, not 0o600"


# --- INV-12, INV-13 and INV-11's notice half (PRESS-0098, 0093, 0097) -------
#
# The folder and suffix names below are written out for the reason the header
# gives: sharing a literal with the module would compare it against itself.
_TEMPLATES = "templates"
_PAGES = "pages"
_FURNITURE = "furniture"
_HTML = ".html"


def _wide_grant(monkeypatch, mode=0o644):
    """Make the descriptor read report a mount that granted more than 0600.

    INV-11's notice half fires on what the filesystem GRANTED, and every
    filesystem the suite runs on grants 0600 -- which is why the owner-only
    test skips on the capability. Patching the read is what makes the branch
    observable here (§5 INV-11).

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
    monkeypatch.setattr(store_module, "_is_windows", lambda: False)


def test_a_listing_returns_only_usable_names(tmp_path):
    """INV-12: a listing returns only names its own path_for accepts, and
    names each file it passed over.

    Four folders, because three of them would leave a half of this rule with
    no falsifier. Furniture is the one that bites hardest: `banner` is a legal
    slug that html_path_for accepts under `pages` and refuses under
    `furniture`, so a pages fixture alone passes against an implementation
    filtering on the shared name rule and ignoring the furniture set.

    The file named exactly `.txt` is the other: _slugs_in drops it before any
    filter added to a listing can see it, so without this case an
    implementation built on that folded set satisfies every other assertion
    here while shipping the silent drop this rule exists to stop.

    Breaks when the notice is emitted from _slugs_in, which exists shares, or
    when the filter is put in _list_names, whose third caller is
    list_photographs -- outside this rule."""
    (tmp_path / _PUBLISHED).mkdir()
    (tmp_path / _TEMPLATES).mkdir()
    (tmp_path / _PAGES).mkdir()
    (tmp_path / _FURNITURE).mkdir()

    (tmp_path / _PUBLISHED / f"legal-one{_SUFFIX}").write_text("x")
    (tmp_path / _PUBLISHED / f"My_Entry{_SUFFIX}").write_text("x")
    (tmp_path / _PUBLISHED / _SUFFIX).write_text("x")
    (tmp_path / _TEMPLATES / f"legal-one{_SUFFIX}").write_text("x")
    (tmp_path / _TEMPLATES / f"My_Entry{_SUFFIX}").write_text("x")
    (tmp_path / _PAGES / f"legal-one{_HTML}").write_text("x")
    (tmp_path / _PAGES / f"My_Entry{_HTML}").write_text("x")
    (tmp_path / _FURNITURE / f"header{_HTML}").write_text("x")
    (tmp_path / _FURNITURE / f"banner{_HTML}").write_text("x")

    for label, call, keep, drop in (
        ("entries", lambda: list_slugs(tmp_path, draft=False), "legal-one", "My_Entry"),
        ("templates", lambda: list_templates(tmp_path), "legal-one", "My_Entry"),
        ("pages", lambda: list_html(tmp_path, _PAGES), "legal-one", "My_Entry"),
        ("furniture", lambda: list_html(tmp_path, _FURNITURE), "header", "banner"),
    ):
        with pytest.warns(StoreNotice) as caught:
            listed = call()
        assert keep in listed, f"{label}: the usable name {keep!r} was not listed"
        assert drop not in listed, (
            f"{label}: {drop!r} was listed, and its own path_for refuses it"
        )
        said = " ".join(str(each.message) for each in caught)
        assert drop in said, f"{label}: nothing named the file it passed over"

    # The empty-slug file is dropped by the folded set before any filter sees
    # it, so it is the one case that proves the listing reads raw names.
    #
    # The needle is the folder and the name, not the suffix: `.txt` also occurs
    # inside `My_Entry.txt`, so searching for it alone passed whether or not
    # this file was named at all -- which a mutation probe caught after the
    # test had gone green. Relative, because PRESS-0005 § 4.4 forbids the
    # notice the full path.
    stranded = f"{_PUBLISHED}/{_SUFFIX}"
    with pytest.warns(StoreNotice) as caught:
        list_slugs(tmp_path, draft=False)
    said = " ".join(str(each.message) for each in caught)
    assert stranded in said, (
        f"nothing named {stranded!r}, the file called exactly {_SUFFIX!r}"
    )
    assert str(tmp_path) not in said, f"a notice names the folder: {said!r}"


def test_a_stranded_file_is_reported(tmp_path):
    """INV-13: a move that leaves the destination folder holding a second file
    naming one slug names both, and moves anyway.

    Asserting the notice alone would pass against an implementation that warns
    and then raises SlugInUse, which §4.3 rejects: the return is what pins that
    the publish went through.

    Reachable on Linux only and never produced by the Store -- it needs a file
    the writer renamed himself. Where the filesystem folds case the two names
    are one file and INV-10 governs, so the fixture is what decides."""
    _require_hard_links(tmp_path)
    _require_distinct_case(tmp_path)
    write(tmp_path, _entry(slug="moved"), draft=True)
    stranded = tmp_path / _PUBLISHED
    stranded.mkdir(exist_ok=True)
    (stranded / f"moved{_SUFFIX.upper()}").write_text("the writer's own copy")

    with pytest.warns(StoreNotice) as caught:
        target = publish(tmp_path, "moved")

    assert target == tmp_path / _PUBLISHED / f"moved{_SUFFIX}"
    assert target.is_file(), "the publish did not go through"
    assert (stranded / f"moved{_SUFFIX.upper()}").is_file(), "the writer's file is gone"
    said = " ".join(str(each.message) for each in caught)
    assert f"moved{_SUFFIX.upper()}" in said, "the notice did not name the stranded file"


def test_a_stem_case_twin_is_reported(tmp_path):
    """INV-13 with section 4.3's fold: a twin differing in the STEM's case
    -- a published entry the writer renamed to Moved.txt -- is a second file
    naming the slug too, and the move names it. exists() calls that address
    taken, so a notice that stayed silent would disagree with it.

    Breaks when the twin check folds only the suffix."""
    _require_hard_links(tmp_path)
    _require_distinct_case(tmp_path)
    write(tmp_path, _entry(slug="moved"), draft=True)
    stranded = tmp_path / _PUBLISHED
    stranded.mkdir(exist_ok=True)
    (stranded / f"Moved{_SUFFIX}").write_text("the writer's own copy")

    with pytest.warns(StoreNotice) as caught:
        target = publish(tmp_path, "moved")

    assert target.is_file(), "the publish did not go through"
    said = " ".join(str(each.message) for each in caught)
    assert f"Moved{_SUFFIX}" in said, "the notice did not name the stranded file"


def test_a_failed_move_reports_no_stranded_twin(tmp_path, monkeypatch):
    """INV-13's notice describes the move that happened, so a move that
    fails says nothing about a twin (PRESS-0162, L1.1): the notice came
    before the move and described one that never took place."""
    _require_distinct_case(tmp_path)
    write(tmp_path, _entry(slug="moved"), draft=True)
    stranded = tmp_path / _PUBLISHED
    stranded.mkdir(exist_ok=True)
    (stranded / f"Moved{_SUFFIX}").write_text("the writer's own copy")

    def refuse(source, target):
        raise FileExistsError("raced")

    monkeypatch.setattr(store_module, "_move_without_overwriting", refuse)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with pytest.raises(SlugInUse):
            publish(tmp_path, "moved")

    assert not [w for w in caught if issubclass(w.category, StoreNotice)]


def test_a_wider_grant_is_reported(tmp_path, monkeypatch):
    """INV-11's notice half: where the mount granted a mode wider than
    owner-only, write says so and completes.

    Never skips. The owner-only half skips on the capability, and the
    capability it skips on is exactly the case this half fires in -- so
    without a patched read this clause would be unfalsifiable on every machine
    the suite runs on."""
    _wide_grant(monkeypatch)
    with pytest.warns(StoreNotice) as caught:
        target = write(tmp_path, _entry(), draft=False)
    assert target.is_file(), "the write did not complete"
    assert read(target).slug == "an-example", "the entry did not survive"
    assert target.stem in " ".join(str(each.message) for each in caught), (
        "the notice did not name the entry"
    )


def test_the_notice_names_no_path(tmp_path, monkeypatch):
    """INV-11's naming clause: the wider-grant notice names the entry by its
    slug, and neither its path nor its folder.

    The row above asserts the notice fires; this one asserts what it SAYS.
    Without it the naming clause cannot fail -- that test once asserted the
    path WAS in the notice, which is the breach `docs/design.md` § Logging
    forbids."""
    _wide_grant(monkeypatch)
    with pytest.warns(StoreNotice) as caught:
        write(tmp_path, _entry(), draft=False)
    said = " ".join(str(each.message) for each in caught)
    assert "an-example" in said, f"the notice did not name the entry: {said!r}"
    assert str(tmp_path) not in said, f"the notice names the folder: {said!r}"


def test_binning_keeps_the_bytes(tmp_path, monkeypatch):
    """INV-14: move_to_bin deletes nothing.

    The file lands at bin/<stamp>/<its relative path> with its bytes intact
    and is gone from where it was. Binning the same path again a second later
    must keep BOTH copies: a bin named by the slug alone passes a single
    binning and loses the first copy on the second, so only a second binning
    under a controlled clock can see it."""
    moments = iter([datetime(2026, 9, 11, 10, 0, 0), datetime(2026, 9, 11, 10, 0, 1)])  # noqa: DTZ001
    monkeypatch.setattr(store_module, "_now", lambda: next(moments))

    write(tmp_path, _entry("seaside", body="first\n"), draft=True)
    draft = path_for(tmp_path, "seaside", draft=True)
    first_bytes = draft.read_bytes()
    first = move_to_bin(tmp_path, draft)
    assert first.parts[-2:] == (_DRAFTS, f"seaside{_SUFFIX}"), (
        f"the bin's copy is not at its relative path: {first}"
    )
    assert first.read_bytes() == first_bytes, "the bin's copy changed"
    assert not draft.exists(), "the draft is still where it was"

    write(tmp_path, _entry("seaside", body="second\n"), draft=True)
    second = move_to_bin(tmp_path, draft)
    assert second != first, "the second binning landed on the first"
    assert first.read_bytes() == first_bytes, "the second binning lost the first copy"
    assert second.read_bytes() != first_bytes, "the second copy is not the second draft"


def test_binning_refuses_a_path_outside_the_store(tmp_path):
    """INV-14's refusal: only a file inside one of the Store's folders of
    writing is binned. A file beside the folder, a file directly in it --
    where the settings file lives -- and a photograph's original are each
    refused with StoreError, and each is still there afterwards."""
    folder = tmp_path / "pressless"
    folder.mkdir()
    beside = tmp_path / "beside.txt"
    loose = folder / "settings.json"
    photograph = folder / "photographs" / "seaside.jpg"
    photograph.parent.mkdir()
    for path in (beside, loose, photograph):
        path.write_bytes(b"keep me")
        with pytest.raises(StoreError) as caught:
            move_to_bin(folder, path)
        assert type(caught.value) is StoreError, (
            f"{path.name} was refused as {type(caught.value).__name__}, not as "
            f"a path outside the Store"
        )
        assert path.read_bytes() == b"keep me", f"{path.name} was moved or changed"


def test_an_ordinary_write_emits_no_notice(tmp_path):
    """INV-11: an ordinary write on a mode-enforcing mount says nothing.

    Not optional. Without it a condition that is inverted, or keyed on
    anything but the grant, warns on every write and the suite stays green."""
    _require_posix_modes(tmp_path)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        write(tmp_path, _entry(), draft=False)
    notices = [each for each in caught if issubclass(each.category, StoreNotice)]
    assert not notices, f"an ordinary write said {[str(n.message) for n in notices]}"


def test_a_grant_wider_only_for_the_owner_is_not_reported(tmp_path, monkeypatch):
    """INV-11: the predicate is any GROUP or OTHER bit, not a difference from
    0600.

    The refuting case for the predicate, and the only one that separates the
    two candidates: on 0700 `granted & 0o077` is nothing and `granted != 0o600`
    is true, so a test using 0644 alone passes against either. §4.5 pins
    Credentials' `& 0o077`; `tests/_mode_support.py`'s exact 0600 asks the
    different question of whether the mount enforces modes at all."""
    _wide_grant(monkeypatch, mode=0o700)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        write(tmp_path, _entry(), draft=False)
    notices = [each for each in caught if issubclass(each.category, StoreNotice)]
    assert not notices, (
        f"a grant of 0700 is owner-only and said {[str(n.message) for n in notices]}"
    )


def test_no_notice_where_the_platform_is_windows(tmp_path, monkeypatch):
    """INV-11: the notice is suppressed where os.name is "nt".

    §4.5 makes that the discriminator, because mkstemp never grants 0600 on
    Windows and the grant is therefore identical in the case that must notice
    and the case that must not. The branch is observable here even though the
    Windows behaviour it exists for is not."""
    _wide_grant(monkeypatch)
    # The platform helper, not os.name: pathlib branches on os.name to choose
    # a path class, so patching it strands every Path the write makes.
    monkeypatch.setattr(store_module, "_is_windows", lambda: True)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        target = write(tmp_path, _entry(), draft=False)
    notices = [each for each in caught if issubclass(each.category, StoreNotice)]
    assert not notices, f"a wide grant on Windows said {[str(n.message) for n in notices]}"
    assert target.is_file(), "the write did not complete"


def test_a_write_whose_grant_report_raises_leaks_no_descriptor(tmp_path, monkeypatch):
    """The same leak as PRESS-0066, by the route the wide-grant report opened.

    _report_a_wide_grant runs on the RAW descriptor, before os.fdopen takes
    ownership. A caller whose warning filter turns StoreNotice into an error
    makes that call raise, and _discard unlinks the path without closing the
    descriptor. Found by a test review on 2026-09-07."""
    handed = []
    real_mkstemp = tempfile.mkstemp

    def recording_mkstemp(*args, **kwargs):
        handle, path = real_mkstemp(*args, **kwargs)
        handed.append(handle)
        return handle, path

    monkeypatch.setattr(tempfile, "mkstemp", recording_mkstemp)
    _wide_grant(monkeypatch)

    with warnings.catch_warnings():
        warnings.simplefilter("error", StoreNotice)
        with pytest.raises((StoreNotice, StoreError)):
            write(tmp_path, _entry(), draft=False)

    # _wide_grant patched os.fstat, and the assertion below calls it -- without
    # this the fake answers and no closed descriptor can ever be observed.
    monkeypatch.undo()
    assert handed, "mkstemp was never reached, so this test proved nothing"
    with pytest.raises(OSError):
        os.fstat(handed[0])


def test_a_move_whose_source_cannot_be_removed_is_undone(tmp_path, monkeypatch):
    """PRESS-0135 #3: the POSIX move links the target and then removes the
    source. Where the removal fails, the entry sat in both folders while the
    caller was told it had not moved -- one slug naming two files, which
    docs/design.md rules out. The link is taken back first.

    Breaks when the unlink's failure is raised with the link left in place.
    """
    # The move's route is safe_write's check, not the Store's (PRESS-0302).
    monkeypatch.setattr(safe_write, "_is_windows", lambda: False)
    write(tmp_path, _entry("an-example"), draft=True)
    source = path_for(tmp_path, "an-example", draft=True)
    real = os.unlink

    def refusing(path, *args, **kwargs):
        if os.fspath(path) == os.fspath(source):
            raise PermissionError(13, "held open")
        return real(path, *args, **kwargs)

    monkeypatch.setattr(os, "unlink", refusing)
    with pytest.raises(StoreError):
        publish(tmp_path, "an-example")
    monkeypatch.setattr(os, "unlink", real)
    assert source.is_file()
    assert not path_for(tmp_path, "an-example", draft=False).exists()


@pytest.mark.parametrize("refusals, written", [(2, True), (50, False)])
def test_a_replace_windows_refuses_for_a_moment_is_retried(tmp_path, monkeypatch,
                                                           refusals, written):
    """PRESS-0135 #2: on Windows, replacing a file another program holds open --
    Defender or the search indexer scanning what was just written -- fails
    with access denied (measured on the Windows box: error 5), where Linux
    succeeds. A save is retried for a moment there; one still refused after
    that is a StoreError, as before, and nothing was replaced.

    Breaks when the first refusal is final on Windows.
    """
    monkeypatch.setattr(safe_write, "_is_windows", lambda: True)
    monkeypatch.setattr(safe_write.time, "sleep", lambda seconds: None)
    write(tmp_path, _entry("an-example", body="Before."), draft=True)
    real = os.replace
    left = [refusals]

    def held(source, target):
        if left[0]:
            left[0] -= 1
            raise PermissionError(13, "Access is denied")
        return real(source, target)

    monkeypatch.setattr(os, "replace", held)
    after = _entry("an-example", body="After.")
    if written:
        write(tmp_path, after, draft=True)
    else:
        with pytest.raises(StoreError):
            write(tmp_path, after, draft=True)
    body = path_for(tmp_path, "an-example", draft=True).read_text(encoding="utf-8")
    assert ("After." in body) is written, body


# The Kelvin sign, U+212A. Python's lower() and casefold() both turn it into
# "k"; Windows keeps it a separate file name (measured, PRESS-0159). Spelled
# as an escape so the fixture cannot be mistaken for an ASCII K.
_KELVIN_SIGN = "\u212a"


def test_exists_folds_the_whole_name(tmp_path):
    """INV-15: exists() reports an address taken where either folder holds a
    file whose name, with A-Z and own letters folded, is <slug>.txt -- and
    not where the only near match differs by a look-alike outside both.

    Windows keeps a name as typed and matches it ignoring case, so a file the
    writer renamed to Seaside.txt is the file a write of `seaside` replaces
    there (measured on the Windows box, PRESS-0159).

    Breaks when exists compares the stem exactly, which is the Windows
    overwrite; or folds with str.lower or str.casefold, which turn the Kelvin
    sign into k."""
    drafts = tmp_path / _DRAFTS
    published = tmp_path / _PUBLISHED
    drafts.mkdir()
    published.mkdir()
    (drafts / f"Seaside{_SUFFIX}").write_text("the writer's own file")
    (published / f"HARBOUR{_SUFFIX.upper()}").write_text("the writer's own file")
    (drafts / f"{_KELVIN_SIGN}elvin{_SUFFIX}").write_text("a look-alike")

    assert exists(tmp_path, "seaside"), "a renamed draft left its address free"
    assert exists(tmp_path, "harbour"), "a renamed published entry left its address free"
    assert not exists(tmp_path, "kelvin"), "a look-alike outside A-Z took the address"
    (drafts / f"Привет{_SUFFIX}").write_text("another alphabet's own file")
    assert exists(tmp_path, "привет"), "a renamed Cyrillic draft left its address free"
    (drafts / f"Ταΰγετος{_SUFFIX}").write_text("a letter whose case-fold decomposes")
    assert exists(tmp_path, "ταΰγετοσ"), "a renamed Greek draft left its address free"


def test_a_byte_order_mark_is_not_part_of_the_header(tmp_path):
    """INV-16: a file beginning with one UTF-8 byte-order mark reads as the
    same entry as the file without it, and reading leaves its bytes alone; no
    file write() produces begins with one.

    Notepad offers to save UTF-8 with a mark. Kept, it becomes part of the
    first field's name, so Title routes to extra and the entry loses its title
    in silence (PRESS-0159).

    Breaks when read decodes the mark as text, or write encodes with
    utf-8-sig."""
    mark = b"\xef\xbb\xbf"
    entry = _entry(slug="marked", title="A title")
    path = write(tmp_path, entry, draft=True)
    marked = mark + path.read_bytes()
    path.write_bytes(marked)

    back = read(path)
    assert back.title == "A title", back
    assert back.extra == (), back.extra
    assert path.read_bytes() == marked, "reading changed the file"

    again = write(tmp_path, back, draft=True)
    assert not again.read_bytes().startswith(mark), "write emitted a byte-order mark"


def test_a_look_alike_is_not_a_stranded_twin(tmp_path):
    """INV-13 with section 4.3's fold: the twin check folds A-Z and own
    letters, so a move beside a file differing by a look-alike outside A-Z emits no
    notice -- that file is not the entry, which is what exists() says too.

    Breaks when the twin check folds with str.lower or str.casefold, which
    turn the Kelvin sign into k and tell the writer an unrelated file names
    the same entry."""
    _require_hard_links(tmp_path)
    write(tmp_path, _entry(slug="kelvin"), draft=True)
    beside = tmp_path / _PUBLISHED
    beside.mkdir(exist_ok=True)
    (beside / f"{_KELVIN_SIGN}elvin{_SUFFIX}").write_text("a look-alike")

    with warnings.catch_warnings():
        warnings.simplefilter("error", StoreNotice)
        target = publish(tmp_path, "kelvin")

    assert target.is_file(), "the publish did not go through"


# PRESS-0182 INV-1: the forwards file (docs/specs/PRESS-0182-published-address.md
# § 4.1). Its keys become folder names on his site, so a hand edit is refused
# here rather than reaching the Builder.

def test_forwards_round_trip(tmp_path):
    """INV-1: read_forwards returns what write_forwards wrote, {} before any
    write, and the file is sorted JSON with LF and a final newline -- and the
    bin takes it, which undo needs.

    Breaks when the file sits loose in the folder, where move_to_bin refuses
    it, or when write re-orders nothing and the bytes depend on insertion."""
    assert store_module.read_forwards(tmp_path) == {}
    store_module.write_forwards(tmp_path, {"old-seaside": "seaside", "a": "b"})
    path = store_module.forwards_path_for(tmp_path)
    assert path == tmp_path / "forwards" / "forwards.json"
    assert store_module.read_forwards(tmp_path) == {"a": "b", "old-seaside": "seaside"}
    assert path.read_bytes() == b'{\n  "a": "b",\n  "old-seaside": "seaside"\n}\n'

    store_module.write_forwards(tmp_path, {})
    assert path.read_bytes() == b"{}\n"
    assert store_module.read_forwards(tmp_path) == {}

    binned = move_to_bin(tmp_path, path)
    assert binned.parts[-2:] == ("forwards", "forwards.json")
    assert store_module.read_forwards(tmp_path) == {}


@pytest.mark.parametrize("text", [
    '{"../x": "seaside"}',
    '{"seaside": "Con"}',
    '{"a": "a"}',
    '["a", "b"]',
    '{"a": 1}',
    "not json",
])
def test_forwards_refuse_an_illegal_slug(tmp_path, text):
    """INV-1's refusal: a key or value path_for refuses, a pair mapping a slug
    to itself, a non-object, a non-string value and bad JSON each raise
    StoreError naming the file.

    Breaks when a hand-edited key such as ../x is read and reaches the
    Builder as a folder name."""
    path = store_module.forwards_path_for(tmp_path)
    path.parent.mkdir()
    path.write_text(text, encoding="utf-8")
    with pytest.raises(StoreError, match="forwards.json"):
        store_module.read_forwards(tmp_path)


# PRESS-0214 INV-1, INV-2: the options file
# (docs/specs/PRESS-0214-journal-switch.md § 4.1). The name is written out
# here rather than imported, so a module naming another file fails.


@pytest.mark.parametrize("data, expected", [
    (None, True),
    (b"{}", True),
    (b'{"journal": true}', True),
    (b'{"journal": false}', False),
    (b"[]", StoreError),
    (b'{"journal": "no"}', StoreError),
    (b"\xff\xfe{}", StoreError),
])
def test_journal_on_reads_the_options_file(tmp_path, data, expected):
    """INV-1: absent means on; a malformed file is refused, never guessed.

    Breaks when an absent file reads as off, or a malformed one as on."""
    if data is not None:
        (tmp_path / "options").mkdir()
        (tmp_path / "options" / "options.json").write_bytes(data)
    if expected is StoreError:
        with pytest.raises(StoreError, match="options.json"):
            store_module.journal_on(tmp_path)
    else:
        assert store_module.journal_on(tmp_path) is expected


def test_write_journal_keeps_other_options(tmp_path):
    """INV-2. Breaks when the file is written as {"journal": ...} alone."""
    (tmp_path / "options").mkdir()
    (tmp_path / "options" / "options.json").write_text('{"other": 1}', encoding="utf-8")
    path = store_module.write_journal(tmp_path, False)
    assert path == tmp_path / "options" / "options.json"
    assert json.loads(path.read_text(encoding="utf-8")) == {"journal": False, "other": 1}
    assert store_module.journal_on(tmp_path) is False


# PRESS-0126 INV-1 (docs/specs/PRESS-0126-starter-site.md § 4.2): what counts
# as a site. Folder names written out.


@pytest.mark.parametrize("where", [
    "published/a.txt", "drafts/a.txt", "pages/a.html", "furniture/header.html",
    "pages-waiting/a.html", "furniture-waiting/header.html", "comments/a.json",
    "photographs/a.jpg", "forwards/forwards.json",
])
def test_holds_a_site_counts_writing_not_templates(tmp_path, where):
    """INV-1. Breaks when templates/ is counted, or a counted folder is left out."""
    for seeded in ("templates/poem.txt", "look/style.css", "options/options.json",
                   "identity/identity.json"):
        (tmp_path / seeded).parent.mkdir()
        (tmp_path / seeded).write_text("x", encoding="utf-8")
    assert store_module.holds_a_site(tmp_path) is False
    target = tmp_path / where
    target.parent.mkdir(exist_ok=True)
    target.write_text("x", encoding="utf-8")
    assert store_module.holds_a_site(tmp_path) is True


# PRESS-0213 INV-1, INV-2: the identity file
# (docs/specs/PRESS-0213-site-identity.md § 4.1). The name is written out
# here rather than imported, so a module naming another file fails.


@pytest.mark.parametrize("data, expected", [
    (None, None),
    (b'{"name": "A"}', store_module.Identity("A", "")),
    (b'{"description": "One line.", "name": "A", "other": 1}',
     store_module.Identity("A", "One line.")),
    (b"[]", StoreError),
    (b"{}", StoreError),
    (b'{"name": 1}', StoreError),
    (b'{"name": " "}', StoreError),
    (b'{"name": "A", "description": "x\\ny"}', StoreError),
    (b'{"name": "A", "description": 2}', StoreError),
    (b"\xff\xfe{}", StoreError),
])
def test_read_identity_reads_the_identity_file(tmp_path, data, expected):
    """INV-1: absent is None; a malformed file is refused, never read as a name.

    Breaks when a malformed file is read as some name, or an absent one raises."""
    if data is not None:
        (tmp_path / "identity").mkdir()
        (tmp_path / "identity" / "identity.json").write_bytes(data)
    if expected is StoreError:
        with pytest.raises(StoreError, match="identity.json"):
            store_module.read_identity(tmp_path)
    else:
        assert store_module.read_identity(tmp_path) == expected


def test_write_identity_refuses_a_bad_name(tmp_path):
    """INV-2. Breaks when a refused identity reaches the disk."""
    path = store_module.write_identity(tmp_path, store_module.Identity("A"))
    assert path == tmp_path / "identity" / "identity.json"
    assert json.loads(path.read_text(encoding="utf-8")) == {"description": "", "name": "A"}
    before = path.read_bytes()
    for refused in (store_module.Identity("two\nlines"), store_module.Identity(" "),
                    store_module.Identity("A", "two\rlines")):
        with pytest.raises(StoreError):
            store_module.write_identity(tmp_path, refused)
        assert path.read_bytes() == before
    assert store_module.identity_problem(store_module.Identity(" ")) == "name"
    assert store_module.identity_problem(store_module.Identity("A", "x\ny")) == "description"
    assert store_module.identity_problem(store_module.Identity("A", "")) is None


@pytest.mark.parametrize("key", ["../x.html", "/x.html", "a/../x.html", "x.png", "a//x.html",
                                 "a\\x.html", "con/x.html", ""])
def test_address_forwards_refuse_a_path_outside_the_site(tmp_path, key):
    """PRESS-0210 INV-5. Breaks when the Builder could join a key to the site
    folder unchecked."""
    target = store_module.address_forwards_path_for(tmp_path)
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps({key: "about"}), encoding="utf-8")
    with pytest.raises(store_module.StoreError):
        store_module.read_address_forwards(tmp_path)


def test_address_forwards_read_back(tmp_path):
    """PRESS-0210 § 4.10: an old path, nested or not, maps to a page, the
    front page included; a name no page can have is refused."""
    assert store_module.read_address_forwards(tmp_path) == {}
    forwards = {"about.html": "about", "team/first post.htm": "index"}
    store_module.write_address_forwards(tmp_path, forwards)
    assert store_module.read_address_forwards(tmp_path) == forwards
    store_module.write_address_forwards(tmp_path, {"about.html": "Not A Name"})
    with pytest.raises(store_module.StoreError):
        store_module.read_address_forwards(tmp_path)


# PRESS-0376: the 2026-11-16 review of the Store.


def test_a_move_cut_short_between_its_link_and_unlink_is_finished(tmp_path):
    """INV-10: a move killed after its link and before its unlink leaves one
    file in both folders. That is the same file, not a second entry, so the
    next move of that slug finishes the first rather than refusing it.

    Breaks when the move treats its own half-made link as an occupied slug:
    the writer is then told to rename one of two identical files."""
    _require_hard_links(tmp_path)
    draft = Path(write(tmp_path, _entry(slug="halfway"), draft=True))
    (tmp_path / _PUBLISHED).mkdir(exist_ok=True)
    os.link(draft, tmp_path / _PUBLISHED / f"halfway{_SUFFIX}")
    held = draft.read_bytes()

    target = publish(tmp_path, "halfway")

    assert target.read_bytes() == held
    assert not draft.exists(), "the draft half of the move was left behind"


def test_a_copy_into_the_bin_is_synced(tmp_path, monkeypatch):
    """PRESS-0376: copy_to_bin keeps the old style code while its replacement
    is written and synced. Unsynced, a power loss can keep the replacement
    and lose the copy, and the old style code is then gone.

    Breaks when the copy is closed without an fsync of its own descriptor."""
    css = store_module.style_code_path(tmp_path)
    css.parent.mkdir()
    css.write_bytes(b"body { color: black; }\n")
    synced = []
    real_fsync = os.fsync

    def watched(descriptor):
        found = os.fstat(descriptor)
        synced.append((found.st_ino, found.st_size))
        return real_fsync(descriptor)

    monkeypatch.setattr(os, "fsync", watched)
    copied = store_module.copy_to_bin(tmp_path, css)
    assert (os.stat(copied).st_ino, len(b"body { color: black; }\n")) in synced


@pytest.mark.parametrize("left", ["drafts/.entry-abc123.tmp", "pages/.page-x1y2.tmp",
                                  "comments/.comments-q.tmp"])
def test_a_save_cut_short_is_not_a_site(tmp_path, left):
    """PRESS-0126 INV-1: a temporary a killed save left behind is not the
    writer's site, so setup still offers the starter site.

    Breaks when holds_a_site counts every file, the Store's own temporaries
    among them."""
    target = tmp_path / left
    target.parent.mkdir()
    target.write_text("half a save", encoding="utf-8")
    assert store_module.holds_a_site(tmp_path) is False


def test_a_header_line_with_no_name_is_refused_on_read(tmp_path):
    """§4.2: a header line with nothing before its colon is refused when the
    file is opened, naming the file -- as write refuses an empty extra name.
    Read as an extra field named '', the entry opened and could never be
    saved (PRESS-0074's class of fault).

    Breaks when read keeps an empty name as an extra field."""
    folder = tmp_path / _PUBLISHED
    folder.mkdir()
    path = folder / f"nameless{_SUFFIX}"
    path.write_text("Slug: nameless\nDate: 2014-11-09 21:32:00\n: a value\n\nBody.\n",
                    encoding="utf-8")
    with pytest.raises(StoreError, match=f"nameless{_SUFFIX}"):
        read(path)


def test_a_stranded_twin_notice_points_at_the_caller(tmp_path):
    """INV-13's notice is attributed to the code that called publish, as
    every listing's notice is to the code that called the listing.

    Breaks when its stacklevel stops inside the Store."""
    _require_hard_links(tmp_path)
    _require_distinct_case(tmp_path)
    write(tmp_path, _entry(slug="moved"), draft=True)
    stranded = tmp_path / _PUBLISHED
    stranded.mkdir(exist_ok=True)
    (stranded / f"Moved{_SUFFIX}").write_text("the writer's own copy")

    with pytest.warns(StoreNotice) as caught:
        publish(tmp_path, "moved")

    assert [each.filename for each in caught] == [__file__]


@pytest.mark.skipif(os.name == "nt", reason="Windows opens no folder descriptor to sync")
def test_a_move_syncs_both_folders(tmp_path, monkeypatch):
    """PRESS-0376: the POSIX move is a link and an unlink, two changes to two
    folders. Each folder is synced, or a power loss can bring the entry back
    in the folder it left, or lose it from the one it reached.

    Breaks when the move returns without syncing a folder."""
    _require_hard_links(tmp_path)
    monkeypatch.setattr(safe_write, "_is_windows", lambda: False)
    write(tmp_path, _entry(slug="moving"), draft=True)
    (tmp_path / _PUBLISHED).mkdir(exist_ok=True)
    synced = []
    real_fsync = os.fsync

    def watched(descriptor):
        synced.append(os.fstat(descriptor).st_ino)
        return real_fsync(descriptor)

    monkeypatch.setattr(os, "fsync", watched)
    publish(tmp_path, "moving")
    for name in (_PUBLISHED, _DRAFTS):
        assert os.stat(tmp_path / name).st_ino in synced, f"{name}/ was never synced"


# ------------------------------------------------- 2026-11-23 review fixes ---


@pytest.mark.parametrize("binning", ["move_to_bin", "copy_to_bin"])
def test_binning_syncs_each_folder_it_names_a_file_or_folder_in(tmp_path, monkeypatch,
                                                                binning):
    """PRESS-0376: the bin's copy must survive a power loss that keeps the
    replacement. A file's own fsync covers its blocks, not the folder entry
    naming it, so the binned file's folder is synced, and so is the folder
    holding each bin folder this call created: bin/ in the Store's folder,
    the stamp in bin/, the kind in the stamp.

    Breaks when copy_to_bin syncs only the copy's bytes, or either binning
    leaves a bin folder it created unsynced."""
    _require_hard_links(tmp_path)
    monkeypatch.setattr(safe_write, "_is_windows", lambda: False)
    monkeypatch.setattr(store_module, "_now", lambda: datetime(2026, 11, 23, 10, 0, 0))  # noqa: DTZ001
    path = write(tmp_path, _entry(slug="binned"), draft=True)
    synced = []
    real_sync = safe_write.sync_folder
    monkeypatch.setattr(safe_write, "sync_folder",
                        lambda folder: (synced.append(Path(folder)), real_sync(folder)))

    getattr(store_module, binning)(tmp_path, path)

    stamp = tmp_path / "bin" / "2026-11-23-100000"
    for folder in (stamp / _DRAFTS, stamp, tmp_path / "bin", tmp_path):
        assert folder in synced, f"{folder.relative_to(tmp_path)} was never synced"


def test_a_write_finishes_a_move_cut_short_first(tmp_path):
    """PRESS-0005 §4.1: a move killed between its link and its unlink leaves one
    file under both folders. A write to either name then replaces only its own
    side, and the slug names two different entries -- the next publish
    refuses with SlugInUse and the stale copy stays. The write finishes the
    move first, into the folder it writes.

    Breaks when write consults no other folder for the same file."""
    _require_hard_links(tmp_path)
    draft = Path(write(tmp_path, _entry(slug="halfway", body="Old.\n"), draft=True))
    (tmp_path / _PUBLISHED).mkdir(exist_ok=True)
    os.link(draft, tmp_path / _PUBLISHED / f"halfway{_SUFFIX}")

    write(tmp_path, _entry(slug="halfway", body="New.\n"), draft=True)

    assert not (tmp_path / _PUBLISHED / f"halfway{_SUFFIX}").exists(), (
        "the published half of the cut-short move was left as a stale copy")
    assert read(draft).body == "New.\n"
    publish(tmp_path, "halfway")


def test_a_refused_identity_names_its_own_reason(tmp_path):
    """PRESS-0213 § 4.1: each refused answer says why in its own words. A
    description may be empty, so its refusal never says it is.

    Breaks when a refusal falls through to another field's sentence."""
    reasons = {
        store_module.Identity("two\nlines"): "the name is empty or holds a line break",
        store_module.Identity("A", "two\nlines"): "the description holds a line break",
        store_module.Identity("A", icon=".hidden.jpg"): "the icon is not a photograph's name",
        store_module.Identity("A", picture=".hidden.jpg"):
            "the picture is not a photograph's name",
        store_module.Identity("A", language="English"):
            "the language is not a language's code",
    }
    assert {store_module.identity_problem(each) for each in reasons} == {
        field.name for field in dataclasses.fields(store_module.Identity)}
    for identity, reason in reasons.items():
        with pytest.raises(StoreError) as raised:
            store_module.write_identity(tmp_path, identity)
        assert str(raised.value) == f"identity.json: {reason}"


def test_every_identity_field_survives_a_write_and_a_read(tmp_path):
    """PRESS-0213 § 4.1, PRESS-0227 § 4.1, PRESS-0241 § 4.4: each field goes to
    the file under its own name and comes back in its own place.

    Breaks when a field is read by position into the wrong slot, or a field is
    left out of the write."""
    pictures = tmp_path / "photographs"
    pictures.mkdir()
    full = store_module.Identity("A", "One line.", icon="icon.jpg",
                                 picture="share.jpg", language="fr")
    store_module.write_identity(tmp_path, full)
    held = json.loads(store_module.identity_path_for(tmp_path).read_text(encoding="utf-8"))
    assert held == {field.name: getattr(full, field.name)
                    for field in dataclasses.fields(store_module.Identity)}
    assert store_module.read_identity(tmp_path) == full


def test_the_mark_changes_with_any_file_a_press_reads(tmp_path):
    """PRESS-0337 § 4.6: equal marks mean nothing a press reads has changed,
    photographs in their own subfolders and the settings file included.

    Breaks when the mark misses a nested file, or differs with nothing changed."""
    write(tmp_path, _entry(slug="seaside"), draft=False)
    nested = tmp_path / "photographs" / "originals" / "beach.jpg"
    nested.parent.mkdir(parents=True)
    nested.write_bytes(b"one")
    settings_file = tmp_path / "settings.json"
    settings_file.write_text("{}", encoding="utf-8")

    first = store_module.mark(tmp_path, settings_file)
    assert store_module.mark(tmp_path, settings_file) == first

    nested.write_bytes(b"three")
    changed = store_module.mark(tmp_path, settings_file)
    assert changed != first, "a photograph in a subfolder changed and the mark did not"
    (nested.parent / "more.jpg").write_bytes(b"x")
    assert store_module.mark(tmp_path, settings_file) != changed
    grown = store_module.mark(tmp_path, settings_file)
    settings_file.write_text('{"a": 1}', encoding="utf-8")
    assert store_module.mark(tmp_path, settings_file) != grown


def test_a_name_keeps_its_own_alphabet(tmp_path):
    """PRESS-0005 INV-17 (PRESS-0175): fold_name keeps another alphabet's
    letters and folds a Latin name as safe_slug does, and every name it
    returns is a legal slug. Breaks when a Cyrillic letter is dropped, a
    final sigma is kept, or path_for admits an upper-case or NFD name."""
    folded = {"Привет, мир!": "привет-мир", "Λόγος": "λόγοσ", "你好，世界": "你好-世界",
              "Café Olé!": "cafe-ole", "—": "", "a" + chr(9) + "b": "ab", "Ｓｅａ ２": "sea-2",
              "Ταΰγετος": "ταΰγετοσ"}
    assert {text: store_module.fold_name(text) for text in folded} == folded
    for name in (name for name in folded.values() if name):
        store_module.path_for(tmp_path, name, draft=True)
    breve, kelvin = chr(0x306), chr(0x212A)
    for refused in ("Привет", "и" + breve, "é", "a/b", kelvin + "elvin"):
        with pytest.raises(StoreError):
            store_module.path_for(tmp_path, refused, draft=True)
    assert store_module.own_letter("п") and store_module.own_letter("你")
    # U+2183 case-folds to a Latin letter, so it is not an own letter either.
    assert not any(map(store_module.own_letter, ("é", "ａ", kelvin, "/", ".", "-", chr(0x2183))))


def test_every_name_fold_name_gives_is_one_path_for_takes(tmp_path):
    """PRESS-0005 INV-17, over every code point: a letter whose case-folded
    form is no longer in NFC (Greek U+0390, U+03B0 and the polytonic
    letters) or is Latin (U+2183) must not yield a name path_for refuses.
    Breaks when the legal-name test asks for the plain casefold."""
    names = {store_module.fold_name(chr(point)) for point in range(0x110000)
             if not 0xD800 <= point <= 0xDFFF}
    names.discard("")
    refused = []
    for name in sorted(names):
        try:
            store_module.path_for(tmp_path, name, draft=True)
        except StoreError:
            refused.append(name)
    assert refused == []
