"""The Store — one file per entry, drafts kept apart from published.

The contract is docs/specs/PRESS-0005-store.md. The Store is handed its
folder and never derives one (§3 decision 1), exactly as Settings is. It
never produces HTML, never reaches the network, and never opens the site
folder (§4.6) — so it imports neither `pressless.marks` nor any network
module (INV-1).

Every read and write names UTF-8 and its line-ending rule explicitly: LF,
or no translation at all for pages and the look's files, which are written
as given. Python's default text encoding is the locale's — cp1252 on
Windows — and its default newline is the platform's, so an unnamed write
would produce CRLF in cp1252 there. A
changed line ending is a changed file to git, and every publish would then
look as though it had touched the whole site (§4.2).
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import stat
import unicodedata
from dataclasses import dataclass, fields
from datetime import datetime
from pathlib import Path
from typing import NoReturn

import pressless.os_reason as os_reason
import pressless.safe_write as safe_write
from pressless.notices import notify
from pressless.safe_write import patiently, write_whole
from pressless.words import ENGLISH


@dataclass(frozen=True)
class Entry:
    slug: str                            # the address's last segment; never empty
    title: str                           # may be empty -- many entries have none
    date: datetime                       # date and time; ordering needs the time
    categories: tuple[str, ...]
    tags: tuple[str, ...]
    body: str                            # verbatim, every newline a line break
    extra: tuple[tuple[str, str], ...]   # unrecognised header fields, in file order


# The five §4.2 recognises, in the order §4.5 writes them. INV-8 locks the
# set: a sixth changes a file format three other items bind to.
RECOGNISED_FIELDS = ("Title", "Slug", "Date", "Categories", "Tags")
LIST_SEPARATOR = ", "
FILE_SUFFIX = ".txt"
PUBLISHED_FOLDER = "published"
DRAFTS_FOLDER = "drafts"
BIN_FOLDER = "bin"

_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# §4.2: what safe_slug already yields, so every live address satisfies it.
# Pinned because the slug becomes a file name -- unpinned it admits "/", "\"
# and "..", which write outside the handed folder, and admits two slugs
# differing only in case, which are one file on Windows and two on Linux.
_ASCII_SLUG = frozenset("abcdefghijklmnopqrstuvwxyz0123456789-")

# PRESS-0211 § 4.2: an Entry.extra field, so the format does not change. The
# key reaches a published page and a Firestore address, and a hand-edited field
# failing this gets no buttons rather than a broken page.
VOTE_KEY = "vote-key"
_LEGAL_VOTE_KEY = re.compile(r"""\A[0-9]{4}-[0-9]{2}-[0-9]{2}-[^/\s"'<>&]{1,189}\Z""")


def vote_key(entry: Entry) -> str | None:
    """The key an entry's votes are kept under: its `vote-key` field where it
    has one, else its date and slug. None where that fails the pattern."""
    key = next((value for name, value in entry.extra if name == VOTE_KEY), None)
    if key is None:
        when = entry.date
        key = f"{when.year:04d}-{when.month:02d}-{when.day:02d}-{entry.slug}"
    return key if _LEGAL_VOTE_KEY.fullmatch(key) else None


# §4.2: refused on EVERY system, not only Windows. Windows resolves these
# names whatever the extension, so opening `nul.txt` there reaches the null
# device rather than failing -- the write appears to succeed and the entry is
# gone, which is worse than a refusal. One rule rather than one per system is
# what makes an entry that saves on one machine save on the other (PRESS-0067).
#
# The list and its rule are safe_write's, which the Publisher shares. A slug
# is tested against the list whole: _legal has already refused dots,
# capitals, `$` and the superscripts.


class StoreError(Exception):
    """A file or a value the Store will not act on."""


class EntryNotFound(StoreError):
    """No entry at that path, or no folder to look in."""


class StoreNotice(UserWarning):
    """Something the caller should know that is not a failure (§4.1).

    Emitted where a listing passed a file over (INV-12), where a move left a
    second file naming one slug (INV-13), and where a write could not make its
    file owner-only (INV-11). Each is the writer's own doing and none costs him
    his writing, so refusing would take away something that works.

    One notice per occasion. Suppressing repeats is the caller's: the default
    warnings filter shows a repeat once, but a caller that CAPTURES sees every
    one -- and capturing is what the Face must do to render it.

    Raised with a key in the words table and its slots, kept as `key` and
    `slots`; its str() is the English words, which the log records
    (PRESS-0242).
    """

    def __init__(self, key: str, **slots: str) -> None:
        super().__init__(ENGLISH[key].format_map(slots))
        self.key, self.slots = key, slots


class SlugInUse(StoreError):
    """The destination already holds that slug; nothing was moved."""


def path_for(folder: Path, slug: str, *, draft: bool) -> Path:
    """Where the entry at `slug` sits, published or draft.

    The slug is checked here rather than in each caller, so guarding it once
    covers write, publish and unpublish alike (§4.2). The check itself is
    _refuse_illegal_slug, which exists and the other kinds' path_for calls
    also make.
    """
    _refuse_illegal_slug(slug, "a slug")
    subfolder = DRAFTS_FOLDER if draft else PUBLISHED_FOLDER
    return Path(folder) / subfolder / f"{slug}{FILE_SUFFIX}"


def exists(folder: Path, slug: str) -> bool:
    """Whether either folder holds `slug`.

    Across both, because §3 decision 5's uniqueness is Store-wide. It is a
    rule callers keep, not one `write` enforces: PRESS-0012 asks before
    offering a new entry and PRESS-0007 before writing an imported one,
    and Import writes both folders in one pass (§4.1).

    Answered from the folder's own names rather than by composing the name
    and asking the platform, which resolves `<slug>.TXT` on Windows and not
    on Linux (§4.3, PRESS-0067). The WHOLE name is folded, as `_folded` says
    -- A-Z and own letters (PRESS-0175), nothing else: Windows matches a
    hand-renamed `Seaside.txt` to `seaside` and a write of that slug
    replaces it, while a look-alike such as the Kelvin sign stays a separate
    file there (measured, PRESS-0159). The slug is still refused here where
    it is illegal, so a caller handed a name the writer typed gets a
    `StoreError` rather than `False`.
    """
    _refuse_illegal_slug(slug, "a slug")
    return any(slug in _slugs_in(folder, draft=draft) for draft in (False, True))


def list_slugs(folder: Path, *, draft: bool) -> tuple[str, ...]:
    """The slugs in one folder, sorted, read off the file names (§4.4).

    Opens nothing. A missing published/ or drafts/ is not an error -- they
    are the Store's own layout rather than the caller's, so a fresh install
    needs no setup step for them (§6).
    """
    handed = _handed(folder)
    subfolder = handed / (DRAFTS_FOLDER if draft else PUBLISHED_FOLDER)
    return _only_usable(
        _raw_names(subfolder, FILE_SUFFIX),
        subfolder,
        lambda slug: path_for(handed, slug, draft=draft),
    )


def _slugs_in(handed: Path, *, draft: bool) -> set[str]:
    """Every address one folder's files take, `_folded` (§4.3, INV-15).

    `exists`'s alone. `list_slugs` does not fold the stem -- `Seaside.txt` is
    a name `path_for` refuses, so the listing passes it over and names it
    (INV-12) while this still reports `seaside` taken. That is the safe way
    round, and §4.3 states it.

    A set, because names differing only in case take one address. A missing
    subfolder holds nothing: the folders are the Store's own layout, so a
    fresh install needs no setup step for them (§6).
    """
    subfolder = Path(handed) / (DRAFTS_FOLDER if draft else PUBLISHED_FOLDER)
    if not subfolder.is_dir():
        return set()
    return {
        _folded(path.name)[: -len(FILE_SUFFIX)]
        for path in subfolder.iterdir()
        # Longer than the suffix, because a file named exactly ".txt" leaves
        # an empty slug -- which path_for refuses, so a listing carrying one
        # cannot be handed back to the Store (PRESS-0067).
        if path.is_file()
        and len(path.name) > len(FILE_SUFFIX)
        and _folded(path.name).endswith(FILE_SUFFIX)
    }


# A-Z to a-z and nothing else (§4.3). str.lower and str.casefold also fold
# look-alikes -- the Kelvin sign becomes "k" -- which Windows keeps as separate
# file names (measured, PRESS-0159), so they would report an address taken
# that no write could reach. NTFS keeps dotless i and long s (U+0131, U+017F)
# apart from i and s as well (measured, PRESS-0400).
_A_TO_Z = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")


def _folded(name: str) -> str:
    """`name` with A-Z folded to a-z and each own letter case-folded and
    composed (NFC), as Windows compares a file name (INV-15). Not `casefold`
    throughout: it turns the Kelvin sign into k. Composed, because the Greek
    `ΐ` case-folds to three characters and a slug is in NFC."""
    return "".join(unicodedata.normalize("NFC", ch.casefold()) if own_letter(ch) else ch
                   for ch in name.translate(_A_TO_Z))


def own_letter(ch: str) -> bool:
    """§ 4.2 (PRESS-0175): a letter, mark or decimal digit of an alphabet
    other than Latin. None is one a Latin name folds to, so none is a
    look-alike of a-z or 0-9, and none is a separator. Its case-fold is
    checked too: U+2183, a Roman numeral, folds to a Latin letter."""
    category = unicodedata.category(ch)
    return ((category[0] in "LM" or category == "Nd")
            and not any("LATIN" in unicodedata.name(part, "") for part in ch + ch.casefold())
            and not any(part.isascii() for part in unicodedata.normalize("NFKD", ch)))


def fold_name(text: str) -> str:
    """§3 decision 4's rule: control and format characters dropped; then, in
    NFKD, an ASCII letter or digit kept lower-cased, any other ASCII
    character a hyphen, an own letter kept case-folded with the marks that
    follow it, and anything else dropped, as `safe_slug` drops it. Each run
    of hyphens is one, none at either end, and the whole in NFC. "" where
    nothing survives."""
    kept: list[str] = []
    after_own = False
    plain = "".join(ch for ch in text if unicodedata.category(ch) not in ("Cc", "Cf"))
    for ch in unicodedata.normalize("NFKD", plain):
        mark = unicodedata.category(ch)[0] == "M"
        if ch.isascii():
            kept.append(ch.lower() if ch.isalnum() else "-")
            after_own = False
        elif own_letter(ch) and (after_own or not mark):
            kept.append(ch.casefold())
            after_own = True
        elif not mark:
            after_own = False
    return re.sub(r"-+", "-", unicodedata.normalize("NFC", "".join(kept))).strip("-")


def _legal(name: str) -> bool:
    """§ 4.2's name rule but the device names."""
    return (bool(name) and unicodedata.normalize("NFC", name) == name
            and all(ch in _ASCII_SLUG or own_letter(ch) for ch in name)
            and _folded(name) == name)


def read(path: Path) -> Entry:
    """Read one entry file. Writes nothing -- ever (§4.4, INV-2).

    Not a repair, not a normalisation, not a re-save of a header it found
    untidy. A file that cannot be parsed raises StoreError naming the file;
    it is never rewritten into something parseable, because S3 invites
    hand-editing and a silent repair loses what the writer meant.

    Bytes are decoded here rather than opened as text, so no newline
    translation can reach the body: every line break the writer typed is
    still there, which is S2 (INV-5).
    """
    target = Path(path)
    text = _read_text(target)
    if text is None:
        raise EntryNotFound(f"there is no entry {target.stem!r}")
    # Notepad offers to save UTF-8 with a byte-order mark. Kept, it becomes
    # part of the first field's name and the title moves to extra in silence.
    # One is dropped; write never emits one (§4.2, INV-16).
    text = text.removeprefix("\ufeff")

    # A blank line ends the header, and a Windows editor spells that line
    # "\r\n\r\n" -- which contains no "\n\n" at all, so looking only for the
    # Unix spelling rejected the writer's own entry after his editor saved it
    # (PRESS-0047). Both are accepted and the EARLIER one wins: a body may
    # hold blank lines of its own, and the header ends at the first.
    # The body is handed back exactly as found either way. §4.4 forbids a
    # repair and INV-5 keeps every line break he typed, so a CRLF body stays
    # CRLF rather than being quietly converted.
    breaks = [at for at in (text.find("\n\n"), text.find("\r\n\r\n")) if at >= 0]
    if not breaks:
        raise StoreError(
            f"{target.name} has no blank line, so where the header ends and the "
            f"body begins is undecidable"
        )
    at = min(breaks)
    header = text[:at]
    body = text[at + (4 if text.startswith("\r\n\r\n", at) else 2):]

    title = ""
    slug = None
    date = None
    categories: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    extra: list[tuple[str, str]] = []

    for line in header.split("\n"):
        name, colon, value = line.partition(":")
        if not colon:
            raise StoreError(f"{target.name}: header line {line!r} has no colon")
        # Compared stripped, so " Title: x" is the Title rather than a near
        # miss routed to extra -- which read back as an empty title and made
        # write() emit a second, empty "Title:" line beside it (PRESS-0048).
        name = name.strip()
        if name == "Title":
            title = value.strip()
        elif name == "Slug":
            slug = value.strip()
        elif name == "Date":
            date = _parse_date(value.strip(), target)
        elif name == "Categories":
            categories = _parse_list(value)
        elif name == "Tags":
            tags = _parse_list(value)
        elif not name:
            # Kept as an extra named '', the entry opened and could never be
            # saved, since write refuses an empty name. Refused here, naming
            # the file, as PRESS-0074 does for the slug (§4.2).
            raise StoreError(f"{target.name}: header line {line!r} has no name before its colon")
        else:
            # Kept and never dropped, which is ADR-0001's promise, and read
            # exactly as the recognised fields are -- one rule for every
            # field rather than two.
            extra.append((name, value.strip()))

    # An absent Title, Categories or Tags reads as empty rather than as an
    # error (§4.2). Only these two are a parse failure: without a slug the
    # entry has no address, and without a date it has no place in the
    # archive.
    if not slug:
        raise StoreError(f"{target.name} has no Slug, so it names no address")
    # §4.2 states the slug rule of a slug, not only of one being written. A
    # hand-created file agreeing with its own header otherwise read as an
    # Entry `write` refuses, so the refusal reached him after he had edited
    # rather than when he opened it (PRESS-0074). The one rule is reused
    # rather than restated (INV-3); only the path is added.
    try:
        _refuse_illegal_slug(slug, "a slug")
    except StoreError as exc:
        raise StoreError(f"{target.name}: {exc}") from exc
    if date is None:
        raise StoreError(f"{target.name} has no Date")

    if target.stem != slug:
        raise StoreError(
            f"{target.name} is named for {target.stem!r} but its Slug header says "
            f"{slug!r}; the header is authoritative, so rename the file or "
            f"correct the header"
        )

    return Entry(
        slug=slug,
        title=title,
        date=date,
        categories=categories,
        tags=tags,
        body=body,
        extra=tuple(extra),
    )


def write(folder: Path, entry: Entry, *, draft: bool) -> Path:
    """Write `entry` into one folder, whole or not at all.

    Create-or-replace within its own folder: the slug identifies the entry,
    so writing a slug that folder already holds replaces that entry, and
    this consults no other folder (§4.1) but to finish a move cut short.
    Store-wide uniqueness is a rule callers keep -- Import writes both
    folders in one pass, and a write that consulted the other could not.

    A temporary file in the destination folder, then os.replace, which is
    atomic on both systems: an interrupted save leaves the previous file
    rather than half an entry (§4.5, INV-3).
    """
    target = path_for(folder, entry.slug, draft=draft)
    _refuse_what_the_format_cannot_carry(entry)
    other = path_for(folder, entry.slug, draft=not draft)
    if _same_file(other, target):
        # A move killed between its link and its unlink: one file under both
        # names. Replacing this name alone would leave the other as a stale
        # second entry with this slug, so the move ends in this folder first.
        _finish_a_cut_short_move(other, entry.slug)
    _write_atomically(folder, target, _entry_text(entry), prefix=".entry-", newline="\n")
    return target


def publish(folder: Path, slug: str) -> Path:
    """Move a draft into the published folder. Reads no body, writes none."""
    return _move(folder, slug, from_draft=True)


def unpublish(folder: Path, slug: str) -> Path:
    """Move a published entry back into drafts.

    Required rather than symmetric: docs/design.md § What may depend on what
    has an undo turn an entry the fetched state does not hold back into a
    draft (§4.1).
    """
    return _move(folder, slug, from_draft=False)


def _now() -> datetime:
    """The moment a move into the bin is stamped with (§4.1).

    A function rather than an inline call so a test can set it: two
    binnings a second apart must land in two folders, and nothing short of
    controlling the clock can show that they do (INV-14).
    """
    return datetime.now()  # noqa: DTZ005 -- a folder name, read by him


def move_to_bin(folder: Path, path: Path) -> Path:
    """Move one file the Store holds into the bin, and say where it went.

    Nothing the Store holds is ever unlinked (§4.1, INV-14). The file goes to
    bin/<stamp>/<its relative path>, so the writer can move it back by hand
    and an entry's name still matches its Slug header. Exactly the path it is
    handed: an entry's comments file is the caller's second call.

    Only a file inside one of _BINNABLE's folders. A photograph's original,
    the bin itself, and a file directly in `folder` -- where the settings
    file lives -- are refused, so no caller can bin one by mistake.
    """
    source, target, relative = _bin_target(folder, path, "moved")
    try:
        holders = _make_bin_folders(target)
        _move_without_overwriting(source, target)   # syncs target's folder
        for holder in holders:
            safe_write.sync_folder(holder)
    except FileExistsError as exc:
        raise StoreError(
            f"the bin already holds {relative.as_posix()} from this second; "
            f"nothing was moved"
        ) from exc
    except OSError as exc:
        raise StoreError(
            f"{source.name} could not be moved to the bin: {_why(exc)}"
        ) from exc
    return target


def copy_to_bin(folder: Path, path: Path) -> Path:
    """move_to_bin's twin that leaves the file in place, so it is never absent
    while its replacement is written (PRESS-0196 § 4.4). The same files only,
    and the copy refuses rather than replacing one already in the bin."""
    source, target, relative = _bin_target(folder, path, "copied")
    try:
        data = source.read_bytes()
        holders = _make_bin_folders(target)
        try:
            with open(target, "xb") as copy:
                copy.write(data)
                # Synced, with the folders naming it below, before the caller
                # writes the replacement, or a power loss can keep the
                # replacement and lose this copy (PRESS-0376).
                copy.flush()
                os.fsync(copy.fileno())
        except FileExistsError:
            raise                   # not this call's file: it is left alone
        except BaseException:
            # This call's own cut-short copy, never a file the Store holds
            # (INV-14). Left, it reads as his old file and refuses a retry in
            # the same second as "already holds" (PRESS-0312). Removed after
            # the close, because Windows refuses to remove an open file.
            with contextlib.suppress(OSError):
                target.unlink()
            raise
        for holder in (target.parent, *holders):
            safe_write.sync_folder(holder)
    except FileExistsError as exc:
        raise StoreError(
            f"the bin already holds {relative.as_posix()} from this second; "
            f"nothing was copied"
        ) from exc
    except OSError as exc:
        raise StoreError(
            f"{source.name} could not be copied to the bin: {_why(exc)}"
        ) from exc
    return target


def _make_bin_folders(target: Path) -> list[Path]:
    """Create the bin folders `target` goes in, and return each folder that
    gained one, deepest first. A file's own sync covers its blocks, not the
    entry naming it (safe_write.sync_folder), so each of these is synced too
    once the file is in place."""
    holders = []
    level = target.parent
    while not level.exists():
        holders.append(level.parent)
        level = level.parent
    target.parent.mkdir(parents=True, exist_ok=True)
    return holders


def _bin_target(folder: Path, path: Path, verb: str) -> tuple[Path, Path, Path]:
    """The checks move_to_bin and copy_to_bin share, and where the file goes:
    (source, bin/<stamp>/<relative path>, relative path)."""
    handed = Path(folder)
    source = Path(path)
    try:
        relative = source.relative_to(handed)
    except ValueError:
        relative = None
    if (
        relative is None
        or len(relative.parts) != 2
        or relative.parts[0] not in _BINNABLE
    ):
        raise StoreError(
            f"{source.name} is not a file the Store holds as writing, so it "
            f"was not {verb} to the bin"
        )
    if not source.is_file():
        verb_to = "move" if verb == "moved" else "copy"
        raise EntryNotFound(f"there is no file {source.name} to {verb_to} to the bin")
    target = handed / BIN_FOLDER / _now().strftime("%Y-%m-%d-%H%M%S") / relative
    return source, target, relative


def _move(folder: Path, slug: str, *, from_draft: bool) -> Path:
    """The one mechanism behind publish and unpublish.

    Refuses rather than overwriting (INV-10). os.replace is silent about a
    destination that exists, and a silent rename here destroys the entry at
    the destination -- which is what §3 decision 5's uniqueness rule exists
    to make impossible, and what this enforces.
    """
    source = path_for(folder, slug, draft=from_draft)
    target = path_for(folder, slug, draft=not from_draft)
    if not source.is_file():
        raise EntryNotFound(f"there is no entry {slug!r} in {source.parent.name}")
    occupied = (
        f"{target.parent.name} already holds {slug!r}; nothing was moved. One of the "
        f"two has to be renamed before this can go ahead"
    )
    if target.exists():
        if _same_file(source, target):
            # A move killed between its link and its unlink: one file in both
            # folders, not two entries. Finishing it overwrites nothing (INV-10).
            _finish_a_cut_short_move(source, slug)
            _report_a_stranded_twin(target, slug)
            return target
        raise SlugInUse(occupied)
    try:
        target.parent.mkdir(exist_ok=True)
        _move_without_overwriting(source, target)
    except FileExistsError as exc:
        # The destination appeared between the check above and the move. The
        # check is a check, not a guarantee (PRESS-0067).
        raise SlugInUse(occupied) from exc
    except OSError as exc:
        raise StoreError(
            f"{slug!r} could not be moved to {target.parent.name}: {_why(exc)}"
        ) from exc
    # After the move, so a move that failed is never described (PRESS-0162).
    _report_a_stranded_twin(target, slug)
    return target


def _same_file(source: Path, target: Path) -> bool:
    try:
        return os.path.samefile(source, target)
    except OSError:
        return False


def _finish_a_cut_short_move(source: Path, slug: str) -> None:
    try:
        os.unlink(source)
    except OSError as exc:
        raise StoreError(
            f"{slug!r} could not be moved out of {source.parent.name}: {_why(exc)}"
        ) from exc
    safe_write.sync_folder(source.parent)


def _report_a_stranded_twin(target: Path, slug: str) -> None:
    """Name a file the move just stranded; the move went ahead (INV-13).

    `path_for` composes the suffix exactly, so a destination differing only in
    the suffix's case is not a collision the move can see. It goes ahead, and
    the writer's own file is then invisible to `read` from that moment with
    nothing said -- which is what this reports.

    Refusing was the alternative and was rejected: it would let a file he
    renamed himself block a publish, with nothing to do about it but rename
    the file back.

    The comparison is §4.3's fold (A-Z and own letters) over the destination
    folder's file names, the one `exists` uses, so a look-alike is not called a twin.
    `_slugs_in` is not the mechanism: it returns slugs rather than names, so it
    can say a twin exists and cannot say what it is called -- and the notice
    has to name it.
    """
    folder = target.parent
    if not folder.is_dir():
        return
    for path in folder.iterdir():
        if path.name != target.name and _folded(path.name) == _folded(target.name):
            # report -> _move -> publish or unpublish -> their caller.
            notify(StoreNotice("notice.store.twin", twin=path.name,
                               target=target.name), stacklevel=4)


def _move_without_overwriting(source: Path, target: Path) -> None:
    """Move `source` onto `target`, refusing rather than replacing it.

    os.replace is silent about a destination that exists, so the refusal
    cannot rest on the exists() check: §6 names a second copy of the app as a
    real case, and between the check and the rename that copy -- or a hand
    copy -- can create the destination, which the rename then destroys.
    INV-10 says that cannot happen, so the operation itself refuses.

    Two calls, because no single one refuses on both systems. os.rename
    raises FileExistsError on Windows when the target exists and silently
    replaces it on POSIX; os.link raises FileExistsError on POSIX. Both
    raise the same error, so the caller branches once.

    The POSIX route needs a filesystem that has hard links. On one that does
    not, a move raises StoreError carrying the system's reason, which is
    visible rather than quiet.
    """
    # safe_write's own check, not this module's _is_windows: `patiently`
    # retries only where safe_write says Windows, so the route and its retry
    # must read the one check or a patch of one gives half a Windows move
    # (PRESS-0302).
    if safe_write._is_windows():
        patiently(lambda: os.rename(source, target))
        return
    os.link(source, target)
    try:
        os.unlink(source)
    except BaseException:
        # Take the link back, so one slug never names a file in both folders
        # while the caller reports the move as not made (PRESS-0135).
        with contextlib.suppress(OSError):  # both stay; the failure raised says so
            os.unlink(target)
        raise
    safe_write.sync_folder(target.parent)
    safe_write.sync_folder(source.parent)


def _refuse_what_the_format_cannot_carry(entry: Entry) -> None:
    """INV-9: refuse a value the format cannot carry, before anything is
    written. Raising after a partial write would leave a file the next read
    cannot parse, so this runs first and writes nothing.

    A comma in Title is fine -- the header runs to the end of the line, so
    nothing splits it, and refusing one would reject archive entries that
    exist. Date needs a check after all: being a datetime refuses neither of
    the two things §4.2's format cannot hold (PRESS-0067 item 6).
    """
    # A zone is refused; a fraction of a second is not. §4.2 splits them
    # because the losses differ. An offset dropped in silence stores a wall
    # clock from somewhere else and reads back as a fact, so the caller is
    # made to decide -- and §4.2 names the decision, so that Import and the
    # archive test make the same one. A fraction below the format's own
    # resolution misorders nothing, and refusing it would reject
    # datetime.now(), which is the value the Face has when the writer saves.
    date = entry.date
    if date.tzinfo is not None and date.tzinfo.utcoffset(date) is not None:
        raise StoreError(
            f"Date carries the time zone {date.tzinfo}, and an entry's Date is "
            f"written without one -- the offset would be dropped in silence and "
            f"the entry stored at a wall clock from somewhere else. Drop the "
            f"offset and keep the wall clock before writing"
        )

    one_line = [("Title", entry.title), ("Slug", entry.slug)]
    one_line.extend((f"Categories[{i}]", v) for i, v in enumerate(entry.categories))
    one_line.extend((f"Tags[{i}]", v) for i, v in enumerate(entry.tags))
    # The rule reaches extra deliberately (§4.2): writing back a field the
    # next read cannot parse would break ADR-0001's promise in the act of
    # keeping it. Its name carries a value too -- a newline in either splits
    # the line.
    for name, value in entry.extra:
        # Three ways an extra field's NAME breaks the format, none of which
        # the line-break rule below catches (PRESS-0048). Each is silent:
        # the write succeeds and the damage appears on the next read.
        bare = name.strip()
        if not bare:
            raise StoreError(
                "an extra field has an empty name, and a header line with "
                "nothing before its colon reads back as a field named ''"
            )
        if ":" in name:
            raise StoreError(
                f"extra field name {name!r} contains a colon, which is what "
                f"separates a name from its value -- the next read would "
                f"split it at the first one"
            )
        if bare in RECOGNISED_FIELDS:
            raise StoreError(
                f"extra field name {name!r} is a field this format already "
                f"carries -- the next read is last-wins, so it would replace "
                f"the entry's own {bare} and then vanish"
            )
        one_line.append((f"extra name {name!r}", name))
        one_line.append((f"extra {name}", value))

    for where, value in one_line:
        if "\n" in value or "\r" in value:
            raise StoreError(
                f"{where} contains a line break, and a header value is one "
                f"line -- a wrapped value would be read back as a new field"
            )

    for where, values in (("Categories", entry.categories), ("Tags", entry.tags)):
        for value in values:
            if "," in value:
                raise StoreError(
                    f"{where} value {value!r} contains a comma, which is "
                    f"{LIST_SEPARATOR!r}'s separator -- it would be silently "
                    f"split into two on the next read"
                )
            if not value.strip() or value != value.strip():
                raise StoreError(
                    f"{where} value {value!r} is empty or has space at an "
                    f"edge, which the next read drops -- so it would not "
                    f"read back as written"
                )


def _parse_list(value: str) -> tuple[str, ...]:
    """Split on the comma and strip around each value, so a file
    hand-edited without the space still reads (§4.2)."""
    return tuple(part.strip() for part in value.split(",") if part.strip())


def _parse_date(value: str, target: Path) -> datetime:
    # Naive on purpose: §4.2 fixes Date as YYYY-MM-DD HH:MM:SS, which carries
    # no zone, and that is the shape the export and the live generator both
    # already use. An aware datetime here would not round-trip the format.
    try:
        return datetime.strptime(value, _DATE_FORMAT)  # noqa: DTZ007
    except ValueError as exc:
        raise StoreError(
            f"{target.name}: Date is {value!r}, not YYYY-MM-DD HH:MM:SS"
        ) from exc


def _read_bytes(target: Path) -> bytes | None:
    """The file's bytes; None where there is no file. Every Store reader
    starts here, so each raises the same StoreError without a full path
    (PRESS-0005 § 4.4); each states its own answer for a missing file."""
    try:
        return target.read_bytes()
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise StoreError(f"{target.name} could not be read: {_why(exc)}") from exc


def _read_text(target: Path) -> str | None:
    """The file decoded as UTF-8; None where there is no file. Never decoded
    with a replacement character: that would silently change his file on the
    next save (PRESS-0006 § 6)."""
    data = _read_bytes(target)
    if data is None:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise StoreError(f"{target.name} is not UTF-8: {exc}") from exc


# What _read_json answers for a missing file. Not None: a file holding
# `null` is a damaged file, never an absent one.
_NO_FILE = object()


def _read_json(target: Path) -> object:
    """The file's JSON value; _NO_FILE where there is no file."""
    data = _read_bytes(target)
    if data is None:
        return _NO_FILE
    try:
        return json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise StoreError(f"{target.name} is not readable JSON: {exc}") from exc


def _why(exc: Exception) -> str:
    """The reason an error carries, never its own words.

    A stock file error quotes the path it failed on, and PRESS-0005 § 4.4
    forbids a full path in anything the Store raises or emits, so an OSError
    gives `os_reason.of`'s reason alone. A UnicodeError names no path, so its
    own words stand.
    """
    return os_reason.of(exc) if isinstance(exc, OSError) else str(exc)


# ---------------------------------------------------------------------------
# PRESS-0006 — the rest of the Store: fixed pages, furniture, templates,
# comments, and where a photograph's original sits.
#
# The contract is docs/specs/PRESS-0006-pages-furniture-comments.md. These
# share the name rule, the atomic write, the error types and the folder handle
# with the entry code above, which is why they are here rather than in a second
# module (§8): one part of the design, one Store.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Comment:
    identifier: str    # unique within its file; what a reply points at
    author: str        # the name as given, published as it is today
    author_url: str    # may be empty
    date: datetime     # naive wall clock, as Entry.date is
    body: str          # verbatim
    parent: str        # the identifier this replies to, or "" if top level


PAGES_FOLDER = "pages"
FURNITURE_FOLDER = "furniture"
TEMPLATES_FOLDER = "templates"
COMMENTS_FOLDER = "comments"
PHOTOGRAPHS_FOLDER = "photographs"
FILES_FOLDER = "files"               # PRESS-0197: uploads that are not photographs
FORWARDS_FOLDER = "forwards"         # PRESS-0182: an old address -> the one it forwards to
FORWARDS_FILE = "forwards.json"
PAGE_FORWARDS_FILE = "pages.json"    # PRESS-0195: a renamed page's old name -> its new one
ADDRESS_FORWARDS_FILE = "addresses.json"   # PRESS-0210: a brought-in page's old path -> its name
OPTIONS_FOLDER = "options"           # PRESS-0214: site-wide switches; absent means every default
OPTIONS_FILE = "options.json"
LOOK_FOLDER = "look"                 # PRESS-0126: the site's own style code
IDENTITY_FOLDER = "identity"         # PRESS-0213: the site's name and description
IDENTITY_FILE = "identity.json"
STYLE_CODE_NAME = "style.css"
LOOK_CHOICES_NAME = "choices.json"   # PRESS-0196: what the style code is made from
EXTRA_CSS_NAME = "extra.css"         # PRESS-0196: their own CSS, added last
# PRESS-0196: the look's files, in the order look.digest reads them. Every
# reader of the set reads this, so a fourth file is added here once.
LOOK_FILES = (LOOK_CHOICES_NAME, EXTRA_CSS_NAME, STYLE_CODE_NAME)
# PRESS-0196 § 4.1: where a saved look waits, the same files under the same
# names, until the look itself is published. Not one of WAITING_FOLDERS, which
# the Builder's HTML kinds key, nor of _SITE_FOLDERS: a look is no site alone.
LOOK_WAITING_FOLDER = "look-waiting"
HTML_SUFFIX = ".html"
COMMENTS_SUFFIX = ".json"

# Where a fixed page or furniture file waits while he edits it, under its own
# name, until he publishes it (PRESS-0014 § 4.1). The Builder lists neither.
WAITING_FOLDERS = {PAGES_FOLDER: "pages-waiting", FURNITURE_FOLDER: "furniture-waiting"}

# What move_to_bin takes a file from (PRESS-0005 §4.1): every folder of
# writing the Store holds, and the kept files (PRESS-0197), and nothing else.
# `mark` also reads it as the list of the Store's folders, photographs added:
# a folder taken out of it, or a new one left out, is a change `mark` misses.
_BINNABLE = (
    PUBLISHED_FOLDER, DRAFTS_FOLDER, PAGES_FOLDER, FURNITURE_FOLDER,
    TEMPLATES_FOLDER, COMMENTS_FOLDER, FORWARDS_FOLDER, OPTIONS_FOLDER,
    IDENTITY_FOLDER, LOOK_FOLDER, FILES_FOLDER, *WAITING_FOLDERS.values(),
    LOOK_WAITING_FOLDER,
)

# §3 decision 2: the site has exactly one header, one footer and one
# navigation. The page set is open (decision 8) and this one is not -- both
# constants are exported because the Builder and the Face have to agree about
# whether a fourth furniture file can exist.
FURNITURE_NAMES = ("header", "footer", "navigation")

# §4.1's six fields, in §4.1's order. The set is exact both ways: a comments
# file missing one is unreadable, and one carrying a seventh is refused rather
# than read, because the likeliest seventh is a field §4.5 forbids (§6).
_COMMENT_FIELDS = ("identifier", "author", "author_url", "date", "body", "parent")


class DanglingReply(StoreError):
    """A reply names a parent its own set does not hold; nothing was written."""


def html_path_for(folder: Path, kind: str, name: str, *,
                  waiting: bool = False) -> Path:
    """Where the fixed page or furniture file `name` sits (§4.3).

    One pair of calls serves both because a fixed page and a furniture file
    are the same thing -- HTML held verbatim -- in different folders. Only
    what reads them differs, and that is the Builder's business rather than
    the Store's (§4.1).

    With `waiting`, the copy his edits wait in until he publishes the page:
    same name, same rules, its own folder (PRESS-0014 § 4.1).
    """
    subfolder = _html_subfolder(kind)
    _refuse_illegal_slug(name, f"a {kind} name")
    if kind == FURNITURE_FOLDER and name not in FURNITURE_NAMES:
        raise StoreError(
            f"{name!r} is not a furniture file: the site has one "
            f"{', one '.join(FURNITURE_NAMES)}, and an open furniture folder "
            f"would let a fourth exist that the Builder has no place for"
        )
    if waiting:
        subfolder = WAITING_FOLDERS[kind]
    return Path(folder) / subfolder / f"{name}{HTML_SUFFIX}"


def list_html(folder: Path, kind: str, *, waiting: bool = False) -> tuple[str, ...]:
    """The names in one HTML folder, sorted, read off the file names (§4.4).
    With `waiting`, the names that have a waiting copy (PRESS-0195 § 4.1).

    Opens nothing, as list_slugs does. The fixed-page set is open (§3 decision
    8): Import creates the pages the site has, and a fifth page later costs a
    file rather than a code change.

    The filter is THIS listing's own path_for and not the shared name rule:
    for the furniture folder that is the furniture set as well, so a legal
    slug which is not one of the three is passed over and named (INV-12).
    """
    handed = _handed(folder)
    subfolder = handed / (WAITING_FOLDERS[_html_subfolder(kind)] if waiting
                          else _html_subfolder(kind))
    return _only_usable(
        _raw_names(subfolder, HTML_SUFFIX),
        subfolder,
        lambda name: html_path_for(handed, kind, name, waiting=waiting),
    )


def read_html(path: Path) -> str:
    """One page or furniture file, decoded and otherwise untouched (§4.2).

    Bytes are decoded here rather than opened as text, so no newline
    translation can reach the markup. No parse, no reformat, no reindent, no
    entity rewriting: the file comes back as it went in, markup errors and
    all, which is what lets the code view hand him his own file (INV-1).
    """
    target = Path(path)
    html = _read_text(target)
    if html is None:
        raise StoreError(f"there is no file {target.name}")
    return html


def write_html(folder: Path, kind: str, name: str, html: str, *,
               waiting: bool = False) -> Path:
    """Write a page or furniture file, whole or not at all (§4.4).

    Written with newline translation OFF, so the line endings he saved are the
    line endings on disk. Entries, templates and comments take the LF rule
    instead: a fixed page is different because the code view hands him the file
    entire, so its bytes are his, and rewriting them on save is the
    reformatting §3 decision 1 exists to forbid (INV-1, INV-10).
    """
    target = html_path_for(folder, kind, name, waiting=waiting)
    _write_atomically(folder, target, html, prefix=".page-", newline="")
    return target


def template_path_for(folder: Path, name: str) -> Path:
    """Where the template `name` sits (§4.3)."""
    _refuse_illegal_slug(name, "a template name")
    return Path(folder) / TEMPLATES_FOLDER / f"{name}{FILE_SUFFIX}"


def list_templates(folder: Path) -> tuple[str, ...]:
    """The template names, sorted, read off the file names (§4.4).

    What PRESS-0017's picker binds to, and what write_template names its file
    from. Only names template_path_for accepts, each refusal named (INV-12).
    """
    handed = _handed(folder)
    subfolder = handed / TEMPLATES_FOLDER
    return _only_usable(
        _raw_names(subfolder, FILE_SUFFIX),
        subfolder,
        lambda name: template_path_for(handed, name),
    )


def write_template(folder: Path, entry: Entry) -> Path:
    """Write an entry file into the templates folder (§4.1).

    A template IS an entry file -- the same header, the same blank line, the
    same body, written by the same code (§4.2), so there is nothing new to
    parse. This call exists only because `write` chooses between the two entry
    folders and a template belongs in neither. There is no read_template for
    the mirror reason: `read` takes a path, so it already reads one.

    Nothing here can move a template into an entry folder, and no other call
    offers to (INV-7).
    """
    target = template_path_for(folder, entry.slug)
    _refuse_what_the_format_cannot_carry(entry)
    _write_atomically(folder, target, _entry_text(entry), prefix=".entry-", newline="\n")
    return target


def comments_path_for(folder: Path, slug: str) -> Path:
    """Where the comments on `slug` sit (§4.3).

    A folder of their own rather than beside the entry (§3 decision 5).
    list_slugs returns every name ending in the entry suffix, so a comments
    file sharing that folder would be returned as an entry; a separate folder
    settles that and leaves the entry folders one rule -- one file, one entry.

    The file is named for the entry it belongs to, which is what makes it
    findable without an index.
    """
    _refuse_illegal_slug(slug, "a comments slug")
    return Path(folder) / COMMENTS_FOLDER / f"{slug}{COMMENTS_SUFFIX}"


def read_comments(path: Path) -> tuple[Comment, ...]:
    """The comments in one file, in the order they were written (§4.2).

    An absent file is (), not an error: most entries have none, so this is the
    ordinary case rather than a failure and the Builder needs no separate
    existence call (§6).

    Never sorted and never re-nested. Ordering is the Builder's decision, and
    reordering at rest makes the file no longer what was written (INV-6).
    """
    target = Path(path)
    text = _read_text(target)
    if text is None:
        return ()
    try:
        carried = json.loads(text)
    except ValueError as exc:
        # Never rewritten into something parseable (§6): a silent repair loses
        # what was there, and these are records nobody can retype.
        raise StoreError(f"{target.name} is not JSON: {exc}") from exc
    if not isinstance(carried, list):
        raise StoreError(
            f"{target.name} holds a {type(carried).__name__}, not a list of comments"
        )

    comments: list[Comment] = []
    for position, record in enumerate(carried):
        if not isinstance(record, dict):
            raise StoreError(
                f"{target.name}: comment {position} is a {type(record).__name__}, "
                f"not an object"
            )
        _refuse_the_wrong_comment_fields(record, position, target)
        comments.append(Comment(
            identifier=record["identifier"],
            author=record["author"],
            author_url=record["author_url"],
            date=_parse_date(record["date"], target),
            body=record["body"],
            parent=record["parent"],
        ))
    return tuple(comments)


def write_comments(folder: Path, slug: str, comments: tuple[Comment, ...]) -> Path:
    """Replace the comments file for `slug` whole (§4.1).

    Whole rather than one at a time: comments are read-only to the writer, so
    Import writes each entry's set once and there is no add-one-comment call
    to build.

    JSON rather than the entry format (§3 decision 6): a comment body may
    contain any line, including a blank one, so a text file holding many of
    them needs a delimiter no body can produce. Comments are also the one
    thing here he never writes -- records rather than his prose -- so the entry
    format's reason for existing does not reach them.
    """
    target = comments_path_for(folder, slug)
    # First because identifiers are the more basic property, not because the
    # order decides anything: either way the set is refused, and a mutation
    # probe swapping these two survived (INV-13).
    _refuse_unsound_identifiers(comments, target)
    _refuse_a_dangling_reply(comments, target)
    _refuse_a_zoned_date(comments, target)
    records = [
        {
            "identifier": comment.identifier,
            "author": comment.author,
            "author_url": comment.author_url,
            # The same format an entry's Date header uses, so one date rule
            # covers the whole Store (§4.2).
            "date": comment.date.strftime(_DATE_FORMAT),
            "body": comment.body,
            "parent": comment.parent,
        }
        for comment in comments
    ]
    text = json.dumps(records, indent=2, ensure_ascii=False) + "\n"
    _write_atomically(folder, target, text, prefix=".comments-", newline="\n")
    return target


def forwards_path_for(folder: Path) -> Path:
    """Where the forwards file sits (PRESS-0182 § 4.1). In a folder of its own,
    because move_to_bin refuses a file loose in `folder` and undo bins it."""
    return Path(folder) / FORWARDS_FOLDER / FORWARDS_FILE


def read_forwards(folder: Path) -> dict[str, str]:
    """Each old address mapped to the address it forwards to; {} where there
    is no file (PRESS-0182 § 4.1).

    Every key becomes a folder name on his site and he may open the file, so
    each slug is put to the same rule path_for uses.
    """
    return _read_mapping(forwards_path_for(folder),
                              lambda name: _refuse_illegal_slug(name, "an address"))


def write_forwards(folder: Path, forwards: dict[str, str]) -> Path:
    """Replace the forwards file whole, keys sorted (PRESS-0182 § 4.1)."""
    return _write_mapping(folder, forwards_path_for(folder), forwards)


def page_forwards_path_for(folder: Path) -> Path:
    """Where a renamed page's forwards sit (PRESS-0195 § 4.1): beside the
    entries' file, apart from it, because a page and an entry may share a
    name."""
    return Path(folder) / FORWARDS_FOLDER / PAGE_FORWARDS_FILE


def read_page_forwards(folder: Path) -> dict[str, str]:
    """Each renamed page's old name mapped to its new one; {} where there is
    no file (PRESS-0195 § 4.1). The homepage is never renamed, so `index` is
    refused on either side."""
    def check(name: str) -> None:
        html_path_for(folder, PAGES_FOLDER, name)
        if name == "index":
            raise StoreError("the homepage is never renamed")
    return _read_mapping(page_forwards_path_for(folder), check)


def write_page_forwards(folder: Path, forwards: dict[str, str]) -> Path:
    """Replace the page forwards file whole, keys sorted (PRESS-0195 § 4.1)."""
    return _write_mapping(folder, page_forwards_path_for(folder), forwards)


def address_forwards_path_for(folder: Path) -> Path:
    """Where a brought-in page's old addresses sit (PRESS-0210 § 4.10)."""
    return Path(folder) / FORWARDS_FOLDER / ADDRESS_FORWARDS_FILE


def _check_old_address(path: str) -> None:
    """A path a forward may be written at: relative, a page's suffix, and each
    segment one name the Store would keep, so it cannot leave the site."""
    if not path.casefold().endswith((".html", ".htm")):
        raise StoreError(f"{path!r} is not the address of a page")
    for segment in path.split("/"):
        _single_name(segment, "a file")


def read_address_forwards(folder: Path) -> dict[str, str]:
    """Each brought-in page's old path, from the site's root, mapped to the
    page's name; {} where there is no file (PRESS-0210 § 4.10)."""
    return _read_mapping(address_forwards_path_for(folder), _check_old_address,
                         lambda name: html_path_for(folder, PAGES_FOLDER, name))


def write_address_forwards(folder: Path, forwards: dict[str, str]) -> Path:
    """Replace the address forwards file whole, keys sorted (PRESS-0210 § 4.10)."""
    return _write_mapping(folder, address_forwards_path_for(folder), forwards)


def _read_mapping(target: Path, check, check_new=None) -> dict[str, str]:
    """A forwards file: a JSON object of names, each put to `check`, none
    mapped to itself. `check_new` checks a value where it differs in kind
    from its key."""
    carried = _read_json(target)
    if carried is _NO_FILE:
        return {}
    if not isinstance(carried, dict) or not all(
            isinstance(value, str) for value in carried.values()):
        raise StoreError(f"{target.name} is not an object of addresses")
    for old, new in carried.items():
        try:
            check(old)
            (check_new or check)(new)
        except StoreError as exc:
            raise StoreError(f"{target.name}: {exc}") from None
        if old == new:
            raise StoreError(f"{target.name} forwards {old!r} to itself")
    return carried


def _write_mapping(folder: Path, target: Path, forwards: dict[str, str]) -> Path:
    text = json.dumps(forwards, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    _write_atomically(folder, target, text, prefix=".forwards-", newline="\n")
    return target


def options_path_for(folder: Path) -> Path:
    """Where the options file sits (PRESS-0214 § 4.1). In a folder of its own,
    because move_to_bin refuses a file loose in `folder` and undo bins it."""
    return Path(folder) / OPTIONS_FOLDER / OPTIONS_FILE


def read_options(folder: Path) -> dict:
    """The site-wide options; {} where there is no file (PRESS-0214 § 4.1)."""
    target = options_path_for(folder)
    carried = _read_json(target)
    if carried is _NO_FILE:
        return {}
    if not isinstance(carried, dict):
        raise StoreError(f"{target.name} is not an object of options")
    return carried


def write_options(folder: Path, options: dict) -> Path:
    """Replace the options file whole, keys sorted (PRESS-0214 § 4.1)."""
    target = options_path_for(folder)
    text = json.dumps(options, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    _write_atomically(folder, target, text, prefix=".options-", newline="\n")
    return target


def journal_on(folder: Path) -> bool:
    """Whether the site has a journal. Absent means on, so a Store that never
    chose builds as it always did (PRESS-0214 § 3 decision 3)."""
    value = read_options(folder).get("journal", True)
    if not isinstance(value, bool):
        raise StoreError(f'{OPTIONS_FILE}: "journal" is not true or false')
    return value


def write_journal(folder: Path, on: bool) -> Path:
    """Set the journal on or off, keeping every other option."""
    options = read_options(folder)
    options["journal"] = on
    return write_options(folder, options)


@dataclass(frozen=True)
class Identity:
    """The site's name and short description (PRESS-0213 § 4.1), and the
    photographs chosen as its icon and sharing picture (PRESS-0227 § 4.1),
    and the language its published words are in (PRESS-0241 § 4.4)."""
    name: str
    description: str = ""
    icon: str = ""       # a photograph's name, or ""
    picture: str = ""    # a photograph's name, or ""
    language: str = ""   # a language's code; "" builds in English


def identity_path_for(folder: Path) -> Path:
    """Where the identity file sits. In a folder of its own, for the reason
    options_path_for gives."""
    return Path(folder) / IDENTITY_FOLDER / IDENTITY_FILE


# PRESS-0241 § 4.4; a script after the hyphen, as zh-hant, is § 4.8's.
_LANGUAGE_CODE = re.compile(r"[a-z]{2,3}(-[a-z]{4})?")


def identity_problem(identity: Identity) -> str | None:
    """Which answer is refused -- "name", "description", "icon", "picture"
    or "language" -- or None. A name is one non-blank line; a description is
    one line and may be empty. A picture is "" or a photograph's name not
    beginning with a dot, which a publish refuses (PRESS-0227 § 4.1). A
    language is "" or two or three lowercase letters, with a script of four
    after a hyphen (zh-hant), a code this Pressless may not know included
    (PRESS-0241 §§ 4.8 and 6)."""
    name = identity.name
    if not name.strip() or "\n" in name or "\r" in name:
        return "name"
    if "\n" in identity.description or "\r" in identity.description:
        return "description"
    for field in ("icon", "picture"):
        chosen = getattr(identity, field)
        if chosen and (chosen.startswith(".") or not _photograph_name(chosen)):
            return field
    if identity.language and not _LANGUAGE_CODE.fullmatch(identity.language):
        return "language"
    return None


def _photograph_name(name: str) -> bool:
    try:
        photograph_path_for(Path(), name)
    except StoreError:
        return False
    return True


# The fields an identity file always carries, as the first Pressless to write
# one did; any other is written only where it is set (PRESS-0227 § 4.1).
_IDENTITY_ALWAYS = ("name", "description")


def _refuse_identity(target: Path, problem: str) -> NoReturn:
    """Why identity_problem refused `problem`: one reason per field of
    Identity, written inside the raise as every Store message is."""
    raise StoreError(f"{target.name}: " + {
        "name": "the name is empty or holds a line break",
        "description": "the description holds a line break",
        "icon": "the icon is not a photograph's name",
        "picture": "the picture is not a photograph's name",
        "language": "the language is not a language's code",
    }[problem])


def read_identity(folder: Path) -> Identity | None:
    """The site's identity; None where there is no file (PRESS-0213 § 4.1)."""
    target = identity_path_for(folder)
    carried = _read_json(target)
    if carried is _NO_FILE:
        return None
    if not isinstance(carried, dict):
        raise StoreError(f"{target.name} is not an object")
    # By name, each absent field taking its default. The name has none, so a
    # file without one reads as dataclasses.MISSING, not text, and is refused.
    values = {field.name: carried.get(field.name, field.default)
              for field in fields(Identity)}
    script = carried.get("script", "")
    if not all(isinstance(value, str) for value in (*values.values(), script)):
        raise StoreError(
            f"{target.name}: the name, description, pictures and language must be text")
    if script and values["language"]:
        # PRESS-0241 § 4.8: the script has a field of its own, so an older
        # Pressless reads the language as the two letters it accepts.
        values["language"] = f"{values['language']}-{script}"
    identity = Identity(**values)
    problem = identity_problem(identity)
    if problem is not None:
        _refuse_identity(target, problem)
    return identity


def write_identity(folder: Path, identity: Identity) -> Path:
    """Write the identity whole, or refuse it before anything is written."""
    problem = identity_problem(identity)
    target = identity_path_for(folder)
    if problem is not None:
        _refuse_identity(target, problem)
    # PRESS-0227 § 4.1: a picture not chosen is left out, so an identity
    # without one is written as an older Pressless wrote it; so is a language
    # (PRESS-0241 § 4.4).
    held = {field.name: getattr(identity, field.name)
            for field in fields(Identity)
            if field.name in _IDENTITY_ALWAYS or getattr(identity, field.name)}
    if "-" in identity.language:     # PRESS-0241 § 4.8
        held["language"], held["script"] = identity.language.split("-")
    text = json.dumps(held, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    _write_atomically(folder, target, text, prefix=".identity-", newline="\n")
    return target


def style_code_path(folder: Path, *, waiting: bool = False) -> Path:
    """Where the site's style code sits (PRESS-0126 § 4.2); with `waiting`,
    the waiting look's (PRESS-0196 § 4.1)."""
    return look_path_for(folder, STYLE_CODE_NAME, waiting=waiting)


def look_path_for(folder: Path, name: str, *, waiting: bool = False) -> Path:
    """Where one of LOOK_FILES sits (PRESS-0196 § 4.1): the live look's, or
    with `waiting` the saved look waiting to be published."""
    if name not in LOOK_FILES:
        raise StoreError(f"{name!r} is not one of the look's files")
    return Path(folder) / (LOOK_WAITING_FOLDER if waiting else LOOK_FOLDER) / name


def look_waits(folder: Path) -> bool:
    """Whether a saved look waits to be published: any of LOOK_FILES in the
    waiting folder (PRESS-0196 § 4.1)."""
    return any(look_path_for(folder, name, waiting=True).is_file() for name in LOOK_FILES)


def read_style_code(folder: Path, *, waiting: bool = False) -> str | None:
    """The style code, decoded and otherwise untouched, as read_html reads a
    page; None where the Store holds none (PRESS-0126 § 4.2)."""
    return read_look_file(folder, STYLE_CODE_NAME, waiting=waiting)


def read_look_file(folder: Path, name: str, *, waiting: bool = False) -> str | None:
    """One of the look's files, decoded and otherwise untouched; None where
    the Store holds none (PRESS-0196 § 4.1)."""
    return _read_text(look_path_for(folder, name, waiting=waiting))


def read_look_bytes(folder: Path, name: str, *, waiting: bool = False) -> bytes | None:
    """One of the look's files, undecoded; None where the Store holds none."""
    return _read_bytes(look_path_for(folder, name, waiting=waiting))


def write_style_code(folder: Path, css: str, *, waiting: bool = False) -> Path:
    """Write the style code whole or not at all, its bytes as given, as
    write_html writes a page (PRESS-0126 § 4.2)."""
    return write_look_file(folder, STYLE_CODE_NAME, css, waiting=waiting)


def write_look_file(folder: Path, name: str, text: str, *, waiting: bool = False) -> Path:
    """Write one of the look's files whole or not at all, its bytes as given
    (PRESS-0196 § 4.2)."""
    target = look_path_for(folder, name, waiting=waiting)
    _write_atomically(folder, target, text, prefix=".look-", newline="")
    return target


def mark(folder: Path, *others: Path) -> str:
    """PRESS-0337 § 4.6: a digest of the relative path, size and modification
    time of every file in the Store's folders, photographs included, and of
    each of `others` (the settings file, which the build reads too). Equal
    marks mean nothing a press reads has changed."""
    handed = Path(folder)
    rows: list[str] = []
    try:
        # One walk and one status read per file: this runs per AI-helper
        # request, under the lock, over every photograph.
        for name in {*_BINNABLE, PHOTOGRAPHS_FOLDER}:
            for top, _, names in os.walk(handed / name, onerror=_raise_unless_gone):
                relative = Path(top).relative_to(handed).as_posix()
                for each in names:
                    found = _status_of_a_file(os.path.join(top, each))
                    if found is not None:
                        rows.append(f"{relative}/{each}\t{found.st_size}"
                                    f"\t{found.st_mtime_ns}")
        rows.sort()
        for other in others:
            if other.is_file():
                found = other.stat()
                rows.append(f"{other.name}\t{found.st_size}\t{found.st_mtime_ns}")
    except OSError as exc:
        raise StoreError(f"the Store's folders could not be read: {_why(exc)}") from exc
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()


def _raise_unless_gone(error: OSError) -> None:
    """os.walk's error hook for `mark`: a folder that is not there holds
    nothing, and any other failure to list one is the Store's to report."""
    if not isinstance(error, FileNotFoundError):
        raise error


def _status_of_a_file(path: str) -> os.stat_result | None:
    """`path`'s status where it is a file, following a link; else None. A
    link to nothing, and a name gone since the listing, are no file."""
    try:
        found = os.stat(path)
    except (FileNotFoundError, NotADirectoryError):
        return None
    return found if stat.S_ISREG(found.st_mode) else None


def _is_a_temporary(name: str) -> bool:
    """A name `_write_atomically` gives its temporary: a prefix starting with a
    dot, and safe_write's `.tmp` suffix."""
    return name.startswith(".") and name.endswith(".tmp")


# PRESS-0126 § 4.2: the folders whose files make a site. Not templates/, which
# every launch seeds, and not look/, options/ or identity/, which are no site on
# their own.
_SITE_FOLDERS = (
    PUBLISHED_FOLDER, DRAFTS_FOLDER, PAGES_FOLDER, FURNITURE_FOLDER,
    *WAITING_FOLDERS.values(), COMMENTS_FOLDER, PHOTOGRAPHS_FOLDER, FORWARDS_FOLDER,
)


def holds_a_site(folder: Path) -> bool:
    """Whether any of the folders that make a site holds a file. Setup offers
    the starter site only where this is False (PRESS-0126 § 4.4). A temporary
    a killed save left behind (`.<kind>-<random>.tmp`) is not his site."""
    handed = Path(folder)
    try:
        return any(child.is_file() and not _is_a_temporary(child.name)
                   for name in _SITE_FOLDERS if (handed / name).is_dir()
                   for child in (handed / name).iterdir())
    except OSError as exc:
        raise StoreError(f"the Store's folders could not be read: {_why(exc)}") from exc


def photograph_path_for(folder: Path, name: str) -> Path:
    """Where the original of the photograph `name` sits (§4.1).

    A weaker rule than the slug one, deliberately: §3 decision 10 leaves what
    a photograph's file may be called to PRESS-0016, and the archive's own
    attachment names would not pass a slug rule -- most carry an underscore.
    What is checked is the one thing a folder needs, that the name is a single
    path component and so cannot reach outside it (INV-11).

    The Store gives a photograph a place and nothing else. It neither copies
    nor opens one, and offers no call that could: putting an original there is
    Import's for the archive and PRESS-0016's afterwards, and the originals
    are never copied to the site folder.
    """
    return Path(folder) / PHOTOGRAPHS_FOLDER / _single_name(name, "a photograph")


def unplace_photograph(folder: Path, name: str) -> None:
    """Delete the original `name`. Only a take-in reversing its own
    placement into an empty Store calls this (PRESS-0218): a copy of what
    the repository still holds, never one of his. move_to_bin still refuses
    a photograph, so nothing else can reach one."""
    target = photograph_path_for(folder, name)
    try:
        target.unlink(missing_ok=True)
    except OSError as exc:
        raise StoreError(f"{name} could not be removed: {_why(exc)}") from exc


def file_path_for(folder: Path, name: str) -> Path:
    """Where the kept file `name` sits (PRESS-0197 § 4.3): refused by
    photograph_path_for's own check, since the names come the same way."""
    return Path(folder) / FILES_FOLDER / _single_name(name, "a file")


def _single_name(name: str, what: str) -> str:
    """`name`, where it is one path component Windows keeps as written."""
    if (
        not name
        or name in (".", "..")
        # Both separators, not just this platform's: a name carrying a
        # backslash is one component on Linux and two on Windows, and the app
        # runs on both.
        or "/" in name
        or "\\" in name
        or os.path.basename(name) != name
    ):
        raise StoreError(
            f"{name!r} is not a file name: {what}'s name is a single "
            f"path component, so that it cannot reach outside the folder it "
            f"was meant for"
        )
    if not _windows_keeps(name):
        raise StoreError(
            f"{name!r} is not a file name Windows keeps as written. It is "
            f"refused everywhere so {what} saved on one machine is kept "
            f"on the other"
        )
    return name


# §3 decision 10's refusals, beside safe_write.WINDOWS_DEVICES. No backslash here, unlike
# publisher.py's set: _single_name has already refused every separator.
_WINDOWS_FORBIDDEN = frozenset('<>:"|?*') | {chr(n) for n in range(32)}


def _windows_keeps(name: str) -> bool:
    """Whether Windows keeps `name` as written: no forbidden character, no
    trailing dot or space (Windows drops them), and no device name."""
    if name[-1] in ". " or _WINDOWS_FORBIDDEN & set(name):
        return False
    return not windows_device(name)


def windows_device(name: str) -> bool:
    """Whether Windows reads the file name `name` as a device, on
    safe_write's rule. sitefile refuses a member naming one."""
    return safe_write.windows_device(name)


def list_photographs(folder: Path) -> tuple[str, ...]:
    """The photograph file names, sorted, whole (§4.4).

    Whole rather than stemmed, unlike every other listing here: what a
    photograph's file is called is PRESS-0016's, so the Store cannot assume a
    suffix to strip. A file photograph_path_for refuses is passed over and
    named, on INV-12's rule (PRESS-0164).
    """
    names = _list_names(folder, PHOTOGRAPHS_FOLDER)
    return _only_usable(tuple((name, name) for name in names),
                        Path(folder) / PHOTOGRAPHS_FOLDER,
                        lambda name: photograph_path_for(folder, name))


def list_files(folder: Path) -> tuple[str, ...]:
    """The kept file names, sorted, whole, on list_photographs' rule
    (PRESS-0197 § 4.3)."""
    names = _list_names(folder, FILES_FOLDER)
    return _only_usable(tuple((name, name) for name in names),
                        Path(folder) / FILES_FOLDER,
                        lambda name: file_path_for(folder, name))


def _html_subfolder(kind: str) -> str:
    """Refuse a `kind` that is neither pages nor furniture, naming what was
    passed (§6)."""
    if kind not in (PAGES_FOLDER, FURNITURE_FOLDER):
        raise StoreError(
            f"kind is {kind!r}; the HTML the Store holds is either "
            f"{PAGES_FOLDER!r} or {FURNITURE_FOLDER!r}"
        )
    return kind


def _refuse_illegal_slug(name: str, what: str) -> None:
    """The one name rule, shared by every call that turns a name into a
    slug-shaped file name (§4.3).

    This is the Store's trust boundary. Every name reaching these calls came
    from a file the writer or the archive supplied, and a name is the only
    thing here that decides where a write lands -- so it is guarded once,
    where the name becomes a path, rather than in each caller (INV-3).
    """
    if not _legal(name):
        raise StoreError(
            f"{name!r} is not {what}: one or more of a-z, 0-9, '-' and another "
            f"alphabet's lower-case letters, and nothing else"
        )
    if name in safe_write.WINDOWS_DEVICES:
        raise StoreError(
            f"{name!r} is not {what}: Windows reserves it as a device name, "
            f"so a file called {name}{FILE_SUFFIX} there is not a file. It is "
            f"refused everywhere so an entry that saves on one machine saves "
            f"on the other"
        )


def _refuse_the_wrong_comment_fields(record: dict, position: int, target: Path) -> None:
    """§6: a comments file carrying a field the record does not have raises,
    naming the file and the field.

    Unlike an entry's unknown header field, which ADR-0001 keeps, an
    unexpected field here is most likely one §4.5 forbids -- the email address
    or the IP address WordPress collected around a comment.
    """
    unexpected = sorted(set(record) - set(_COMMENT_FIELDS))
    if unexpected:
        raise StoreError(
            f"{target.name}: comment {position} carries {unexpected!r}, which a "
            f"comment does not have. A comment is {list(_COMMENT_FIELDS)!r} "
            f"and nothing else"
        )
    missing = sorted(set(_COMMENT_FIELDS) - set(record))
    if missing:
        raise StoreError(
            f"{target.name}: comment {position} is missing {missing!r}"
        )
    for name in _COMMENT_FIELDS:
        if not isinstance(record[name], str):
            # Every field is text. Another type would escape as a raw
            # TypeError, or read as something else: a 0 parent is top-level
            # (PRESS-0135).
            raise StoreError(
                f"{target.name}: comment {position}'s {name} is a "
                f"{type(record[name]).__name__}, not text"
            )


def _refuse_unsound_identifiers(comments: tuple[Comment, ...], target: Path) -> None:
    """INV-13: refuse a set carrying an empty identifier, or two that are
    equal, before anything is written.

    A third guard beside the dangling-reply and zoned-date ones, and on the
    same ground: both faults are visible in the set handed in.

    The empty one is the sharp case, and it is why INV-5's guard cannot stand
    in for this one. "" is also `parent`'s top-level sentinel (§4.2), so a
    reply to such a comment carries a FALSY parent -- which the dangling check
    skips by construction, whichever order the two run in. It reads as
    top-level, and the Builder renders it at the root with nothing raised.

    A repeated identifier leaves the tree ambiguous instead: a reply resolves
    to whichever of the two the Builder reaches first.
    """
    seen: set[str] = set()
    for comment in comments:
        if not comment.identifier:
            raise StoreError(
                f"{target.name}: a comment has an empty identifier; nothing was "
                f"written. An empty identifier is also what a top-level "
                f"comment's parent holds, so a reply to this one would be "
                f"read as top-level rather than refused"
            )
        if comment.identifier in seen:
            raise StoreError(
                f"{target.name}: two comments share the identifier "
                f"{comment.identifier!r}; nothing was written. A reply naming "
                f"it could not say which of the two it answers"
            )
        seen.add(comment.identifier)


def _refuse_a_dangling_reply(comments: tuple[Comment, ...], target: Path) -> None:
    """INV-5: refuse a set in which a reply names a parent that set does not
    hold, before anything is written.

    The Builder has to render a tree, and a parent that is not there is a tree
    it cannot build; refusing at the write is where the caller still knows
    what it dropped. The export spells a top-level comment's parent `0` and
    the Store treats any non-empty parent as naming another comment, so a `0`
    carried through unchanged arrives here as a dangling reply and the whole
    archive is refused (§4.2). Turning the export's fields into a Comment is
    PRESS-0007's.
    """
    held = {comment.identifier for comment in comments}
    for comment in comments:
        if comment.parent and comment.parent not in held:
            raise DanglingReply(
                f"{target.name}: comment {comment.identifier!r} replies to "
                f"{comment.parent!r}, which is not in the same set; nothing "
                f"was written"
            )


def _refuse_a_zoned_date(comments: tuple[Comment, ...], target: Path) -> None:
    """INV-6: refuse a comment whose date carries a zone, before anything is
    written -- the rule an entry's Date already takes (PRESS-0067 item 6).

    §4.2's format holds no offset, so strftime would drop one in silence and
    the value would read back as a wall clock from somewhere else. That is
    part of a field lost across the round trip INV-6 requires, so refusing is
    what makes INV-6 holdable. A fraction of a second is not refused, for the
    reason the entry path gives: it misorders nothing, and refusing it would
    reject datetime.now().

    read_comments builds every date with strptime, so only a caller that
    builds its own comments can hand one in.
    """
    for comment in comments:
        date = comment.date
        if date.tzinfo is not None and date.tzinfo.utcoffset(date) is not None:
            raise StoreError(
                f"{target.name}: comment {comment.identifier!r} carries the time "
                f"zone {date.tzinfo}, and a comment's date is written without "
                f"one -- the offset would be dropped in silence and the "
                f"comment stored at a wall clock from somewhere else. Drop "
                f"the offset and keep the wall clock before writing; nothing "
                f"was written"
            )


def _handed(folder: Path) -> Path:
    """The folder a caller handed, refused where it is not a folder: a mistyped
    folder is not a Store to list or to start filling (§6). Every listing and
    `_write_atomically` start here."""
    handed = Path(folder)
    if not handed.is_dir():
        raise StoreError("the folder handed to the Store is not a folder")
    return handed


def _raw_names(subfolder: Path, suffix: str) -> tuple[tuple[str, str], ...]:
    """Every (name, file name) the folder holds, nothing judged (§4.4).

    The file name is carried beside the stripped one because a notice has to
    NAME the file it passed over, and stripping loses it: a file called exactly
    `.txt` strips to the empty string, and a folder path with that joined on is
    the folder.

    The RAW names, deliberately, and not `_slugs_in`'s folded set: that set
    already drops a file called exactly `.txt`, so a listing built on it passes
    that file over in silence -- the one unusable name reaching production
    today, and the answer §4.4 rejects (INV-12).

    `suffix` is lower case and matched A-Z folded, as _slugs_in matches it.
    The entries, page and template listings share this helper, each after
    `_handed` has refused a mistyped folder; the whole-name listings use
    _list_names. A missing subfolder holds nothing (§6).
    """
    if not subfolder.is_dir():
        return ()
    return tuple(sorted(
        (path.name[: -len(suffix)], path.name)
        for path in subfolder.iterdir()
        if path.is_file() and _folded(path.name).endswith(suffix)
    ))


def _only_usable(
    names: tuple[tuple[str, str], ...], subfolder: Path, compose
) -> tuple[str, ...]:
    """The names `compose` accepts, naming each one it refuses (INV-12).

    `compose` is the listing's OWN path_for, not the shared name rule: for the
    furniture folder that is the furniture set as well, and a legal slug which
    is not one of the three is passed over like any other.

    Neither of the obvious answers. Filtering in silence loses the writer's
    file from the app's view while it sits in his folder, and S3 invites him
    into that folder; raising lets one hand-dropped file abort a whole build.

    What is RETURNED is one name per slug, per §4.3: two names differing only
    in the suffix's case are one address, and the raw names are what is judged
    rather than what is handed back.
    """
    usable: dict[str, None] = {}   # ordered, and a set's lookup
    for name, file_name in names:
        try:
            compose(name)
        except StoreError as exc:
            notify(StoreNotice("notice.store.passed_over",
                               file=f"{subfolder.name}/{file_name}", reason=str(exc)),
                   stacklevel=3)
            continue
        usable.setdefault(name)
    return tuple(usable)


def _list_names(folder: Path, subfolder: str) -> tuple[str, ...]:
    """Whole file names in one subfolder, sorted, opening nothing (§4.4), for
    list_photographs and list_files. The entry, page and template listings
    strip a suffix and use _raw_names instead.

    A missing subfolder lists nothing rather than raising: these folders are
    the Store's own layout rather than the caller's, so a fresh install needs
    no setup step for them (§6), the same answer _raw_names gives.
    """
    handed = _handed(folder)
    destination = handed / subfolder
    if not destination.is_dir():
        return ()
    return tuple(sorted(
        path.name for path in destination.iterdir() if path.is_file()
    ))


def _entry_text(entry: Entry) -> str:
    """One entry file's text: the recognised fields the entry HAS, in §4.2's
    order, then any extra fields in their original order, then the blank line,
    then the body.

    Slug and Date are always written and are never empty; Title, Categories
    and Tags appear only where they carry a value (§4.2). Writing the five
    unconditionally added two empty lines to every entry of twelve imported
    years -- Pressless editing files nobody asked it to change, against a
    design that promises elsewhere they survive the round trip. Nothing is
    lost by it: `read` takes an absent one as empty, so an omitted line and an
    empty one parse alike.

    Shared by `write` and `write_template` because a template IS an entry file
    (§4.2), and the rule is the emitter's, so it reaches both. Entry.extra
    carries no anchor into the recognised fields, and inventing one would buy
    an ordering nothing reads.
    """
    lines = []
    if entry.title:
        lines.append(f"Title: {entry.title}")
    lines.append(f"Slug: {entry.slug}")
    lines.append(f"Date: {entry.date.strftime(_DATE_FORMAT)}")
    if entry.categories:
        lines.append(f"Categories: {LIST_SEPARATOR.join(entry.categories)}")
    if entry.tags:
        lines.append(f"Tags: {LIST_SEPARATOR.join(entry.tags)}")
    lines.extend(f"{name}: {value}" for name, value in entry.extra)
    return "\n".join(lines) + "\n\n" + entry.body


def _is_windows() -> bool:
    """The wide-grant notice's platform test, read at call time so a test can
    patch this module's notice alone (§4.5). The platform rule itself, and
    why it is not `os.name`, is safe_write._is_windows."""
    return safe_write._is_windows()


def _report_a_wide_grant(handle: int, target: Path) -> None:
    """Say so where the mount granted more than owner-only (§4.5, INV-11).

    `safe_write.wider_than_owner` reads the grant off the descriptor, the
    check `credentials.py` refuses on (PRESS-0042). Its predicate is any group
    or other bit, and not `tests/_mode_support.py`'s exact `0600`, which asks the different
    question of whether the mount enforces modes at all.

    Credentials REFUSES here and this reports, because his own writing is not a
    secret and refusing would stop him saving to a memory stick.

    Windows is outside it: `mkstemp` never grants `0600` there, so the grant is
    identical in the case that must report and the case that must not, and
    nothing else in the folder can tell them apart.
    """
    if _is_windows():
        return
    granted = safe_write.wider_than_owner(handle)
    if granted:
        notify(StoreNotice("notice.store.not_private", file=target.name,
                           mode=f"{granted:03o}"), stacklevel=2)


def _write_atomically(
    folder: Path, target: Path, text: str, *, prefix: str, newline: str
) -> None:
    """A temporary file in the destination folder, then os.replace over the
    target -- atomic on both systems, so an interrupted save leaves the
    previous file rather than half a new one (§4.5, INV-3).

    The destination subfolder is created; the handed folder is not. A mistyped
    folder is not a folder to start filling (§6).

    `newline` is named by every caller rather than defaulted: Python's default
    is the platform's, so an unnamed write produces CRLF on Windows. A file
    shown to the writer as he wrote it -- a page, a look file -- passes "" to
    turn translation off and keep its bytes; every other passes "\\n" (§4.2).
    """
    _handed(folder)
    destination = Path(target).parent
    try:
        destination.mkdir(exist_ok=True)
    except OSError as exc:
        raise StoreError(
            f"{destination.name} could not be created: {_why(exc)}"
        ) from exc

    # UnicodeError joins OSError because INV-9 covers it: text UTF-8 cannot
    # encode -- a lone surrogate in a body -- is a value the format cannot
    # carry, and the up-front check cannot see it, since it inspects header
    # values rather than the encoded bytes (PRESS-0067 item 5). A TypeError
    # from a caller passing the wrong type is NOT covered and still escapes
    # raw: that is a bug in the caller, and StoreError would hide it.
    try:
        write_whole(target, text, prefix=prefix, newline=newline,
                    check=lambda handle: _report_a_wide_grant(handle, target))
    except (OSError, UnicodeError) as exc:
        raise StoreError(f"{target.name} could not be written: {_why(exc)}") from exc
